# SEARCH — lotul 1 — raport

## Rezumat

- **Variante încercate:** 24 în lotul 1; contor cumulativ al programului **45** (pornit de la 21).
- **Au trecut screening-ul MDE** (proiecție OOS ≥ 0.8× n necesar → au consumat OOS): **18 din 24**; 6 sub-powered anticipat, fără nicio cifră OOS calculată.
- **Marcate structural dezavantajate** (cost_R complet median > 0,35 pe semnalele din antrenare): 0.
- **Verdicte:** ACCEPTAT STANDARD, PICĂ CORECȚIA DE MULTIPLICITATE: 1; RESPINS: 15; SUB-POWERED: 2; SUB-POWERED ANTICIPAT (OOS neconsumat): 6.
- **Acceptate la porțile standard** (înainte de multiplicitate): 1 (T6). **Câștigători după Holm–Bonferroni (m=24):** **0**.
- **Fals-pozitive așteptate** (sub ipoteza nulă, poarta CI95 bilaterală acceptă ~2,5% din teste): 0.45 la 18 ipoteze testate OOS; 0.60 la 24 (lot); 1.12 la 45 (cumulativ). Cu Holm (FWER 0,05) pe lot: ≤ 0,05.
- **Candidat real pentru lane-ul exploratoriu: NU.** Nicio ipoteză nu a trecut porțile standard ȘI corecția de multiplicitate.

## Metodă

- Registru: `docs/search/registry.md` / `registry.json` (comis înainte de MDE și OOS); sha256 înghețat în MDE: `1bb4d20a6b1436a9…`. Perioada: sfârșit 2026-12-14 00:00 UTC.
- Comenzi: `python3 -m backtests.search.run --stage registry|mde|oos` (vezi `backtests/search/README.md`). Etapa `oos` refuză fără registru + MDE, verifică sha256 registru, amprentele datelor și reproducerea n de antrenare per ipoteză.
- Convenții: entry executabil, SL-first, funding taxat, costuri complete, walk-forward purged 5 blocuri, CI95 cluster-zi, porți PB2–PB6 + Holm–Bonferroni (vezi registru).
- Date (sursă, nr. bare, goluri față de pasul nominal, per timeframe):

| tf | simboluri | bare totale | surse | goluri (Σ) |
|---|---|---|---|---|
| 1d | 12 | 17818 | binance_spot | 0 |
| 4h | 12 | 88512 | binance_spot | 0 |
| 1h | 12 | 325248 | binance_spot | 0 |
| 15m | 12 | 1272192 | binance_spot | 0 |
| 5m | 12 | 1271040 | binance_spot | 0 |
| 1m | 12 | 1063680 | binance_spot | 0 |

- Paritate spot–perp (30 zile, M15, close): mediana mediană 6.67 bps, maxim 42.77 bps (`12` simboluri cu date MEXC).
- Acces la surse (403/451/erori), fapte verificate: niciun eveniment înregistrat.

## Screening MDE (blocul de antrenare; `SEARCH-mde.json`, comis înainte de OOS)

n necesar = max(100, ((z₀,₉₇₅+z₀,₈₀)·σ/0,15)²). Consumă OOS dacă proiecția ≥ 0,8 × n necesar.

| id | tf | model | n antrenare | σ (R) | n necesar | proiecție OOS | raport | cost_R median (măsurat) | structural | consumă OOS |
|---|---|---|---|---|---|---|---|---|---|---|
| T1 | 1d | taker | 61 | 1.86 | 1205 | 244 | 0.20× | 0.01 | nu | nu |
| T2 | 1d | taker | 40 | 1.38 | 662 | 160 | 0.24× | 0.01 | nu | nu |
| T3 | 1h | taker | 565 | 2.77 | 2677 | 2260 | 0.84× | 0.06 | nu | DA |
| T4 | 4h | taker | 110 | 1.15 | 463 | 440 | 0.95× | 0.02 | nu | DA |
| T5 | 1d | taker | 217 | 1.00 | 346 | 868 | 2.51× | 0.01 | nu | DA |
| T6 | 4h | taker | 749 | 1.49 | 780 | 2996 | 3.84× | 0.02 | nu | DA |
| T7 | 1d | taker | 24 | 1.20 | 503 | 96 | 0.19× | 0.01 | nu | nu |
| T8 | 1h | taker | 162 | 3.16 | 3490 | 648 | 0.19× | 0.04 | nu | nu |
| B1 | 1h | taker | 973 | 1.98 | 1373 | 3892 | 2.83× | 0.09 | nu | DA |
| B2 | 4h | taker | 246 | 1.77 | 1090 | 984 | 0.90× | 0.04 | nu | DA |
| B3 | 15m | taker | 3281 | 1.97 | 1357 | 13124 | 9.67× | 0.21 | nu | DA |
| M1 | 1d | taker | 9 | 1.20 | 503 | 36 | 0.07× | 0.01 | nu | nu |
| M2 | 4h | taker | 77 | 0.91 | 287 | 308 | 1.07× | 0.02 | nu | DA |
| M3 | 1h | taker | 264 | 0.95 | 313 | 1056 | 3.37× | 0.05 | nu | DA |
| M4 | 1h | taker | 717 | 1.14 | 451 | 2868 | 6.36× | 0.08 | nu | DA |
| M5 | 15m | taker | 5548 | 1.13 | 443 | 22192 | 50.09× | 0.12 | nu | DA |
| M6 | 5m | MAKER | 4016 | 0.94 | 307 | 16064 | 52.33× | 0.12 | nu | DA |
| X1 | 1m | MAKER | 892 | 0.90 | 283 | 3568 | 12.61× | 0.25 | nu | DA |
| F1 | 4h | taker | 174 | 0.69 | 165 | 696 | 4.22× | 0.03 | nu | DA |
| F2 | 4h | taker | 51 | 1.13 | 450 | 204 | 0.45× | 0.03 | nu | nu |
| S1 | 15m | taker | 1413 | 1.64 | 941 | 5652 | 6.01× | 0.14 | nu | DA |
| S2 | 15m | taker | 828 | 1.25 | 543 | 3312 | 6.10× | 0.12 | nu | DA |
| V1 | 1h | taker | 319 | 1.24 | 540 | 1276 | 2.36× | 0.05 | nu | DA |
| V2 | 4h | taker | 89 | 0.88 | 271 | 356 | 1.31× | 0.02 | nu | DA |

## Rezultate OOS (doar ipotezele care au consumat OOS)

