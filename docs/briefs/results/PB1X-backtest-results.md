# PB1X-backtest — rezultate

## Rezumat

**Simboluri ACCEPTATE (varianta principală, porțile §6): niciunul.** Respinse: DOGEUSDT, XRPUSDT, ADAUSDT, DOTUSDT, NEARUSDT, ARBUSDT. Sub-powered: BTCUSDT, ETHUSDT, SOLUSDT, LINKUSDT, AVAXUSDT, LTCUSDT. Agregat descriptiv pe univers (OOS, toate cele 12): n=5940, expectancy -0.547 R, CI95 [-0.580; -0.514]. Multiplicitate: 12 simboluri × α=0,05 ⇒ ~0,6 pozitive false așteptate; contor cumulativ de variante: 21. Promovarea în live cere decizia lui Mihai; backtestul doar propune candidați.

### Verdict per simbol (varianta principală) — long și short separat

| simbol | verdict | n OOS | expectancy R | CI95 cluster-zi | poarta 1 | poarta 2 (>MDE_R) | poarta 3 (n≥100) | long: n / E[R] / CI95 | short: n / E[R] / CI95 |
|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | **SUB-POWERED** | 242 | -0.603 | [-0.748; -0.459] | eșuează | eșuează (MDE_R=0.190) | trece | 120 / -0.513 / [-0.730; -0.296] | 122 / -0.693 / [-0.877; -0.508] |
| ETHUSDT | **SUB-POWERED** | 393 | -0.620 | [-0.727; -0.512] | eșuează | eșuează (MDE_R=0.155) | trece | 177 / -0.616 / [-0.775; -0.457] | 216 / -0.623 / [-0.772; -0.473] |
| SOLUSDT | **SUB-POWERED** | 489 | -0.563 | [-0.674; -0.452] | eșuează | eșuează (MDE_R=0.181) | trece | 225 / -0.600 / [-0.740; -0.461] | 264 / -0.532 / [-0.701; -0.363] |
| DOGEUSDT | **RESPINS** | 526 | -0.484 | [-0.589; -0.378] | eșuează | eșuează (MDE_R=0.140) | trece | 245 / -0.470 / [-0.643; -0.298] | 281 / -0.496 / [-0.631; -0.361] |
| XRPUSDT | **RESPINS** | 520 | -0.500 | [-0.595; -0.404] | eșuează | eșuează (MDE_R=0.125) | trece | 222 / -0.575 / [-0.722; -0.428] | 298 / -0.444 / [-0.571; -0.316] |
| ADAUSDT | **RESPINS** | 528 | -0.530 | [-0.635; -0.424] | eșuează | eșuează (MDE_R=0.144) | trece | 227 / -0.711 / [-0.846; -0.575] | 301 / -0.393 / [-0.552; -0.235] |
| LINKUSDT | **SUB-POWERED** | 522 | -0.496 | [-0.599; -0.394] | eșuează | eșuează (MDE_R=0.154) | trece | 233 / -0.599 / [-0.735; -0.463] | 289 / -0.414 / [-0.563; -0.264] |
| AVAXUSDT | **SUB-POWERED** | 498 | -0.580 | [-0.683; -0.477] | eșuează | eșuează (MDE_R=0.160) | trece | 235 / -0.624 / [-0.776; -0.473] | 263 / -0.541 / [-0.680; -0.402] |
| DOTUSDT | **RESPINS** | 610 | -0.551 | [-0.647; -0.454] | eșuează | eșuează (MDE_R=0.126) | trece | 294 / -0.610 / [-0.744; -0.475] | 316 / -0.496 / [-0.640; -0.352] |
| NEARUSDT | **RESPINS** | 598 | -0.503 | [-0.603; -0.402] | eșuează | eșuează (MDE_R=0.128) | trece | 279 / -0.552 / [-0.702; -0.402] | 319 / -0.460 / [-0.595; -0.324] |
| ARBUSDT | **RESPINS** | 531 | -0.647 | [-0.740; -0.554] | eșuează | eșuează (MDE_R=0.137) | trece | 285 / -0.708 / [-0.833; -0.582] | 246 / -0.576 / [-0.719; -0.434] |
| LTCUSDT | **SUB-POWERED** | 483 | -0.543 | [-0.645; -0.440] | eșuează | eșuează (MDE_R=0.153) | trece | 236 / -0.540 / [-0.689; -0.391] | 247 / -0.545 / [-0.693; -0.397] |


### Replicarea DOGE / SOL pe 36 de luni (varianta (b))

