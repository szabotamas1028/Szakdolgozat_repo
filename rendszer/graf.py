"""A tudásgráf (7.3.2): felépítés a PDF-ből, betöltés a Neo4j-ba, visszaolvasás a Neo4j-ból.

Négy gráf van, mindegyik egy bekezdéslistából épül:
  afa                    ÁFA 8. §, 20 bekezdés                          kérdés-válasz rendszer
  szja                   SZJA 59–62. §, 4 szakasz                       kérdés-válasz rendszer
  contra_v2_afa_levonas  ÁFA 119–137. § + 20 beszúrt tesztbekezdés      ellentmondáskereső
  contra_v2_szja_vagyon  SZJA 58–64/A. § + 20 beszúrt tesztbekezdés     ellentmondáskereső

Egy gráf: Section (bekezdések, embeddinggel), Entity (GLiNER 2.5 + GPT-4o-mini, Hybrid v4;
kinyeres.py), MENTIONS, RELATION (GPT-4o-mini) és REFERS_TO (hivatkozasok.py). A build() a
Neo4j-ba tölti (adatbazis.py). A keresés és a detektor a Graph osztályon keresztül a Neo4j-ból olvas.
"""
from __future__ import annotations

from collections import defaultdict
import re

from rendszer import adatbazis, config, kinyeres, llm
from rendszer.hivatkozasok import reference_edges
from rendszer.korpusz import load_sections, sha
from rendszer.tesztkeszlet import cases_for_law

AFA, SZJA = "2007. évi CXXVII. törvény az általános forgalmi adóról", "1995. évi CXVII. törvény a személyi jövedelemadóról"
NAMES = {
    "afa": AFA, "szja": SZJA,
    "contra_v2_afa_levonas": "TESZT: " + AFA + " – 119–137. § + beszúrások",
    "contra_v2_szja_vagyon": "TESZT: " + SZJA + " – 58–64/A. § + beszúrások",
}


# A Gráfok bekezdései
def afa_8_paragraphs() -> list[dict]:
    """ÁFA 8. § bekezdésekre bontva (a szöveg vágás nélkül)."""
    section = load_sections(config.JOGSZABALYOK / "afa.pdf", "8. §", "8. §")[0]
    text = section["text"]
    # bekezdéshatár: "(k) Nagybetű", előtte mondatvég; a "(3) bekezdés" típusú hivatkozás nem határ
    marks = [m for m in re.finditer(r"(?<!\S)\(([1-9][0-9]*[a-z]?)\)\s*(?P<first>\S)", text)
             if m.group("first").isupper() and (not text[:m.start()].rstrip() or text[:m.start()].rstrip()[-1] in ".!?")]
    expected = "1 2 3 3a 4 4a 4b 4c 5 6 7 8 8a 9 10 10a 11 11a 12 13".split()
    assert [m.group(1) for m in marks] == expected, "ÁFA 8. §: a bekezdéshatárok nem a vártak"
    units = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        units.append({**{k: section[k] for k in ("page", "part", "chapter", "subheading")},
                      "number": f"8. § ({m.group(1)})", "parent_number": "8. §", "paragraph": m.group(1),
                      "text": text[0 if i == 0 else m.start():end], "position": i + 1})
    return units


def szja_sections() -> list[dict]:
    """SZJA 59–62. §, szakaszonként egy egység."""
    units = load_sections(config.JOGSZABALYOK / "szja.pdf", "59. §", "62. §")
    return [{**u, "parent_number": u["number"], "paragraph": None, "position": i} for i, u in enumerate(units, 1)]


def contradiction_sections(law: str, corpus: dict, data: dict) -> tuple[list[dict], list[dict]]:
    """(a törvényrész eredeti bekezdései, a tesztkészlet beszúrt bekezdései)."""
    originals = corpus["units"]
    by_number = {u["number"]: u for u in originals}
    inserted = []
    # a beszúrt bekezdés a célbekezdés részét/fejezetét örökli, a helyét nem (az a helyes válasz lenne)
    for i, case in enumerate(sorted(cases_for_law(data, law), key=lambda c: c["inserted"]), 1):
        target = by_number[case["target"]]
        inserted.append({"number": case["inserted"], "text": case["text"], "page": None,
                         "part": target["part"], "chapter": target["chapter"], "subheading": None,
                         "position": len(originals) + i, "text_sha256": sha(case["text"])})
    return originals, inserted


#Építés
def build(gid: str, originals: list[dict], inserted: list[dict]) -> None:
    """Egy gráf felépítése (entitások, relációk, hivatkozások, embeddingek) és betöltése a Neo4j-ba."""
    units = originals + inserted
    entities, mentions, relations = kinyeres.run(units, gid)
    references, _ = reference_edges(originals, inserted)
    print("Embeddingek (text-embedding-3-small)")
    vectors = llm.embed([u["text"] for u in units])
    synthetic = {u["number"] for u in inserted}
    sections = [{"number": u["number"], "text": u["text"], "page": u.get("page"), "part": u.get("part"),
                 "chapter": u.get("chapter"), "subheading": u.get("subheading"), "position": u["position"],
                 "parent_number": u.get("parent_number"), "paragraph": u.get("paragraph"),
                 "synthetic": u["number"] in synthetic, "embedding": v} for u, v in zip(units, vectors)]
    print(f"Betöltés a Neo4j-ba: {gid}")
    adatbazis.write_graph(gid, NAMES[gid], sections, [{"name": e["name"], "type": e["type"]} for e in entities],
                          mentions, relations, references)


# Olvasás (Neo4j)
class Graph:
    """Egy gráf a Neo4j-ból visszaolvasva (a keresés és a detektor ezt használja)."""
    def __init__(self, gid: str):
        data = adatbazis.read_graph(gid)
        self.gid = gid
        self.sections = {s["number"]: s for s in data["sections"]}
        self.entities = {e["name"]: e["type"] for e in data["entities"]}
        self.relations = data["relations"] 
        self.references = data["references"] 
        self.section_entities: dict[str, set[str]] = defaultdict(set)
        for m in data["mentions"]:
            self.section_entities[m["number"]].add(m["entity"])

    def context_row(self, number: str) -> dict:
        """Egy bekezdés a kérdés-válasz rendszer válaszgenerálójának (forrásmezők)."""
        s = self.sections[number]
        return {"section_number": number, "section_text": s["text"], "page": s["page"], "part": s["part"],
                "chapter": s["chapter"], "subheading": s["subheading"]}

    def section_view(self, number: str) -> dict:
        """Egy bekezdés a detektornak: szöveg, entitások, relációk és a hivatkozott bekezdések."""
        entities = sorted(({"name": n, "type": self.entities[n]} for n in self.section_entities[number]),
                          key=lambda e: (e["name"], e["type"] or ""))
        relations = sorted(({"source": r["source"], "kind": r["kind"], "target": r["target"]}
                            for r in self.relations if r["section"] == number),
                           key=lambda r: (r["source"], r["kind"] or "", r["target"]))
        relations = [dict(t) for t in dict.fromkeys(tuple(r.items()) for r in relations)]
        cited = sorted({e["target"] for e in self.references if e["source"] == number},
                       key=lambda n: (self.sections[n]["position"], n))
        return {"number": number, "text": self.sections[number]["text"], "entities": entities,
                "relations": relations,
                "references": [{"number": n, "text": self.sections[n]["text"]} for n in cited]}
