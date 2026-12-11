"""A dolgozat két rendszerének futtatása és kiértékelése.

    python futtatas.py ellentmondas                         # ellentmondáskereső
    python futtatas.py ellentmondas --modell gpt-6.2-sol    # csak egy detektormodell
    python futtatas.py kerdesvalasz                         # kérdés-válasz rendszer

Mindkét rendszer felépíti a gráfot, betölti a Neo4j-ba, és onnan olvas.
Minden futás új mappát kap: kimenet/ellentmondas_<időpont>/ vagy kimenet/kerdesvalasz_<időpont>/.

Ellentmondáskereső:
  1. korpusz és a 40 esetes tesztkészlet
  2. a két gráf felépítése (a 20-20 beszúrt bekezdéssel)
  3. kulcsszavak minden eset célbekezdésére
  4. modellenként: hibrid keresés (top-5), majd a detektor minden jelöltre
     (<modell>/dontesek.jsonl, esetek.jsonl, osszesites.json)
  5. EREDMENY.md és eredmeny.json
Kérdés-válasz rendszer:
  1. az afa és szja gráf felépítése
  2. a 20 kérdésre: kulcsszavak, hibrid keresés (top-5), válasz, RAG Triad értékelés
  3. EREDMENY.md és eredmenyek.json
"""
import argparse
import json
import os
from datetime import datetime

from rendszer import config, llm
from rendszer import detektor, graf, kerdesvalasz, kereses, kiertekeles, tesztkeszlet
from rendszer.korpusz import load_corpus


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    lines = [json.dumps(row, ensure_ascii=False) + "\n" for row in rows]
    path.write_text("".join(lines), encoding="utf-8")


# Ellentmondáskeresés

def build_contradiction_graphs():
    print("1. Korpusz a PDF-ekből")
    corpora = {}
    for law in config.LAWS:
        corpora[law] = load_corpus(law)
    data = tesztkeszlet.load(corpora)

    graphs = {}
    for law in config.LAWS:
        gid = "contra_v2_" + law
        print("2. Gráfépítés:", gid)
        originals, inserted = graf.contradiction_sections(law, corpora[law], data)
        graf.build(gid, originals, inserted)
        graphs[law] = graf.Graph(gid)
    return data, graphs


def detect_with_model(folder, model, data, graphs, words):
    folder.mkdir(parents=True, exist_ok=True)
    decisions = {}  
    rows = []
    usage = {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}

    for law in config.LAWS:
        g = graphs[law]
        retriever = kereses.Retriever(g, "tie_aware")
        for case in tesztkeszlet.cases_for_law(data, law):
            source = case["target"]
            found = retriever.retrieve(words[case["id"]], g.sections[source]["embedding"], source)

            candidates = []
            gold = None
            for number in found:
                pair = (law, source, number)
                if pair not in decisions:
                    analysis, used = detektor.detect(g.section_view(source), g.section_view(number), model)
                    for k in usage:
                        usage[k] += used[k]
                    decisions[pair] = {"law": law, "source": source, "candidate": number,
                                       "verdict": detektor.verdict(analysis), "analysis": analysis, "usage": used}
                candidate = {"candidate": number, "is_gold": number == case["inserted"],
                             "verdict": decisions[pair]["verdict"]}
                candidates.append(candidate)
                if candidate["is_gold"]:
                    gold = candidate

            rows.append({
                "id": case["id"], "law": law, "label": case["label"], "type": case["type"],
                "target": source, "inserted": case["inserted"], "top5": found,
                "rank": found.index(case["inserted"]) + 1 if gold else None,
                "gold_verdict": gold["verdict"] if gold else None,
                "candidates": candidates,
            })
        print("  ", law, "kész")

    summary = kiertekeles.run_summary(rows)
    summary["model"] = model
    summary["llm_calls"] = len(decisions)
    summary["usage"] = usage
    write_jsonl(folder / "dontesek.jsonl", decisions.values())
    write_jsonl(folder / "esetek.jsonl", rows)
    write_json(folder / "osszesites.json", summary)
    return summary


def run_contradiction(out, model):
    data, graphs = build_contradiction_graphs()

    print("3. Kulcsszavak a célbekezdésekre")
    words = {}
    for case in data["cases"]:
        target_text = graphs[case["law"]].sections[case["target"]]["text"]
        words[case["id"]] = kereses.keywords(target_text)

    models = [model] if model else config.MODELS
    rows = {}
    for m in models:
        print("4. Detektálás:", m)
        summary = detect_with_model(out / m, m, data, graphs, words)
        rows[m] = kiertekeles.table_row(summary)

    write_json(out / "eredmeny.json", rows)
    table = kiertekeles.markdown(rows)
    text = f"# A teljes rendszer kiértékelése\n\nFutás: {out.name}\n\n{table}\n"
    (out / "EREDMENY.md").write_text(text, encoding="utf-8")
    print("\n5. Eredmény:\n" + table)