Referința validării originale (12 luni M5, brief): DOGE +0,29R/trade, PF 1,81. Aici, același detector înghețat pe 36 de luni (OOS = ultimele ~29 de luni, 4 fold-uri), cu costuri complete.

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| DOGEUSDT (agregat) | 526 | -0.484 | [-0.589; -0.378] | 0.34 | 31.0% | 254.46 |
| DOGEUSDT long | 245 | -0.470 | [-0.643; -0.298] | 0.39 | 30.6% | 115.17 |
| DOGEUSDT short | 281 | -0.496 | [-0.631; -0.361] | 0.30 | 31.3% | 140.58 |
| SOLUSDT (agregat) | 489 | -0.563 | [-0.674; -0.452] | 0.31 | 27.2% | 276.10 |
| SOLUSDT long | 225 | -0.600 | [-0.740; -0.461] | 0.26 | 26.7% | 136.79 |
| SOLUSDT short | 264 | -0.532 | [-0.701; -0.363] | 0.35 | 27.7% | 140.35 |
| DOGE+SOL (grupat, descriptiv) | 1015 | -0.522 | [-0.599; -0.445] | 0.33 | 29.2% | 529.88 |

Per fold (expectancy R net / n):

| simbol | fold 1 | fold 2 | fold 3 | fold 4 |
|---|---|---|---|---|
| DOGEUSDT | -0.493 / 161 | -0.391 / 138 | -0.447 / 113 | -0.619 / 114 |
| SOLUSDT | -0.431 / 120 | -0.528 / 117 | -0.531 / 119 | -0.742 / 133 |

## Metodă

- Simboluri (12, fixe): BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT, NEARUSDT, ARBUSDT, LTCUSDT. Perioadă: 2023-12-13 00:00 → 2026-12-13 00:00 UTC (36 luni) + 5 zile de încălzire înainte (PDH/PDL, equal highs). Primele 30 de zile (2023-12-13 → 2024-01-12) sunt folosite DOAR pentru pasul ROUND_STEP al celor 8 simboluri noi; semnale se evaluează de la 2024-01-12 (interpretarea lui „doar date de încălzire”; evită orice folosire a datelor viitoare la un semnal).
- Detectorul: `sfp.detect_sfp` / `sfp.build_levels` / `sfp.opposite_pool` / `sfp.funding_grade` neschimbate; apelat pe `bars[i-700:i+1]` (adaptare de performanță, echivalentă cu seria completă — test în `tests/test_pb1x.py`). Parametrii: BUFFER 0,0005, TOL 0,0008, PIVOT_K 2, EQ_LOOKBACK 150, CVD_WIN 12, MIN_STOP_PCT 0,0015, FUNDING_PCTILE 0,80; ferestre 07:00–08:30 și 13:00–14:30 UTC. Rezolvare: `journal2.resolve_sfp_row` neschimbat.
- Sursa barelor, amprentă sha256 scurtă, funding și ROUND_STEP per simbol:

| simbol | src M5 | bare M5 | amprentă | bare cu CVD proxy | settle-uri funding MEXC | primul settle | ROUND_STEP | sursă pas |
|---|---|---|---|---|---|---|---|---|
| BTCUSDT | binance_spot | 317088 | 452ea8861290cf8d | 0 | 1618 | 2025-06-22 | 1000 | înghețat |
| ETHUSDT | binance_spot | 317088 | 1e7e7e56fbe38bcb | 0 | 1618 | 2025-06-22 | 100 | înghețat |
| SOLUSDT | binance_spot | 317088 | 51eb9f90d9166058 | 0 | 1618 | 2025-06-22 | 5 | înghețat |
| DOGEUSDT | binance_spot | 317088 | eb4dc3b20e361d65 | 0 | 1618 | 2025-06-22 | 0.01 | înghețat |
| XRPUSDT | binance_spot | 317088 | efd71abf21640386 | 0 | 1618 | 2025-06-22 | 0.02 | regulă 3%×mediană=0.6177 |
| ADAUSDT | binance_spot | 317088 | a5a23dbc8a5b007a | 0 | 1618 | 2025-06-22 | 0.02 | regulă 3%×mediană=0.6021 |
| LINKUSDT | binance_spot | 317088 | 8e8ea844993339de | 0 | 1618 | 2025-06-22 | 0.5 | regulă 3%×mediană=14.844 |
| AVAXUSDT | binance_spot | 317088 | b9e47a2b3b09bbbc | 0 | 1618 | 2025-06-22 | 1 | regulă 3%×mediană=40.05 |
| DOTUSDT | binance_spot | 317088 | aacca38a4fa57c7e | 0 | 1618 | 2025-06-22 | 0.2 | regulă 3%×mediană=7.666 |
| NEARUSDT | binance_spot | 317088 | 0309f032f05cb404 | 0 | 1618 | 2025-06-22 | 0.1 | regulă 3%×mediană=3.494 |
| ARBUSDT | binance_spot | 317088 | 70e50841e97b4440 | 0 | 1618 | 2025-06-22 | 0.05 | regulă 3%×mediană=1.4519 |
| LTCUSDT | binance_spot | 317088 | 7f5438ad55693eb4 | 0 | 1618 | 2025-06-22 | 2 | regulă 3%×mediană=71.92 |

