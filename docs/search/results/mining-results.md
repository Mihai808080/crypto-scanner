# SEARCH lot 1 (minare GitHub) — raport de testare

> **Reconciliere (14 decembrie 2026):** minarea a rulat în paralel cu lotul 1
> SEARCH; contorul propriu al lotului de minare e 21→38, dar contorul
> cumulativ corect al programului este **62** (45 lotul 1 + 17 minare).
> Holm aplicat per lot, conform brief-urilor; 0 câștigători în ambele loturi.


## Rezumat

- Contor cumulativ de variante: **21 → 38** (lot 1 = 17 ipoteze minate, toate declarate înainte de test).
- Au trecut screening-ul MDE (OOS deschis): **13 din 17**; sub-powered anticipat (OOS neconsumat): **4**.
- Câștigători (porți standard + Holm–Bonferroni pe N_lot=17): **0** .
- Fals-pozitive așteptate sub H0: la poarta CI95 (unilateral 2,5%) ≈ 0.33 din 13 deschise; sub Holm, FWER ≤ 0.05 pe întreaga familie.

## Metodă

- Perioadă: 2023-12-14 00:00 → 2026-12-14 00:00 UTC (36 luni) + încălzire per timeframe (5m: 10 zile, 1h: 30 zile, 4h: 100 zile, 1d: 320 zile). Granițe walk-forward: 2023-12-14 00:00, 2024-07-20 04:48, 2025-02-24 09:36, 2025-10-01 14:24, 2026-05-08 19:12, 2026-12-14 00:00.
- Bare: mirror Binance spot (`data-api.binance.vision`), doar bare închise; funding MEXC (istoric real doar din 2025-06; înainte: estimare marcată `funding_est`).
- Reguli de decizie și convenții: vezi `docs/search/registry.md` (comis înainte de OOS); convențiile de execuție = PB6 (entry open bara următoare, SL-first, costuri complete).
- Etapa MDE a rulat pe seria tăiată la 2024-07-20 04:48 (nicio bară OOS vizibilă); `SEARCH-mde.json` comis înainte de cifrele OOS.

## Screening MDE (înghețat înainte de OOS)

| id | ipoteză | tf | n antrenare | σ (R) | n necesar (+0,15R) | rată/zi | proiecție OOS | raport proiecție/necesar | cost_R median | structural dezavantajată | OOS deschis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M01 | turtle_1d_20_10 | 1d | 69 | 1.58 | 874 | 0.315 | 276 | 0.32 | 0.010 | nu | nu |
| M02 | turtle_1d_55_20 | 1d | 40 | 1.38 | 662 | 0.182 | 160 | 0.24 | 0.009 | nu | nu |
| M03 | supertrend_4h_10_3 | 4h | 339 | 1.28 | 575 | 1.547 | 1356 | 2.36 | 0.014 | nu | DA |
| M04 | supertrend_1h_10_3 | 1h | 1411 | 1.37 | 652 | 6.437 | 5644 | 8.66 | 0.030 | nu | DA |
| M05 | hlhb_4h | 4h | 237 | 1.50 | 784 | 1.081 | 948 | 1.21 | 0.024 | nu | DA |
| M06 | ema2050_ha_1h | 1h | 1055 | 2.88 | 2902 | 4.813 | 4220 | 1.45 | 0.054 | nu | DA |
| M07 | ema921_adx_4h | 4h | 63 | 1.63 | 929 | 0.287 | 252 | 0.27 | 0.034 | nu | nu |
| M08 | ewma_16_48_1d | 1d | 28 | 1.20 | 503 | 0.128 | 112 | 0.22 | 0.006 | nu | nu |
| M09 | psar_4h | 4h | 1325 | 1.17 | 476 | 6.045 | 5300 | 11.13 | 0.025 | nu | DA |
| M10 | adx_di_trend_4h | 4h | 249 | 1.46 | 742 | 1.136 | 996 | 1.34 | 0.031 | nu | DA |
| M11 | prevday_breakout_1h | 1h | 1536 | 1.16 | 469 | 7.007 | 6144 | 13.10 | 0.052 | nu | DA |
| M12 | asia_range_london_breakout_1h | 1h | 1120 | 1.16 | 473 | 5.109 | 4480 | 9.47 | 0.054 | nu | DA |
| M13 | connors_rsi2_1d | 1d | 117 | 0.50 | 100 | 0.534 | 468 | 4.68 | 0.008 | nu | DA |
| M14 | rsi14_reentry_4h | 4h | 363 | 0.94 | 310 | 1.656 | 1452 | 4.68 | 0.023 | nu | DA |
| M15 | bb_reentry_4h | 4h | 811 | 0.82 | 236 | 3.700 | 3244 | 13.75 | 0.024 | nu | DA |
| M16 | vwap_reclaim_1h | 1h | 1146 | 0.85 | 251 | 5.228 | 4584 | 18.26 | 0.054 | nu | DA |
| M17 | ema2050_ha_5m | 5m | 8283 | 2.33 | 1896 | 37.787 | 33132 | 17.47 | 0.219 | nu | DA |

