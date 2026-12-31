# Lot HK — preînregistrare: trei strategii Algovibes pe piața originală (Nasdaq 100, 5m / 1m) (1 ian. 2027)

Cererea lui Mihai (a): continuarea testelor Algovibes pe Nasdaq. Coada de după GK (aur GL, calendar GM, VXX GN,
profesorul GO) e terminată, așa că am citit lista celor 22 de videoclipuri Algovibes (transcrieri publice, sozai.app)
și am ales strategiile pe Nasdaq **încă netestate** care au reguli complete în video sau în lucrarea citată.
Regulile sunt fixate aici și în cod (`lothk.py`) înainte de orice rulare cu semn. Prima etapă e doar puterea (`mde_HK.json`).

## Verificarea registrului
- GK-K1 = varianta „viewer" a benzii de zgomot (breakout 8 bare + medie crescătoare + ER > 0,4, doar long) → **nu** se reia.
- GK-ORB = varianta „survivor" (stop 10% din range-ul mediu, fără țintă), sărită fără putere → H2 e regula din lucrare, alt stop și altă țintă.
- GI / GI-V / FA–FC (Fabio), GP (Williams), GY (gap SPY) sunt alte reguli. HJ (zile macro → BTC) e altă piață și altă regulă.
- **Sărite din lista Algovibes, declarat:**
  - modelul random forest (12 din cele 15 intrări nu sunt date);
  - Candle Range Theory (pe Nasdaq nici videoclipul nu găsește nimic peste monedă, iar grila are 167.362 de variante);
  - momentum pe prima minută după știri (pierde în video la orice cost);
  - videoclipul „every popular strategy" (transcrierea n-a putut fi citită: 429).

## Date (gratuite, fără cont)
- Indicele Nasdaq 100, HistData NSXUSD, 1 minut, ora New York cu DST (aceleași fișiere ca GK).
  - Sesiunile 09:30–16:00 sunt cele din GK: 3.716 sesiuni, nov. 2010 – nov. 2026, 2023 incomplet.
  - Pentru H3 se folosesc minutele 08:25–09:30 (CFD-ul cotează și înainte de deschidere).
- Datele raportului de locuri de muncă (Employment Situation): arhiva BLS, 2010–2026, citită în browser (`.cache/lotHJ`, `.cache/lotHK`).
- **Limite:** e un CFD/indice, nu NQ/QQQ, și nu are volum. Videoclipurile au testat 2018/2020–2026, deci **2010–2019 e nevăzut** de ele.

## Unitatea și costurile
Bani: randament net % pe tranzacție, notional fix 1×, cost 1,5 bp pe picior (ca GK/GP), cu sensibilitate la 3 și 5 bp.

