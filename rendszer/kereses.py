"""Hibrid visszakeresés: kulcsszavak, lexikális és szemantikus ág, RRF, top-5.

Mindkét rendszer ezt használja; a gráfot (szöveg, embedding) a Neo4j-ból olvassa.
  1. kulcsszavak : GPT-4o-mini 3–5 kisbetűs szótövet ad a kérdésből (ellentmondáskeresésnél a
                   vizsgált bekezdés teljes szövegéből), temperature 0.
  2. lexikális ág: a rögzített Cypher-lekérdezés (adatbazis.LEXICAL): pontszám = hány kulcsszó
                   szerepel a bekezdés kisbetűs szövegében.
  3. szemantikus : koszinusz-hasonlóság a text-embedding-3-small vektorokon, első 10.
  4. hibrid      : RRF (k=60) a két ág első 10-10 találatán, top-5.
"""
from __future__ import annotations

import hashlib
import math

from pydantic import BaseModel, Field

from rendszer import adatbazis, config, llm
from rendszer.graf import Graph

PROMPT = """
You generate lexical search fragments for Hungarian legal text retrieval.

Return exactly 3 to 5 distinct search fragments.

Rules:
- Output search fragments only through the structured schema.
- Prefer short Hungarian word stems/substrings that are likely to occur
  verbatim inside the statute text.
- Prefer legally meaningful content words.
- Use lowercase.
- A fragment may be an inflected word when it is very likely to occur,
  but prefer a stable stem when Hungarian morphology could vary.
- Avoid full phrases copied from the question.
- Avoid generic question words and weak terms such as:
  "milyen", "hogyan", "mi", "mikor", "kell", "lehet".
- Do not invent synonyms that are unlikely to occur in the statute.
- Do not use AND/OR logic and do not generate Cypher.
- Do not use outside knowledge to answer the question.
- Your only task is retrieval-term selection.

Examples:
Question: "Mi történik, ha a képviselő megszűnik?"
Good fragments:
["képviselő", "megszűn", "kijelöl"]

Question: "Milyen költségeket lehet levonni ingatlan átruházásakor?"
Good fragments:
["ingatlan", "átruház", "költség", "levon"]
"""


class KeywordPlan(BaseModel):
    keywords: list[str] = Field(min_length=3, max_length=5)


def keywords(text: str) -> list[str]:
    """3–5 kisbetűs kulcsszó; az ismétlődéseket kiszűri."""
    plan = llm.parse(PROMPT, text, KeywordPlan, model=config.KEYWORD_MODEL, temperature=0.0)
    out = []
    for k in plan.keywords:
        k = " ".join(k.lower().strip().split())
        if k and k not in out:
            out.append(k)
    if not out:
        raise ValueError("A kulcsszógenerálás nem adott használható kulcsszót.")
    return out[:5]


def neutral_key(number: str) -> str:
    """Azonosítótól független, de determinisztikus holtverseny-feloldó kulcs."""
    return hashlib.sha256(number.encode("utf-8")).hexdigest()


def unit(vector: list[float]) -> list[float]:
    """Egységnyi hosszúra normált vektor (így a skalárszorzat = koszinusz-hasonlóság)."""
    norm = math.hypot(*vector)
    return [x / norm for x in vector]


class Retriever:
    """Hibrid keresés egy gráfon (a Neo4j-ból olvasott szövegeken és embeddingeken)."""
    def __init__(self, graph: Graph, ties: str):
        self.graph, self.ties = graph, ties
        self.vectors = {n: unit(s["embedding"]) for n, s in graph.sections.items()}

    def lexical(self, words: list[str], source: str | None) -> list[tuple[str, int]]:
        """(bekezdés, rang) párok a lexikális ágból (rögzített Cypher a Neo4j-ban), a forrás nélkül."""
        pool = [(n, sc) for n, sc in adatbazis.lexical(self.graph.gid, words) if n != source]
        if self.ties == "legacy":
            return [(n, rank) for rank, (n, _) in enumerate(pool[:config.BRANCH_K], 1)]
        ranked = [(n, 1 + sum(other > sc for _, other in pool)) for n, sc in pool]    # versenyrangsor
        ranked = [(n, rank) for n, rank in ranked if rank <= config.BRANCH_K]
        return sorted(ranked, key=lambda x: (x[1], neutral_key(x[0])))

    def dense(self, query: list[float], source: str | None) -> list[tuple[str, int]]:
        """(bekezdés, rang) párok a szemantikus ágból, a forrás nélkül."""
        query = unit(query)
        scores = [(n, max(-1.0, min(1.0, math.fsum(a * b for a, b in zip(query, v)))))
                  for n, v in self.vectors.items()]
        ranked = [n for n, _ in sorted(scores, key=lambda x: (-x[1], x[0])) if n != source]
        return [(n, rank) for rank, n in enumerate(ranked[:config.BRANCH_K], 1)]

    def retrieve(self, words: list[str], query: list[float], source: str | None = None) -> list[str]:
        """Top-5 bekezdés: RRF, pontszám = Σ 1/(60 + rang) a két ágon.
        query: a kérdés embeddingje (ellentmondáskeresésnél a vizsgált bekezdés tárolt vektora)."""
        score: dict[str, float] = {}
        for ranking in (self.lexical(words, source), self.dense(query, source)):
            for number, rank in ranking:
                score[number] = score.get(number, 0.0) + 1.0 / (config.RRF_K + rank)
        tie = (lambda n: n) if self.ties == "legacy" else neutral_key
        ranked = sorted(score, key=lambda n: (-score[n], tie(n)))
        return [n for n in ranked if n != source][:config.TOP_K]