Regula de deschidere (scrisă în registru): proiecție ≥ 0,5 × max(100, n necesar). Cele nedeschise nu au cifre OOS în acest raport (jurnalul de semnale arată semnalele, nu rezultatele lor).

## Cifre OOS (doar ipotezele deschise)

| id | ipoteză | n | expectancy R net | CI95 cluster-zi | CI Bonferroni (1−α/N) | p (bilateral) | prag Holm | PF | win | maxDD (R) | MDE_R(n) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M03 | supertrend_4h_10_3 | 1426 | 0.072 | [-0.086; 0.230] | [-0.168; 0.312] | 0.3688 | 0.0033 | 1.17 | 37.0% | 87.6 | 0.095 | **RESPINS** |
| M04 | supertrend_1h_10_3 | 5999 | 0.011 | [-0.072; 0.094] | [-0.116; 0.137] | 0.8026 | 0.0038 | 1.02 | 33.7% | 232.4 | 0.049 | **RESPINS** |
| M05 | hlhb_4h | 765 | 0.163 | [-0.270; 0.596] | [-0.497; 0.822] | 0.4600 | 0.0036 | 1.25 | 27.8% | 70.8 | 0.152 | **SUB-POWERED** |
| M06 | ema2050_ha_1h | 4292 | 0.009 | [-0.138; 0.156] | [-0.215; 0.232] | 0.9069 | 0.0042 | 1.01 | 24.1% | 442.6 | 0.123 | **RESPINS** |
| M09 | psar_4h | 5113 | 0.052 | [-0.022; 0.126] | [-0.060; 0.165] | 0.1666 | 0.0031 | 1.13 | 38.1% | 121.7 | 0.046 | **RESPINS** |
| M10 | adx_di_trend_4h | 924 | 0.236 | [-0.090; 0.562] | [-0.261; 0.732] | 0.1553 | 0.0029 | 1.36 | 30.6% | 79.7 | 0.134 | **RESPINS** |
| M11 | prevday_breakout_1h | 6202 | -0.033 | [-0.111; 0.045] | [-0.151; 0.085] | 0.4023 | 0.0071 | 0.93 | 39.8% | 327.4 | 0.041 | **RESPINS** |
| M12 | asia_range_london_breakout_1h | 4515 | -0.088 | [-0.163; -0.012] | [-0.203; 0.027] | 0.0230 | 0.0083 | 0.82 | 40.9% | 397.5 | 0.049 | **RESPINS** |
| M13 | connors_rsi2_1d | 527 | -0.009 | [-0.103; 0.086] | [-0.153; 0.136] | 0.8586 | 0.0100 | 0.97 | 58.4% | 21.6 | 0.061 | **RESPINS** |
| M14 | rsi14_reentry_4h | 1549 | -0.047 | [-0.141; 0.047] | [-0.190; 0.095] | 0.3227 | 0.0125 | 0.90 | 53.8% | 93.2 | 0.067 | **RESPINS** |
| M15 | bb_reentry_4h | 3354 | -0.047 | [-0.106; 0.012] | [-0.137; 0.043] | 0.1200 | 0.0167 | 0.88 | 57.7% | 199.5 | 0.040 | **RESPINS** |
| M16 | vwap_reclaim_1h | 4776 | -0.070 | [-0.116; -0.023] | [-0.141; 0.001] | 0.0034 | 0.0250 | 0.80 | 28.8% | 385.5 | 0.034 | **RESPINS** |
| M17 | ema2050_ha_5m | 32055 | -0.224 | [-0.272; -0.176] | [-0.297; -0.151] | 0.0000 | 0.0500 | 0.73 | 22.0% | 7178.7 | 0.036 | **RESPINS** |

### M03 — supertrend_4h_10_3 (4h)

- n OOS=1426 (purge 48, embargo 3); expectancy net 0.072 R; brut 0.093 R; fee −0.014 R, slippage −0.006 R, funding -0.002 R (estimat la 518 din 1426 trade-uri).
- Concentrare: top-5 trade-uri = 94.9 R din ΣR=102.9 R; cele mai bune 3: [45.39, 14.72, 14.11]; cele mai proaste 3: [-1.05, -1.06, -1.07]; durată mediană de deținere 128.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 3, prag 0.0033).
- Semnale în OOS: 1465, tranzacționate 1465; suprimări: niciuna.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 334 | 0.340 | [-0.168; 0.847] | 1.92 | 44.3% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 348 | 0.060 | [-0.160; 0.280] | 1.16 | 39.9% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 389 | -0.164 | [-0.371; 0.044] | 0.67 | 28.3% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 355 | 0.091 | [-0.168; 0.351] | 1.19 | 36.9% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 118 | 0.140 | [-0.177; 0.456] | 1.34 |
| ARBUSDT | 119 | 0.075 | [-0.156; 0.306] | 1.17 |
| AVAXUSDT | 121 | 0.021 | [-0.187; 0.230] | 1.05 |
| BTCUSDT | 127 | -0.014 | [-0.237; 0.209] | 0.97 |
| DOGEUSDT | 112 | 0.231 | [-0.067; 0.529] | 1.58 |
| DOTUSDT | 109 | 0.105 | [-0.126; 0.336] | 1.26 |
| ETHUSDT | 122 | 0.067 | [-0.203; 0.338] | 1.15 |
| LINKUSDT | 125 | -0.041 | [-0.262; 0.180] | 0.91 |
| LTCUSDT | 123 | -0.090 | [-0.303; 0.122] | 0.80 |
| NEARUSDT | 115 | 0.139 | [-0.189; 0.468] | 1.32 |
| SOLUSDT | 118 | 0.004 | [-0.233; 0.242] | 1.01 |
| XRPUSDT | 117 | 0.264 | [-0.528; 1.057] | 1.59 |