- Comandă: `python3 -m backtests.pb1x.run --stage mde` apoi `--stage oos` (vezi `backtests/pb1x/README.md`). `PB1X-mde.json` (inclusiv pașii ROUND_STEP) a fost comis înaintea acestui raport.
- Costuri: fee 0,05%/leg + slippage 0,02%/leg (2 leg-uri efective); funding −dir·Σrate/slPct pe settle-uri în (fill, ieșire], real MEXC unde istoricul acoperă intrarea, altfel estimare marcată (`funding_est`, rata mediană a simbolului din istoricul disponibil).
- Gradare funding: `sfp.funding_grade` pe ultimele 91 de settle-uri REALE cu t ≤ închiderea barei de semnal (cauzal). Cu <91 settle-uri anterioare (inclusiv tot intervalul dinaintea istoricului MEXC) gradul e B și semnalul e marcat `funding_missing` — deci gradul A e posibil doar în partea târzie a perioadei (vezi tabelul grad A vs B). Varianta principală tranzacționează toate gradele.
- Interpretări de implementare (brief tace): poziție unică per simbol (semnal în timpul unui ordin/trade deschis → `position_open`); trade-uri nerezolvate la sfârșitul datelor excluse (`unresolved_end`); detalii în `backtests/pb1x/sim.py`.
- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (σ + proiecție), 4 fold-uri OOS; atribuire după fill, purge dacă ieșirea trece o graniță, embargo 1 zi. Excluse (main): 0 purge, 45 embargo. Etapa `mde` a rulat pe seria TĂIATĂ la granița antrenare/OOS.

## MDE și proiecție de eșantion per simbol (înghețate în `PB1X-mde.json`, înainte de cifrele OOS)

n = ((z₀,₉₇₅ + z₀,₈₀)·σ/0,15)²; proiecție = rata de trade-uri/zi din antrenare × zilele OOS (877); antrenare = 189 zile. Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, n necesar); altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.

| simbol | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar verdict | proiecție OOS | proiecția trece? | realizat OOS |
|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 72 | 1.054 | bloc antrenare | 388 | 388 | 333.7 | NU (sub-powered așteptat) | 242 |
| ETHUSDT | 73 | 1.100 | bloc antrenare | 423 | 423 | 338.3 | NU (sub-powered așteptat) | 393 |
| SOLUSDT | 110 | 1.430 | bloc antrenare | 714 | 714 | 509.8 | NU (sub-powered așteptat) | 489 |
| DOGEUSDT | 91 | 1.144 | bloc antrenare | 457 | 457 | 421.7 | NU (sub-powered așteptat) | 526 |
| XRPUSDT | 80 | 1.018 | bloc antrenare | 362 | 362 | 370.7 | da | 520 |
| ADAUSDT | 113 | 1.178 | bloc antrenare | 485 | 485 | 523.7 | da | 528 |
| LINKUSDT | 122 | 1.253 | bloc antrenare | 548 | 548 | 565.4 | da | 522 |
| AVAXUSDT | 112 | 1.274 | bloc antrenare | 567 | 567 | 519.0 | NU (sub-powered așteptat) | 498 |
| DOTUSDT | 115 | 1.113 | bloc antrenare | 433 | 433 | 532.9 | da | 610 |
| NEARUSDT | 127 | 1.117 | bloc antrenare | 436 | 436 | 588.5 | da | 598 |
| ARBUSDT | 131 | 1.128 | bloc antrenare | 445 | 445 | 607.1 | da | 531 |
| LTCUSDT | 101 | 1.201 | bloc antrenare | 503 | 503 | 468.1 | NU (sub-powered așteptat) | 483 |

## Cifre OOS

### Per simbol, agregat (varianta principală)

| simbol | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT | 242 | -0.603 | [-0.748; -0.459] | 0.27 | 25.2% | 147.77 |
| ETHUSDT | 393 | -0.620 | [-0.727; -0.512] | 0.26 | 26.0% | 243.53 |
| SOLUSDT | 489 | -0.563 | [-0.674; -0.452] | 0.31 | 27.2% | 276.10 |
| DOGEUSDT | 526 | -0.484 | [-0.589; -0.378] | 0.34 | 31.0% | 254.46 |
| XRPUSDT | 520 | -0.500 | [-0.595; -0.404] | 0.35 | 33.1% | 259.83 |
| ADAUSDT | 528 | -0.530 | [-0.635; -0.424] | 0.33 | 26.5% | 280.50 |
| LINKUSDT | 522 | -0.496 | [-0.599; -0.394] | 0.34 | 27.2% | 259.08 |
| AVAXUSDT | 498 | -0.580 | [-0.683; -0.477] | 0.29 | 25.9% | 291.72 |
| DOTUSDT | 610 | -0.551 | [-0.647; -0.454] | 0.31 | 26.6% | 344.09 |
| NEARUSDT | 598 | -0.503 | [-0.603; -0.402] | 0.37 | 29.3% | 301.73 |
| ARBUSDT | 531 | -0.647 | [-0.740; -0.554] | 0.23 | 23.7% | 343.44 |
| LTCUSDT | 483 | -0.543 | [-0.645; -0.440] | 0.33 | 30.4% | 265.01 |
| UNIVERS (descriptiv) | 5940 | -0.547 | [-0.580; -0.514] | 0.31 | 27.8% | 3249.19 |