# Kérdés-válasz rendszer

def answer_question(q, graph, retriever, gold):
    words = kereses.keywords(q["question"])
    sources = retriever.retrieve(words, llm.embed([q["question"]])[0])
    result = {"id": q["id"], "law": q["law"], "graph_id": graph.gid, "question": q["question"],
              "gold_answer": q["gold_answer"], "keywords": words, "sources": sources, "gold_ref": gold,
              "rank": sources.index(gold) + 1 if gold in sources else None, "error": None}
    try:
        context = [graph.context_row(n) for n in sources]
        result["answer"] = kerdesvalasz.answer(q["question"], context)
        result["evaluation"] = kerdesvalasz.evaluate(q["question"], q["gold_answer"], context, result["answer"])
    except Exception as error:
        result["evaluation"] = None
        result["error"] = str(error)
    return result


def qa_table(summary, results):
    s = summary
    lines = [
        "| Módszer | Kontextusrelevancia | Alátámasztottság | Válaszrelevancia | Triad | MRR@5 | n |",
        "|---|---|---|---|---|---|---|",
        f"| Hibrid (top-5) | {s['context_relevance']} | {s['groundedness']} | {s['answer_relevance']} "
        f"| {s['triad']} | {s['mrr5']} | {s['n']} |",
        "",
        "| Kérdés | Források (top-5) | Referencia | Hely | CR | G | AR |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        e = r["evaluation"] or {}
        scores = [str(e.get(a, "hiba")) for a in kerdesvalasz.ASPECTS]
        lines.append(f"| {r['id']} | {', '.join(r['sources'])} | {r['gold_ref']} | {r['rank'] or '–'} | "
                     + " | ".join(scores) + " |")
    return "\n".join(lines)


def run_qa(out):
    print("1. Gráfépítés: afa, szja")
    graf.build("afa", graf.afa_8_paragraphs(), [])
    graf.build("szja", graf.szja_sections(), [])
    graphs = {"afa": graf.Graph("afa"), "szja": graf.Graph("szja")}
    retrievers = {"afa": kereses.Retriever(graphs["afa"], "legacy"),
                  "szja": kereses.Retriever(graphs["szja"], "legacy")}

    folder = config.TESZTESETEK / "8_3_rag_kerdesek"
    questions = json.loads((folder / "kerdesek.json").read_text(encoding="utf-8"))["questions"]
    gold_refs = json.loads((folder / "gold_refs_20.json").read_text(encoding="utf-8"))["references"]

    print("2. Kérdések")
    results = []
    for q in questions:
        gid = kerdesvalasz.GRAPH_OF_LAW[q["law"]]
        result = answer_question(q, graphs[gid], retrievers[gid], gold_refs[q["id"]])
        results.append(result)
        scores = None
        if result["evaluation"]:
            scores = {a: result["evaluation"][a] for a in kerdesvalasz.ASPECTS}
        print("  ", q["id"], scores)

    summary = kerdesvalasz.summary(results)
    write_json(out / "eredmenyek.json", {"summary": summary, "results": results})
    table = qa_table(summary, results)
    text = f"# A kérdés-válasz rendszer kiértékelése\n\nFutás: {out.name}\n\n{table}\n"
    (out / "EREDMENY.md").write_text(text, encoding="utf-8")
    print("\n3. Eredmény:\n" + table)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="rendszer", required=True)
    contra = sub.add_parser("ellentmondas", help="az ellentmondáskereső rendszer")
    contra.add_argument("--modell", choices=list(config.MODELS), help="csak ez a modell (alapból mind)")
    sub.add_parser("kerdesvalasz", help="a kérdés-válasz rendszer")
    args = parser.parse_args()

    llm.load_env()
    for key in ("OPENAI_API_KEY", "NEO4J_PASSWORD"):
        if not os.environ.get(key):
            raise SystemExit(f"Hiányzik a(z) {key} (környezeti változó vagy .env fájl).")

    out = config.OUT / (args.rendszer + "_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
    out.mkdir(parents=True)
    print("Futás mappája:", out)

    if args.rendszer == "ellentmondas":
        run_contradiction(out, args.modell)
    else:
        run_qa(out)


if __name__ == "__main__":
    main()
