"""Entitás- és relációkinyerés (a végleges „Hybrid v4” módszer) – élő LLM/GLiNER futás.

A folyamat bekezdések listáján négy lépésben:
  1. GLiNER 2.5 (fastino/gliner2.5-multi-v1, magyar kategórialeírások, küszöb 0,35)
     – független entitásfelismerés, 3000 karakteres, 300 karakteres átfedésű darabokon.
  2. GPT-4o-mini – ugyanazzal a 15 kategóriás ontológiával, szintén függetlenül.
  3. A kettő egyesítése, majd GPT-4o-mini kanonizálás: minden (felszíni alak, típus) párhoz
     egy szótári alakot rendel. Nem adhat hozzá, nem törölhet és nem tipizálhat át.
     Ha a két modell más típust adott ugyanarra a kanonikus névre: a GLiNER típusa nyer
  4. GPT-4o-mini relációkinyerés, KIZÁRÓLAG a végleges entitások között.

A 4. lépés után az assemble() állítja elő a gráf JSON-jeit (entitások, említések, relációk).
"""
from __future__ import annotations

from collections import Counter, defaultdict
import json
import re
import unicodedata
from typing import Literal

from pydantic import BaseModel, Field

from rendszer import config
from rendszer import llm

# Beállítások (config-ból)
GLINER_MODEL = "fastino/gliner2.5-multi-v1"
GLINER_THRESHOLD = 0.35
CHUNK_SIZE, CHUNK_OVERLAP = 3000, 300      # karakter; GLiNER és GPT is ezt használja
MODEL = config.KEYWORD_MODEL               # gpt-4o-mini

# A 15 kategóriás jogi ontológia: angol rövid leírás (GPT) és magyar leírás (GLiNER).
ONTOLOGY = {
    "person": "konkrét természetes személy",
    "organization": "konkrét szervezet, hatóság, intézmény vagy vállalkozás",
    "legal role": "jogilag meghatározott szereplő vagy szerep, pl. adóalany, tag, képviselő",
    "status": "jogi állapot vagy minősítés",
    "right": "jog vagy jogosultság",
    "obligation": "jogi kötelezettség, felelősség vagy előírt magatartás",
    "condition": "jogi feltétel vagy előfeltétel",
    "procedure": "formális jogi, hatósági vagy adózási eljárás vagy eljárási cselekmény",
    "application": "kérelem vagy kérvény",
    "declaration": "nyilatkozat, hozzájárulás, bejelentés vagy beleegyezés",
    "permission": "engedély, jóváhagyás vagy hivatalos hozzájárulás",
    "deadline": "jogilag releváns határidő, időtartam vagy időpont",
    "event": "jogilag releváns esemény vagy változás, pl. létrejövetel, csatlakozás, kiválás, megszűnés",
    "legal consequence": "joghatás, szankció vagy más jogkövetkezmény",
    "legal concept": "explicit, jogilag jelentős fogalom, amely nem illik pontosabban más típusba",
}
ONTOLOGY_HU = {
    "személy": "A jogszabály szövegében kifejezetten megnevezett konkrét természetes személy.",
    "szervezet": "Konkrét szervezet, hatóság, intézmény, vállalkozás vagy más szervezeti egység.",
    "jogi szerep": "Jogilag meghatározott szereplő vagy szerep, például adóalany, csoporttag, képviselő, jogelőd vagy jogutód.",
    "jogi státusz": "Személy, szervezet vagy jogalany jogi állapota, minősítése vagy jogilag releváns helyzete.",
    "jog": "Jogszabály által biztosított jog, jogosultság, felhatalmazás vagy lehetőség.",
    "kötelezettség": "Jogszabályból eredő kötelezettség, teljesítési kötelezettség, vállalás vagy előírt magatartás.",
    "feltétel": "Olyan követelmény vagy előfeltétel, amelynek teljesülése jogi szabályt vagy joghatást befolyásol.",
    "eljárás": "Jogi, hatósági, adózási, felszámolási, kényszertörlési vagy más formális eljárás, illetve eljárási cselekmény.",
    "kérelem": "Jogszabály alapján benyújtott formális kérelem, kérvény vagy igény.",
    "nyilatkozat": "Jogszabály szerinti nyilatkozat, hozzájárulás, bejelentés, beleegyezés vagy kötelezettségvállalás.",
    "engedély": "Hatósági engedély, jóváhagyás, felhatalmazás vagy hivatalos hozzájárulás.",
    "határidő": "Jogilag releváns határidő, időtartam vagy meghatározott időpont, amelyhez cselekmény vagy joghatás kapcsolódik.",
    "jogi esemény": "Jogilag releváns esemény vagy változás, például létrejövetel, csatlakozás, kiválás, megszűnés vagy jogutódlás.",
    "jogkövetkezmény": "Cselekményből, mulasztásból, feltételből vagy eseményből eredő joghatás, szankció, felelősségi vagy más jogkövetkezmény.",
    "jogi fogalom": "A jogszabályban kifejezetten szereplő, jogilag jelentős fogalom, amely nem sorolható pontosabban valamely más kategóriába.",
}
HU_TO_CANONICAL = dict(zip(ONTOLOGY_HU, ONTOLOGY))   # magyar címke -> angol típusnév (azonos sorrend)