### Per simbol × direcție

| simbol / direcție | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT long | 120 | -0.513 | [-0.730; -0.296] | 0.36 | 30.8% | 64.91 |
| BTCUSDT short | 122 | -0.693 | [-0.877; -0.508] | 0.19 | 19.7% | 84.50 |
| ETHUSDT long | 177 | -0.616 | [-0.775; -0.457] | 0.26 | 25.4% | 109.05 |
| ETHUSDT short | 216 | -0.623 | [-0.772; -0.473] | 0.26 | 26.4% | 134.49 |
| SOLUSDT long | 225 | -0.600 | [-0.740; -0.461] | 0.26 | 26.7% | 136.79 |
| SOLUSDT short | 264 | -0.532 | [-0.701; -0.363] | 0.35 | 27.7% | 140.35 |
| DOGEUSDT long | 245 | -0.470 | [-0.643; -0.298] | 0.39 | 30.6% | 115.17 |
| DOGEUSDT short | 281 | -0.496 | [-0.631; -0.361] | 0.30 | 31.3% | 140.58 |
| XRPUSDT long | 222 | -0.575 | [-0.722; -0.428] | 0.30 | 30.2% | 127.61 |
| XRPUSDT short | 298 | -0.444 | [-0.571; -0.316] | 0.39 | 35.2% | 132.22 |
| ADAUSDT long | 227 | -0.711 | [-0.846; -0.575] | 0.17 | 20.3% | 161.30 |
| ADAUSDT short | 301 | -0.393 | [-0.552; -0.235] | 0.47 | 31.2% | 122.33 |
| LINKUSDT long | 233 | -0.599 | [-0.735; -0.463] | 0.23 | 21.5% | 140.13 |
| LINKUSDT short | 289 | -0.414 | [-0.563; -0.264] | 0.43 | 31.8% | 126.97 |
| AVAXUSDT long | 235 | -0.624 | [-0.776; -0.473] | 0.26 | 24.7% | 149.48 |
| AVAXUSDT short | 263 | -0.541 | [-0.680; -0.402] | 0.31 | 27.0% | 142.35 |
| DOTUSDT long | 294 | -0.610 | [-0.744; -0.475] | 0.25 | 25.9% | 186.16 |
| DOTUSDT short | 316 | -0.496 | [-0.640; -0.352] | 0.36 | 27.2% | 158.32 |
| NEARUSDT long | 279 | -0.552 | [-0.702; -0.402] | 0.34 | 28.0% | 159.58 |
| NEARUSDT short | 319 | -0.460 | [-0.595; -0.324] | 0.41 | 30.4% | 146.59 |
| ARBUSDT long | 285 | -0.708 | [-0.833; -0.582] | 0.19 | 23.9% | 201.67 |
| ARBUSDT short | 246 | -0.576 | [-0.719; -0.434] | 0.27 | 23.6% | 144.87 |
| LTCUSDT long | 236 | -0.540 | [-0.689; -0.391] | 0.32 | 30.9% | 134.83 |
| LTCUSDT short | 247 | -0.545 | [-0.693; -0.397] | 0.33 | 30.0% | 134.71 |
| UNIVERS long (descriptiv) | 2778 | -0.597 | [-0.647; -0.547] | 0.27 | 26.4% | 1658.36 |
| UNIVERS short (descriptiv) | 3162 | -0.503 | [-0.551; -0.455] | 0.35 | 29.1% | 1590.83 |

### Per fold (expectancy R net / n, varianta principală)