| id | tf | model | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) | MDE_R(n) | p (bilateral) | CI jos Bonferroni (α/24) | Holm m=24 | Holm m=45 | verdict standard | verdict final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T3 | 1h | taker | 2259 | 0.156 | [-0.125; 0.438] | 1.20 | 22.1% | 263.48 | 0.163 | 0.2759 | -0.287 | nu | nu | SUB-POWERED | **SUB-POWERED** |
| T4 | 4h | taker | 473 | 0.477 | [-0.050; 1.004] | 2.04 | 35.9% | 32.09 | 0.148 | 0.0759 | -0.356 | nu | nu | RESPINS | **RESPINS** |
| T5 | 1d | taker | 861 | 0.094 | [-0.045; 0.233] | 1.45 | 29.2% | 37.37 | 0.095 | 0.1828 | -0.124 | nu | nu | RESPINS | **RESPINS** |
| T6 | 4h | taker | 2618 | 0.134 | [0.020; 0.248] | 1.52 | 31.1% | 87.95 | 0.082 | 0.0209 | -0.045 | nu | nu | ACCEPTAT | **ACCEPTAT STANDARD, PICĂ CORECȚIA DE MULTIPLICITATE** |
| B1 | 1h | taker | 3890 | -0.062 | [-0.195; 0.070] | 0.90 | 28.4% | 426.69 | 0.089 | 0.3555 | -0.271 | nu | nu | RESPINS | **RESPINS** |
| B2 | 4h | taker | 1065 | 0.238 | [-0.043; 0.519] | 1.41 | 32.7% | 109.08 | 0.152 | 0.0962 | -0.205 | nu | nu | SUB-POWERED | **SUB-POWERED** |
| B3 | 15m | taker | 12117 | -0.217 | [-0.279; -0.154] | 0.70 | 26.0% | 2651.17 | 0.050 | 0.0000 | -0.315 | respins (efect NEGATIV) | respins (efect NEGATIV) | RESPINS | **RESPINS** |
| M2 | 4h | taker | 338 | -0.035 | [-0.224; 0.154] | 0.92 | 50.6% | 22.91 | 0.138 | 0.7161 | -0.335 | nu | nu | RESPINS | **RESPINS** |
| M3 | 1h | taker | 1322 | -0.085 | [-0.180; 0.009] | 0.83 | 49.2% | 138.84 | 0.073 | 0.0776 | -0.235 | nu | nu | RESPINS | **RESPINS** |
| M4 | 1h | taker | 2821 | -0.139 | [-0.213; -0.065] | 0.78 | 40.8% | 407.73 | 0.060 | 0.0002 | -0.255 | respins (efect NEGATIV) | respins (efect NEGATIV) | RESPINS | **RESPINS** |
| M5 | 15m | taker | 21980 | -0.140 | [-0.169; -0.111] | 0.77 | 42.1% | 3094.22 | 0.021 | 0.0000 | -0.185 | respins (efect NEGATIV) | respins (efect NEGATIV) | RESPINS | **RESPINS** |
| M6 | 5m | MAKER | 15896 | -0.141 | [-0.167; -0.115] | 0.73 | 48.6% | 2252.58 | 0.021 | 0.0000 | -0.182 | respins (efect NEGATIV) | respins (efect NEGATIV) | RESPINS | **RESPINS** |
| X1 | 1m | MAKER | 4351 | -0.194 | [-0.233; -0.155] | 0.62 | 53.3% | 850.10 | 0.038 | 0.0000 | -0.257 | respins (efect NEGATIV) | respins (efect NEGATIV) | RESPINS | **RESPINS** |
| F1 | 4h | taker | 807 | -0.052 | [-0.127; 0.023] | 0.84 | 47.1% | 55.13 | 0.068 | 0.1721 | -0.171 | nu | nu | RESPINS | **RESPINS** |
| S1 | 15m | taker | 5414 | -0.200 | [-0.290; -0.110] | 0.74 | 29.6% | 1097.91 | 0.063 | 0.0000 | -0.342 | respins (efect NEGATIV) | respins (efect NEGATIV) | RESPINS | **RESPINS** |
| S2 | 15m | taker | 3654 | -0.212 | [-0.310; -0.115] | 0.67 | 35.5% | 782.30 | 0.058 | 0.0000 | -0.366 | respins (efect NEGATIV) | respins (efect NEGATIV) | RESPINS | **RESPINS** |
| V1 | 1h | taker | 1000 | -0.093 | [-0.256; 0.071] | 0.84 | 35.3% | 136.46 | 0.110 | 0.2670 | -0.351 | nu | nu | RESPINS | **RESPINS** |
| V2 | 4h | taker | 285 | -0.055 | [-0.380; 0.270] | 0.91 | 31.2% | 77.00 | 0.146 | 0.7383 | -0.571 | nu | nu | RESPINS | **RESPINS** |

Ipoteze maker (M6, X1) se judecă separat de cele taker; etichetate în coloana „model”. Holm „respins” = ipoteza nulă (expectancy = 0) respinsă la FWER 0,05, bilateral — inclusiv în direcția NEGATIVĂ (nu e un câștigător).

## Ipoteze fără OOS (sub-powered anticipat)

Pentru acestea s-au simulat DOAR barele din blocul de antrenare (serie tăiată la graniță); jurnalul lor de semnale conține doar perioada de antrenare.

| id | nume | proiecție OOS | n necesar | raport | motiv principal |
|---|---|---|---|---|---|
| T1 | Donchian 20/10 pe 1d + EMA100 | 244 | 1205 | 0.20× | frecvență de semnal prea mică pentru +0,15R |
| T2 | Donchian 55/20 pe 1d + EMA200 (Turtle S2) | 160 | 662 | 0.24× | frecvență de semnal prea mică pentru +0,15R |
| T7 | Cross EMA20/EMA60 pe 1d | 96 | 503 | 0.19× | frecvență de semnal prea mică pentru +0,15R |
| T8 | Cross EMA50/EMA200 pe 1h + filtru de volatilitate | 648 | 3490 | 0.19× | frecvență de semnal prea mică pentru +0,15R |
| M1 | RSI(14) extrem + confirmare pe 1d | 36 | 503 | 0.07× | frecvență de semnal prea mică pentru +0,15R |
| F2 | Funding extrem + pierdere de impuls (EMA20, 4h) | 204 | 450 | 0.45× | frecvență de semnal prea mică pentru +0,15R |

## Detaliu T3 — Donchian 96/48 pe 1h + EMA288

Proiecție 2260 vs realizat 2259 (necesar 2677); purge 33, embargo 6.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 2259 | 0.156 | [-0.125; 0.438] | 1.20 | 22.1% | 263.48 |
| fold 1 (2024-07-20 → 2025-02-24) | 551 | 0.470 | [-0.239; 1.178] | 1.65 | 27.9% | 68.26 |
| fold 2 (2025-02-24 → 2025-10-01) | 587 | 0.106 | [-0.405; 0.617] | 1.14 | 23.3% | 117.37 |
| fold 3 (2025-10-01 → 2026-05-08) | 601 | -0.348 | [-0.676; -0.020] | 0.60 | 14.6% | 233.83 |
| fold 4 (2026-05-08 → 2026-12-14) | 520 | 0.464 | [-0.204; 1.132] | 1.59 | 23.1% | 89.89 |

