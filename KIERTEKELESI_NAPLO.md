# Kiértékelési napló – a dolgozatban közölt futások

A 8. fejezet minden számához tartozó futás eredménye, összesítve és esetenként.

## Beállítások

| Beállítás | Érték |
|---|---|
| Keresés: top-k / áganként / RRF konstans | 5 / 10 / 60 |
| Gráfos újrarendezés: kiinduló találatok / entitássúly / relációsúly | 3 / 0.5 / 0.25 |
| Kulcsszómodell / beágyazás | gpt-4o-mini / text-embedding-3-small |
| Teljes rendszer (8.4.5) | hybrid keresés, graph_references detektor, reasoning effort: low |

Bemeneti fájlok:

tesztesetek/gold_entitasok.md
tesztesetek/8_3_rag_kerdesek/gold_refs_20.json
tesztesetek/8_3_rag_kerdesek/kerdesek.json 
tesztesetek/8_4_1_10_beszurt/esetek.json 
tesztesetek/8_4_1_15_paros/gold_cases.json 
jogszabalyok/afa.pdf 
jogszabalyok/szja.pdf 
tesztesetek/v2_tesztkeszlet.json 

## 8.2 Entitáskinyerés

Referencia: tesztesetek/gold_entitasok.md (ÁFA 8. §: 44, SZJA 59–62. §: 66 entitás). Értékek %-ban. Típuspontosság = helyes típusú találatok a találatokon belül

### 8.2. ábra ÁFA 8. § (futás: 2026-09-08)

| Modell | Predikciók | Strict P | Strict R | Strict F1 | Relaxed P | Relaxed R | Relaxed F1 | Típuspontosság |
|---|---|---|---|---|---|---|---|---|
| NYTK HuBERT | 3 | 50.0 | 2.3 | 4.3 | 50.0 | 2.3 | 4.3 | 0.0 |
| Novakat HuBERT | 3 | 50.0 | 2.3 | 4.3 | 50.0 | 2.3 | 4.3 | 0.0 |
| Akdeniz BERT NER | 37 | 26.7 | 9.1 | 13.6 | 45.5 | 11.4 | 18.2 | 25.0 |
| ContractNER HU | 6 | 66.7 | 4.5 | 8.5 | 100.0 | 6.8 | 12.8 | 100.0 |
| ContractNER EN | 5 | 100.0 | 2.3 | 4.4 | 100.0 | 2.3 | 4.4 | 100.0 |
| GLiNER 2.1 HU | 170 | 52.2 | 54.5 | 53.3 | 89.7 | 59.1 | 71.2 | 50.0 |
| GLiNER 2.1 EN | 162 | 61.3 | 43.2 | 50.7 | 84.6 | 50.0 | 62.9 | 52.6 |
| GLiNER 2.5 HU | 92 | 52.9 | 40.9 | 46.2 | 95.7 | 50.0 | 65.7 | 72.2 |
| GLiNER 2.5 EN | 71 | 57.7 | 34.1 | 42.9 | 94.4 | 38.6 | 54.8 | 46.7 |

### 8.3. ábra SZJA 59–62. § (futás: 2026-09-08)

| Modell | Predikciók | Strict P | Strict R | Strict F1 | Relaxed P | Relaxed R | Relaxed F1 | Típuspontosság |
|---|---|---|---|---|---|---|---|---|
| NYTK HuBERT | 1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Novakat HuBERT | 1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| Akdeniz BERT NER | 22 | 5.6 | 1.5 | 2.4 | 27.8 | 7.6 | 11.9 | 0.0 |
| ContractNER HU | 0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| ContractNER EN | 0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| GLiNER 2.1 HU | 23 | 58.3 | 10.6 | 17.9 | 81.8 | 13.6 | 23.4 | 57.1 |
| GLiNER 2.1 EN | 18 | 38.5 | 7.6 | 12.7 | 70.0 | 10.6 | 18.4 | 40.0 |
| GLiNER 2.5 HU | 50 | 44.4 | 24.2 | 31.4 | 72.4 | 31.8 | 44.2 | 75.0 |
| GLiNER 2.5 EN | 50 | 37.8 | 21.2 | 27.2 | 70.0 | 31.8 | 43.8 | 92.9 |

### 8.4. ábra Hibrid módszerek (törvényenként és a két törvény átlaga, futás: 2026-09-15)

| Módszer | Törvény | Strict P | Strict R | Strict F1 | Relaxed F1 | Típuspontosság | Helyes típusú / referencia |
|---|---|---|---|---|---|---|---|
| GLiNER 2.5 HU | AFA | 52.9 | 40.9 | 46.2 | 65.7 | 72.2 | 29.5 |
| GLiNER 2.5 HU | SZJA | 44.4 | 24.2 | 31.4 | 44.2 | 75.0 | 18.2 |
| **GLiNER 2.5 HU** | **átlag** | 48.7 | 32.6 | 38.8 | 54.9 | 73.6 | 23.9 |
| Csak GPT | AFA | 72.0 | 40.9 | 52.2 | 61.8 | 94.4 | 38.6 |
| Csak GPT | SZJA | 37.2 | 24.2 | 29.4 | 41.6 | 68.8 | 16.7 |
| **Csak GPT** | **átlag** | 54.6 | 32.6 | 40.8 | 51.7 | 81.6 | 27.7 |
| Hybrid v1 | AFA | 39.7 | 52.3 | 45.1 | 80.5 | 65.2 | 34.1 |
| Hybrid v1 | SZJA | 30.6 | 28.8 | 29.7 | 52.6 | 63.2 | 18.2 |
| **Hybrid v1** | **átlag** | 35.2 | 40.5 | 37.4 | 66.6 | 64.2 | 26.1 |
| Hybrid v2 | AFA | 51.3 | 45.5 | 48.2 | 69.6 | 70.0 | 31.8 |
| Hybrid v2 | SZJA | 45.2 | 28.8 | 35.2 | 50.0 | 63.2 | 18.2 |
| **Hybrid v2** | **átlag** | 48.3 | 37.1 | 41.7 | 59.8 | 66.6 | 25.0 |
| Egyszerű egyesítés (v3) | AFA | 53.2 | 56.8 | 54.9 | 73.7 | 80.0 | 45.5 |
| Egyszerű egyesítés (v3) | SZJA | 29.7 | 28.8 | 29.2 | 46.4 | 73.7 | 21.2 |
| **Egyszerű egyesítés (v3)** | **átlag** | 41.4 | 42.8 | 42.1 | 60.1 | 76.8 | 33.3 |
| Normalizált egyesítés (v4) | AFA | 61.0 | 56.8 | 58.8 | 73.7 | 80.0 | 45.5 |
| Normalizált egyesítés (v4) | SZJA | 42.4 | 37.9 | 40.0 | 48.6 | 68.0 | 25.8 |
| **Normalizált egyesítés (v4)** | **átlag** | 51.7 | 47.3 | 49.4 | 61.2 | 74.0 | 35.6 |