| simbol | fold 1 (2024-07) | fold 2 (2025-02) | fold 3 (2025-09) | fold 4 (2026-05) |
|---|---|---|---|---|
| BTCUSDT | -0.532 / 58 | -0.714 / 68 | -0.498 / 56 | -0.645 / 60 |
| ETHUSDT | -0.596 / 94 | -0.548 / 108 | -0.668 / 102 | -0.677 / 89 |
| SOLUSDT | -0.431 / 120 | -0.528 / 117 | -0.531 / 119 | -0.742 / 133 |
| DOGEUSDT | -0.493 / 161 | -0.391 / 138 | -0.447 / 113 | -0.619 / 114 |
| XRPUSDT | -0.397 / 117 | -0.583 / 147 | -0.402 / 130 | -0.599 / 126 |
| ADAUSDT | -0.689 / 147 | -0.316 / 131 | -0.556 / 117 | -0.541 / 133 |
| LINKUSDT | -0.452 / 141 | -0.567 / 139 | -0.492 / 129 | -0.470 / 113 |
| AVAXUSDT | -0.333 / 140 | -0.789 / 125 | -0.582 / 122 | -0.655 / 111 |
| DOTUSDT | -0.623 / 136 | -0.697 / 174 | -0.554 / 160 | -0.296 / 140 |
| NEARUSDT | -0.418 / 173 | -0.538 / 126 | -0.536 / 134 | -0.538 / 165 |
| ARBUSDT | -0.697 / 152 | -0.659 / 138 | -0.729 / 124 | -0.480 / 117 |
| LTCUSDT | -0.734 / 131 | -0.565 / 144 | -0.552 / 104 | -0.261 / 104 |

### Grad A vs B (descriptiv, OOS, varianta principală)

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| UNIVERS grad A | 616 | -0.512 | [-0.609; -0.416] | 0.34 | 27.8% | 317.92 |
| UNIVERS grad B | 5324 | -0.551 | [-0.586; -0.516] | 0.31 | 27.8% | 2933.49 |
| BTCUSDT grad A | 13 | -0.449 | [-1.116; 0.219] | 0.35 | 38.5% | 8.12 |
| BTCUSDT grad B | 229 | -0.612 | [-0.760; -0.465] | 0.27 | 24.5% | 141.94 |
| ETHUSDT grad A | 26 | -0.612 | [-0.983; -0.241] | 0.20 | 26.9% | 16.66 |
| ETHUSDT grad B | 367 | -0.620 | [-0.734; -0.506] | 0.26 | 25.9% | 227.62 |
| SOLUSDT grad A | 40 | -0.830 | [-1.142; -0.517] | 0.11 | 15.0% | 33.19 |
| SOLUSDT grad B | 449 | -0.539 | [-0.656; -0.423] | 0.33 | 28.3% | 242.91 |
| DOGEUSDT grad A | 45 | -0.173 | [-0.554; 0.208] | 0.62 | 42.2% | 12.56 |
| DOGEUSDT grad B | 481 | -0.513 | [-0.624; -0.402] | 0.33 | 29.9% | 246.66 |
| XRPUSDT grad A | 56 | -0.561 | [-0.841; -0.280] | 0.29 | 32.1% | 31.50 |
| XRPUSDT grad B | 464 | -0.492 | [-0.594; -0.391] | 0.35 | 33.2% | 228.43 |
| ADAUSDT grad A | 72 | -0.297 | [-0.709; 0.115] | 0.59 | 26.4% | 26.81 |
| ADAUSDT grad B | 456 | -0.567 | [-0.670; -0.463] | 0.29 | 26.5% | 259.13 |
| LINKUSDT grad A | 47 | -0.257 | [-0.622; 0.109] | 0.57 | 36.2% | 18.49 |
| LINKUSDT grad B | 475 | -0.520 | [-0.626; -0.414] | 0.32 | 26.3% | 247.02 |
| AVAXUSDT grad A | 49 | -0.890 | [-1.187; -0.593] | 0.15 | 18.4% | 43.59 |
| AVAXUSDT grad B | 449 | -0.546 | [-0.655; -0.438] | 0.30 | 26.7% | 248.13 |
| DOTUSDT grad A | 92 | -0.355 | [-0.653; -0.058] | 0.48 | 25.0% | 39.15 |
| DOTUSDT grad B | 518 | -0.586 | [-0.688; -0.483] | 0.28 | 26.8% | 305.25 |
| NEARUSDT grad A | 78 | -0.489 | [-0.748; -0.229] | 0.36 | 32.1% | 40.45 |
| NEARUSDT grad B | 520 | -0.505 | [-0.614; -0.396] | 0.38 | 28.8% | 263.61 |
| ARBUSDT grad A | 49 | -0.782 | [-1.105; -0.460] | 0.16 | 20.4% | 39.24 |
| ARBUSDT grad B | 482 | -0.633 | [-0.730; -0.536] | 0.23 | 24.1% | 305.11 |
| LTCUSDT grad A | 49 | -0.722 | [-1.055; -0.388] | 0.26 | 26.5% | 35.37 |
| LTCUSDT grad B | 434 | -0.522 | [-0.629; -0.416] | 0.33 | 30.9% | 229.64 |

### Variante (fiecare separat; variante PB1X: 3, total proiect: 21)

**(a) doar grad A** — per simbol:

| simbol | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT | 13 | -0.449 | [-1.116; 0.219] | 0.35 | 38.5% | 8.12 |
| ETHUSDT | 27 | -0.603 | [-0.960; -0.247] | 0.20 | 25.9% | 16.66 |
| SOLUSDT | 40 | -0.830 | [-1.142; -0.517] | 0.11 | 15.0% | 33.19 |
| DOGEUSDT | 45 | -0.173 | [-0.554; 0.208] | 0.62 | 42.2% | 12.56 |
| XRPUSDT | 56 | -0.561 | [-0.841; -0.280] | 0.29 | 32.1% | 31.50 |
| ADAUSDT | 74 | -0.305 | [-0.707; 0.097] | 0.57 | 27.0% | 28.28 |
| LINKUSDT | 49 | -0.285 | [-0.638; 0.068] | 0.53 | 34.7% | 20.38 |
| AVAXUSDT | 49 | -0.890 | [-1.187; -0.593] | 0.15 | 18.4% | 43.59 |
| DOTUSDT | 93 | -0.355 | [-0.650; -0.061] | 0.48 | 24.7% | 39.50 |
| NEARUSDT | 81 | -0.500 | [-0.756; -0.245] | 0.35 | 32.1% | 43.14 |
| ARBUSDT | 50 | -0.774 | [-1.090; -0.458] | 0.16 | 20.0% | 39.61 |
| LTCUSDT | 49 | -0.722 | [-1.055; -0.388] | 0.26 | 26.5% | 35.37 |
| UNIVERS grad A (descriptiv) | 626 | -0.515 | [-0.610; -0.419] | 0.34 | 27.6% | 324.32 |

| simbol | verdict (a) | n | MDE_R(n) | proiecție vs realizat |
|---|---|---|---|---|
| BTCUSDT | SUB-POWERED | 13 | 0.932 | 0.0 vs 13 |
| ETHUSDT | SUB-POWERED | 27 | 0.647 | 0.0 vs 27 |
| SOLUSDT | SUB-POWERED | 40 | 0.532 | 0.0 vs 40 |
| DOGEUSDT | SUB-POWERED | 45 | 0.501 | 0.0 vs 45 |
| XRPUSDT | SUB-POWERED | 56 | 0.449 | 0.0 vs 56 |
| ADAUSDT | SUB-POWERED | 74 | 0.391 | 0.0 vs 74 |
| LINKUSDT | SUB-POWERED | 49 | 0.480 | 0.0 vs 49 |
| AVAXUSDT | SUB-POWERED | 49 | 0.480 | 0.0 vs 49 |
| DOTUSDT | SUB-POWERED | 93 | 0.349 | 0.0 vs 93 |
| NEARUSDT | SUB-POWERED | 81 | 0.374 | 0.0 vs 81 |
| ARBUSDT | SUB-POWERED | 50 | 0.475 | 0.0 vs 50 |
| LTCUSDT | SUB-POWERED | 49 | 0.480 | 0.0 vs 49 |

**(b) doar DOGE+SOL** = varianta principală restrânsă la cele două simboluri (vezi secțiunea de replicare; cifrele per simbol sunt identice cu cele din varianta principală, simulate separat și verificate).

| simbol (b) | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| DOGEUSDT | 526 | -0.484 | [-0.589; -0.378] | 0.34 | 31.0% | 254.46 |
| SOLUSDT | 489 | -0.563 | [-0.674; -0.452] | 0.31 | 27.2% | 276.10 |

## Costuri (OOS, varianta principală, medie per trade în R)

| simbol | n | R brut | fees | slippage | funding (+ = încasat) | R net | trade-uri cu funding estimat |
|---|---|---|---|---|---|---|---|
| BTCUSDT | 242 | 0.090 | −0.496 | −0.198 | 0.001 | -0.603 | 104 |
| ETHUSDT | 393 | 0.025 | −0.460 | −0.184 | -0.000 | -0.620 | 164 |
| SOLUSDT | 489 | 0.086 | −0.464 | −0.186 | 0.000 | -0.563 | 195 |
| DOGEUSDT | 526 | 0.122 | −0.433 | −0.173 | 0.001 | -0.484 | 244 |
| XRPUSDT | 520 | 0.124 | −0.446 | −0.178 | 0.000 | -0.500 | 195 |
| ADAUSDT | 528 | 0.112 | −0.459 | −0.184 | 0.001 | -0.530 | 227 |
| LINKUSDT | 522 | 0.148 | −0.460 | −0.184 | 0.000 | -0.496 | 219 |
| AVAXUSDT | 498 | 0.071 | −0.466 | −0.186 | 0.000 | -0.580 | 213 |
| DOTUSDT | 610 | 0.080 | −0.450 | −0.180 | -0.000 | -0.551 | 226 |
| NEARUSDT | 598 | 0.104 | −0.433 | −0.173 | 0.000 | -0.503 | 247 |
| ARBUSDT | 531 | -0.030 | −0.441 | −0.176 | 0.001 | -0.647 | 227 |
| LTCUSDT | 483 | 0.102 | −0.461 | −0.184 | -0.000 | -0.543 | 219 |
| UNIVERS | 5940 | 0.087 | −0.453 | −0.181 | 0.000 | -0.547 | 2480 |