- Costuri medii/trade (R): brut 0.231; fees −0.049; slippage −0.020; funding -0.006 (+ = încasat); net 0.156. Funding estimat (nu real) la 885 din 2259 trade-uri.
- Top-5 trade-uri = 68.0% din ΣR; expectancy fără top-5: 0.050 R. Ieșiri: PERIOD_END 4, SIGNAL 677, STOP 1578. Durata mediană de deținere: 23.0 h.
- Semnale OOS: 9141, tranzacționate 2294; suprimări: cost 1, filter 357, position_open 6527.
- Per simbol (n / expectancy): BTC 206/-0.08, ETH 174/0.20, SOL 178/0.13, DOGE 191/0.16, XRP 189/0.66, ADA 181/0.13, LINK 192/0.10, AVAX 187/0.16, DOT 198/-0.04, NEAR 174/0.35, ARB 180/0.36, LTC 209/-0.17.

## Detaliu T4 — Cross EMA20/EMA50 pe 4h + filtru de volatilitate

Proiecție 440 vs realizat 473 (necesar 463); purge 13, embargo 5.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 473 | 0.477 | [-0.050; 1.004] | 2.04 | 35.9% | 32.09 |
| fold 1 (2024-07-20 → 2025-02-24) | 133 | 1.033 | [-0.670; 2.736] | 3.33 | 36.1% | 19.50 |
| fold 2 (2025-02-24 → 2025-10-01) | 123 | -0.105 | [-0.372; 0.161] | 0.77 | 30.9% | 23.70 |
| fold 3 (2025-10-01 → 2026-05-08) | 107 | 0.183 | [-0.340; 0.707] | 1.36 | 33.6% | 25.42 |
| fold 4 (2026-05-08 → 2026-12-14) | 110 | 0.741 | [0.018; 1.463] | 2.67 | 43.6% | 18.22 |

- Costuri medii/trade (R): brut 0.496; fees −0.013; slippage −0.005; funding -0.001 (+ = încasat); net 0.477. Funding estimat (nu real) la 213 din 473 trade-uri.
- Top-5 trade-uri = 63.7% din ΣR; expectancy fără top-5: 0.175 R. Ieșiri: PERIOD_END 9, SIGNAL 341, STOP 123. Durata mediană de deținere: 152.0 h.
- Semnale OOS: 1195, tranzacționate 486; suprimări: filter 709.
- Per simbol (n / expectancy): BTC 40/0.35, ETH 43/0.28, SOL 31/0.20, DOGE 26/0.16, XRP 42/1.53, ADA 47/0.41, LINK 34/0.47, AVAX 39/0.40, DOT 43/0.36, NEAR 34/1.06, ARB 43/0.65, LTC 51/-0.11.

## Detaliu T5 — Momentum time-series 30 zile pe 1d

Proiecție 868 vs realizat 861 (necesar 346); purge 48, embargo 7.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 861 | 0.094 | [-0.045; 0.233] | 1.45 | 29.2% | 37.37 |
| fold 1 (2024-07-20 → 2025-02-24) | 230 | 0.156 | [-0.284; 0.597] | 1.61 | 27.4% | 29.51 |
| fold 2 (2025-02-24 → 2025-10-01) | 229 | -0.049 | [-0.154; 0.057] | 0.74 | 27.5% | 14.62 |
| fold 3 (2025-10-01 → 2026-05-08) | 258 | -0.047 | [-0.169; 0.075] | 0.77 | 27.5% | 25.04 |
| fold 4 (2026-05-08 → 2026-12-14) | 144 | 0.474 | [0.140; 0.809] | 3.64 | 37.5% | 11.49 |

- Costuri medii/trade (R): brut 0.105; fees −0.006; slippage −0.003; funding -0.002 (+ = încasat); net 0.094. Funding estimat (nu real) la 354 din 861 trade-uri.
- Top-5 trade-uri = 80.9% din ΣR; expectancy fără top-5: 0.018 R. Ieșiri: PERIOD_END 12, SIGNAL 831, STOP 18. Durata mediană de deținere: 72.0 h.
- Semnale OOS: 908, tranzacționate 903; suprimări: position_open 5.
- Per simbol (n / expectancy): BTC 82/0.13, ETH 61/0.24, SOL 62/0.07, DOGE 76/0.16, XRP 94/0.20, ADA 67/0.05, LINK 80/0.03, AVAX 68/0.07, DOT 71/0.07, NEAR 64/-0.00, ARB 47/0.13, LTC 89/-0.02.

## Detaliu T6 — Momentum time-series 90 bare (15 zile) pe 4h

Proiecție 2996 vs realizat 2618 (necesar 780); purge 48, embargo 13.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 2618 | 0.134 | [0.020; 0.248] | 1.52 | 31.1% | 87.95 |
| fold 1 (2024-07-20 → 2025-02-24) | 685 | 0.214 | [-0.118; 0.547] | 1.82 | 29.8% | 63.73 |
| fold 2 (2025-02-24 → 2025-10-01) | 657 | -0.003 | [-0.140; 0.133] | 0.99 | 30.9% | 56.59 |
| fold 3 (2025-10-01 → 2026-05-08) | 716 | 0.011 | [-0.125; 0.147] | 1.04 | 32.1% | 72.61 |
| fold 4 (2026-05-08 → 2026-12-14) | 560 | 0.356 | [0.102; 0.611] | 2.34 | 31.4% | 46.06 |

- Costuri medii/trade (R): brut 0.160; fees −0.017; slippage −0.007; funding -0.002 (+ = încasat); net 0.134. Funding estimat (nu real) la 1005 din 2618 trade-uri.
- Top-5 trade-uri = 51.0% din ΣR; expectancy fără top-5: 0.066 R. Ieșiri: PERIOD_END 12, SIGNAL 2388, STOP 218. Durata mediană de deținere: 16.0 h.
- Semnale OOS: 2687, tranzacționate 2667; suprimări: position_open 20.
- Per simbol (n / expectancy): BTC 242/0.12, ETH 185/0.23, SOL 194/0.08, DOGE 222/0.20, XRP 237/0.32, ADA 235/0.11, LINK 214/0.07, AVAX 249/0.03, DOT 230/0.03, NEAR 212/0.11, ARB 188/0.21, LTC 210/0.13.

## Detaliu B1 — Squeeze → expansiune pe 1h