### M04 — supertrend_1h_10_3 (1h)

- n OOS=5999 (purge 48, embargo 2); expectancy net 0.011 R; brut 0.054 R; fee −0.029 R, slippage −0.012 R, funding -0.002 R (estimat la 2242 din 5999 trade-uri).
- Concentrare: top-5 trade-uri = 109.0 R din ΣR=63.4 R; cele mai bune 3: [23.91, 21.78, 21.5]; cele mai proaste 3: [-1.19, -1.25, -1.27]; durată mediană de deținere 30.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 5, prag 0.0038).
- Semnale în OOS: 6039, tranzacționate 6037; suprimări: {'cost': 2}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 1422 | 0.090 | [-0.081; 0.260] | 1.20 | 34.5% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 1510 | 0.023 | [-0.135; 0.181] | 1.05 | 34.4% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 1554 | -0.051 | [-0.208; 0.106] | 0.89 | 33.3% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 1513 | -0.013 | [-0.193; 0.168] | 0.97 | 32.6% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 488 | 0.052 | [-0.105; 0.209] | 1.11 |
| ARBUSDT | 531 | -0.036 | [-0.149; 0.076] | 0.92 |
| AVAXUSDT | 536 | -0.050 | [-0.159; 0.058] | 0.89 |
| BTCUSDT | 504 | -0.005 | [-0.149; 0.139] | 0.99 |
| DOGEUSDT | 474 | 0.117 | [-0.063; 0.298] | 1.26 |
| DOTUSDT | 471 | 0.036 | [-0.097; 0.168] | 1.08 |
| ETHUSDT | 515 | -0.025 | [-0.175; 0.126] | 0.95 |
| LINKUSDT | 497 | -0.015 | [-0.129; 0.100] | 0.97 |
| LTCUSDT | 497 | -0.069 | [-0.182; 0.045] | 0.85 |
| NEARUSDT | 492 | 0.038 | [-0.080; 0.157] | 1.09 |
| SOLUSDT | 523 | 0.013 | [-0.118; 0.144] | 1.03 |
| XRPUSDT | 471 | 0.090 | [-0.091; 0.272] | 1.20 |

### M05 — hlhb_4h (4h)

- n OOS=765 (purge 22, embargo 0); expectancy net 0.163 R; brut 0.195 R; fee −0.022 R, slippage −0.009 R, funding -0.002 R (estimat la 295 din 765 trade-uri).
- Concentrare: top-5 trade-uri = 183.7 R din ΣR=124.4 R; cele mai bune 3: [126.3, 19.59, 13.7]; cele mai proaste 3: [-1.1, -1.11, -1.14]; durată mediană de deținere 72.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): da; (3) n ≥ 100: da; Holm: nu respinge (rang 4, prag 0.0036).
- Semnale în OOS: 871, tranzacționate 779; suprimări: {'position_open': 92}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 182 | 0.900 | [-0.801; 2.602] | 2.46 | 30.8% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 193 | -0.122 | [-0.491; 0.248] | 0.81 | 30.6% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 192 | -0.119 | [-0.496; 0.257] | 0.82 | 26.0% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 198 | 0.035 | [-0.341; 0.411] | 1.05 | 24.2% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 59 | 0.370 | [-0.305; 1.044] | 1.62 |
| ARBUSDT | 63 | -0.090 | [-0.564; 0.383] | 0.86 |
| AVAXUSDT | 72 | -0.015 | [-0.517; 0.488] | 0.98 |
| BTCUSDT | 64 | -0.047 | [-0.456; 0.363] | 0.93 |
| DOGEUSDT | 63 | -0.084 | [-0.516; 0.348] | 0.87 |
| DOTUSDT | 68 | 0.035 | [-0.496; 0.565] | 1.05 |
| ETHUSDT | 61 | -0.015 | [-0.486; 0.456] | 0.98 |
| LINKUSDT | 59 | -0.082 | [-0.478; 0.314] | 0.87 |
| LTCUSDT | 59 | -0.105 | [-0.547; 0.337] | 0.84 |
| NEARUSDT | 55 | -0.057 | [-0.532; 0.418] | 0.91 |
| SOLUSDT | 74 | 0.319 | [-0.414; 1.052] | 1.46 |
| XRPUSDT | 68 | 1.569 | [-2.179; 5.317] | 3.40 |

### M06 — ema2050_ha_1h (1h)