EntityType = Literal[
    "person", "organization", "legal role", "status", "right", "obligation", "condition",
    "procedure", "application", "declaration", "permission", "deadline", "event",
    "legal consequence", "legal concept",
]


# ---------------------------------------------------------------- az LLM-válaszok sémái
class GPTEntity(BaseModel):
    text: str = Field(description="Verbatim continuous substring from the supplied legal text.")
    type: EntityType


class GPTEntityList(BaseModel):
    entities: list[GPTEntity]


class NormalizationDecision(BaseModel):
    candidate_id: str
    canonical_name: str


class NormalizationDecisionList(BaseModel):
    decisions: list[NormalizationDecision]


class Relation(BaseModel):
    source: str
    relation: str
    target: str


class RelationList(BaseModel):
    relations: list[Relation]


# Segédfüggvények
def norm(text: str) -> str:
    """Kisbetűs, egységes kötőjelű, egy szóközös alak (összehasonlításhoz)."""
    text = unicodedata.normalize("NFKC", text or "").lower().replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", text).strip()


def overlapping_chunks(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
    """(darab, kezdőpozíció) párok; a vágás lehetőleg szóköznél, a darabok overlap karakterrel átfednek."""
    n, start = len(text), 0
    while text and start < n:
        end = min(n, start + size)
        if end < n:
            space = text.rfind(" ", start + size // 2, end)
            if space > start:
                end = space
        if text[start:end].strip():
            yield text[start:end], start
        if end >= n:
            break
        next_start = max(0, end - overlap)
        if next_start > 0:
            space = text.find(" ", next_start, min(n, next_start + 80))
            if space != -1:  
                next_start = space + 1
        start = next_start if next_start > start else end


def exact_spans(haystack: str, needle: str) -> list[tuple[int, int]]:
    """A szövegrészek összes előfordulása; ha pontosan nincs, kisbetűsítve keresi."""
    for h, n in ((haystack, needle), (haystack.lower(), needle.lower())):
        spans, start = [], 0
        while needle and (i := h.find(n, start)) >= 0:
            spans.append((i, i + len(needle)))
            start = i + max(1, len(needle))
        if spans:
            return spans
    return []


def dedupe(items: list[dict]) -> list[dict]:
    """Azonos (forrás, pozíció, szöveg, típus, felismerő) találatokból a legnagyobb pontszámú marad."""
    score = lambda d: -1.0 if d.get("score") is None else float(d["score"]) 
    best = {}
    for item in items:
        key = (item.get("source_id"), int(item.get("start", -1)), int(item.get("end", -1)),
               norm(item.get("text", "")), item.get("ontology_label"), item.get("detected_by"))
        if key not in best or score(item) > score(best[key]):
            best[key] = item
    return sorted(best.values(), key=lambda x: (x.get("source_id", ""), int(x.get("start", -1)),
                                                int(x.get("end", -1)), x.get("ontology_label", "")))


def occurrence(doc: dict, start: int, end: int, native: str, label: str, score, by: str) -> dict:
    """Egy találat rekordja a bekezdésen belüli pozícióval."""
    span = doc["text"][start:end]
    return {"source_id": doc["source_id"], "graph_id": doc["graph_id"], "section_number": doc["number"],
            "text": span, "raw_text": span, "source_span": span, "native_label": native,
            "ontology_label": label, "score": score, "start": start, "end": end, "detected_by": by}


def ontology_prompt() -> str:
    return "\n".join(["Use ONLY these entity types:"] + [f"- {k}: {v}" for k, v in ONTOLOGY.items()])


# 1. GLiNER
def extract_gliner(docs: list[dict], threshold: float = GLINER_THRESHOLD) -> list[dict]:
    """GLiNER 2.5 találatok; a 0,35 alatti konfidenciájúakat eldobja."""
    from gliner2 import AutoExtractor

    model = AutoExtractor.from_pretrained(GLINER_MODEL)
    found = []
    for doc in docs:
        print(f"  GLiNER: {doc['source_id']}")
        for chunk, offset in overlapping_chunks(doc["text"]):
            result = model.extract_entities(chunk, ONTOLOGY_HU, include_confidence=True, include_spans=True)
            for native, entities in result.get("entities", {}).items():
                label = HU_TO_CANONICAL.get(str(native))
                if label is None:
                    continue
                for e in entities:
                    score = e.get("confidence")
                    if score is not None and float(score) < threshold:
                        continue
                    found.append(occurrence(doc, offset + int(e["start"]), offset + int(e["end"]),
                                            str(native), label, None if score is None else float(score), "gliner"))
    return dedupe(found)


# 2. GPT
GPT_ENTITY_PROMPT = f"""
You are an entity extractor for Hungarian legal text.

{ontology_prompt()}

Rules:
1. Extract ALL explicit legally meaningful entities supported by the current text.
2. Do not invent information and do not infer entities absent from the text.
3. `text` MUST be copied VERBATIM from the supplied text as one continuous span.
4. Do not lemmatize or canonicalize the raw `text` field.
5. Prefer the SMALLEST ATOMIC span that still expresses one complete legal entity.
6. Do not output whole clauses, sentences, lists of multiple entities, section numbers,
   paragraph numbers, footnote markers, or generic grammatical fragments.
7. Use only the supplied ontology. Do not create new types.
8. This extraction is independent: you are not given GLiNER predictions.
""".strip()


def extract_gpt(docs: list[dict]) -> list[dict]:
    """GPT-4o-mini találatok; a visszaadott szöveget a bekezdésben megkeresve kap pozíciót."""
    found = []
    for doc in docs:
        print(f"  GPT entities: {doc['source_id']}")
        for index, (chunk, offset) in enumerate(overlapping_chunks(doc["text"]), start=1):
            user = f"SOURCE_ID: {doc['source_id']}\nCHUNK_INDEX: {index}\n\nHUNGARIAN LEGAL TEXT:\n{chunk}"
            parsed = llm.parse(GPT_ENTITY_PROMPT, user, GPTEntityList, model=MODEL, store=False)
            for e in parsed.entities:
                for start, end in exact_spans(chunk, e.text):   # a szöveg minden előfordulása találat
                    found.append(occurrence(doc, offset + start, offset + end, e.type, e.type, None, "gpt"))
    return dedupe(found)


# 3. egyesítés + kanonizálás
CANONICAL_PROMPT = f"""
You are the CANONICAL NORMALIZATION stage of a Hungarian legal knowledge-graph pipeline.

The entities were ALREADY extracted independently by GLiNER and GPT.
You are NOT performing entity extraction, filtering, validation, or type classification.

{ontology_prompt()}

For every supplied candidate, return exactly one canonical_name.

STRICT RULES:
1. You MUST NOT add a new entity.
2. You MUST NOT delete or reject an entity.
3. You MUST NOT change or reinterpret its supplied ontology type.
4. Only normalize the entity surface to a short, context-independent Hungarian form.
5. Preserve the SAME entity meaning. Do not broaden or narrow it semantically.
6. Prefer dictionary/nominative form, singular where appropriate.
7. Remove inflection and purely grammatical/contextual wrappers only when they are not part of the entity itself.
8. Preserve meaningful multi-word legal terms.
9. Do not invent synonyms or information absent from the supplied surface/context.
10. Do not expand an abbreviation unless the supplied context explicitly defines it.
11. If the surface is already canonical, return it unchanged.

Examples of normalization style only:
- "kérelmének" -> "kérelem"
- "engedélyeket" -> "engedély"
- "jogutódok" -> "jogutód"
""".strip()


def canonicalize(gliner: list[dict], gpt: list[dict], docs: list[dict], batch: int = 30) -> list[dict]:
    """A két találatlista egyesítése és kanonikus névre képezése (típusütközés-feloldással)."""
    union = dedupe([dict(x) for x in gliner] + [dict(x) for x in gpt])
    text_of = {d["source_id"]: d["text"] for d in docs}

    # (felszíni alak, típus) csoportok; mindegyikhez legfeljebb 2 különböző szövegkörnyezet
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for item in union:
        groups[(norm(item["text"]), item["ontology_label"])].append(item)
    candidates = []
    for i, (key, occs) in enumerate(sorted(groups.items(), key=lambda kv: kv[0]), start=1):
        contexts, seen = [], set()
        for o in occs:
            if o["source_id"] not in text_of:
                continue
            t, s, e = text_of[o["source_id"]], int(o["start"]), int(o["end"])
            context = t[max(0, s - 180):min(len(t), e + 180)]
            if norm(context) and norm(context) not in seen:
                contexts.append(context)
                seen.add(norm(context))
            if len(contexts) >= 2:
                break
        candidates.append({"candidate_id": f"n{i}", "surface": occs[0]["text"], "type": key[1],
                           "detected_by": sorted({o["detected_by"] for o in occs}),
                           "occurrence_count": len(occs), "contexts": contexts, "_key": key})

    # 30-as csomagokban kérjük a kanonikus neveket; hibás vagy hiányzó válasznál marad az eredeti alak
    canonical = {}
    for start in range(0, len(candidates), batch):
        part = candidates[start:start + batch]
        public = [{k: c[k] for k in ("candidate_id", "surface", "type", "detected_by", "occurrence_count", "contexts")}
                  for c in part]
        user = ("Normalize every already extracted entity below. Return exactly one decision per candidate_id.\n\n"
                + json.dumps(public, ensure_ascii=False, indent=2))
        parsed = llm.parse(CANONICAL_PROMPT, user, NormalizationDecisionList, model=MODEL, store=False)
        supplied, decided = {c["candidate_id"]: c for c in part}, {}
        for d in parsed.decisions:
            if d.candidate_id in supplied and d.candidate_id not in decided:
                name = d.canonical_name.strip()
                plausible = norm(name) and len(norm(name)) <= 180 and not re.fullmatch(r"[\W_]+", norm(name))
                decided[d.candidate_id] = name if plausible else supplied[d.candidate_id]["surface"].strip()
        for c in part:
            canonical[c["_key"]] = decided.get(c["candidate_id"], c["surface"].strip())

    mapped = []
    for o in union:
        name = canonical.get((norm(o["text"]), o["ontology_label"]), o["text"].strip())
        mapped.append({**o, "raw_text": o["text"], "canonical_name": name, "text": name})

    # Típusütközés: ha van GLiNER-találat, csak azok szavaznak; holtversenyben a GLiNER-konfidencia dönt.
    by_name: dict[str, list[dict]] = defaultdict(list)
    for o in mapped:
        by_name[norm(o["canonical_name"])].append(o)
    chosen, source, variants = {}, {}, {}
    for key, occs in by_name.items():
        g = [o for o in occs if o["detected_by"] == "gliner"]
        p = [o for o in occs if o["detected_by"] == "gpt"]
        counts = Counter(o["ontology_label"] for o in (g or p))
        tied = sorted(t for t, c in counts.items() if c == max(counts.values()))
        if len(tied) > 1 and g:
            best = {t: max([float(o["score"]) for o in g if o["ontology_label"] == t and o.get("score") is not None]
                           or [-1.0]) for t in tied}
            tied = sorted(tied, key=lambda t: (-best[t], t))
        chosen[key] = tied[0]
        source[key] = "+".join(n for n, lst in (("gliner", g), ("gpt", p)) if lst)
        variants[key] = sorted({o["raw_text"] for o in occs if o.get("raw_text")})
    return dedupe([{**o, "ontology_label": chosen[k], "native_label": chosen[k], "detected_by": source[k],
                    "surface_variants": variants[k]}
                   for o in mapped for k in [norm(o["canonical_name"])]])


# 4. relációk
RELATION_PROMPT = """
Extract explicit semantic relationships from Hungarian legal text.

IMPORTANT:
- The entity list is FINAL and CLOSED.
- `source` and `target` MUST be copied exactly from the supplied canonical entity list.
- Do NOT create new entities.
- Do NOT use a surface variant if a canonical name is supplied.
- Extract only relationships explicitly supported by the text.
- Use concise UPPERCASE_SNAKE_CASE relation names.
- Do not create self-relations unless the text explicitly requires one.
""".strip()


def extract_relations(docs: list[dict], canonical: list[dict]) -> dict[str, list[dict]]:
    """Bekezdésenként a relációk; csak a darabban előforduló kanonikus entitások között."""
    by_source: dict[str, list[dict]] = defaultdict(list)
    for o in canonical:
        by_source[o["source_id"]].append(o)
    out: dict[str, list[dict]] = defaultdict(list)
    for doc in docs:
        seen = set()
        for chunk, start in overlapping_chunks(doc["text"]):
            end = start + len(chunk)
            names = sorted({o["canonical_name"] for o in by_source.get(doc["source_id"], [])
                            if int(o["end"]) > start and int(o["start"]) < end})
            if len(names) < 2:                                   # egy entitás között nincs reláció
                continue
            user = (f"SECTION: {doc['number']}\n\nCANONICAL ENTITIES:\n{json.dumps(names, ensure_ascii=False, indent=2)}"
                    f"\n\nLEGAL TEXT:\n{chunk}")
            parsed = llm.parse(RELATION_PROMPT, user, RelationList, model=MODEL, store=False)
            allowed = {norm(n): n for n in names}
            for r in parsed.relations:
                a, b = allowed.get(norm(r.source)), allowed.get(norm(r.target))
                kind = re.sub(r"[^A-Z0-9_]+", "_", r.relation.upper()).strip("_")   # pl. "MEGÁLLAPÍTÁS" -> "MEG_LLAP_T_S"
                if a is None or b is None or not kind or (a, kind, b) in seen:
                    continue                                     # ismeretlen végpont vagy ismétlés
                seen.add((a, kind, b))
                out[doc["source_id"]].append({"source": a, "relation": kind, "target": b})
    return out


# 5. gráf-JSON-ok összeállítása
def key(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def assemble(docs: list[dict], canonical: list[dict], relations: dict[str, list[dict]]):
    """A gráf JSON-jai: (entitások, említések, relációk)."""
    text_of = {d["source_id"]: d["text"] for d in docs}
    number_of = {d["source_id"]: d["number"] for d in docs}
    names, mentions = {}, {}
    for o in canonical:
        sid, s, e = o["source_id"], int(o["start"]), int(o["end"])
        span = text_of[sid][s:e]
        if (o.get("raw_text") or o.get("source_span")) != span:
            raise ValueError(f"Az entitás pozíciója nem forráshű: {sid}, {s}:{e}")
        name, kind, k = o["canonical_name"].strip(), o["ontology_label"], key(o["canonical_name"])
        if k in names and names[k]["type"] != kind:
            raise ValueError(f"Azonos fogalom ellentmondó típussal: {name}")
        names.setdefault(k, {"name": name, "type": kind, "extraction_method": "gliner_gpt_canonical_union_v4"})
        m = mentions.setdefault((sid, k), {"number": number_of[sid], "entity_key": k, "spans": set(), "by": set()})
        m["spans"].add(span)
        m["by"].update(o["detected_by"].split("+"))
    entities = [dict(v) for _, v in sorted(names.items())]
    mention_rows = [{"number": m["number"], "entity": names[m["entity_key"]]["name"], "spans": sorted(m["spans"]),
                     "detected_by": "+".join(sorted(m["by"]))} for _, m in sorted(mentions.items())]
    in_section = defaultdict(set)
    for sid, k in mentions:
        in_section[sid].add(k)
    relation_rows, seen = [], set()
    for sid, found in relations.items():
        for r in found:
            a, b = key(r["source"]), key(r["target"])
            if a not in in_section[sid] or b not in in_section[sid]:
                raise ValueError(f"Reláció végpontja nincs meg az adott bekezdésben: {sid}")
            row = {"source": names[a]["name"], "target": names[b]["name"], "kind": r["relation"],
                   "section": number_of[sid], "extraction_method": "gpt_over_canonical_entities_v4"}
            t = (row["source"], row["target"], row["kind"], row["section"])
            if t not in seen:
                seen.add(t)
                relation_rows.append(row)
    return entities, mention_rows, relation_rows


def run(units: list[dict], graph_id: str) -> tuple[list, list, list]:
    """A teljes 1–5. lépés egy bekezdéslistára."""
    docs = [{"source_id": f"{graph_id}:{u['number']}", "graph_id": graph_id, "number": u["number"],
             "text": u["text"]} for u in units]

    print(f"[1/4] GLiNER 2.5: {len(docs)} bekezdés")
    gliner = extract_gliner(docs)
    print("[2/4] GPT: független entitáskinyerés")
    gpt = extract_gpt(docs)
    print("[3/4] Egyesítés és kanonizálás")
    canonical = canonicalize(gliner, gpt, docs)
    print("[4/4] Relációkinyerés a végleges entitások között")
    relations = extract_relations(docs, canonical)
    return assemble(docs, canonical, relations)
