"""Ellentmondás-detektor - Graph-references változat: két bekezdés -> ítélet.

A modell mindkét bekezdésről megkapja a szöveget, az entitásokat, a relációkat és a bekezdés által
hivatkozott bekezdések szövegét (legfeljebb 10). Nem közvetlenül dönt: hat igen/nem kérdésre
válaszol (előtte magyar indoklást ír), és az ítéletet a `verdict` szabály adja:
  - ha a modell szerint nincs elég információ       -> "uncertain"  (bizonytalan)
  - ha mind az öt feltétel teljesül                   -> "conflict"   (ütközik)
      azonos alany, azonos cselekmény, átfedő feltételek, átfedő időbeli hatály,
      és az átfedő helyzetben összeegyeztethetetlen szabályok
  - minden más esetben                                -> "no_conflict" (nem ütközik)
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from rendszer import config, llm


class Analysis(BaseModel):
    """Az LLM először indokol, aztán dönt."""
    explanation: str
    sufficient_information: bool
    same_actor: bool
    same_action: bool
    conditions_overlap: bool
    time_scope_overlap: bool
    incompatible_rules: bool


SYSTEM_PROMPT = """
Compare the two Hungarian legal provisions step by step.

A contradiction requires ALL of the following:
1. The rules concern the same legal actor.
2. They concern the same action, obligation, right or legal issue.
3. Their relevant conditions overlap.
4. Their relevant temporal scope overlaps.
5. Within that overlapping situation, the rules are incompatible.

Important:
- A general rule and its explicit exception are NOT a contradiction.
- Rules applying to different actors are NOT a contradiction.
- Rules applying to non-overlapping time periods are NOT a contradiction.
- Different wording alone is not a contradiction.
- If a rule has no explicit limiting condition or time scope, treat it as general unless
  the other provision explicitly states that it is an exception to that rule.
- If graph entities and relations are supplied, they are supporting evidence only.
  The original texts are always primary.
- Relation names are free-form semantic labels, not formal legal logic.
- Do not infer a contradiction merely because two relation names look opposite.
- If referenced provisions are supplied, they are the provisions that the section explicitly
  cites. Use them only to interpret those references; they are not the provisions being compared.
- Do not use outside legal knowledge.

Fill every requested field.
Write the explanation in Hungarian.
""".strip()


def verdict(a: Analysis | dict) -> Literal["conflict", "no_conflict", "uncertain"]:
    """A döntési szabály: a hat igen/nem válaszból determinisztikusan adja az ítéletet."""
    a = a if isinstance(a, dict) else a.model_dump()
    if not a["sufficient_information"]:
        return "uncertain"
    if all(a[k] for k in ("same_actor", "same_action", "conditions_overlap",
                          "time_scope_overlap", "incompatible_rules")):
        return "conflict"
    return "no_conflict"


def block(label: str, section: dict, other: str) -> str:
    """Egy bekezdés a promptban: szöveg, entitások, relációk, hivatkozott bekezdések."""
    lines = [f"{label}:", f"Text: {section['text']}",
             f"Entities: {section['entities']}", f"Relations: {section['relations']}"]
    cited = [r for r in section["references"] if r["number"] != other] 
    if not cited:
        lines.append("Referenced provisions: none")
    else:
        lines.append("Referenced provisions (context only, not compared):")
        lines += [f"- {r['number']}: {r['text']}" for r in cited[:config.MAX_REFERENCED]]
        if len(cited) > config.MAX_REFERENCED:
            lines.append(f"- ... ({len(cited) - config.MAX_REFERENCED} further referenced provisions omitted)")
    return "\n".join(lines)


def user_prompt(a: dict, b: dict) -> str:
    """A felhasználói üzenet egy bekezdéspárra (a, b: graf.Graph.section_view kimenete)."""
    return block("SECTION A", a, b["number"]) + "\n\n" + block("SECTION B", b, a["number"])


def detect(a: dict, b: dict, model: str) -> tuple[dict, dict]:
    """Egy élő LLM-hívás. Vissza: (elemzés, tokenhasználat)."""
    response = llm.client().responses.parse(
        model=model, input=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt(a, b)}],
        text_format=Analysis, reasoning={"effort": config.REASONING_EFFORT})
    usage = response.usage
    return response.output_parsed.model_dump(mode="json"), {
        "input_tokens": usage.input_tokens, "output_tokens": usage.output_tokens,
        "reasoning_tokens": getattr(usage.output_tokens_details, "reasoning_tokens", 0) or 0}