- n OOS=4292 (purge 35, embargo 6); expectancy net 0.009 R; brut 0.085 R; fee −0.052 R, slippage −0.021 R, funding -0.004 R (estimat la 1589 din 4292 trade-uri).
- Concentrare: top-5 trade-uri = 204.9 R din ΣR=37.6 R; cele mai bune 3: [60.94, 43.97, 41.78]; cele mai proaste 3: [-1.28, -1.29, -1.36]; durată mediană de deținere 22.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 6, prag 0.0042).
- Semnale în OOS: 4330, tranzacționate 4321; suprimări: {'cost': 9}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 983 | 0.223 | [-0.044; 0.491] | 1.34 | 27.2% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 1107 | -0.041 | [-0.318; 0.236] | 0.94 | 24.8% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 1119 | -0.174 | [-0.443; 0.095] | 0.76 | 23.1% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 1083 | 0.054 | [-0.300; 0.408] | 1.07 | 21.8% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 346 | 0.121 | [-0.172; 0.414] | 1.17 |
| ARBUSDT | 362 | 0.028 | [-0.222; 0.277] | 1.04 |
| AVAXUSDT | 341 | 0.045 | [-0.217; 0.308] | 1.06 |
| BTCUSDT | 326 | -0.133 | [-0.474; 0.208] | 0.83 |
| DOGEUSDT | 371 | 0.192 | [-0.140; 0.525] | 1.28 |
| DOTUSDT | 335 | 0.091 | [-0.147; 0.329] | 1.14 |
| ETHUSDT | 379 | -0.033 | [-0.301; 0.234] | 0.96 |
| LINKUSDT | 364 | -0.034 | [-0.289; 0.221] | 0.95 |
| LTCUSDT | 382 | -0.245 | [-0.435; -0.054] | 0.67 |
| NEARUSDT | 376 | -0.002 | [-0.231; 0.226] | 1.00 |
| SOLUSDT | 339 | -0.006 | [-0.303; 0.290] | 0.99 |
| XRPUSDT | 371 | 0.090 | [-0.304; 0.484] | 1.12 |

### M09 — psar_4h (4h)

- n OOS=5113 (purge 46, embargo 9); expectancy net 0.052 R; brut 0.086 R; fee −0.023 R, slippage −0.009 R, funding -0.001 R (estimat la 1994 din 5113 trade-uri).
- Concentrare: top-5 trade-uri = 88.9 R din ΣR=267.3 R; cele mai bune 3: [28.53, 20.3, 14.1]; cele mai proaste 3: [-1.11, -1.12, -1.12]; durată mediană de deținere 44.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): da; (3) n ≥ 100: da; Holm: nu respinge (rang 2, prag 0.0031).
- Semnale în OOS: 5155, tranzacționate 5155; suprimări: niciuna.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 1278 | 0.137 | [-0.010; 0.285] | 1.36 | 39.7% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 1342 | 0.026 | [-0.095; 0.147] | 1.07 | 40.0% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 1272 | -0.031 | [-0.169; 0.108] | 0.93 | 36.6% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 1221 | 0.079 | [-0.108; 0.266] | 1.18 | 36.0% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 430 | 0.049 | [-0.074; 0.172] | 1.12 |
| ARBUSDT | 447 | 0.051 | [-0.067; 0.170] | 1.13 |
| AVAXUSDT | 415 | 0.099 | [-0.033; 0.232] | 1.25 |
| BTCUSDT | 432 | -0.058 | [-0.180; 0.065] | 0.88 |
| DOGEUSDT | 410 | 0.120 | [-0.025; 0.265] | 1.31 |
| DOTUSDT | 433 | 0.092 | [-0.025; 0.208] | 1.24 |
| ETHUSDT | 403 | 0.044 | [-0.129; 0.218] | 1.09 |
| LINKUSDT | 438 | 0.003 | [-0.105; 0.111] | 1.01 |
| LTCUSDT | 430 | 0.017 | [-0.087; 0.120] | 1.05 |
| NEARUSDT | 451 | 0.023 | [-0.081; 0.126] | 1.06 |
| SOLUSDT | 434 | 0.041 | [-0.088; 0.170] | 1.10 |
| XRPUSDT | 390 | 0.163 | [-0.029; 0.355] | 1.42 |

### M10 — adx_di_trend_4h (4h)

- n OOS=924 (purge 9, embargo 13); expectancy net 0.236 R; brut 0.284 R; fee −0.031 R, slippage −0.013 R, funding -0.005 R (estimat la 377 din 924 trade-uri).
- Concentrare: top-5 trade-uri = 156.1 R din ΣR=217.8 R; cele mai bune 3: [55.11, 42.85, 20.06]; cele mai proaste 3: [-1.12, -1.12, -1.13]; durată mediană de deținere 60.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): da; (3) n ≥ 100: da; Holm: nu respinge (rang 1, prag 0.0029).
- Semnale în OOS: 2043, tranzacționate 944; suprimări: {'position_open': 1099}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 229 | 0.500 | [-0.500; 1.500] | 1.78 | 31.4% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 243 | 0.157 | [-0.326; 0.639] | 1.25 | 29.6% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 215 | -0.143 | [-0.610; 0.324] | 0.79 | 27.4% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 237 | 0.405 | [-0.141; 0.951] | 1.61 | 33.8% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 74 | 0.726 | [-0.519; 1.971] | 2.26 |
| ARBUSDT | 68 | 0.299 | [-0.297; 0.896] | 1.49 |
| AVAXUSDT | 83 | -0.000 | [-0.393; 0.392] | 1.00 |
| BTCUSDT | 86 | -0.010 | [-0.499; 0.479] | 0.99 |
| DOGEUSDT | 77 | 0.118 | [-0.350; 0.586] | 1.18 |
| DOTUSDT | 79 | 0.194 | [-0.319; 0.706] | 1.29 |
| ETHUSDT | 75 | 0.315 | [-0.341; 0.970] | 1.49 |
| LINKUSDT | 77 | 0.212 | [-0.358; 0.783] | 1.33 |
| LTCUSDT | 80 | -0.252 | [-0.668; 0.164] | 0.68 |
| NEARUSDT | 72 | 0.398 | [-0.334; 1.129] | 1.67 |
| SOLUSDT | 79 | -0.065 | [-0.459; 0.328] | 0.90 |
| XRPUSDT | 74 | 1.040 | [-0.594; 2.674] | 2.62 |