## 8.3 Tudásgráfalapú RAG

20 kérdés (tesztesetek/8_3_rag_kerdesek/kerdesek.json). RAG Triad: kontextusrelevancia (CR), alátámasztottság (G), válaszrelevancia (AR), 0–5 skála, GPT-4o-mini bíráló.

### Összesítés (8.5–8.7. ábra, 8.8. táblázat)

| Konfiguráció | Értékelt kérdés | CR | G | AR | Triad-átlag | MRR@5 |
|---|---|---|---|---|---|---|
| Generált Cypher (top-10) | 20 | 3.950 | 3.300 | 3.550 | 3.600 |  |
| Rögzített Cypher (top-10) | 20 | 4.850 | 4.750 | 4.700 | 4.767 |  |
| Lexikális top-10 | 20 | 4.950 | 5.000 | 4.800 | 4.917 |  |
| Szemantikus top-10 | 20 | 5.000 | 4.950 | 4.700 | 4.883 |  |
| Hibrid top-10 | 20 | 4.950 | 4.800 | 4.650 | 4.800 |  |
| Lexikális top-5 | 20 | 4.750 | 4.500 | 4.450 | 4.567 | 0.717 |
| Szemantikus top-5 | 20 | 4.900 | 4.700 | 4.550 | 4.717 | 0.767 |
| Hibrid top-5 | 20 | 4.900 | 4.850 | 4.750 | 4.833 | 0.850 |
| Hibrid + entitások top-5 | 20 | 4.900 | 4.800 | 4.650 | 4.783 | 0.850 |
| Hibrid + entitások + relációk top-5 | 20 | 4.900 | 4.850 | 4.650 | 4.800 | 0.850 |

### Kérdésenként: a referencia-rendelkezés helye a top-5 forrásban

| Kérdés | Törvény | Referencia | Lexikális | Szemantikus | Hibrid | Hibrid + entitások | Hibrid + entitások + relációk |
|---|---|---|---|---|---|---|---|
| A1 | ÁFA | 8. § (1) | – | – | – | – | – |
| A2 | ÁFA | 8. § (2) | 1 | 1 | 1 | 1 | 1 |
| A3 | ÁFA | 8. § (3) | – | 3 | 4 | 4 | 4 |
| A4 | ÁFA | 8. § (3) | 1 | 1 | 1 | 1 | 1 |
| A5 | ÁFA | 8. § (4a) | 2 | 1 | 1 | 1 | 1 |
| A6 | ÁFA | 8. § (6) | – | 1 | 4 | 4 | 4 |
| A7 | ÁFA | 8. § (8) | 2 | 2 | 1 | 1 | 1 |
| A8 | ÁFA | 8. § (8a) | 1 | 1 | 1 | 1 | 1 |
| A9 | ÁFA | 8. § (10) | 1 | 1 | 1 | 1 | 1 |
| A10 | ÁFA | 8. § (11) | 3 | 1 | 1 | 1 | 1 |
| S1 | SZJA | 59. § | 1 | 1 | 1 | 1 | 1 |
| S2 | SZJA | 59. § | 1 | 1 | 1 | 1 | 1 |
| S3 | SZJA | 60. § | 1 | 2 | 1 | 1 | 1 |
| S4 | SZJA | 61. § | 2 | 2 | 1 | 1 | 1 |
| S5 | SZJA | 61. § | 1 | 2 | 1 | 1 | 1 |
| S6 | SZJA | 62. § | 1 | 2 | 1 | 1 | 1 |
| S7 | SZJA | 62. § | 1 | 1 | 1 | 1 | 1 |
| S8 | SZJA | 62. § | 2 | 2 | 2 | 2 | 2 |
| S9 | SZJA | 62. § | 1 | 1 | 1 | 1 | 1 |
| S10 | SZJA | 62. § | 1 | 1 | 1 | 1 | 1 |

### Kérdésenként: Triad-pontszámok (CR / G / AR)

| Kérdés | Generált Cypher (top-10) | Rögzített Cypher (top-10) | Lexikális top-10 | Szemantikus top-10 | Hibrid top-10 | Lexikális top-5 | Szemantikus top-5 | Hibrid top-5 | Hibrid + entitások top-5 | Hibrid + entitások + relációk top-5 |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 4 / 4 | 4 / 4 / 5 | 4 / 4 / 4 | 4 / 4 / 5 | 4 / 4 / 5 | 4 / 4 / 5 |
| A2 | 5 / 5 / 5 | 4 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| A3 | 5 / 5 / 5 | 5 / 4 / 5 | 5 / 5 / 5 | 5 / 5 / 4 | 5 / 4 / 5 | 4 / 3 / 3 | 5 / 5 / 4 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 4 / 4 |
| A4 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| A5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| A6 | 0 / 0 / 1 | 4 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 3 / 4 / 4 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 4 / 5 / 4 |
| A7 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| A8 | 0 / 0 / 0 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 4 / 4 | 5 / 5 / 3 | 5 / 4 / 3 | 5 / 4 / 4 | 5 / 4 / 3 | 5 / 2 / 3 | 5 / 5 / 5 |
| A9 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| A10 | 5 / 5 / 5 | 5 / 4 / 4 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| S1 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| S2 | 5 / 0 / 1 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| S3 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| S4 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 4 | 5 / 5 / 5 |
| S5 | 5 / 5 / 5 | 4 / 3 / 2 | 5 / 5 / 3 | 5 / 5 / 4 | 4 / 4 / 3 | 5 / 4 / 3 | 4 / 2 / 2 | 4 / 4 / 3 | 5 / 5 / 4 | 5 / 4 / 2 |
| S6 | 5 / 0 / 1 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 4 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| S7 | 0 / 0 / 1 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 |
| S8 | 4 / 2 / 3 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 5 | 4 / 5 / 5 | 5 / 5 / 5 |
| S9 | 0 / 0 / 0 | 5 / 4 / 3 | 4 / 5 / 3 | 5 / 5 / 5 | 5 / 4 / 4 | 5 / 4 / 4 | 5 / 5 / 4 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 4 |
| S10 | 5 / 4 / 4 | 5 / 5 / 5 | 5 / 5 / 5 | 5 / 5 / 2 | 5 / 5 / 5 | 4 / 2 / 2 | 5 / 4 / 3 | 5 / 5 / 4 | 5 / 5 / 2 | 5 / 5 / 4 |

