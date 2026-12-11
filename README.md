# Jogszabály-feldolgozó és lokális RAG alapú kérdés-válasz rendszer

A 7.2-es fejezetben megvalósított vektoros RAG alapú kérdés-válasz rendszer és annak leírása az alábbi repositoryban található:
https://github.com/szabotamas1028/Szakdolgozat_Vektor_RAG_Szabo_Tamas_Janos


# Ellentmondáskereső rendszer magyar jogszabályokhoz

A rendszer a két végső eredményt állítja elő, rendszerenként egy paranccsal: 
-  a teljes ellentmondáskereső rendszer kiértékelését a 40 esetes
tesztkészleten
-  a kérdés-válasz rendszer kiértékelését a 20 kérdésen
A dolgozat többi kísérletének eredményei részletekkel a [KIERTEKELESI_NAPLO.md](KIERTEKELESI_NAPLO.md) fájlban vannak.

## Az ellentmondáskereső rendszer

1. **Korpusz:** a két törvényrész (ÁFA 119–137. §, SZJA 58–64/A. §) bekezdései a PDF-ből.
2. **Tudásgráf:** bekezdések, entitások (GLiNER 2.5 + GPT-4o-mini, Hybrid v4), relációk,
   kereszthivatkozások és embeddingek, a Neo4j-ba töltve. A tesztkészlet 40 beszúrt bekezdése is a gráfba kerül.
3. **Hibrid keresés (a Neo4j-ból):** a vizsgált bekezdéshez kulcsszavas (rögzített Cypher-lekérdezés)
   és szemantikus keresés, RRF-fel összevonva, top-5 jelölt.
4. **Detektor (Graph-references):** minden jelöltpárra a nyelvi modell válasza alapján ad eredményt (ütközik / nem ütközik / bizonytalan).
5. **Kiértékelés:** TP/FN/FP/TN, precision, recall, F1, visszakeresett ellentmondások, téves riasztások.

## A kérdés-válasz rendszer

1. **Tudásgráf:** ÁFA 8. § (20 bekezdés) és SZJA 59–62. §, ugyanazzal a gráfépítéssel, a Neo4j-ba töltve.
2. **Hibrid keresés (a Neo4j-ból):** a kérdés kulcsszavai és embeddingje alapján top-5 bekezdés.
3. **Válasz:** GPT-4o-mini, kizárólag a visszakeresett bekezdések alapján.
4. **Kiértékelés:** RAG Triad (kontextusrelevancia, alátámasztottság, válaszrelevancia) és MRR@5 a referencia-rendelkezésre.

## Telepítés

```
pip install -r requirements.txt
cp .env.example .env        # OPENAI_API_KEY-t és egy NEO4J_PASSWORD-ot
docker compose up -d        # Neo4j (http://localhost:7474)
```

## Futtatás

```
python futtatas.py ellentmondas                          # mindkét modell (gpt-6-luna, gpt-6.2-sol), egyszer
python futtatas.py ellentmondas --modell gpt-6.2-sol     # csak egy modell
python futtatas.py kerdesvalasz                          # a kérdés-válasz rendszer
```

Mindkét parancs felépíti a gráfot, betölti a Neo4j-ba (az azonos nevű régi gráf helyére), és a
keresés onnan olvas.

Az LLM-ek miatt egy új futás számai kissé eltérhetnek a dolgozatétól. A dolgozatban közölt
futások pontos eredményei a kiértékelési naplóban vannak.

Az eredmények reprodukálhatósága érdekében a futtatáskor használt konstansok a rendszer/config.py fileban találhatóak.

## Mappaszerkezet

```
futtatas.py             a két rendszer futtatása (ellentmondas, kerdesvalasz)
docker-compose.yml      Neo4j
rendszer/
  config.py             minden beállítás (törvényrészek, keresés, modellek)
  llm.py                OpenAI-hívások (strukturált válasz, szöveges válasz, embedding)
  adatbazis.py          Neo4j: a gráf betöltése és visszaolvasása, a lexikális Cypher-lekérdezés
  korpusz.py            PDF -> szakaszok -> bekezdések
  hivatkozasok.py       kereszthivatkozások (REFERS_TO) regex-szel
  tesztkeszlet.py       a 40 esetes tesztkészlet betöltése és ellenőrzése
  kinyeres.py           entitás- és relációkinyerés (Hybrid v4: GLiNER 2.5 + GPT-4o-mini)
  graf.py               a négy gráf felépítése, és a Neo4j-ból olvasott gráf (detektornézet, válaszkontextus)
  kereses.py            kulcsszavak és hibrid keresés (lexikális + szemantikus, RRF, top-5)
  detektor.py           a Graph-references detektor és a döntési szabály
  kiertekeles.py        kiértékelés a mutatók alapján
  kerdesvalasz.py       a kérdés-válasz rendszer: válasz, RAG Triad értékelés, MRR@5
jogszabalyok/           a két törvény PDF-je
tesztesetek/
  v2_tesztkeszlet.json  a 40 eset (20 ellentmondásos, 20 ellentmondásmentes) – ezen fut a rendszer
  gold_entitasok.md     a 8.2 kézi referencia-entitásai (ÁFA 44, SZJA 66)
  8_3_rag_kerdesek/     a 8.3 20 kérdése és a referencia-rendelkezések – ezen fut a kérdés-válasz rendszer
  8_4_1_15_paros/       a 8.4.1 15 mesterséges rendelkezéspárja
  8_4_1_10_beszurt/     a 8.4.1 10 beszúrt ellentmondása
KIERTEKELESI_NAPLO.md   a dolgozat összes futásának eredménye, esetenként
```