Proiecție 3892 vs realizat 3890 (necesar 1373); purge 20, embargo 10.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 3890 | -0.062 | [-0.195; 0.070] | 0.90 | 28.4% | 426.69 |
| fold 1 (2024-07-20 → 2025-02-24) | 1009 | -0.025 | [-0.226; 0.175] | 0.96 | 28.0% | 86.47 |
| fold 2 (2025-02-24 → 2025-10-01) | 1018 | -0.028 | [-0.229; 0.173] | 0.96 | 31.3% | 157.75 |
| fold 3 (2025-10-01 → 2026-05-08) | 989 | -0.176 | [-0.405; 0.052] | 0.74 | 26.1% | 195.63 |
| fold 4 (2026-05-08 → 2026-12-14) | 874 | -0.017 | [-0.438; 0.404] | 0.97 | 28.0% | 142.64 |

- Costuri medii/trade (R): brut 0.047; fees −0.077; slippage −0.031; funding -0.003 (+ = încasat); net -0.062. Funding estimat (nu real) la 1558 din 3890 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-242.73≤0) din ΣR; expectancy fără top-5: -0.103 R. Ieșiri: SIGNAL 2068, STOP 1780, TIME 42. Durata mediană de deținere: 10.0 h.
- Semnale OOS: 5526, tranzacționate 3914; suprimări: cost 135, position_open 1482.
- Per simbol (n / expectancy): BTC 265/-0.05, ETH 290/-0.19, SOL 361/0.01, DOGE 334/0.01, XRP 325/0.13, ADA 324/-0.23, LINK 322/-0.09, AVAX 336/0.03, DOT 325/-0.16, NEAR 348/-0.17, ARB 326/-0.00, LTC 334/-0.06.

## Detaliu B2 — Squeeze → expansiune pe 4h

Proiecție 984 vs realizat 1065 (necesar 1090); purge 19, embargo 0.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 1065 | 0.238 | [-0.043; 0.519] | 1.41 | 32.7% | 109.08 |
| fold 1 (2024-07-20 → 2025-02-24) | 261 | 0.424 | [0.045; 0.804] | 1.87 | 41.8% | 19.54 |
| fold 2 (2025-02-24 → 2025-10-01) | 281 | 0.304 | [-0.181; 0.789] | 1.56 | 37.0% | 26.66 |
| fold 3 (2025-10-01 → 2026-05-08) | 293 | -0.295 | [-0.604; 0.014] | 0.58 | 22.2% | 89.11 |
| fold 4 (2026-05-08 → 2026-12-14) | 230 | 0.625 | [-0.349; 1.600] | 2.02 | 30.4% | 42.45 |

- Costuri medii/trade (R): brut 0.293; fees −0.037; slippage −0.015; funding -0.004 (+ = încasat); net 0.238. Funding estimat (nu real) la 419 din 1065 trade-uri.
- Top-5 trade-uri = 43.6% din ΣR; expectancy fără top-5: 0.135 R. Ieșiri: PERIOD_END 1, SIGNAL 506, STOP 465, TIME 93. Durata mediană de deținere: 40.0 h.
- Semnale OOS: 1514, tranzacționate 1083; suprimări: position_open 431.
- Per simbol (n / expectancy): BTC 98/0.11, ETH 89/0.49, SOL 87/0.15, DOGE 82/0.34, XRP 90/0.22, ADA 88/0.35, LINK 87/0.30, AVAX 86/0.18, DOT 90/0.34, NEAR 98/0.17, ARB 88/0.11, LTC 82/0.09.

## Detaliu B3 — Squeeze → expansiune pe 15m

Proiecție 13124 vs realizat 12117 (necesar 1357); purge 6, embargo 49.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 12117 | -0.217 | [-0.279; -0.154] | 0.70 | 26.0% | 2651.17 |
| fold 1 (2024-07-20 → 2025-02-24) | 3452 | -0.206 | [-0.318; -0.094] | 0.71 | 26.6% | 722.04 |
| fold 2 (2025-02-24 → 2025-10-01) | 3409 | -0.183 | [-0.305; -0.061] | 0.74 | 27.5% | 688.13 |
| fold 3 (2025-10-01 → 2026-05-08) | 2757 | -0.219 | [-0.372; -0.067] | 0.71 | 23.8% | 746.03 |
| fold 4 (2026-05-08 → 2026-12-14) | 2499 | -0.273 | [-0.388; -0.159] | 0.63 | 25.5% | 734.54 |

- Costuri medii/trade (R): brut -0.029; fees −0.133; slippage −0.053; funding -0.000 (+ = încasat); net -0.217. Funding estimat (nu real) la 5408 din 12117 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-2623.78≤0) din ΣR; expectancy fără top-5: -0.228 R. Ieșiri: SIGNAL 6446, STOP 5671. Durata mediană de deținere: 2.2 h.
- Semnale OOS: 22291, tranzacționate 12169; suprimări: cost 5938, no_entry_bar 1, position_open 4302, stop_too_tight 287.
- Per simbol (n / expectancy): BTC 272/-0.38, ETH 698/-0.22, SOL 1077/-0.26, DOGE 1125/-0.20, XRP 825/-0.22, ADA 1181/-0.24, LINK 1066/-0.21, AVAX 1177/-0.15, DOT 1189/-0.24, NEAR 1259/-0.18, ARB 1306/-0.15, LTC 942/-0.30.

## Detaliu M2 — RSI(14) extrem + confirmare pe 4h

Proiecție 308 vs realizat 338 (necesar 287); purge 0, embargo 2.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 338 | -0.035 | [-0.224; 0.154] | 0.92 | 50.6% | 22.91 |
| fold 1 (2024-07-20 → 2025-02-24) | 77 | -0.066 | [-0.402; 0.271] | 0.85 | 50.6% | 14.45 |
| fold 2 (2025-02-24 → 2025-10-01) | 105 | -0.059 | [-0.423; 0.306] | 0.88 | 46.7% | 16.10 |
| fold 3 (2025-10-01 → 2026-05-08) | 80 | 0.184 | [-0.278; 0.645] | 1.50 | 60.0% | 13.29 |
| fold 4 (2026-05-08 → 2026-12-14) | 76 | -0.201 | [-0.537; 0.135] | 0.60 | 46.1% | 19.39 |

- Costuri medii/trade (R): brut -0.010; fees −0.019; slippage −0.008; funding 0.002 (+ = încasat); net -0.035. Funding estimat (nu real) la 126 din 338 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-11.79≤0) din ΣR; expectancy fără top-5: -0.066 R. Ieșiri: SIGNAL 148, STOP 144, TIME 46. Durata mediană de deținere: 36.0 h.
- Semnale OOS: 371, tranzacționate 340; suprimări: position_open 31.
- Per simbol (n / expectancy): BTC 20/-0.48, ETH 44/-0.01, SOL 31/0.13, DOGE 35/0.26, XRP 33/0.15, ADA 26/-0.31, LINK 24/0.10, AVAX 28/-0.05, DOT 24/-0.07, NEAR 22/-0.40, ARB 25/-0.12, LTC 26/0.03.

