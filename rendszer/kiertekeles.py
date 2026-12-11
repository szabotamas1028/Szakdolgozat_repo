"""A teljes rendszer mutatói. Minden szabály itt, egy helyen van kimondva.

Esetenként a beszúrt (gold) bekezdéssel alkotott pár ítélete számít:
  TP: ellentmondásos eset, ítélet "conflict"        FN: ellentmondásos eset, ítélet NEM "conflict"
  FP: ellentmondásmentes eset, ítélet "conflict"    TN: ellentmondásmentes eset, ítélet NEM "conflict"
Ha a keresés nem hozta a gold bekezdést a top-5-be, nincs ítélet: ellentmondásos esetnél FN,
ellentmondásmentesnél TN. 
A bizonytalan ítélet ugyanígy: ellentmondásos esetnél FN, egyébként TN.
A top-5 többi (címkézetlen) jelöltjére adott "conflict" jelzések száma külön mutató, a P/R/F1-be nem számít.
Visszakeresett: hány ellentmondásos esetben került a gold bekezdés a top-5-be.
"""
from __future__ import annotations



def r4(x):
    return None if x is None else round(x, 4)


def run_summary(rows: list[dict]) -> dict:
    """Egy futás mutatói az esetenkénti sorokból ({label, rank, gold_verdict, candidates})."""
    tp = sum(r["label"] == "conflict" and r["gold_verdict"] == "conflict" for r in rows)
    fn = sum(r["label"] == "conflict" and r["gold_verdict"] != "conflict" for r in rows)
    fp = sum(r["label"] == "no_conflict" and r["gold_verdict"] == "conflict" for r in rows)
    tn = sum(r["label"] == "no_conflict" and r["gold_verdict"] != "conflict" for r in rows)
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f1 = None if p is None or r is None else (2 * p * r / (p + r) if p + r else 0.0)
    return {"n": len(rows), "n_conflict": tp + fn, "tp": tp, "fn": fn, "fp": fp, "tn": tn,
            "precision": r4(p), "recall": r4(r), "f1": r4(f1),
            "retrieved_conflicts": sum(r["label"] == "conflict" and r["rank"] is not None for r in rows),
            "unlabelled_flags": sum(c["verdict"] == "conflict" and not c["is_gold"] for r in rows for c in r["candidates"])}


def table_row(s: dict) -> dict:
    """Eredmény táblázat egy sora egy futás mutatóiból."""
    r3 = lambda x: None if x is None else round(x, 3)  # noqa: E731
    return {"visszakeresett": f"{s['retrieved_conflicts']}/{s['n_conflict']}", "felismert": s["tp"],
            "precision": r3(s["precision"]), "recall": r3(s["recall"]), "f1": r3(s["f1"]),
            "teves_riasztas_cimkezett": s["fp"], "jelzes_cimkezetlen": s["unlabelled_flags"]}


HEADER = {"visszakeresett": "Visszakeresett ellentmondás", "felismert": "Felismert",
          "precision": "Precision", "recall": "Recall", "f1": "F1",
          "teves_riasztas_cimkezett": "Téves riasztás (címkézett)", "jelzes_cimkezetlen": "Jelzés címkézetlen jelöltre"}


def markdown(rows: dict[str, dict]) -> str:
    """Eredmény táblázat Markdownban (sor: modell)."""
    cols = list(HEADER)
    out = ["| Modell | " + " | ".join(HEADER[c] for c in cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for model, row in rows.items():
        out.append(f"| {model} | " + " | ".join("–" if row[c] is None else str(row[c]) for c in cols) + " |")
    return "\n".join(out)