### M11 — prevday_breakout_1h (1h)

- n OOS=6202 (purge 33, embargo 5); expectancy net -0.033 R; brut 0.039 R; fee −0.050 R, slippage −0.020 R, funding -0.002 R (estimat la 2400 din 6202 trade-uri).
- Concentrare: top-5 trade-uri = 64.3 R din ΣR=-205.7 R; cele mai bune 3: [19.0, 12.06, 11.79]; cele mai proaste 3: [-1.29, -1.29, -1.3]; durată mediană de deținere 9.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 11, prag 0.0071).
- Semnale în OOS: 6253, tranzacționate 6240; suprimări: {'cost': 13}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 1545 | -0.000 | [-0.130; 0.129] | 1.00 | 43.9% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 1579 | 0.025 | [-0.141; 0.192] | 1.05 | 41.9% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 1528 | -0.017 | [-0.178; 0.145] | 0.96 | 38.6% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 1550 | -0.142 | [-0.305; 0.022] | 0.74 | 34.6% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 523 | -0.109 | [-0.211; -0.007] | 0.79 |
| ARBUSDT | 532 | 0.007 | [-0.109; 0.123] | 1.01 |
| AVAXUSDT | 524 | -0.063 | [-0.163; 0.036] | 0.87 |
| BTCUSDT | 508 | -0.036 | [-0.148; 0.075] | 0.93 |
| DOGEUSDT | 508 | 0.020 | [-0.092; 0.132] | 1.04 |
| DOTUSDT | 527 | -0.093 | [-0.201; 0.014] | 0.81 |
| ETHUSDT | 490 | 0.014 | [-0.126; 0.154] | 1.03 |
| LINKUSDT | 520 | -0.014 | [-0.114; 0.087] | 0.97 |
| LTCUSDT | 512 | -0.056 | [-0.161; 0.049] | 0.88 |
| NEARUSDT | 535 | -0.043 | [-0.141; 0.055] | 0.91 |
| SOLUSDT | 522 | -0.011 | [-0.118; 0.096] | 0.98 |
| XRPUSDT | 501 | -0.007 | [-0.134; 0.119] | 0.99 |

### M12 — asia_range_london_breakout_1h (1h)

- n OOS=4515 (purge 23, embargo 9); expectancy net -0.088 R; brut -0.013 R; fee −0.053 R, slippage −0.021 R, funding -0.001 R (estimat la 1879 din 4515 trade-uri).
- Concentrare: top-5 trade-uri = 44.0 R din ΣR=-395.8 R; cele mai bune 3: [11.43, 9.71, 7.73]; cele mai proaste 3: [-1.27, -1.27, -1.28]; durată mediană de deținere 9.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 12, prag 0.0083).
- Semnale în OOS: 4554, tranzacționate 4547; suprimări: {'cost': 7}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 1175 | -0.111 | [-0.232; 0.009] | 0.76 | 41.4% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 1218 | -0.045 | [-0.193; 0.103] | 0.90 | 43.7% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 1110 | -0.042 | [-0.232; 0.149] | 0.92 | 39.7% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 1012 | -0.162 | [-0.304; -0.021] | 0.68 | 38.0% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 363 | -0.113 | [-0.221; -0.005] | 0.77 |
| ARBUSDT | 367 | -0.076 | [-0.189; 0.036] | 0.84 |
| AVAXUSDT | 376 | -0.115 | [-0.222; -0.009] | 0.77 |
| BTCUSDT | 379 | -0.177 | [-0.291; -0.062] | 0.69 |
| DOGEUSDT | 349 | -0.051 | [-0.177; 0.075] | 0.89 |
| DOTUSDT | 386 | -0.064 | [-0.178; 0.050] | 0.86 |
| ETHUSDT | 371 | -0.052 | [-0.194; 0.089] | 0.90 |
| LINKUSDT | 367 | -0.096 | [-0.205; 0.013] | 0.80 |
| LTCUSDT | 378 | -0.155 | [-0.267; -0.043] | 0.70 |
| NEARUSDT | 393 | -0.030 | [-0.140; 0.080] | 0.93 |
| SOLUSDT | 397 | -0.070 | [-0.187; 0.047] | 0.86 |
| XRPUSDT | 389 | -0.054 | [-0.178; 0.069] | 0.89 |