## Detaliu M3 — RSI(14) extrem + confirmare pe 1h

Proiecție 1056 vs realizat 1322 (necesar 313); purge 3, embargo 15.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 1322 | -0.085 | [-0.180; 0.009] | 0.83 | 49.2% | 138.84 |
| fold 1 (2024-07-20 → 2025-02-24) | 319 | -0.171 | [-0.353; 0.012] | 0.69 | 44.8% | 71.92 |
| fold 2 (2025-02-24 → 2025-10-01) | 337 | -0.124 | [-0.308; 0.061] | 0.76 | 47.8% | 63.94 |
| fold 3 (2025-10-01 → 2026-05-08) | 358 | -0.016 | [-0.208; 0.176] | 0.97 | 50.8% | 34.74 |
| fold 4 (2026-05-08 → 2026-12-14) | 308 | -0.035 | [-0.244; 0.174] | 0.92 | 53.2% | 46.33 |

- Costuri medii/trade (R): brut -0.028; fees −0.042; slippage −0.017; funding 0.002 (+ = încasat); net -0.085. Funding estimat (nu real) la 497 din 1322 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-112.75≤0) din ΣR; expectancy fără top-5: -0.094 R. Ieșiri: SIGNAL 629, STOP 598, TIME 95. Durata mediană de deținere: 9.0 h.
- Semnale OOS: 1483, tranzacționate 1340; suprimări: position_open 143.
- Per simbol (n / expectancy): BTC 127/-0.19, ETH 143/-0.02, SOL 97/-0.19, DOGE 120/-0.12, XRP 105/-0.03, ADA 99/-0.07, LINK 101/-0.09, AVAX 125/-0.12, DOT 104/0.06, NEAR 94/0.05, ARB 111/-0.10, LTC 96/-0.20.

## Detaliu M4 — Revenire BB(20,2.5) în regim de range (ADX<20) pe 1h

Proiecție 2868 vs realizat 2821 (necesar 451); purge 13, embargo 1.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 2821 | -0.139 | [-0.213; -0.065] | 0.78 | 40.8% | 407.73 |
| fold 1 (2024-07-20 → 2025-02-24) | 690 | -0.164 | [-0.301; -0.028] | 0.75 | 40.3% | 144.93 |
| fold 2 (2025-02-24 → 2025-10-01) | 586 | -0.124 | [-0.278; 0.029] | 0.81 | 40.8% | 83.32 |
| fold 3 (2025-10-01 → 2026-05-08) | 822 | -0.119 | [-0.281; 0.043] | 0.81 | 41.6% | 117.11 |
| fold 4 (2026-05-08 → 2026-12-14) | 723 | -0.149 | [-0.282; -0.016] | 0.77 | 40.2% | 118.96 |

- Costuri medii/trade (R): brut -0.039; fees −0.072; slippage −0.029; funding 0.001 (+ = încasat); net -0.139. Funding estimat (nu real) la 1003 din 2821 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-391.58≤0) din ΣR; expectancy fără top-5: -0.144 R. Ieșiri: PERIOD_END 1, STOP 1621, TIME 178, TP 1021. Durata mediană de deținere: 6.0 h.
- Semnale OOS: 11354, tranzacționate 2834; suprimări: cost 119, filter 7679, position_open 1069.
- Per simbol (n / expectancy): BTC 208/-0.18, ETH 251/-0.12, SOL 233/-0.10, DOGE 262/-0.06, XRP 272/-0.17, ADA 233/-0.14, LINK 230/-0.17, AVAX 221/-0.06, DOT 222/-0.18, NEAR 236/-0.14, ARB 228/-0.14, LTC 225/-0.20.

## Detaliu M5 — Revenire la VWAP zilnic pe 15m (taker)

Proiecție 22192 vs realizat 21980 (necesar 443); purge 16, embargo 81.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 21980 | -0.140 | [-0.169; -0.111] | 0.77 | 42.1% | 3094.22 |
| fold 1 (2024-07-20 → 2025-02-24) | 5826 | -0.114 | [-0.166; -0.062] | 0.81 | 42.5% | 679.70 |
| fold 2 (2025-02-24 → 2025-10-01) | 5645 | -0.158 | [-0.215; -0.101] | 0.75 | 41.4% | 903.53 |
| fold 3 (2025-10-01 → 2026-05-08) | 5343 | -0.156 | [-0.221; -0.090] | 0.75 | 41.7% | 878.39 |
| fold 4 (2026-05-08 → 2026-12-14) | 5166 | -0.132 | [-0.188; -0.077] | 0.78 | 43.1% | 697.55 |

- Costuri medii/trade (R): brut -0.006; fees −0.096; slippage −0.038; funding 0.000 (+ = încasat); net -0.140. Funding estimat (nu real) la 8905 din 21980 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-3075.77≤0) din ΣR; expectancy fără top-5: -0.141 R. Ieșiri: PERIOD_END 2, STOP 11574, TIME 2925, TP 7479. Durata mediană de deținere: 2.5 h.
- Semnale OOS: 41689, tranzacționate 22074; suprimări: cost 2599, no_entry_bar 1, position_open 17288, stop_too_tight 56.
- Per simbol (n / expectancy): BTC 1350/-0.21, ETH 1747/-0.15, SOL 1915/-0.15, DOGE 1830/-0.16, XRP 1763/-0.18, ADA 1909/-0.12, LINK 1821/-0.13, AVAX 1956/-0.17, DOT 1902/-0.12, NEAR 1948/-0.10, ARB 2030/-0.12, LTC 1809/-0.10.

## Detaliu M6 — Revenire la VWAP zilnic pe 5m — MAKER [MAKER]

Proiecție 16064 vs realizat 15896 (necesar 307); purge 11, embargo 168.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 15896 | -0.141 | [-0.167; -0.115] | 0.73 | 48.6% | 2252.58 |
| fold 1 (2026-02-25 → 2026-05-09) | 3914 | -0.144 | [-0.196; -0.092] | 0.72 | 48.1% | 575.43 |
| fold 2 (2026-05-09 → 2026-07-21) | 4127 | -0.157 | [-0.211; -0.103] | 0.70 | 48.4% | 664.28 |
| fold 3 (2026-07-21 → 2026-10-02) | 3741 | -0.146 | [-0.194; -0.098] | 0.72 | 48.4% | 559.66 |
| fold 4 (2026-10-02 → 2026-12-14) | 4114 | -0.117 | [-0.172; -0.062] | 0.77 | 49.6% | 490.74 |

