"""Minden OpenAI-hívás egy helyen.

A kulcs az OPENAI_API_KEY környezeti változóból jön (vagy a mappa .env fájljából).

Háromféle hívás van (a detektor a saját hívását a detektor.py-ban végzi, mert tokent is számol):
  parse(...)  : strukturált válasz egy pydantic sémába (kinyerés, kulcsszavak, RAG Triad értékelés)
  text(...)   : szabad szöveges válasz (a kérdés-válasz rendszer válasza)
  embed(...)  : szövegbeágyazás (text-embedding-3-small)
"""
from __future__ import annotations

import os

from rendszer import config

_CLIENT = None


def load_env() -> None:
    """A mappa .env fájljából betölti a hiányzó környezeti változókat (KULCS=érték soronként)."""
    path = config.ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def client():
    """Egyetlen közös OpenAI kliens."""
    global _CLIENT
    if _CLIENT is None:
        from openai import OpenAI
        load_env()
        _CLIENT = OpenAI()
    return _CLIENT


def parse(system: str, user: str, schema, model: str = config.KEYWORD_MODEL,
          temperature: float | None = 0.0, **extra):
    """Strukturált LLM-válasz: a schema (pydantic) egy példánya."""
    params = dict(extra)
    if temperature is not None:
        params["temperature"] = temperature
    response = client().responses.parse(
        model=model,
        input=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        text_format=schema, **params)
    if response.output_parsed is None:
        raise RuntimeError("Az LLM nem adott értelmezhető strukturált választ.")
    return response.output_parsed


def text(instructions: str, user: str, model: str = config.KEYWORD_MODEL) -> str:
    """Szabad szöveges LLM-válasz (temperature: API-alapérték, ahogy a dolgozat futásaiban)."""
    return client().responses.create(model=model, instructions=instructions, input=user).output_text


def embed(texts: list[str], model: str = config.EMBEDDING_MODEL, batch: int = 16) -> list[list[float]]:
    """Szövegek beágyazása."""
    vectors = []
    for start in range(0, len(texts), batch):
        response = client().embeddings.create(model=model, input=texts[start:start + batch],
                                              encoding_format="float")
        vectors += [item.embedding for item in sorted(response.data, key=lambda x: x.index)]
    return vectors
