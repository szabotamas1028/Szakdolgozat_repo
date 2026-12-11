"""Minden beállítás egy helyen. Az értékek a dolgozat két végső rendszerének a beállításai.

Titkos adat (OpenAI API-kulcs, Neo4j-jelszó) nincs itt: a környezeti változókból vagy a .env fájlból jön.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent     # a projekt gyökere
JOGSZABALYOK = ROOT / "jogszabalyok"              # a két törvény PDF-je (Nemzeti Jogszabálytár)
TESZTESETEK = ROOT / "tesztesetek"                # a 40 esetes tesztkészlet (és a dolgozat többi tesztesete)

OUT = Path(os.environ.get("SZAKDOGA_KIMENET") or ROOT / "kimenet")      # Egy futás minden kimenete ide kerül;

# Korpusz: az ellentmondáskereső két törvényrésze
LAWS = {
    "afa_levonas": {"pdf": "afa.pdf", "first": "119. §", "last": "137. §",
                    "name": "2007. évi CXXVII. törvény (ÁFA), 119–137. § Adó levonása"},
    "szja_vagyon": {"pdf": "szja.pdf", "first": "58. §", "last": "64/A. §",
                    "name": "1995. évi CXVII. törvény (SZJA), 58–64/A. § A vagyonátruházás"},
}

# Gráfépítés (7.3.1)
KEYWORD_MODEL = "gpt-4o-mini"            # entitás-/relációkinyerés és kulcsszavak (temperature 0)
EMBEDDING_MODEL = "text-embedding-3-small"

# Hibrid visszakeresés (7.3.3)
TOP_K = 5            # a detektornak / a válaszgenerálónak átadott bekezdések száma
BRANCH_K = 10        # jelöltek száma áganként (lexikális és szemantikus)
RRF_K = 60           # Reciprocal Rank Fusion konstans

# Detektor (7.4.2): Graph-references változat
MAX_REFERENCED = 10          # bekezdésenként legfeljebb ennyi hivatkozott bekezdés kerül a promptba
REASONING_EFFORT = "low"
# A detektor modelljei (a 8.13. táblázat sorai); mindegyik egyszer fut.
MODELS = ("gpt-6-luna", "gpt-6.2-sol")