- Costuri medii/trade (R): brut 0.008; fees −0.111; slippage −0.038; funding 0.000 (+ = încasat); net -0.141. Funding estimat (nu real) la 0 din 15896 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-2237.03≤0) din ΣR; expectancy fără top-5: -0.141 R. Ieșiri: PERIOD_END 5, STOP 6295, TIME 3201, TP 6395. Durata mediană de deținere: 1.3 h.
- Maker: semnale OOS fără fill 1296; fill-uri: maker 3197, marketable 12699.
- Semnale OOS: 38512, tranzacționate 16070; suprimări: cost 3894, no_fill 1296, position_open 17741, stop_too_tight 396.
- Per simbol (n / expectancy): BTC 881/-0.18, ETH 1214/-0.15, SOL 1331/-0.18, DOGE 1396/-0.15, XRP 1254/-0.16, ADA 1424/-0.15, LINK 1332/-0.16, AVAX 1404/-0.12, DOT 1428/-0.08, NEAR 1472/-0.14, ARB 1443/-0.10, LTC 1317/-0.14.

## Detaliu X1 — Revenire la VWAP zilnic pe 1m — MAKER [MAKER]

Proiecție 3568 vs realizat 4351 (necesar 283); purge 7, embargo 428.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 4351 | -0.194 | [-0.233; -0.155] | 0.62 | 53.3% | 850.10 |
| fold 1 (2026-10-26 → 2026-11-07) | 793 | -0.167 | [-0.232; -0.102] | 0.66 | 56.0% | 139.49 |
| fold 2 (2026-11-07 → 2026-11-19) | 1253 | -0.192 | [-0.282; -0.102] | 0.62 | 54.1% | 245.34 |
| fold 3 (2026-11-19 → 2026-12-01) | 979 | -0.219 | [-0.347; -0.090] | 0.58 | 51.8% | 226.67 |
| fold 4 (2026-12-01 → 2026-12-14) | 1326 | -0.193 | [-0.246; -0.139] | 0.62 | 52.0% | 261.15 |

- Costuri medii/trade (R): brut -0.002; fees −0.144; slippage −0.048; funding 0.000 (+ = încasat); net -0.194. Funding estimat (nu real) la 0 din 4351 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-842.98≤0) din ΣR; expectancy fără top-5: -0.196 R. Ieșiri: PERIOD_END 4, STOP 1625, TIME 568, TP 2154. Durata mediană de deținere: 0.3 h.
- Maker: semnale OOS fără fill 810; fill-uri: maker 735, marketable 3616.
- Semnale OOS: 16652, tranzacționate 4781; suprimări: cost 6035, no_fill 810, position_open 5631, stop_too_tight 613.
- Per simbol (n / expectancy): BTC 221/-0.23, ETH 288/-0.17, SOL 342/-0.19, DOGE 287/-0.24, XRP 321/-0.15, ADA 408/-0.21, LINK 341/-0.22, AVAX 328/-0.30, DOT 440/-0.13, NEAR 543/-0.15, ARB 462/-0.20, LTC 370/-0.20.

## Detaliu F1 — Funding extrem la settle nou, contrarian (4h)

Proiecție 696 vs realizat 807 (necesar 165); purge 5, embargo 7.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 807 | -0.052 | [-0.127; 0.023] | 0.84 | 47.1% | 55.13 |
| fold 1 (2025-10-25 → 2026-02-06) | 196 | -0.155 | [-0.333; 0.023] | 0.60 | 42.3% | 30.41 |
| fold 2 (2026-02-06 → 2026-05-20) | 200 | -0.057 | [-0.194; 0.080] | 0.82 | 46.5% | 16.53 |
| fold 3 (2026-05-20 → 2026-09-01) | 213 | 0.013 | [-0.132; 0.158] | 1.04 | 49.3% | 17.45 |
| fold 4 (2026-09-01 → 2026-12-14) | 198 | -0.016 | [-0.159; 0.127] | 0.94 | 50.0% | 13.45 |

- Costuri medii/trade (R): brut -0.018; fees −0.025; slippage −0.010; funding 0.001 (+ = încasat); net -0.052. Funding estimat (nu real) la 0 din 807 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-42.16≤0) din ΣR; expectancy fără top-5: -0.074 R. Ieșiri: STOP 165, TIME 642. Durata mediană de deținere: 24.0 h.
- Semnale OOS: 1126, tranzacționate 817; suprimări: position_open 309.
- Per simbol (n / expectancy): BTC 73/-0.07, ETH 81/-0.00, SOL 73/-0.14, DOGE 62/-0.01, XRP 89/-0.05, ADA 63/-0.05, LINK 59/-0.05, AVAX 63/-0.06, DOT 56/-0.07, NEAR 55/-0.12, ARB 59/-0.01, LTC 74/-0.01.

## Detaliu S1 — Breakout de range Asia la deschiderea Londrei (15m)

Proiecție 5652 vs realizat 5414 (necesar 941); purge 12, embargo 26.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 5414 | -0.200 | [-0.290; -0.110] | 0.74 | 29.6% | 1097.91 |
| fold 1 (2024-07-20 → 2025-02-24) | 1447 | -0.248 | [-0.392; -0.105] | 0.67 | 29.6% | 360.07 |
| fold 2 (2025-02-24 → 2025-10-01) | 1436 | -0.132 | [-0.310; 0.046] | 0.82 | 32.7% | 273.32 |
| fold 3 (2025-10-01 → 2026-05-08) | 1317 | -0.192 | [-0.408; 0.024] | 0.76 | 27.8% | 287.01 |
| fold 4 (2026-05-08 → 2026-12-14) | 1214 | -0.232 | [-0.418; -0.045] | 0.71 | 27.7% | 324.41 |

- Costuri medii/trade (R): brut -0.050; fees −0.107; slippage −0.043; funding -0.001 (+ = încasat); net -0.200. Funding estimat (nu real) la 2268 din 5414 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-1082.63≤0) din ΣR; expectancy fără top-5: -0.211 R. Ieșiri: SIGNAL 1891, STOP 3523. Durata mediană de deținere: 4.8 h.
- Semnale OOS: 5982, tranzacționate 5452; suprimări: cost 530, stop_too_tight 10.
- Per simbol (n / expectancy): BTC 232/-0.31, ETH 407/-0.24, SOL 477/-0.17, DOGE 426/-0.07, XRP 440/-0.13, ADA 500/-0.31, LINK 492/-0.22, AVAX 496/-0.23, DOT 485/-0.15, NEAR 522/-0.18, ARB 507/-0.19, LTC 430/-0.26.

## Detaliu S2 — Momentum primele 30 min la deschiderea NY (15m)