## Suprimări, rata de fill și jurnal de semnale (OOS, jurnal orb complet)

Jurnalul complet (antrenare + OOS, fiecare semnal cu fill/no_fill/suprimat + motiv, direcție, grad, nivel, round_step) e în `PB1X-signal-log.csv`; tabelul numără semnalele OOS ale variantei principale. Rata de fill = filled / (filled + no_fill).

| simbol | semnale | long | short | stop_too_tight | position_open | grade_b | unresolved_end | no_fill | filled | rata de fill |
|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 1900 | 933 | 967 | 1565 | 38 | 0 | 0 | 85 | 244 | 74.2% |
| ETHUSDT | 1706 | 794 | 912 | 1183 | 49 | 0 | 0 | 107 | 396 | 78.7% |
| SOLUSDT | 1849 | 885 | 964 | 1221 | 51 | 0 | 0 | 117 | 491 | 80.8% |
| DOGEUSDT | 1948 | 876 | 1072 | 1267 | 61 | 0 | 0 | 127 | 529 | 80.6% |
| XRPUSDT | 2136 | 977 | 1159 | 1452 | 40 | 0 | 0 | 144 | 523 | 78.4% |
| ADAUSDT | 1781 | 870 | 911 | 1078 | 46 | 0 | 0 | 148 | 532 | 78.2% |
| LINKUSDT | 1617 | 712 | 905 | 921 | 47 | 0 | 0 | 138 | 533 | 79.4% |
| AVAXUSDT | 1577 | 800 | 777 | 899 | 51 | 0 | 0 | 148 | 503 | 77.3% |
| DOTUSDT | 1777 | 863 | 914 | 984 | 53 | 0 | 0 | 150 | 614 | 80.4% |
| NEARUSDT | 1645 | 776 | 869 | 846 | 52 | 0 | 0 | 169 | 600 | 78.0% |
| ARBUSDT | 1406 | 750 | 656 | 706 | 29 | 0 | 0 | 146 | 533 | 78.5% |
| LTCUSDT | 2138 | 1079 | 1059 | 1508 | 66 | 0 | 0 | 125 | 487 | 79.6% |
| UNIVERS | 21480 | 10315 | 11165 | 13630 | 583 | 0 | 0 | 1604 | 5985 | 78.9% |

Ieșiri OOS (UNIVERS): BE 2126, SL 2623, TIME 93, TP2 1098.

## Paritate spot–perp (ultimele 30 de zile, M15, close, bps)

| simbol | n | mediană | p95 | max |
|---|---|---|---|---|
| BTCUSDT | 2880 | 4.59 | 6.23 | 25.91 |
| ETHUSDT | 2880 | 4.72 | 6.40 | 25.86 |
| SOLUSDT | 2880 | 5.56 | 9.62 | 21.23 |
| DOGEUSDT | 2880 | 6.07 | 10.18 | 23.94 |
| XRPUSDT | 2880 | 5.28 | 8.72 | 31.52 |
| ADAUSDT | 2880 | 7.70 | 19.87 | 33.81 |
| LINKUSDT | 2880 | 5.89 | 9.79 | 22.89 |
| AVAXUSDT | 2880 | 7.23 | 12.23 | 23.99 |
| DOTUSDT | 2880 | 9.52 | 22.14 | 42.77 |
| NEARUSDT | 2880 | 6.65 | 13.91 | 55.26 |
| ARBUSDT | 2880 | 7.59 | 15.71 | 40.44 |
| LTCUSDT | 2880 | 7.15 | 12.71 | 26.77 |

## Accese de rețea problematice (fapte verificate)

- Niciun 403/451/eroare de rețea înregistrat în această rulare.

## Limitări

- **Fapt:** barele sunt spot (mirror Binance), execuția presupusă pe perp MEXC; paritatea e măsurată doar pe ultimele 30 de zile.
- **Fapt:** istoricul de funding MEXC e scurt față de 36 de luni (vezi tabelul): înainte de primul settle funding-ul e ESTIMAT (marcat) și gradul e B (`funding_missing`). Deci comparația grad A vs B și varianta (a) se bazează doar pe partea târzie a perioadei, iar costul de funding din partea timpurie e o estimare.
- **Presupunere:** fill-ul limit se consideră executat dacă prețul atinge nivelul (fără prioritate în coadă/fill parțial) — optimist pentru un limit atins exact; slippage 0,02%/leg fix pentru toate simbolurile (ARB/NEAR/DOT pot avea mai mult).
- **Presupunere:** worst-case intrabar pe bara de fill (SL bate TP) și ieșire exactă la nivelul stopului (fără gap-uri).
- Simbolurile se însumează fără model de portofoliu; clusterele pe zi acoperă doar parțial corelația dintre simboluri (sweep-uri simultane pe altcoins corelate cu BTC).
- Pași ROUND_STEP noi derivați mecanic (regulă pre-înregistrată); sensibilitatea la alt pas nu e testată (ar fi retunare).
- Modulele `sfp.py`/`journal2.py` și codul PB2–PB6 au fost reutilizate fără modificări de comportament.