### M13 — connors_rsi2_1d (1d)

- n OOS=527 (purge 11, embargo 5); expectancy net -0.009 R; brut 0.003 R; fee −0.009 R, slippage −0.004 R, funding 0.001 R (estimat la 220 din 527 trade-uri).
- Concentrare: top-5 trade-uri = 7.4 R din ΣR=-4.5 R; cele mai bune 3: [1.78, 1.67, 1.42]; cele mai proaste 3: [-1.02, -1.03, -1.03]; durată mediană de deținere 72.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 13, prag 0.0100).
- Semnale în OOS: 1007, tranzacționate 541; suprimări: {'position_open': 466, 'no_entry_bar': 1}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 143 | -0.094 | [-0.264; 0.075] | 0.70 | 50.3% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 145 | 0.002 | [-0.236; 0.240] | 1.01 | 55.9% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 115 | 0.125 | [-0.031; 0.282] | 1.73 | 68.7% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 124 | -0.046 | [-0.201; 0.109] | 0.81 | 61.3% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 38 | -0.076 | [-0.267; 0.114] | 0.73 |
| ARBUSDT | 52 | 0.053 | [-0.116; 0.222] | 1.24 |
| AVAXUSDT | 42 | 0.022 | [-0.175; 0.219] | 1.08 |
| BTCUSDT | 36 | 0.130 | [-0.068; 0.328] | 1.82 |
| DOGEUSDT | 48 | -0.159 | [-0.359; 0.042] | 0.58 |
| DOTUSDT | 46 | -0.092 | [-0.297; 0.113] | 0.74 |
| ETHUSDT | 47 | 0.014 | [-0.183; 0.210] | 1.05 |
| LINKUSDT | 44 | -0.008 | [-0.164; 0.149] | 0.96 |
| LTCUSDT | 48 | 0.191 | [0.049; 0.332] | 2.59 |
| NEARUSDT | 45 | -0.137 | [-0.326; 0.053] | 0.61 |
| SOLUSDT | 42 | -0.045 | [-0.231; 0.141] | 0.83 |
| XRPUSDT | 39 | 0.011 | [-0.180; 0.202] | 1.05 |

### M14 — rsi14_reentry_4h (4h)

- n OOS=1549 (purge 7, embargo 12); expectancy net -0.047 R; brut -0.018 R; fee −0.021 R, slippage −0.008 R, funding 0.001 R (estimat la 623 din 1549 trade-uri).
- Concentrare: top-5 trade-uri = 12.4 R din ΣR=-73.0 R; cele mai bune 3: [3.82, 2.41, 2.13]; cele mai proaste 3: [-1.1, -1.11, -1.12]; durată mediană de deținere 32.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 14, prag 0.0125).
- Semnale în OOS: 1908, tranzacționate 1564; suprimări: {'position_open': 344}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 412 | -0.130 | [-0.287; 0.027] | 0.74 | 49.5% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 385 | 0.049 | [-0.150; 0.248] | 1.12 | 59.2% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 399 | -0.029 | [-0.251; 0.193] | 0.94 | 53.1% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 353 | -0.075 | [-0.241; 0.090] | 0.84 | 53.8% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 132 | -0.104 | [-0.261; 0.052] | 0.79 |
| ARBUSDT | 134 | -0.124 | [-0.282; 0.034] | 0.75 |
| AVAXUSDT | 126 | 0.036 | [-0.136; 0.208] | 1.08 |
| BTCUSDT | 127 | -0.073 | [-0.243; 0.096] | 0.85 |
| DOGEUSDT | 130 | -0.065 | [-0.228; 0.098] | 0.86 |
| DOTUSDT | 123 | 0.005 | [-0.157; 0.166] | 1.01 |
| ETHUSDT | 138 | -0.104 | [-0.268; 0.060] | 0.80 |
| LINKUSDT | 129 | 0.039 | [-0.132; 0.209] | 1.09 |
| LTCUSDT | 119 | -0.006 | [-0.171; 0.159] | 0.99 |
| NEARUSDT | 123 | -0.046 | [-0.206; 0.115] | 0.90 |
| SOLUSDT | 133 | -0.081 | [-0.242; 0.080] | 0.83 |
| XRPUSDT | 135 | -0.025 | [-0.185; 0.135] | 0.94 |

### M15 — bb_reentry_4h (4h)