Proiecție 3312 vs realizat 3654 (necesar 543); purge 0, embargo 8.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 3654 | -0.212 | [-0.310; -0.115] | 0.67 | 35.5% | 782.30 |
| fold 1 (2024-07-20 → 2025-02-24) | 978 | -0.185 | [-0.374; 0.004] | 0.70 | 36.6% | 186.77 |
| fold 2 (2025-02-24 → 2025-10-01) | 1084 | -0.123 | [-0.320; 0.074] | 0.79 | 38.2% | 190.99 |
| fold 3 (2025-10-01 → 2026-05-08) | 774 | -0.276 | [-0.490; -0.063] | 0.60 | 32.7% | 276.84 |
| fold 4 (2026-05-08 → 2026-12-14) | 818 | -0.304 | [-0.484; -0.123] | 0.55 | 33.1% | 266.62 |

- Costuri medii/trade (R): brut -0.078; fees −0.096; slippage −0.038; funding -0.000 (+ = încasat); net -0.212. Funding estimat (nu real) la 1594 din 3654 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-776.13≤0) din ΣR; expectancy fără top-5: -0.222 R. Ieșiri: SIGNAL 1791, STOP 1863. Durata mediană de deținere: 3.0 h.
- Semnale OOS: 3862, tranzacționate 3662; suprimări: cost 200, stop_too_tight 5.
- Per simbol (n / expectancy): BTC 277/-0.27, ETH 313/-0.10, SOL 330/-0.22, DOGE 305/-0.22, XRP 300/-0.30, ADA 296/-0.25, LINK 302/-0.23, AVAX 322/-0.18, DOT 286/-0.18, NEAR 310/-0.21, ARB 311/-0.17, LTC 302/-0.23.

## Detaliu V1 — Expansiune ATR + breakout pe 1h

Proiecție 1276 vs realizat 1000 (necesar 540); purge 5, embargo 12.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 1000 | -0.093 | [-0.256; 0.071] | 0.84 | 35.3% | 136.46 |
| fold 1 (2024-07-20 → 2025-02-24) | 292 | -0.176 | [-0.432; 0.080] | 0.71 | 33.6% | 73.84 |
| fold 2 (2025-02-24 → 2025-10-01) | 189 | 0.022 | [-0.278; 0.322] | 1.04 | 40.7% | 29.25 |
| fold 3 (2025-10-01 → 2026-05-08) | 225 | -0.143 | [-0.446; 0.159] | 0.75 | 34.2% | 57.68 |
| fold 4 (2026-05-08 → 2026-12-14) | 294 | -0.044 | [-0.447; 0.358] | 0.93 | 34.4% | 46.73 |

- Costuri medii/trade (R): brut -0.031; fees −0.043; slippage −0.017; funding -0.001 (+ = încasat); net -0.093. Funding estimat (nu real) la 404 din 1000 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-92.54≤0) din ΣR; expectancy fără top-5: -0.142 R. Ieșiri: STOP 487, TIME 513. Durata mediană de deținere: 12.0 h.
- Semnale OOS: 1408, tranzacționate 1017; suprimări: position_open 391.
- Per simbol (n / expectancy): BTC 115/-0.09, ETH 104/-0.17, SOL 71/-0.10, DOGE 101/-0.12, XRP 117/-0.05, ADA 69/0.10, LINK 61/-0.29, AVAX 71/-0.19, DOT 63/0.10, NEAR 67/0.04, ARB 80/-0.03, LTC 81/-0.27.

## Detaliu V2 — Expansiune ATR + breakout pe 4h

Proiecție 356 vs realizat 285 (necesar 271); purge 1, embargo 0.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 285 | -0.055 | [-0.380; 0.270] | 0.91 | 31.2% | 77.00 |
| fold 1 (2024-07-20 → 2025-02-24) | 79 | 0.018 | [-0.411; 0.446] | 1.03 | 32.9% | 10.73 |
| fold 2 (2025-02-24 → 2025-10-01) | 86 | -0.513 | [-0.828; -0.198] | 0.32 | 22.1% | 45.85 |
| fold 3 (2025-10-01 → 2026-05-08) | 47 | -0.383 | [-0.720; -0.046] | 0.39 | 23.4% | 19.39 |
| fold 4 (2026-05-08 → 2026-12-14) | 73 | 0.617 | [-0.466; 1.700] | 2.31 | 45.2% | 10.14 |

- Costuri medii/trade (R): brut -0.024; fees −0.020; slippage −0.008; funding -0.003 (+ = încasat); net -0.055. Funding estimat (nu real) la 119 din 285 trade-uri.
- Top-5 trade-uri = n/a (ΣR=-15.69≤0) din ΣR; expectancy fără top-5: -0.210 R. Ieșiri: STOP 159, TIME 126. Durata mediană de deținere: 40.0 h.
- Semnale OOS: 420, tranzacționate 286; suprimări: position_open 134.
- Per simbol (n / expectancy): BTC 24/0.12, ETH 22/0.10, SOL 17/-0.19, DOGE 29/0.12, XRP 35/0.32, ADA 21/-0.24, LINK 17/-0.35, AVAX 18/0.06, DOT 21/-0.25, NEAR 32/-0.15, ARB 24/-0.09, LTC 25/-0.40.

## Multiplicitate

- N lot = 24; N cumulativ = 45. Familia Holm = lotul (24); ipotezele fără OOS au p = 1.
- p-valori bilaterale (SE cluster-robust pe zi, df = G−1) și praguri Holm (α/(m−k+1), m=24) pentru ipotezele testate:

| rang | id | p | prag Holm | respins |
|---|---|---|---|---|
| 1 | M6 | 0.00000 | 0.00208 | da (efect NEGATIV) |
| 2 | M5 | 0.00000 | 0.00217 | da (efect NEGATIV) |
| 3 | X1 | 0.00000 | 0.00227 | da (efect NEGATIV) |
| 4 | B3 | 0.00000 | 0.00238 | da (efect NEGATIV) |
| 5 | S1 | 0.00001 | 0.00250 | da (efect NEGATIV) |
| 6 | S2 | 0.00002 | 0.00263 | da (efect NEGATIV) |
| 7 | M4 | 0.00024 | 0.00278 | da (efect NEGATIV) |
| 8 | T6 | 0.02091 | 0.00294 | nu |
| 9 | T4 | 0.07593 | 0.00313 | nu |
| 10 | M3 | 0.07762 | 0.00333 | nu |
| 11 | B2 | 0.09619 | 0.00357 | nu |
| 12 | F1 | 0.17213 | 0.00385 | nu |
| 13 | T5 | 0.18283 | 0.00417 | nu |
| 14 | V1 | 0.26705 | 0.00455 | nu |
| 15 | T3 | 0.27589 | 0.00500 | nu |
| 16 | B1 | 0.35550 | 0.00556 | nu |
| 17 | M2 | 0.71607 | 0.00625 | nu |
| 18 | V2 | 0.73827 | 0.00714 | nu |

