"""Kereszthivatkozások kinyerése (REFERS_TO élek, 7.3.2). Reguláris kifejezésekkel, LLM nélkül.

Felismert alakok:
  abszolút: "120. §", "120. § (3)", "120. § (3)–(5)", "120. és 121. §"
  relatív : "(1) bekezdés" – a forrásbekezdés saját §-án belül

Feloldási szabályok:
  - Él csak a korpusz EREDETI bekezdéseire mutathat; a korpuszon kívüli hivatkozás
    (pl. "6. §", "153/C. §") feloldatlan marad, és nem lesz belőle él
  - Egész §-ra mutató hivatkozás a § ÖSSZES bekezdésére mutat.
  - A beszúrt bekezdéseknek nincs §-a, ezért náluk csak az abszolút hivatkozás
    számít; a célbekezdés helyét (gold információ) nem használjuk.
  - Önhivatkozás és ismétlődő él nincs.
Eredmény: ÁFA 88 él, SZJA 103 él.
"""
from __future__ import annotations

import re

_DASH = r"\s*[–-]\s*"
_SEC = r"\d+(?:/[A-Z])?"
_PAR = r"\d+[a-z]?"
ABSOLUTE = re.compile(
    rf"(?<![\d:/.])(?P<list>(?:{_SEC}\.\s*(?:,\s*|\s+és\s+|\s+vagy\s+))*)"
    rf"(?P<sec>{_SEC})\.\s*§(?:-\w+)?"
    rf"(?:\s*\((?P<a>{_PAR})\)(?:{_DASH}\((?P<b>{_PAR})\))?)?")
RELATIVE = re.compile(rf"\((?P<a>{_PAR})\)(?:{_DASH}\((?P<b>{_PAR})\))?\s*bekezdés")
OWN_LABEL = re.compile(rf"^\s*\({_PAR}\)\s*")


def extract_references(text: str, parent: str | None) -> list[dict]:
    """A szöveg hivatkozásai: {surface, kind, section, from, to}. A bekezdés saját "(k)" jelét kihagyja."""
    # a bekezdés saját "(k)" jele nem hivatkozás
    body = OWN_LABEL.sub("", text, count=1)
    refs, spans = [], []
    for m in ABSOLUTE.finditer(body):
        spans.append(m.span())
        # felsorolás eleje: "120. és 121. §" esetén a 120. § is hivatkozás
        for listed in re.findall(rf"({_SEC})\.", m.group("list") or ""):   # "120. és 121. §" eleje
            refs.append({"surface": m.group(0), "kind": "absolute", "section": f"{listed}. §",
                         "from": None, "to": None})
        refs.append({"surface": m.group(0), "kind": "absolute", "section": f"{m.group('sec')}. §",
                     "from": m.group("a"), "to": m.group("b")})
    if parent is not None:
        for m in RELATIVE.finditer(body):
            if not any(a <= m.start() < b for a, b in spans):   # nem része egy abszolút hivatkozásnak
                refs.append({"surface": m.group(0), "kind": "relative", "section": parent,
                             "from": m.group("a"), "to": m.group("b")})
    return refs


def resolve(ref: dict, units: list[dict]) -> list[str]:
    """A hivatkozott eredeti bekezdések azonosítói (üres lista: a korpuszon kívül esik)."""
    # a hivatkozott § bekezdései
    same = [u for u in units if u["parent_number"] == ref["section"]]
    # egész §-ra mutató hivatkozás: a § minden bekezdése
    if ref["from"] is None:
        return [u["number"] for u in same]
    labels = [u["paragraph"] for u in same]
    if ref["from"] not in labels:
        return []
    start = labels.index(ref["from"])
    if ref["to"] is None:
        return [same[start]["number"]]
    if ref["to"] not in labels:
        return []
    end = labels.index(ref["to"])
    return [u["number"] for u in same[start:end + 1]]


def reference_edges(originals: list[dict], inserted: list[dict]) -> tuple[list[dict], list[dict]]:
    """(élek, feloldatlan hivatkozások). Él: {source, target, surface, kind}."""
    edges, unresolved, seen = [], [], set()
    rows = [(u["number"], u["text"], u["parent_number"]) for u in originals]
    # beszúrt bekezdésnél nincs saját §, ezért ott relatív hivatkozás nem értelmezhető
    rows += [(u["number"], u["text"], None) for u in inserted]
    for number, text, parent in rows:
        for ref in extract_references(text, parent):
            targets = resolve(ref, originals)
            if not targets:
                unresolved.append({"source": number, **ref})
            for target in targets:
                # önhivatkozás és ismétlődő él nincs
                if target != number and (number, target) not in seen:
                    seen.add((number, target))
                    edges.append({"source": number, "target": target,
                                  "surface": ref["surface"], "kind": ref["kind"]})
    return edges, unresolved