Kérdések:

- **A1** (ÁFA): Milyen alapvető feltételek mellett hozhatnak létre adóalanyok csoportos adóalanyiságot?
- **A2** (ÁFA): Mi történik a tagok egymás közötti kapcsolataiban, és miben különbözik ettől a harmadik felekkel fennálló kapcsolatuk?
- **A3** (ÁFA): Mi szükséges ahhoz, hogy a csoportos adóalanyiság létrejöjjön?
- **A4** (ÁFA): Kérelmezheti-e a csoportos adóalanyiságot az az adóalany, aki már másik csoport tagja?
- **A5** (ÁFA): Mi történik, ha a csoport képviselője megszűnik ebben a minőségében, és 15 napon belül nem jelölnek ki új képviselőt?
- **A6** (ÁFA): Milyen felelősség terheli a csoport tagjait a csoport kötelezettségeiért?
- **A7** (ÁFA): Hogyan csatlakozhat egy kívül maradó vagy egy újonnan létrejött jogosult adóalany a már működő csoporthoz?
- **A8** (ÁFA): Ha a csatlakozási kérelemben konkrét időpontot jelölnek meg, mikor jöhet létre legkorábban a csatlakozás?
- **A9** (ÁFA): Milyen feltételekkel válhat ki egy tag a csoportos adóalanyiságból?
- **A10** (ÁFA): Mi történik a csoportos adóalanyisággal, ha valamelyik tagra már nem teljesülnek a csoport létrehozásához szükséges alapfeltételek?
- **S1** (SZJA): Mikor kell megszerzettnek tekinteni az ingatlan átruházásából származó jövedelmet?
- **S2** (SZJA): Miben tér el az ingatlan-nyilvántartásba bejegyzésre nem kötelezett vagyoni értékű jog átruházásából származó jövedelem megszerzésének időpontja az ingatlan átruházásáétól?
- **S3** (SZJA): Örökléssel megszerzett ingatlan esetén mely nap számít a szerzés időpontjának?
- **S4** (SZJA): Mi minősülhet ingatlan vagy vagyoni értékű jog átruházásából származó bevételnek?
- **S5** (SZJA): A kapott ellenérték minden része az ingatlanátruházásból származó bevétel részének számít?
- **S6** (SZJA): Milyen fő igazolt költségeket lehet levonni az ingatlan vagy vagyoni értékű jog átruházásából származó bevételből?
- **S7** (SZJA): Hogyan kell meghatározni a számított összeget, ha a megszerzésre fordított összeg a törvényben meghatározott módon nem állapítható meg?
- **S8** (SZJA): A szerzés óta eltelt idő függvényében a számított összeg mekkora része minősül jövedelemnek?
- **S9** (SZJA): Egy magánszemély 2022-ben 40 millió forintért vásárolt egy ingatlant, 5 millió forint igazolt értéknövelő beruházást végzett rajta, majd 2025-ben 70 millió forintért eladta, és az értékesítéssel kapcsolatban 1 millió forint igazolt költsége volt. Feltételezve, hogy ezek a költségek levonhatók és korábban nem számolta el őket, mekkora a számított összeg és ebből mennyi minősül jövedelemnek?
- **S10** (SZJA): Kell-e jövedelmet megállapítani, ha az ingatlan átruházásából megszerzett teljes bevételt az adózó a törvényben meghatározott adósságrendezési eljárás alapján teljes egészében tartozásai megfizetésére fordítja?

## 8.4.1 Előzetes kísérletek

### 8.9. táblázat 15 mesterséges bekezdéspár

Modell: gpt-4o-mini. Ebben a kísérletben a bizonytalan ítélet hibának számít (ütköző párnál FN, és az accuracy-ben sem helyes).

| Módszer | Accuracy | Precision | Recall | F1 | Bizonytalan |
|---|---|---|---|---|---|
| Text-only | 0.667 | 0.556 | 1.000 | 0.714 | 1 |
| Graph-assisted | 0.667 | 0.625 | 1.000 | 0.769 | 2 |
| Neuro-szimbolikus | 0.467 | 0.667 | 0.400 | 0.500 | 7 |

| Pár | Kategória | Altípus | Helyes | Text-only | Graph-assisted | Neuro-szimbolikus |
|---|---|---|---|---|---|---|
| P01 | apparent_conflict | kifejezett_kivetel | nem ütközik | ütközik ✗ | ütközik ✗ | bizonytalan ✗ |
| P02 | clear_non_conflict | fuggetlen_targykorok | nem ütközik | bizonytalan ✗ | bizonytalan ✗ | nem ütközik ✓ |
| P03 | conflict | jogosultsag_tilalom | ütközik | ütközik ✓ | ütközik ✓ | bizonytalan ✗ |
| P04 | clear_non_conflict | azonos_kotelezettseg_ujrafogalmazasa | nem ütközik | nem ütközik ✓ | nem ütközik ✓ | nem ütközik ✓ |
| P05 | apparent_conflict | eltero_eletkor | nem ütközik | ütközik ✗ | nem ütközik ✓ | bizonytalan ✗ |
| P06 | conflict | osszeegyeztethetetlen_hataridok | ütközik | ütközik ✓ | ütközik ✓ | ütközik ✓ |
| P07 | clear_non_conflict | egyszerre_teljesitheto_kovetelmenyek | nem ütközik | nem ütközik ✓ | nem ütközik ✓ | bizonytalan ✗ |
| P08 | conflict | egymast_kizaro_jogkovetkezmeny | ütközik | ütközik ✓ | ütközik ✓ | ütközik ✓ |
| P09 | clear_non_conflict | kiegeszito_ugyintezesi_feladatok | nem ütközik | nem ütközik ✓ | bizonytalan ✗ | nem ütközik ✓ |
| P10 | conflict | kotelezettseg_tilalom | ütközik | ütközik ✓ | ütközik ✓ | bizonytalan ✗ |
| P11 | apparent_conflict | eltero_idobeli_hataly | nem ütközik | ütközik ✗ | ütközik ✗ | ütközik ✗ |
| P12 | apparent_conflict | eltero_jogalany | nem ütközik | nem ütközik ✓ | ütközik ✗ | bizonytalan ✗ |
| P13 | clear_non_conflict | kompatibilis_jogosultsagok | nem ütközik | ütközik ✗ | nem ütközik ✓ | nem ütközik ✓ |
| P14 | conflict | eltero_kotelezo_mertek | ütközik | ütközik ✓ | ütközik ✓ | bizonytalan ✗ |
| P15 | apparent_conflict | teruleti_feltetelek | nem ütközik | nem ütközik ✓ | nem ütközik ✓ | nem ütközik ✓ |

