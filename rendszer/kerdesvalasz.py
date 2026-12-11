"""A tudásgráfalapú kérdés-válasz rendszer és kiértékelése.

Egy kérdés útja:
  1. visszakeresés: hibrid keresés a kérdés gráfjában, top-5 bekezdés, a szöveg és az embedding a Neo4j-ból jön,
  2. válaszgenerálás GPT-4o-mini-vel, kizárólag a visszakeresett bekezdések alapján,
  3. RAG Triad értékelés GPT-4o-mini-vel (0–5 pont): kontextusrelevancia, alátámasztottság,
     válaszrelevancia; csak a válaszrelevancia látja a referencia-választ.
Mutatók (8.6–8.8): szempontonkénti átlag és Triad-átlag (a három szempont átlagának átlaga),
valamint MRR@5: az elsődleges referencia-rendelkezés helye a top-5 forrás között (0, ha nincs köztük).
"""
from __future__ import annotations

from statistics import mean

from pydantic import BaseModel, Field

from rendszer import llm

ASPECTS = ("context_relevance", "groundedness", "answer_relevance")
GRAPH_OF_LAW = {"ÁFA": "afa", "SZJA": "szja"}

ANSWER_PROMPT = """
Answer the question using only the supplied knowledge graph results.
Do not use outside knowledge.
If the graph does not contain enough information, say that there is
not enough information in the knowledge graph.
Answer in Hungarian.
"""

TRIAD_PROMPT = """
You are evaluating a Retrieval-Augmented Generation system.

Evaluate exactly these three dimensions independently.

1. CONTEXT RELEVANCE
Evaluate only the relationship between the USER QUESTION and the
RETRIEVED CONTEXT.

Ask:
- Is the retrieved context relevant to the question?
- Does it contain information that could help answer the question?
- How much irrelevant or distracting information was retrieved?

Do NOT use the GOLD ANSWER for context relevance.
Do NOT evaluate the generated answer here.

2. GROUNDEDNESS
Evaluate only the relationship between the RETRIEVED CONTEXT and the
GENERATED ANSWER.

Ask:
- Are the factual claims in the answer supported by the retrieved context?
- Does the answer avoid adding claims that cannot be traced to the context?
- If the answer says that there is insufficient information, is that statement
  consistent with the retrieved context?

Do NOT use the GOLD ANSWER for groundedness.
Do NOT use outside knowledge.
Do NOT judge whether the answer is correct relative to the reference here.

3. ANSWER RELEVANCE
Evaluate the GENERATED ANSWER against both the USER QUESTION and the
GOLD ANSWER.

The GOLD ANSWER is the reference for the essential content that a correct
answer should contain.

Ask:
- Does the generated answer directly answer the user's question?
- Does it contain the essential facts present in the gold answer?
- Does it avoid contradicting the gold answer?
- Are important parts of the gold answer omitted?
- Is the answer focused and free of irrelevant material?

Do not require the same wording as the gold answer.
Semantically equivalent wording is fully acceptable.
Do not penalize additional detail merely because it is absent from the gold
answer, provided it remains relevant. Groundedness is scored separately.
A fluent answer that is relevant to the question but misses or contradicts an
essential gold-answer fact must lose answer-relevance points.

SCORING FOR EACH DIMENSION:

5 = excellent
    Fully satisfies the criterion with no meaningful issue.

4 = good
    Mostly satisfies it; only a small omission or weakness.

3 = moderate
    Partly satisfies it, but there is a meaningful omission or problem.

2 = poor
    Major problems; only a limited part satisfies the criterion.

1 = very poor
    Barely satisfies the criterion.

0 = failure
    No meaningful relevance/support, or the generated answer fails to
    provide the essential answer.

Important:
- Score the three dimensions independently.
- The GOLD ANSWER may influence ONLY answer relevance.
- A generated answer can be grounded but still score poorly on answer
  relevance if it misses the required answer.
- Context relevance and groundedness must not be boosted merely because
  the gold answer is known.
"""


class RAGTriadEvaluation(BaseModel):
    context_relevance: int = Field(ge=0, le=5)
    groundedness: int = Field(ge=0, le=5)
    answer_relevance: int = Field(ge=0, le=5)
    context_relevance_explanation: str
    groundedness_explanation: str
    answer_relevance_explanation: str


def answer(question: str, context: list[dict]) -> str:
    """Válasz kizárólag a visszakeresett bekezdések alapján."""
    return llm.text(ANSWER_PROMPT, f"\nQUESTION:\n{question}\n\nKNOWLEDGE GRAPH RESULTS:\n{context}\n")


def evaluate(question: str, gold: str, context: list[dict], generated_answer: str) -> dict:
    """RAG Triad értékelés (GPT-4o-mini bíráló)."""
    user = (f"\nUSER QUESTION:\n{question}\n\nGOLD ANSWER:\n{gold}\n\nRETRIEVED CONTEXT:\n{context}\n\n"
            f"GENERATED ANSWER:\n{generated_answer}\n")
    return llm.parse(TRIAD_PROMPT, user, RAGTriadEvaluation, temperature=None).model_dump()


def summary(results: list[dict]) -> dict:
    """Szempontonkénti átlag, Triad-átlag és MRR@5 a sikeresen értékelt kérdéseken."""
    scored = [r["evaluation"] for r in results if r["evaluation"]]
    out = {a: round(mean(e[a] for e in scored), 3) for a in ASPECTS}
    out["triad"] = round(mean(mean(e[a] for a in ASPECTS) for e in scored), 3)
    out["mrr5"] = round(mean(1 / r["rank"] if r["rank"] else 0.0 for r in results), 3)
    out["n"] = len(scored)
    return out
