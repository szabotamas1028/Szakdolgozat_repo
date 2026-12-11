"""A 40 esetes tesztkészlet (tesztesetek/v2_tesztkeszlet.json) betöltése és ellenőrzése.

Törvényrészenként 10 ellentmondásos és 10 ellentmondásmentes eset. Minden eset egy MEGLÉVŐ
bekezdést céloz (`target`), és egy beszúrt bekezdést ad a gráfhoz semleges azonosítóval
(`inserted`, pl. "B236"), hogy se a címke, se a típus ne derüljön ki belőle. A címke (`label`)
és a típus (`type`) csak a kiértékelésnél kell: a gráfba és a detektor bemenetébe nem kerül.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json

from rendszer import config
from rendszer.korpusz import sha

FILE = config.TESZTESETEK / "v2_tesztkeszlet.json"


def load(corpora: dict[str, dict]) -> dict:
    """Betölti a tesztkészletet, és ellenőrzi a korpuszokhoz képest (a célbekezdések szövege nem változott)."""
    data = json.loads(FILE.read_text(encoding="utf-8"))
    payload = {k: data[k] for k in ("dataset_version", "corpus_version", "cases")}
    digest = hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    assert data["dataset_sha256"] == digest, "a tesztkészlet tartalma megváltozott"
    for law, corpus in corpora.items():
        units = {u["number"]: u for u in corpus["units"]}
        cases = [c for c in data["cases"] if c["law"] == law]
        assert Counter(c["label"] for c in cases) == {"conflict": 10, "no_conflict": 10}, law
        for case in cases:
            assert units[case["target"]]["text_sha256"] == case["target_text_sha256"], case["id"]
            assert case["inserted"] not in units and sha(case["text"]) == case["text_sha256"], case["id"]
    return data


def cases_for_law(data: dict, law: str) -> list[dict]:
    """Egy törvényrész esetei azonosító szerint rendezve."""
    return sorted((c for c in data["cases"] if c["law"] == law), key=lambda c: c["id"])