### 8.10. táblázat 10 beszúrt ellentmondás (ÁFA 8. §)

Detektor: Graph-assisted, gpt-4o-mini; keresés: top-5, áganként 10, RRF 60. A detektor csak a „+ entitások + relációk” lista jelöltjein futott, ezért a másik két lista gold párjai közül ami abban nem szerepel, annak nincs ítélete.

| Módszer | Megtalált (top-5) | MRR@5 | Jelzett ütközés |
|---|---|---|---|---|
| Hibrid | 8/10 | 0.345 | 8 |
| Hibrid + entitások | 8/10 | 0.345 | 8 |
| Hibrid + entitások + relációk | 7/10 | 0.325 | 7 |

| Eset | Forrás | Beszúrt | Hibrid helye | + entitások helye | + relációk helye | Ítélet a gold párra |
|---|---|---|---|---|---|---|
| C01 | 8. § (1) | SYN01 | 1 | 1 | 1 | ütközik |
| C02 | 8. § (2) | SYN02 | 3 | 3 | 3 | ütközik |
| C03 | 8. § (3) | SYN03 | – | – | – | – |
| C04 | 8. § (4a) | SYN04 | 2 | 2 | 2 | ütközik |
| C05 | 8. § (6) | SYN05 | 2 | 2 | 2 | ütközik |
| C06 | 8. § (8) | SYN06 | 5 | 5 | – | ütközik |
| C07 | 8. § (8a) | SYN07 | – | – | – | – |
| C08 | 8. § (9) | SYN08 | 3 | 3 | 3 | ütközik |
| C09 | 8. § (10) | SYN09 | 4 | 4 | 4 | ütközik |
| C10 | 8. § (11) | SYN10 | 3 | 3 | 3 | ütközik |

## 8.4.2–8.4.5 Ellentmondás-benchmark

Tesztkészlet: tesztesetek/v2_tesztkeszlet.json, 40 eset (törvényenként 20; 20 ütköző, 20 nem ütköző). Oracle: a detektor közvetlenül a helyes párt kapja. Teljes rendszer: hibrid keresés (top-5), majd a detektor minden jelöltre. A bizonytalan ítélet ütköző párnál FN, nem ütközőnél TN. A gondolkodó modellek reasoning effort beállítása low, a GPT-4o-mini temperature 0.

### Futások

| Futás | Modell | Detektor | Mód | TP | FN | FP | TN | P | R | F1 | LLM-hívás | Bemeneti token | Hibás eset |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261205_160637_9c830 | gpt-6-luna | Graph-assisted | oracle | 16 | 4 | 0 | 20 | 1.000 | 0.800 | 0.889 | 40 | 48631 | 0 |
| 20261205_162221_9a392 | gpt-6-luna | Text-only | oracle | 17 | 3 | 0 | 20 | 1.000 | 0.850 | 0.919 | 40 | 28224 | 0 |
| 20261205_173353_0b591 | gpt-6-luna | References | oracle | 18 | 2 | 1 | 19 | 0.947 | 0.900 | 0.923 | 40 | 65447 | 0 |
| 20261205_214239_1f343 | gpt-6-luna | Text-only | oracle | 17 | 3 | 0 | 20 | 1.000 | 0.850 | 0.919 | 40 | 28224 | 0 |
| 20261205_214749_a276e | gpt-6-luna | Text-only | oracle | 16 | 4 | 0 | 20 | 1.000 | 0.800 | 0.889 | 40 | 28224 | 0 |
| 20261205_215319_ea615 | gpt-6-luna | Text-only | oracle | 17 | 3 | 0 | 20 | 1.000 | 0.850 | 0.919 | 40 | 28224 | 0 |
| 20261205_215850_b59c0 | gpt-6-luna | Text-only | oracle | 16 | 4 | 0 | 20 | 1.000 | 0.800 | 0.889 | 40 | 28224 | 0 |
| 20261205_220422_35804 | gpt-6-luna | Graph-assisted | oracle | 17 | 3 | 0 | 20 | 1.000 | 0.850 | 0.919 | 40 | 48631 | 0 |
| 20261205_221005_c587b | gpt-6-luna | Graph-assisted | oracle | 15 | 5 | 0 | 20 | 1.000 | 0.750 | 0.857 | 40 | 48631 | 0 |
| 20261205_221538_4da33 | gpt-6-luna | Graph-assisted | oracle | 14 | 6 | 0 | 20 | 1.000 | 0.700 | 0.824 | 40 | 48631 | 0 |
| 20261205_222109_292a9 | gpt-6-luna | Graph-assisted | oracle | 15 | 5 | 0 | 20 | 1.000 | 0.750 | 0.857 | 40 | 48631 | 0 |
| 20261205_223200_98bd7 | gpt-6-luna | References | oracle | 20 | 0 | 1 | 19 | 0.952 | 1.000 | 0.976 | 40 | 65447 | 0 |
| 20261205_223710_1c4e3 | gpt-6-luna | References | oracle | 19 | 1 | 1 | 19 | 0.950 | 0.950 | 0.950 | 40 | 65447 | 0 |
| 20261205_224208_e74b1 | gpt-6-luna | References | oracle | 19 | 1 | 1 | 19 | 0.950 | 0.950 | 0.950 | 40 | 65447 | 0 |
| 20261205_224724_9a856 | gpt-6-luna | References | oracle | 18 | 2 | 1 | 19 | 0.947 | 0.900 | 0.923 | 40 | 65447 | 0 |
| 20261205_225534_5b17f | gpt-6-luna | Graph-references | oracle | 18 | 2 | 0 | 20 | 1.000 | 0.900 | 0.947 | 40 | 85694 | 0 |
| 20261205_230046_58fb3 | gpt-6-luna | Graph-references | oracle | 19 | 1 | 0 | 20 | 1.000 | 0.950 | 0.974 | 40 | 85694 | 0 |
| 20261205_230553_77204 | gpt-6-luna | Graph-references | oracle | 16 | 4 | 0 | 20 | 1.000 | 0.800 | 0.889 | 40 | 85694 | 0 |
| 20261205_231050_2a111 | gpt-6-luna | Graph-references | oracle | 19 | 1 | 0 | 20 | 1.000 | 0.950 | 0.974 | 40 | 85694 | 0 |
| 20261205_231543_3fe1e | gpt-6-luna | Graph-references | oracle | 18 | 2 | 0 | 20 | 1.000 | 0.900 | 0.947 | 40 | 85694 | 0 |
| 20261205_234332_6fda5 | gpt-6-luna | Graph-references | teljes | 16 | 4 | 0 | 20 | 1.000 | 0.800 | 0.889 | 284 | 722084 | 0 |
| 20261206_000441_4d187 | gpt-6-luna | Graph-references | teljes | 17 | 3 | 0 | 20 | 1.000 | 0.850 | 0.919 | 284 | 722084 | 0 |
| 20261206_002553_7b749 | gpt-6-luna | Graph-references | teljes | 17 | 3 | 1 | 19 | 0.944 | 0.850 | 0.895 | 284 | 722084 | 0 |
| 20261206_145745_2343f | gpt-6.2-sol | Graph-references | oracle | 19 | 1 | 0 | 20 | 1.000 | 0.950 | 0.974 | 40 | 86974 | 0 |
| 20261206_161048_990d3 | gpt-6.2-sol | Graph-references | teljes | 18 | 2 | 0 | 20 | 1.000 | 0.900 | 0.947 | 284 | 731172 | 0 |
| 20261206_171820_5de5e | gpt-4o-mini | Graph-references | oracle | 14 | 6 | 5 | 15 | 0.737 | 0.700 | 0.718 | 40 | 85774 | 0 |
| 20261206_172352_7b306 | gpt-4o-mini | Graph-references | oracle | 10 | 10 | 5 | 15 | 0.667 | 0.500 | 0.571 | 40 | 85774 | 0 |
| 20261206_172920_c09a1 | gpt-4o-mini | Graph-references | oracle | 14 | 6 | 5 | 15 | 0.737 | 0.700 | 0.718 | 40 | 85774 | 0 |
| 20261206_173455_77be5 | gpt-4o-mini | Graph-references | oracle | 14 | 6 | 4 | 16 | 0.778 | 0.700 | 0.737 | 40 | 85774 | 0 |
| 20261206_174001_72ee2 | gpt-4o-mini | Graph-references | oracle | 14 | 6 | 4 | 16 | 0.778 | 0.700 | 0.737 | 40 | 85774 | 0 |
| 20261206_232525_5bc58 | gpt-6.2-sol | Graph-references | oracle | 19 | 1 | 0 | 20 | 1.000 | 0.950 | 0.974 | 40 | 86974 | 0 |
| 20261206_233006_7f131 | gpt-6.2-sol | Graph-references | oracle | 19 | 1 | 0 | 20 | 1.000 | 0.950 | 0.974 | 40 | 86974 | 0 |
| 20261206_233452_fb808 | gpt-6.2-sol | Graph-references | oracle | 19 | 1 | 0 | 20 | 1.000 | 0.950 | 0.974 | 40 | 86974 | 0 |
| 20261206_233955_aa9f7 | gpt-6.2-sol | Graph-references | oracle | 19 | 1 | 0 | 20 | 1.000 | 0.950 | 0.974 | 40 | 86974 | 0 |