- n OOS=3354 (purge 12, embargo 18); expectancy net -0.047 R; brut -0.015 R; fee −0.023 R, slippage −0.009 R, funding 0.001 R (estimat la 1329 din 3354 trade-uri).
- Concentrare: top-5 trade-uri = 15.2 R din ΣR=-157.7 R; cele mai bune 3: [3.82, 3.32, 2.84]; cele mai proaste 3: [-1.11, -1.12, -1.14]; durată mediană de deținere 24.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 15, prag 0.0167).
- Semnale în OOS: 3944, tranzacționate 3381; suprimări: {'position_open': 563}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 886 | -0.172 | [-0.274; -0.070] | 0.63 | 51.7% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 821 | -0.027 | [-0.154; 0.100] | 0.93 | 58.7% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 796 | 0.058 | [-0.088; 0.205] | 1.16 | 61.7% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 851 | -0.035 | [-0.134; 0.064] | 0.91 | 59.2% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 281 | -0.140 | [-0.241; -0.039] | 0.69 |
| ARBUSDT | 268 | -0.057 | [-0.156; 0.042] | 0.85 |
| AVAXUSDT | 274 | 0.013 | [-0.096; 0.122] | 1.03 |
| BTCUSDT | 294 | -0.076 | [-0.178; 0.025] | 0.82 |
| DOGEUSDT | 283 | -0.030 | [-0.126; 0.066] | 0.92 |
| DOTUSDT | 275 | -0.124 | [-0.222; -0.025] | 0.72 |
| ETHUSDT | 286 | -0.022 | [-0.119; 0.074] | 0.94 |
| LINKUSDT | 283 | -0.029 | [-0.126; 0.068] | 0.93 |
| LTCUSDT | 268 | -0.017 | [-0.119; 0.086] | 0.96 |
| NEARUSDT | 272 | -0.013 | [-0.112; 0.086] | 0.97 |
| SOLUSDT | 285 | -0.045 | [-0.142; 0.053] | 0.89 |
| XRPUSDT | 285 | -0.023 | [-0.117; 0.071] | 0.94 |

### M16 — vwap_reclaim_1h (1h)

- n OOS=4776 (purge 2, embargo 11); expectancy net -0.070 R; brut 0.001 R; fee −0.050 R, slippage −0.020 R, funding -0.000 R (estimat la 1832 din 4776 trade-uri).
- Concentrare: top-5 trade-uri = 42.8 R din ΣR=-332.7 R; cele mai bune 3: [10.72, 10.46, 9.32]; cele mai proaste 3: [-1.22, -1.24, -1.25]; durată mediană de deținere 4.0 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 16, prag 0.0250).
- Semnale în OOS: 4798, tranzacționate 4789; suprimări: {'cost': 9}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 1227 | -0.071 | [-0.164; 0.021] | 0.80 | 29.6% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 1154 | -0.031 | [-0.135; 0.074] | 0.91 | 29.2% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 1235 | -0.103 | [-0.199; -0.007] | 0.73 | 28.0% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 1160 | -0.071 | [-0.151; 0.009] | 0.79 | 28.5% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 399 | -0.032 | [-0.133; 0.069] | 0.91 |
| ARBUSDT | 408 | -0.102 | [-0.181; -0.023] | 0.71 |
| AVAXUSDT | 385 | -0.097 | [-0.178; -0.016] | 0.73 |
| BTCUSDT | 418 | -0.096 | [-0.188; -0.004] | 0.76 |
| DOGEUSDT | 411 | -0.082 | [-0.170; 0.006] | 0.77 |
| DOTUSDT | 384 | -0.062 | [-0.143; 0.020] | 0.81 |
| ETHUSDT | 431 | -0.031 | [-0.123; 0.060] | 0.91 |
| LINKUSDT | 388 | -0.055 | [-0.137; 0.028] | 0.84 |
| LTCUSDT | 395 | -0.104 | [-0.184; -0.025] | 0.70 |
| NEARUSDT | 377 | -0.058 | [-0.141; 0.025] | 0.83 |
| SOLUSDT | 393 | -0.045 | [-0.143; 0.052] | 0.88 |
| XRPUSDT | 387 | -0.072 | [-0.172; 0.029] | 0.80 |

### M17 — ema2050_ha_5m (5m)

- n OOS=32055 (purge 21, embargo 102); expectancy net -0.224 R; brut -0.029 R; fee −0.139 R, slippage −0.056 R, funding -0.000 R (estimat la 14163 din 32055 trade-uri).
- Concentrare: top-5 trade-uri = 222.5 R din ΣR=-7178.7 R; cele mai bune 3: [55.7, 49.01, 44.49]; cele mai proaste 3: [-1.39, -1.42, -1.48]; durată mediană de deținere 1.6 h.
- Porți: (1) mean>0 și CI95 jos>0: nu; (2) efect > MDE_R(n): nu; (3) n ≥ 100: da; Holm: nu respinge (rang 17, prag 0.0500).
- Semnale în OOS: 55030, tranzacționate 32175; suprimări: {'cost': 22855, 'stop_too_tight': 1120}.

| fold | n | expectancy R | CI95 cluster-zi | PF | win |
|---|---|---|---|---|---|
| 1 (2024-07-20 04:48 → 2025-02-24 09:36) | 9179 | -0.182 | [-0.269; -0.094] | 0.77 | 23.0% |
| 2 (2025-02-24 09:36 → 2025-10-01 14:24) | 8737 | -0.211 | [-0.308; -0.114] | 0.75 | 21.9% |
| 3 (2025-10-01 14:24 → 2026-05-08 19:12) | 7376 | -0.241 | [-0.351; -0.130] | 0.71 | 22.1% |
| 4 (2026-05-08 19:12 → 2026-12-14 00:00) | 6763 | -0.280 | [-0.369; -0.192] | 0.66 | 20.8% |