## Verdict față de porți (varianta principală, per simbol)

| simbol | 1. E>0 și CI95 jos>0 | 2. efect > MDE_R(n) | 3. n ≥ 100 | verdict |
|---|---|---|---|---|
| BTCUSDT | EȘUAT (E=-0.603, CI jos -0.748) | EȘUAT (MDE_R=0.190) | TRECUT (n=242) | **SUB-POWERED** |
| ETHUSDT | EȘUAT (E=-0.620, CI jos -0.727) | EȘUAT (MDE_R=0.155) | TRECUT (n=393) | **SUB-POWERED** |
| SOLUSDT | EȘUAT (E=-0.563, CI jos -0.674) | EȘUAT (MDE_R=0.181) | TRECUT (n=489) | **SUB-POWERED** |
| DOGEUSDT | EȘUAT (E=-0.484, CI jos -0.589) | EȘUAT (MDE_R=0.140) | TRECUT (n=526) | **RESPINS** |
| XRPUSDT | EȘUAT (E=-0.500, CI jos -0.595) | EȘUAT (MDE_R=0.125) | TRECUT (n=520) | **RESPINS** |
| ADAUSDT | EȘUAT (E=-0.530, CI jos -0.635) | EȘUAT (MDE_R=0.144) | TRECUT (n=528) | **RESPINS** |
| LINKUSDT | EȘUAT (E=-0.496, CI jos -0.599) | EȘUAT (MDE_R=0.154) | TRECUT (n=522) | **SUB-POWERED** |
| AVAXUSDT | EȘUAT (E=-0.580, CI jos -0.683) | EȘUAT (MDE_R=0.160) | TRECUT (n=498) | **SUB-POWERED** |
| DOTUSDT | EȘUAT (E=-0.551, CI jos -0.647) | EȘUAT (MDE_R=0.126) | TRECUT (n=610) | **RESPINS** |
| NEARUSDT | EȘUAT (E=-0.503, CI jos -0.603) | EȘUAT (MDE_R=0.128) | TRECUT (n=598) | **RESPINS** |
| ARBUSDT | EȘUAT (E=-0.647, CI jos -0.740) | EȘUAT (MDE_R=0.137) | TRECUT (n=531) | **RESPINS** |
| LTCUSDT | EȘUAT (E=-0.543, CI jos -0.645) | EȘUAT (MDE_R=0.153) | TRECUT (n=483) | **SUB-POWERED** |

**Candidați pentru universul live PB1 (propunere, decizia aparține lui Mihai): niciunul.**

## Notă de interpretare (post-hoc; nu modifică verdictele de mai sus)

- **Fapt (din tabelul de costuri):** pe tot universul R brut e +0,087R/trade, dar fees (−0,453R) + slippage (−0,181R) îl duc la −0,547R net. Costul în R e 2·(0,05%+0,02%)/slPct; cu stopuri SFP de ordinul a 0,15–0,3% din preț, costul de round-trip e 0,5–0,9R per trade. Funding-ul e neglijabil (≈0,000R).
- **Fapt:** nicio monedă nu are R brut peste ~0,15R; cea mai bună (LINK) are +0,148R brut și −0,496R net. Edge-ul brut există slab, dar nu acoperă costurile din brief.
- **Presupunere (neverificată aici):** validarea originală (+0,29R DOGE) a folosit probabil un model de costuri mai ușor (de ex. fee maker pe intrarea limit, fără slippage pe limit). Brief-ul PB1X impune fee 0,05%/leg + slippage 0,02%/leg; nu am retunat costurile post-hoc. Dacă Mihai vrea un test cu fee maker, e un brief separat (variantă nouă, contor +1).
- **Fapt de implementare:** `position_open` suprimă ~63% din semnale (13.630 din 21.480 OOS) — semnalele SFP vin în grupuri pe aceleași bare/niveluri. Regula de poziție unică e o alegere a implementării (brief-ul tace); n-ar schimba semnul rezultatului, dar schimbă n.
- Grad A (varianta (a)) are date doar în ultimii ~6 luni de funding real; vezi tabelul (a): toate simbolurile sunt SUB-POWERED/respinse.