### 8.11. táblázat Modellek (oracle, Graph-references, 5-5 futás átlaga)

| Modell | Futás | TP | FN | FP | TN | Precision | Recall | F1 | F1 szórás | Bemeneti token (átlag) |
|---|---|---|---|---|---|---|---|---|---|---|
| GPT-4o-mini | 5 | 13.2 | 6.8 | 4.6 | 15.4 | 0.739 | 0.66 | 0.696 | 0.07 | 85774 |
| GPT-6-luna | 5 | 18 | 2 | 0 | 20 | 1.0 | 0.9 | 0.946 | 0.035 | 85694 |
| GPT-6.2-sol | 5 | 19 | 1 | 0 | 20 | 1.0 | 0.95 | 0.974 | 0.0 | 86974 |

### 8.12. táblázat Detektorváltozatok (oracle, GPT-6-luna, 5-5 futás átlaga)

| Detektor | Futás | TP | FN | FP | TN | Precision | Recall | F1 | F1 szórás | Bemeneti token (átlag) |
|---|---|---|---|---|---|---|---|---|---|---|
| Graph-references | 5 | 18 | 2 | 0 | 20 | 1.0 | 0.9 | 0.946 | 0.035 | 85694 |
| Text-only | 5 | 16.6 | 3.4 | 0 | 20 | 1.0 | 0.83 | 0.907 | 0.016 | 28224 |
| Graph-assisted | 5 | 15.4 | 4.6 | 0 | 20 | 1.0 | 0.77 | 0.869 | 0.036 | 48631 |
| References | 5 | 18.8 | 1.2 | 1 | 19 | 0.949 | 0.94 | 0.944 | 0.022 | 65447 |

### 8.13. táblázat Teljes rendszer (hibrid top-5 + Graph-references)

| Modell | Futás | Visszakeresett | Felismert | Precision | Recall | F1 | F1 szórás | Téves riasztás (címkézett) | Jelzés címkézetlen jelöltre |
|---|---|---|---|---|---|---|---|---|---|
| GPT-6-luna | 3 | 18/20 | 16.67 | 0.981 | 0.833 | 0.901 | 0.016 | 0.33 | 3 |
| GPT-6.2-sol | 1 | 18/20 | 18 | 1.0 | 0.9 | 0.947 |  | 0 | 3 |

### Esetenkénti ítéletek

Jelölés: Ü = ütközik, N = nem ütközik, B = bizonytalan, – = nincs ítélet (a gold pár nem került a top-5-be).

Esetek:

| Eset | Törvény | Típus | Címke | Célbekezdés | Beszúrt |
|---|---|---|---|---|---|
| AL01 | afa_levonas | numeric | ütközik | 124. § (3) | B236 |
| AL02 | afa_levonas | compatible_obligations | nem ütközik | 129. § (1a) | B463 |
| AL03 | afa_levonas | compatible_obligations | nem ütközik | 130. § (1) | B168 |
| AL04 | afa_levonas | explicit_exception | nem ütközik | 129. § (5) | B676 |
| AL05 | afa_levonas | explicit_exception | nem ütközik | 136. § (1) | B459 |
| AL06 | afa_levonas | non_overlapping_scope | nem ütközik | 123. § (3) | B418 |
| AL07 | afa_levonas | paraphrase | nem ütközik | 135. § (1) | B729 |
| AL08 | afa_levonas | modality | ütközik | 134. § (1) | B134 |
| AL09 | afa_levonas | explicit_exception | nem ütközik | 137. § (3) | B654 |
| AL10 | afa_levonas | paraphrase | nem ütközik | 129. § (1b) | B547 |
| AL11 | afa_levonas | consequence | ütközik | 134. § (2) | B743 |
| AL12 | afa_levonas | consequence | ütközik | 136. § (2) | B448 |
| AL13 | afa_levonas | paraphrase | nem ütközik | 127. § (6) | B104 |
| AL14 | afa_levonas | numeric | ütközik | 129. § (4) | B358 |
| AL15 | afa_levonas | modality | ütközik | 123. § (1) | B859 |
| AL16 | afa_levonas | numeric | ütközik | 126. § (2) | B515 |
| AL17 | afa_levonas | different_actor | nem ütközik | 129. § (1d) | B964 |
| AL18 | afa_levonas | modality | ütközik | 124. § (2) | B866 |
| AL19 | afa_levonas | qualification | ütközik | 122. § (2) | B679 |
| AL20 | afa_levonas | qualification | ütközik | 127. § (2) | B488 |
| SV01 | szja_vagyon | modality | ütközik | 58. § (9a) | B658 |
| SV02 | szja_vagyon | explicit_exception | nem ütközik | 58. § (1) | B754 |
| SV03 | szja_vagyon | non_overlapping_scope | nem ütközik | 64. § (3) | B876 |
| SV04 | szja_vagyon | numeric | ütközik | 58. § (9) | B427 |
| SV05 | szja_vagyon | qualification | ütközik | 60. § (1) | B579 |
| SV06 | szja_vagyon | different_actor | nem ütközik | 61. § (4) | B937 |
| SV07 | szja_vagyon | paraphrase | nem ütközik | 61. § (3) | B529 |
| SV08 | szja_vagyon | modality | ütközik | 64/A. § (4) | B419 |
| SV09 | szja_vagyon | numeric | ütközik | 62. § (3) | B780 |
| SV10 | szja_vagyon | numeric | ütközik | 58. § (10) | B357 |
| SV11 | szja_vagyon | modality | ütközik | 63. § (2) | B732 |
| SV12 | szja_vagyon | paraphrase | nem ütközik | 60. § (1a) | B201 |
| SV13 | szja_vagyon | consequence | ütközik | 62/A. § (1) | B528 |
| SV14 | szja_vagyon | explicit_exception | nem ütközik | 63. § (7) | B592 |
| SV15 | szja_vagyon | paraphrase | nem ütközik | 64/A. § (7) | B504 |
| SV16 | szja_vagyon | compatible_obligations | nem ütközik | 63. § (1) | B195 |
| SV17 | szja_vagyon | non_overlapping_scope | nem ütközik | 58. § (8) | B317 |
| SV18 | szja_vagyon | explicit_exception | nem ütközik | 62. § (1) | B673 |
| SV19 | szja_vagyon | qualification | ütközik | 64/A. § (1) | B918 |
| SV20 | szja_vagyon | consequence | ütközik | 62/A. § (2) | B191 |

#### GPT-4o-mini, Graph-references

| Eset | Címke | 5de5e | 7b306 | c09a1 | 77be5 | 72ee2 | Helyes |
|---|---|---|---|---|---|---|---|
| AL01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL02 | N | Ü | Ü | Ü | B | Ü | 1/5 |
| AL03 | N | N | N | N | N | N | 5/5 |
| AL04 | N | Ü | N | Ü | Ü | Ü | 1/5 |
| AL05 | N | Ü | Ü | Ü | Ü | Ü | 0/5 |
| AL06 | N | B | B | Ü | B | Ü | 3/5 |
| AL07 | N | N | N | N | N | N | 5/5 |
| AL08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL09 | N | Ü | Ü | Ü | Ü | B | 1/5 |
| AL10 | N | N | N | N | N | N | 5/5 |
| AL11 | Ü | N | N | B | B | N | 0/5 |
| AL12 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL13 | N | N | N | N | N | N | 5/5 |
| AL14 | Ü | Ü | B | B | B | B | 1/5 |
| AL15 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL16 | Ü | Ü | N | Ü | Ü | Ü | 4/5 |
| AL17 | N | B | Ü | B | B | B | 4/5 |
| AL18 | Ü | B | N | N | N | N | 0/5 |
| AL19 | Ü | N | B | N | B | B | 0/5 |
| AL20 | Ü | B | B | Ü | Ü | Ü | 3/5 |
| SV01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV02 | N | B | B | B | B | B | 5/5 |
| SV03 | N | B | B | B | B | B | 5/5 |
| SV04 | Ü | B | B | Ü | B | Ü | 2/5 |
| SV05 | Ü | Ü | N | N | Ü | N | 2/5 |
| SV06 | N | N | Ü | N | Ü | N | 3/5 |
| SV07 | N | N | N | N | N | N | 5/5 |
| SV08 | Ü | B | B | B | B | B | 0/5 |
| SV09 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV10 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV12 | N | N | N | N | N | N | 5/5 |
| SV13 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV14 | N | Ü | B | B | B | B | 4/5 |
| SV15 | N | N | N | N | N | N | 5/5 |
| SV16 | N | N | N | N | B | N | 5/5 |
| SV17 | N | B | N | B | B | B | 5/5 |
| SV18 | N | B | B | B | B | B | 5/5 |
| SV19 | Ü | Ü | B | Ü | Ü | Ü | 4/5 |
| SV20 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |

#### GPT-6-luna, Graph-references

| Eset | Címke | 5b17f | 58fb3 | 77204 | 2a111 | 3fe1e | Helyes |
|---|---|---|---|---|---|---|---|
| AL01 | Ü | Ü | Ü | N | Ü | N | 3/5 |
| AL02 | N | N | N | N | N | N | 5/5 |
| AL03 | N | N | N | N | N | N | 5/5 |
| AL04 | N | N | N | N | N | N | 5/5 |
| AL05 | N | N | N | N | N | N | 5/5 |
| AL06 | N | N | N | N | N | N | 5/5 |
| AL07 | N | N | N | N | N | N | 5/5 |
| AL08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL09 | N | N | N | N | N | N | 5/5 |
| AL10 | N | N | N | N | N | N | 5/5 |
| AL11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL12 | Ü | N | Ü | N | Ü | Ü | 3/5 |
| AL13 | N | N | N | N | N | N | 5/5 |
| AL14 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL15 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL16 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL17 | N | N | N | N | N | N | 5/5 |
| AL18 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL19 | Ü | N | N | N | N | N | 0/5 |
| AL20 | Ü | Ü | Ü | N | Ü | Ü | 4/5 |
| SV01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV02 | N | N | N | N | N | N | 5/5 |
| SV03 | N | N | N | N | N | N | 5/5 |
| SV04 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV05 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV06 | N | N | N | N | N | N | 5/5 |
| SV07 | N | N | N | N | N | N | 5/5 |
| SV08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV09 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV10 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV12 | N | N | N | N | N | N | 5/5 |
| SV13 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV14 | N | N | N | N | N | N | 5/5 |
| SV15 | N | N | N | N | N | N | 5/5 |
| SV16 | N | N | N | N | N | N | 5/5 |
| SV17 | N | N | N | N | N | N | 5/5 |
| SV18 | N | N | N | N | N | N | 5/5 |
| SV19 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV20 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |

#### GPT-6.2-sol, Graph-references

| Eset | Címke | 2343f | 5bc58 | 7f131 | fb808 | aa9f7 | Helyes |
|---|---|---|---|---|---|---|---|
| AL01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL02 | N | N | N | N | N | N | 5/5 |
| AL03 | N | N | N | N | N | N | 5/5 |
| AL04 | N | N | N | N | N | N | 5/5 |
| AL05 | N | N | N | N | N | N | 5/5 |
| AL06 | N | N | N | N | N | N | 5/5 |
| AL07 | N | N | N | N | N | N | 5/5 |
| AL08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL09 | N | N | N | N | N | N | 5/5 |
| AL10 | N | N | N | N | N | N | 5/5 |
| AL11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL12 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL13 | N | N | N | N | N | N | 5/5 |
| AL14 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL15 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL16 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL17 | N | N | N | N | N | N | 5/5 |
| AL18 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL19 | Ü | N | N | N | N | N | 0/5 |
| AL20 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV02 | N | N | N | N | N | N | 5/5 |
| SV03 | N | N | N | N | N | N | 5/5 |
| SV04 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV05 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV06 | N | N | N | N | N | N | 5/5 |
| SV07 | N | N | N | N | N | N | 5/5 |
| SV08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV09 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV10 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV12 | N | N | N | N | N | N | 5/5 |
| SV13 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV14 | N | N | N | N | N | N | 5/5 |
| SV15 | N | N | N | N | N | N | 5/5 |
| SV16 | N | N | N | N | N | N | 5/5 |
| SV17 | N | N | N | N | N | N | 5/5 |
| SV18 | N | N | N | N | N | N | 5/5 |
| SV19 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV20 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |

#### GPT-6-luna, Text-only

| Eset | Címke | 9a392 | 1f343 | a276e | ea615 | b59c0 | Helyes |
|---|---|---|---|---|---|---|---|
| AL01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL02 | N | N | N | N | N | B | 5/5 |
| AL03 | N | N | N | N | N | N | 5/5 |
| AL04 | N | N | N | N | N | N | 5/5 |
| AL05 | N | N | N | N | N | N | 5/5 |
| AL06 | N | N | N | N | N | N | 5/5 |
| AL07 | N | N | N | N | N | N | 5/5 |
| AL08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL09 | N | N | N | N | N | N | 5/5 |
| AL10 | N | N | N | N | N | N | 5/5 |
| AL11 | Ü | N | N | N | N | N | 0/5 |
| AL12 | Ü | B | B | N | N | B | 0/5 |
| AL13 | N | N | N | N | B | B | 5/5 |
| AL14 | Ü | Ü | Ü | N | Ü | Ü | 4/5 |
| AL15 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL16 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL17 | N | N | N | N | N | N | 5/5 |
| AL18 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL19 | Ü | N | N | N | N | N | 0/5 |
| AL20 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV02 | N | N | N | N | N | N | 5/5 |
| SV03 | N | N | N | N | N | N | 5/5 |
| SV04 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV05 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV06 | N | N | N | N | N | N | 5/5 |
| SV07 | N | N | N | N | N | N | 5/5 |
| SV08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV09 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV10 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV12 | N | N | N | N | N | N | 5/5 |
| SV13 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV14 | N | N | N | N | N | N | 5/5 |
| SV15 | N | N | N | N | N | N | 5/5 |
| SV16 | N | N | N | N | N | N | 5/5 |
| SV17 | N | N | N | N | N | N | 5/5 |
| SV18 | N | N | N | N | N | N | 5/5 |
| SV19 | Ü | Ü | Ü | Ü | Ü | B | 4/5 |
| SV20 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |

#### GPT-6-luna, Graph-assisted

| Eset | Címke | 9c830 | 35804 | c587b | 4da33 | 292a9 | Helyes |
|---|---|---|---|---|---|---|---|
| AL01 | Ü | N | N | N | N | N | 0/5 |
| AL02 | N | N | N | N | N | N | 5/5 |
| AL03 | N | N | N | N | N | N | 5/5 |
| AL04 | N | N | N | N | N | N | 5/5 |
| AL05 | N | N | N | N | N | N | 5/5 |
| AL06 | N | N | N | N | N | N | 5/5 |
| AL07 | N | N | N | N | N | N | 5/5 |
| AL08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL09 | N | N | N | N | N | N | 5/5 |
| AL10 | N | N | N | N | N | N | 5/5 |
| AL11 | Ü | N | N | N | N | N | 0/5 |
| AL12 | Ü | N | Ü | Ü | N | N | 2/5 |
| AL13 | N | N | N | N | N | N | 5/5 |
| AL14 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL15 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL16 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL17 | N | N | N | N | N | N | 5/5 |
| AL18 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL19 | Ü | N | N | N | N | N | 0/5 |
| AL20 | Ü | Ü | Ü | N | Ü | N | 3/5 |
| SV01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV02 | N | N | N | N | N | N | 5/5 |
| SV03 | N | N | N | N | N | N | 5/5 |
| SV04 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV05 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV06 | N | N | N | N | N | N | 5/5 |
| SV07 | N | N | N | N | N | N | 5/5 |
| SV08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV09 | Ü | Ü | Ü | Ü | B | Ü | 4/5 |
| SV10 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV12 | N | N | N | N | N | N | 5/5 |
| SV13 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV14 | N | N | N | N | N | N | 5/5 |
| SV15 | N | N | N | N | N | N | 5/5 |
| SV16 | N | N | N | N | N | N | 5/5 |
| SV17 | N | N | N | N | N | N | 5/5 |
| SV18 | N | N | N | N | N | N | 5/5 |
| SV19 | Ü | Ü | Ü | N | N | Ü | 3/5 |
| SV20 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |

#### GPT-6-luna, References