## Ipoteze (toate cu direcția și regulile din sursă)
- **H1 — banda de zgomot originală** (Zarattini–Aziz–Barbon 2024; video „The Only Day Trading Strategy I Couldn't Break"), ambele sensuri.
  - σ(τ) = media pe ultimele 14 sesiuni a |close(τ)/open − 1|.
  - Banda de sus = max(open, close de ieri) × (1 + σ(τ)); banda de jos = min(open, close de ieri) × (1 − σ(τ)).
  - Verificare la închiderea barelor de 10:00, 10:30, …, 15:30.
  - Peste banda de sus → long, sub banda de jos → short. Ieșire când prețul revine în bandă (sau inversare dacă trece de partea cealaltă).
  - Execuție la open-ul barei următoare; flat la 16:00. Sesiunea de ieri trebuie să fie la ≤ 4 zile.
  - **Abatere declarată:** regula originală iese și la traversarea VWAP; fără volum nu există VWAP, deci ieșirea e doar la bandă.
- **H2 — ORB pe prima bară de 5 minute** (Zarattini–Aziz 2023; video „I Hate That I Couldn't Break This Day Trading Strategy").
  - Bara 09:30–09:35 verde → long la 09:35, roșie → short, doji → nimic.
  - Stop la minimul (maximul) primei bare, țintă 10R, altfel ieșire la 16:00.
  - O bară care atinge și stopul, și ținta → stopul. Raportez și R mediu, descriptiv.
- **H3 — fade după raportul de locuri de muncă** (video „The Market Lies at 8:30 AM").
  - În zilele NFP: miscarea = close-ul minutului 08:34 − open-ul minutului 08:30.
  - Intrare **contra** mișcării la open-ul minutului 08:35, ieșire la open-ul minutului 09:30.
  - Ziua intră doar dacă există toate cele 4 minute.

## Testare și criterii (ca GP)
- Holm în lot, m = 3. Null: 1.000 de permutări ale direcțiilor între tranzacții.
- Câștigător = toate:
  - p Holm ≤ 0,05 și medie > 0;
  - peste percentila 95 a permutărilor;
  - ≥ 2/3 dintre anii cu ≥ 30 de tranzacții pozitivi (H3: anii cu ≥ 8);
  - fără top 1% încă pozitivă;
  - pozitiv și înainte de 2019, și din 2019.
- Plus Holm cumulat pe M_CUM = 500. Raportez separat media pe anii **nevăzuți de video** (înainte de 2020).

## Poarta de putere (fixată înainte de MDE)
MDE ≤ 0,05% pe tranzacție (ca GM/GP), calculat cu z pentru Holm m = 3 și putere 80%, din rms-ul net. Ce nu trece se sare și nu se numără.

## Cererile (b) și (c), verificate înainte de date (nu sunt ipoteze în acest lot)
- **(b) scăderea soldului de stablecoins → short BTC (CH-H3), replicare doar pe date nevăzute.** Soldurile DeFiLlama pe burse încep în nov. 2022 și sunt folosite integral de CH. Confirmarea fără Binance (CJ) a picat deja. Date noi de la rularea lui CH (30–31 dec.): ~2 zile, adică 0 evenimente. **Nu există date nevăzute** → nu se rulează, nu se numără.
- **(c) BC, replicare curată.** Toate piețele istorice independente cu date gratuite au fost încercate: BD, BE, BF, BI, CE, EG, EI. Date noi de la BC (29 dec.): ~3 zile, adică ~2 semnale (ritm ~16 pe lună), cu MDE de ordinul zecilor de procente. **Nu există încă date nevăzute cu putere** → nu se rulează, nu se numără. O replicare curată e posibilă doar înainte, cu regula înghețată (~2–4 ani, vezi `pregatire-4-ianuarie.md`).

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HK.json`)
| Ipoteză | Tranzacții | rms net | MDE (Holm m = 3) | Decizie |
|---|---|---|---|---|
| H1 banda de zgomot originală | 3.047 | 0,57% | **0,033%** | **rulează** |
| H2 ORB prima bară 5m, 10R | 3.683 | 0,57% | **0,030%** | **rulează** |
| H3 fade NFP 08:35 → 09:30 | 171 (20 de zile fără minute) | 0,32% | 0,079% | sărit, fără putere |

## Rezultat (`results_lotHK.json`, `run_HK.log`) — RESPINS (contor +2)
- **H1:** net **+0,015%** pe tranzacție (p 0,15); brut +0,045%, peste permutări (pct 1,00, permutările dau −0,03%).
  - Pozitiv și înainte, și după 2019, dar doar 9 din 16 ani pozitivi și negativ fără top 1% (−0,013%).
  - La 3 bp pe picior devine −0,015%. Pe anii nevăzuți de video (2010–2019): +0,008%.
  - 2 din 5 criterii. Seamănă cu K1: brutul există, costul îl mănâncă.
- **H2:** net **+0,003%** (p 0,73); brut +0,033%, peste permutări.
  - Negativ înainte de 2019 (−0,001%), 9 din 17 ani pozitivi, negativ fără top 1%.
  - R mediu brut +0,15R (descriptiv), dar riscul primei bare e mic, deci costul în R e mare.
  - 1 din 5 criterii.
- Niciuna nu se păstrează pentru 4 ianuarie.