- Fals-pozitive așteptate fără corecție: 0.45 (testate OOS), 0.60 (lot), 1.12 (cumulativ, dacă toate cele 45 ar fi fost testate OOS). Observat: 1 acceptate standard.

## Verdict față de porți (scrise în registru înainte de rezultate)

| id | poarta 1 (mean>0 ȘI CI95 jos>0) | poarta 2 (efect > MDE_R(n)) | poarta 3 (n≥100) | n ≥ n necesar | Holm | final |
|---|---|---|---|---|---|---|
| T1 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.20×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| T2 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.24×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| T3 | eșuează | eșuează | trece | nu | nu | SUB-POWERED |
| T4 | eșuează | trece | trece | da | nu | RESPINS |
| T5 | eșuează | eșuează | trece | da | nu | RESPINS |
| T6 | trece | trece | trece | da | nu | ACCEPTAT STANDARD, PICĂ CORECȚIA DE MULTIPLICITATE |
| T7 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.19×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| T8 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.19×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| B1 | eșuează | eșuează | trece | da | nu | RESPINS |
| B2 | eșuează | trece | trece | nu | nu | SUB-POWERED |
| B3 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |
| M1 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.07×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| M2 | eșuează | eșuează | trece | da | nu | RESPINS |
| M3 | eșuează | eșuează | trece | da | nu | RESPINS |
| M4 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |
| M5 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |
| M6 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |
| X1 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |
| F1 | eșuează | eșuează | trece | da | nu | RESPINS |
| F2 | n/a (OOS neconsumat) | n/a | n/a | nu (proiecție 0.45×) | n/a | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| S1 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |
| S2 | eșuează | eșuează | trece | da | respins (efect NEGATIV) | RESPINS |
| V1 | eșuează | eșuează | trece | da | nu | RESPINS |
| V2 | eșuează | eșuează | trece | da | nu | RESPINS |

## Limitări

- Maker: fee 0,02% e o presupunere neverificată; simularea de fill e conservatoare (trecere strictă) dar nu modelează coada de ordine.
- Funding: istoric MEXC real doar de la 2025-06-21; înainte, estimare marcată (rata mediană a simbolului). Ipotezele funding folosesc fereastra de 17 luni.
- 1m: fereastră de 2 luni (puțină istorie) — chiar dacă ar trece, n ar fi mic; 5m: 12 luni.
- Prețuri: bare spot Binance, execuție pe perp MEXC — paritatea a fost măsurată pe 30 de zile (tabel mai sus), nu pe toată perioada.
- Cele 12 simboluri sunt puternic corelate: CI cluster-zi corectează corelația în aceeași zi, nu pe orizonturi mai lungi.
- Ora sesiunii NY e fixă în UTC (fără DST). VWAP-ul e ancorat la ziua UTC.
- Statistica a fost pe σ din antrenare; ipotezele cu σ mare (trend 1d) cer mii de trade-uri pentru +0,15R — neatingibil cu 12 simboluri în 36 de luni.

## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* toate cele 7 ipoteze cu expectancy net semnificativ sunt **negative** (B3, M4, M5, M6, X1, S1, S2): Holm le respinge în direcția pierderii. Pe timeframe-uri ≤ 1h, R brut e ≈ 0 (ex. M5 −0,006R, M6 maker +0,008R, X1 maker −0,002R) iar costurile (fees −0,07…−0,14R + slippage −0,03…−0,05R pe trade) produc rezultatul net. Nu e un efect de cost pe care maker îl rezolvă: pe 5m/1m maker semnalul brut nu are avantaj.
- *Fapt:* singura ipoteză acceptată la porțile standard este **T6** (momentum time-series 90 bare pe 4h): +0,134R, CI95 [0,020; 0,248], p = 0,021. **Pică corecția Holm** (prag 0,0029; CI Bonferroni jos −0,045) și nu e candidat. Datele ei: top-5 trade-uri = 51% din ΣR (fără ele 0,066R); fold-urile 2–3 ≈ 0 (−0,003 / +0,011), fold-ul 4 = +0,356; funding estimat (nu real) pe 1005 din 2618 trade-uri.
- *Fapt:* ipotezele de trend/breakout pe 4h–1d au expectancy pozitiv dar nesemnificativ (T4 +0,48R p=0,076; B2 +0,24R; T5 +0,09R; T6 +0,13R), în timp ce reversia/sesiunile/volatilitatea pe 1h–1m sunt negative. Direcția seamănă cu PB6 (+0,18R, nesemnificativ), dar aceste ipoteze **nu sunt independente** (aceleași mișcări de piață, 12 simboluri corelate) — nu se adună ca dovadă.
- *Presupunere (de verificat):* un semnal de trend HTF poate exista, dar nu e demonstrat; următorul pas rațional e confirmare forward, nu mai multe variante backtest pe aceleași date.

**Neconcordanță documentată (artefact de tăiere, nu look-ahead):** MDE rulează pe serie tăiată la granița antrenare/OOS (nealiniată la zi). O poziție care iese la open-ul barei încă nefinalizate la graniță devine `period_end` în seria tăiată și se elimină, deși în rularea completă e un trade legitim de antrenare (ex. T5: 217 în `SEARCH-mde.json` vs 219 complet). Verificarea mecanică din etapa `oos` cere: trade-urile MDE ⊆ rularea completă și orice diferență = ieșire la open-ul barei nefinalizate la graniță; altfel refuză. Valorile din `SEARCH-mde.json` (n, σ, proiecție) nu s-au modificat; efectul asupra lor e sub 1%.

**Erată:** mesajul commit-ului `SEARCH-mde.json` spune „17/24 trec screening-ul” și enumeră greșit ipotezele sub-powered; corect: **18/24 consumă OOS**, sub-powered anticipat sunt T1, T2, T7, T8, M1, F2 (fișierul JSON și acest raport sunt corecte).

**Recomandare pentru lotul 2 (decide Mihai):**

1. Nu mai căuta pe ≤ 1h cu aceste familii: brut ≈ 0, costul decide; X1/M6 confirmă că maker nu salvează un semnal fără avantaj brut.
2. Mută efortul pe timeframe-uri 4h–1d unde brutul e pozitiv: variante *pre-declarate* ale unei singure idei (TSMOM/trend), nu un grid nou — fiecare variantă nouă crește N și înăspri Holm.
3. Singura cale spre bani rămâne Faza D: T6 poate fi pus în jurnal forward (sizing 0) *doar dacă Mihai decide*, deși nu e câștigător formal; are cea mai bună dovadă din lot și cost de testare nul.
4. Ipotezele sub-powered anticipat (1d: T1, T2, T7, M1) nu pot fi testate la +0,15R cu 12 simboluri în 36 de luni (cer 500–1200 de trade-uri, proiectate 36–244): fie se renunță, fie se lărgește universul — decizie separată.