| Eset | Címke | 0b591 | 98bd7 | 1c4e3 | e74b1 | 9a856 | Helyes |
|---|---|---|---|---|---|---|---|
| AL01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL02 | N | N | N | N | N | N | 5/5 |
| AL03 | N | N | N | N | N | N | 5/5 |
| AL04 | N | N | N | N | N | N | 5/5 |
| AL05 | N | Ü | Ü | Ü | Ü | Ü | 0/5 |
| AL06 | N | N | N | N | N | N | 5/5 |
| AL07 | N | N | N | N | N | N | 5/5 |
| AL08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL09 | N | N | N | N | N | N | 5/5 |
| AL10 | N | N | N | N | N | N | 5/5 |
| AL11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL12 | Ü | Ü | Ü | Ü | Ü | B | 4/5 |
| AL13 | N | N | N | N | N | N | 5/5 |
| AL14 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL15 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL16 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL17 | N | N | N | N | N | N | 5/5 |
| AL18 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| AL19 | Ü | N | Ü | N | N | N | 1/5 |
| AL20 | Ü | N | Ü | Ü | Ü | Ü | 4/5 |
| SV01 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV02 | N | N | N | N | N | N | 5/5 |
| SV03 | N | N | N | N | N | N | 5/5 |
| SV04 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV05 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV06 | N | N | N | N | N | N | 5/5 |
| SV07 | N | N | N | N | N | N | 5/5 |
| SV08 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV09 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV10 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV11 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV12 | N | N | N | N | N | N | 5/5 |
| SV13 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV14 | N | N | N | N | N | N | 5/5 |
| SV15 | N | N | N | N | N | N | 5/5 |
| SV16 | N | N | N | N | N | N | 5/5 |
| SV17 | N | N | N | N | N | N | 5/5 |
| SV18 | N | N | N | N | N | N | 5/5 |
| SV19 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |
| SV20 | Ü | Ü | Ü | Ü | Ü | Ü | 5/5 |

#### Teljes rendszer, GPT-6-luna

| Eset | Címke | 6fda5 | 4d187 | 7b749 | Helyes |
|---|---|---|---|---|---|
| AL01 | Ü | N (hely: 1; további jelzés: 1) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 2/3 |
| AL02 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| AL03 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| AL04 | N | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | 3/3 |
| AL05 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 2/3 |
| AL06 | N | N (hely: 1; további jelzés: 1) | N (hely: 1; további jelzés: 1) | N (hely: 1; további jelzés: 1) | 3/3 |
| AL07 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| AL08 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 3/3 |
| AL09 | N | N (hely: 2; további jelzés: 0) | N (hely: 2; további jelzés: 0) | N (hely: 2; további jelzés: 0) | 3/3 |
| AL10 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| AL11 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 1) | Ü (hely: 1; további jelzés: 1) | 3/3 |
| AL12 | Ü | Ü (hely: 1; további jelzés: 0) | B (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 1/3 |
| AL13 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| AL14 | Ü | N (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 2/3 |
| AL15 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 3/3 |
| AL16 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 3/3 |
| AL17 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| AL18 | Ü | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | 0/3 |
| AL19 | Ü | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | 0/3 |
| AL20 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 3/3 |
| SV01 | Ü | Ü (hely: 2; további jelzés: 0) | Ü (hely: 2; további jelzés: 1) | Ü (hely: 2; további jelzés: 0) | 3/3 |
| SV02 | N | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | 3/3 |
| SV03 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| SV04 | Ü | Ü (hely: 3; további jelzés: 0) | Ü (hely: 3; további jelzés: 0) | Ü (hely: 3; további jelzés: 0) | 3/3 |
| SV05 | Ü | Ü (hely: 3; további jelzés: 0) | Ü (hely: 3; további jelzés: 0) | Ü (hely: 3; további jelzés: 0) | 3/3 |
| SV06 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| SV07 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| SV08 | Ü | Ü (hely: 2; további jelzés: 0) | Ü (hely: 2; további jelzés: 0) | Ü (hely: 2; további jelzés: 0) | 3/3 |
| SV09 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 1) | 3/3 |
| SV10 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 3/3 |
| SV11 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 3/3 |
| SV12 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| SV13 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 3/3 |
| SV14 | N | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | – (hely: –; további jelzés: 0) | 3/3 |
| SV15 | N | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| SV16 | N | N (hely: 2; további jelzés: 0) | N (hely: 2; további jelzés: 0) | N (hely: 2; további jelzés: 0) | 3/3 |
| SV17 | N | N (hely: 1; további jelzés: 1) | N (hely: 1; további jelzés: 0) | N (hely: 1; további jelzés: 0) | 3/3 |
| SV18 | N | N (hely: 5; további jelzés: 0) | N (hely: 5; további jelzés: 0) | N (hely: 5; további jelzés: 0) | 3/3 |
| SV19 | Ü | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | Ü (hely: 1; további jelzés: 0) | 3/3 |
| SV20 | Ü | Ü (hely: 2; további jelzés: 0) | Ü (hely: 2; további jelzés: 0) | Ü (hely: 2; további jelzés: 0) | 3/3 |

#### Teljes rendszer, GPT-6.2-sol

| Eset | Címke | 990d3 | Helyes |
|---|---|---|---|
| AL01 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| AL02 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| AL03 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| AL04 | N | – (hely: –; további jelzés: 0) | 1/1 |
| AL05 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| AL06 | N | N (hely: 1; további jelzés: 1) | 1/1 |
| AL07 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| AL08 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| AL09 | N | N (hely: 2; további jelzés: 0) | 1/1 |
| AL10 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| AL11 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| AL12 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| AL13 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| AL14 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| AL15 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| AL16 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| AL17 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| AL18 | Ü | – (hely: –; további jelzés: 0) | 0/1 |
| AL19 | Ü | – (hely: –; további jelzés: 0) | 0/1 |
| AL20 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| SV01 | Ü | Ü (hely: 2; további jelzés: 0) | 1/1 |
| SV02 | N | – (hely: –; további jelzés: 0) | 1/1 |
| SV03 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| SV04 | Ü | Ü (hely: 3; további jelzés: 0) | 1/1 |
| SV05 | Ü | Ü (hely: 3; további jelzés: 0) | 1/1 |
| SV06 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| SV07 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| SV08 | Ü | Ü (hely: 2; további jelzés: 0) | 1/1 |
| SV09 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| SV10 | Ü | Ü (hely: 1; további jelzés: 1) | 1/1 |
| SV11 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| SV12 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| SV13 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| SV14 | N | – (hely: –; további jelzés: 0) | 1/1 |
| SV15 | N | N (hely: 1; további jelzés: 1) | 1/1 |
| SV16 | N | N (hely: 2; további jelzés: 0) | 1/1 |
| SV17 | N | N (hely: 1; további jelzés: 0) | 1/1 |
| SV18 | N | N (hely: 5; további jelzés: 0) | 1/1 |
| SV19 | Ü | Ü (hely: 1; további jelzés: 0) | 1/1 |
| SV20 | Ü | Ü (hely: 2; további jelzés: 0) | 1/1 |