| simbol | n | expectancy R | CI95 cluster-zi | PF |
|---|---|---|---|---|
| ADAUSDT | 3067 | -0.220 | [-0.305; -0.135] | 0.74 |
| ARBUSDT | 3552 | -0.170 | [-0.251; -0.090] | 0.79 |
| AVAXUSDT | 3141 | -0.189 | [-0.269; -0.109] | 0.77 |
| BTCUSDT | 715 | -0.253 | [-0.387; -0.120] | 0.68 |
| DOGEUSDT | 2715 | -0.215 | [-0.297; -0.132] | 0.74 |
| DOTUSDT | 3182 | -0.266 | [-0.344; -0.188] | 0.68 |
| ETHUSDT | 1665 | -0.209 | [-0.326; -0.091] | 0.74 |
| LINKUSDT | 3240 | -0.233 | [-0.304; -0.161] | 0.71 |
| LTCUSDT | 2236 | -0.341 | [-0.421; -0.260] | 0.59 |
| NEARUSDT | 3950 | -0.224 | [-0.299; -0.149] | 0.73 |
| SOLUSDT | 2471 | -0.196 | [-0.276; -0.115] | 0.76 |
| XRPUSDT | 2121 | -0.218 | [-0.312; -0.125] | 0.73 |

## Verdict per ipoteză

| id | ipoteză | tf | verdict |
|---|---|---|---|
| M01 | turtle_1d_20_10 | 1d | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| M02 | turtle_1d_55_20 | 1d | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| M03 | supertrend_4h_10_3 | 4h | RESPINS |
| M04 | supertrend_1h_10_3 | 1h | RESPINS |
| M05 | hlhb_4h | 4h | SUB-POWERED |
| M06 | ema2050_ha_1h | 1h | RESPINS |
| M07 | ema921_adx_4h | 4h | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| M08 | ewma_16_48_1d | 1d | SUB-POWERED ANTICIPAT (OOS neconsumat) |
| M09 | psar_4h | 4h | RESPINS |
| M10 | adx_di_trend_4h | 4h | RESPINS |
| M11 | prevday_breakout_1h | 1h | RESPINS |
| M12 | asia_range_london_breakout_1h | 1h | RESPINS |
| M13 | connors_rsi2_1d | 1d | RESPINS |
| M14 | rsi14_reentry_4h | 4h | RESPINS |
| M15 | bb_reentry_4h | 4h | RESPINS |
| M16 | vwap_reclaim_1h | 1h | RESPINS |
| M17 | ema2050_ha_5m | 5m | RESPINS |

## Acces la date (fapte verificate)

- Fără erori de acces înregistrate.

## Sursa barelor (amprentă)

| simbol | 1d (n, sha) | 1h (n, sha) | 4h (n, sha) | 5m (n, sha) | settle-uri funding |
|---|---|---|---|---|
| BTCUSDT | 1416, 1eef2b5ed29bc0c5 | 27024, 2c642b83a22a8c53 | 7176, 47915919e5662794 | 318528, 79a68cee071b41e9 | 1620 |
| ETHUSDT | 1416, 607e8382a761b241 | 27024, dc324c99a2714eb2 | 7176, 5f70d6a4abefdab1 | 318528, a973e7e4d01dc5a2 | 1620 |
| SOLUSDT | 1416, fcba9b791eaa313d | 27024, 8d82d6789ae4e625 | 7176, a678fc5463bc1a2c | 318528, f899af4cdb7bc718 | 1620 |
| DOGEUSDT | 1416, a2423fa808ded129 | 27024, 28fbfbded3bec4b3 | 7176, 50b4c24dc878f85d | 318528, 5c499a75f93068ae | 1620 |
| XRPUSDT | 1416, f59947cb515d179d | 27024, 07e254eff189212f | 7176, 06b946f2ef0ed0a4 | 318528, 6c15680c50227d49 | 1620 |
| ADAUSDT | 1416, 4c7b0620894f42bf | 27024, 4b4645674dbe594f | 7176, 9acd47ba5b81e77c | 318528, 6468c20d61460564 | 1620 |
| LINKUSDT | 1416, 0a04e572470baa75 | 27024, 4a547ffd60662eb3 | 7176, d2bb21c9ef7e8dd9 | 318528, ebe461b8e012aaa2 | 1620 |
| AVAXUSDT | 1416, 711db236ca294655 | 27024, b1584b918e80f72b | 7176, a9c0b0d05987a4fa | 318528, b9d1ce10ff3668a0 | 1620 |
| DOTUSDT | 1416, 3502636b55b8f314 | 27024, bdfe888c7f435c04 | 7176, d22a2413e73d06e2 | 318528, 89357b1219073491 | 1620 |
| NEARUSDT | 1416, 1c6db4cb316f98c9 | 27024, 75c083f28808b797 | 7176, 4c30a70bcce07d23 | 318528, 599457a7b6dbd5a4 | 1620 |
| ARBUSDT | 1362, 84470ddd2cdb95c9 | 27024, d488d0ae29a1f6d0 | 7176, 5aa6ed989b6fbc4d | 318528, dd92c5fb4bea9e25 | 1620 |
| LTCUSDT | 1416, 4e6c75a94b364010 | 27024, ffa179ec7ae87ec3 | 7176, 81d32417468a1bd3 | 318528, 447c66fd971da5ae | 1620 |
