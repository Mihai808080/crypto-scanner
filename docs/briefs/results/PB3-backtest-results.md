# PB3-backtest — rezultate

## Rezumat

**Verdict varianta principală: SUB-POWERED.** Proiecția din etapa MDE (înghețată înainte de OOS): 732 trade-uri OOS așteptate vs 955 necesare. Rezultat OOS agregat: n=674 trade-uri, expectancy net -0.269 R, CI95 cluster-robust pe zi [-0.417; -0.121] (321 zile-clustere). MDE: 955 trade-uri pentru +0,15R (σ=1.65R); la n=674 efectul minim detectabil e 0.178 R. Variante încercate în proiect: 6 (PB2: 3; PB3: 3); verdictul oficial e al variantei principale, rafinările (a)/(b) sunt raportate separat.

## Metodă

- Simboluri (12, fixe): BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT, NEARUSDT, ARBUSDT, LTCUSDT. Perioadă evaluată: 2023-12-13 00:00 → 2026-12-13 00:00 UTC (36 luni) + 75 zile de încălzire înainte (nefolosite pentru semnale).
- Sursa barelor (`src`), amprente sha256 scurte și acoperirea funding-ului per simbol:

| simbol | src M15 | src 4h | bare M15 | amprentă M15 | amprentă 4h | settle-uri funding MEXC |
|---|---|---|---|---|---|---|
| BTCUSDT | binance_spot | binance_spot | 112417 | 92606fb0d36622da | 2602b998216e4065 | 1620 |
| ETHUSDT | binance_spot | binance_spot | 112417 | d8b31a46089be7e1 | 7950caaee6cea8a9 | 1620 |
| SOLUSDT | binance_spot | binance_spot | 112417 | 2be6aa80c7c59ffc | b628959cb7520fef | 1620 |
| DOGEUSDT | binance_spot | binance_spot | 112417 | 2805f5b2e90e3415 | e3e281e8fc7d27ea | 1620 |
| XRPUSDT | binance_spot | binance_spot | 112417 | 291e3097100c0cac | 10a7ff8a7bb80524 | 1620 |
| ADAUSDT | binance_spot | binance_spot | 112417 | 31cbbb7374143d82 | 5985fc3ebd498ad6 | 1620 |
| LINKUSDT | binance_spot | binance_spot | 112417 | 6a1459b3a2bf71b0 | 2067f7a22c03cc47 | 1620 |
| AVAXUSDT | binance_spot | binance_spot | 112417 | e6221ed17c43bab3 | 4d461b05dd063779 | 1620 |
| DOTUSDT | binance_spot | binance_spot | 112417 | 5a7e34c2b748d63d | c5a4a4594a297c96 | 1620 |
| NEARUSDT | binance_spot | binance_spot | 112417 | d7a72fd637110700 | bc5c29dc2bda3d10 | 1620 |
| ARBUSDT | binance_spot | binance_spot | 112417 | 8b3e97ecd42c6a52 | d11d9a3e3d4933cb | 1620 |
| LTCUSDT | binance_spot | binance_spot | 112417 | 5a56face51dd122c | 755720337ebf13bf | 1620 |

- Comandă: `python3 -m backtests.pb3.run --stage mde` apoi `--stage oos` (vezi `backtests/pb3/README.md`).
- Reguli: brief §3 integral; interpretările alese sunt în docstring-urile `backtests/pb3/signals.py` și `backtests/pb3/sim.py`. Parametri înghețați: pivoturi 4h k=3, bandă range 1,5–6×ATR4h, sweep 0,05%, reclaim ≤2 bare, buffer stop 0,1×ATR M15, stop minim 0,15%, TP1 mijloc 50%, TP2 granița opusă −10% din înălțime, time-stop 48 bare, poartă cost 0,25R.
- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix, funding −dir·Σrate/slPct (real MEXC unde istoricul acoperă intrarea, altfel estimare `journal2._funding_r` cu rata mediană a simbolului — marcată).
- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ și proiecția de frecvență, nimic retunat), blocurile 2–5 = 4 fold-uri OOS. Purge pe trade-uri care traversează o graniță, embargo 1 zi. Excluse (varianta principală): 0 purge, 2 embargo.

## MDE și proiecție de eșantion (înghețate în `PB3-mde.json`, înainte de cifrele OOS)

n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Proiecție = rata de trade-uri/zi din antrenare (toate simbolurile) × zilele OOS (877); antrenare = 219 zile. Proiecția nu scade purge/embargo (efect mic).

| variantă | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar pt. verdict (max cu 100) | rată/zi | proiecție OOS | proiecția trece? |
|---|---|---|---|---|---|---|---|---|
| main | 183 | 1.654 | bloc antrenare | 955 | 955 | 0.835 | 732 | NU (sub-powered așteptat) |
| a_cvd | 49 | 1.646 | bloc antrenare | 945 | 945 | 0.224 | 196 | NU (sub-powered așteptat) |
| b_2touch | 110 | 1.814 | bloc antrenare | 1149 | 1149 | 0.502 | 440 | NU (sub-powered așteptat) |

Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, n necesar); altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.

## Cifre OOS

### Varianta principală — agregat și per fold

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 674 | -0.269 | [-0.417; -0.121] | 0.68 | 27.4% | 189.20 |
| fold 1 (2024-07-19 → 2025-02-23) | 179 | -0.466 | [-0.705; -0.227] | 0.49 | 22.9% | 91.35 |
| fold 2 (2025-02-23 → 2025-09-30) | 126 | -0.298 | [-0.666; 0.071] | 0.68 | 22.2% | 45.97 |
| fold 3 (2025-09-30 → 2026-05-07) | 203 | -0.233 | [-0.497; 0.031] | 0.70 | 32.5% | 54.70 |
| fold 4 (2026-05-07 → 2026-12-13) | 166 | -0.079 | [-0.432; 0.273] | 0.90 | 30.1% | 29.77 |

### Per simbol (OOS agregat, varianta principală)

| simbol | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT | 19 | -0.497 | [-1.072; 0.078] | 0.40 | 31.6% | 9.65 |
| ETHUSDT | 41 | 0.122 | [-0.397; 0.641] | 1.20 | 48.8% | 4.15 |
| SOLUSDT | 48 | -0.425 | [-0.872; 0.022] | 0.54 | 22.9% | 23.45 |
| DOGEUSDT | 56 | -0.412 | [-0.846; 0.022] | 0.53 | 26.8% | 28.60 |
| XRPUSDT | 49 | -0.552 | [-0.955; -0.148] | 0.37 | 22.4% | 28.96 |
| ADAUSDT | 65 | -0.085 | [-0.532; 0.361] | 0.89 | 32.3% | 17.57 |
| LINKUSDT | 64 | -0.779 | [-1.049; -0.508] | 0.23 | 14.1% | 51.66 |
| AVAXUSDT | 68 | -0.145 | [-0.771; 0.480] | 0.83 | 27.9% | 17.66 |
| DOTUSDT | 51 | 0.178 | [-0.545; 0.902] | 1.25 | 37.3% | 9.44 |
| NEARUSDT | 85 | -0.402 | [-0.729; -0.075] | 0.54 | 24.7% | 43.20 |
| ARBUSDT | 67 | 0.361 | [-0.283; 1.005] | 1.44 | 31.3% | 12.32 |
| LTCUSDT | 61 | -0.662 | [-0.956; -0.368] | 0.28 | 19.7% | 41.74 |

### Variante (fiecare separat; variante PB3: 3, total proiect: 6)

| variantă | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| main: varianta principală (fără filtre) | 674 | -0.269 | [-0.417; -0.121] | 0.68 | 27.4% | 189.20 |
| a_cvd: (a) confirmare CVD (6 bare M15 până la reclaim) | 207 | -0.373 | [-0.640; -0.106] | 0.59 | 23.2% | 78.69 |
| b_2touch: (b) granițe cu ≥2 atingeri (equal highs/lows, 0,1×ATR4h) | 333 | -0.245 | [-0.435; -0.056] | 0.71 | 28.8% | 95.01 |

| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) | proiecție vs n OOS |
|---|---|---|---|---|---|---|
| main | SUB-POWERED | eșuează | eșuează | trece | 0.178 | 732 vs 674 |
| a_cvd | SUB-POWERED | eșuează | eșuează | trece | 0.320 | 196 vs 207 |
| b_2touch | SUB-POWERED | eșuează | eșuează | trece | 0.279 | 440 vs 333 |

## Costuri (OOS, varianta principală, medie per trade în R)

- R brut: -0.086; fees: −0.133; slippage: −0.053; funding: 0.002 (semn + = încasat); R net: -0.269.
- Trade-uri OOS cu funding ESTIMAT (nu real): 253 din 674.

## Rata de suprimare per poartă (OOS, varianta principală)

Sweep-uri în regim range (jurnal complet, ambele direcții): 12597; reclaim-uri (semnale): 1877; tranzacționate: 676. Un rând poate avea mai multe motive.

| motiv | rânduri | % din sweep-uri | % din reclaim-uri |
|---|---|---|---|
| range_invalid | 8305 | 65.9% | — |
| no_reclaim | 8 | 0.1% | — |
| breakout | 2407 | 19.1% | — |
| stop_too_tight | 71 | 0.6% | 3.8% |
| cost | 1031 | 8.2% | 54.9% |
| open_trade | 378 | 3.0% | 20.1% |
| tp1_behind_entry | 2 | 0.0% | 0.1% |
| unresolved_end | 1 | 0.0% | 0.1% |

## Paritate spot–perp (ultimele 30 de zile, M15, close, bps)

| simbol | n | mediană | p95 | max |
|---|---|---|---|---|
| BTCUSDT | 2881 | 4.59 | 6.23 | 25.91 |
| ETHUSDT | 2881 | 4.72 | 6.40 | 25.86 |
| SOLUSDT | 2881 | 5.56 | 9.62 | 21.23 |
| DOGEUSDT | 2881 | 6.07 | 10.18 | 23.94 |
| XRPUSDT | 2881 | 5.28 | 8.72 | 31.52 |
| ADAUSDT | 2881 | 7.70 | 19.87 | 33.81 |
| LINKUSDT | 2881 | 5.89 | 9.79 | 22.89 |
| AVAXUSDT | 2881 | 7.23 | 12.23 | 23.99 |
| DOTUSDT | 2881 | 9.51 | 22.14 | 42.77 |
| NEARUSDT | 2881 | 6.65 | 13.91 | 55.26 |
| ARBUSDT | 2881 | 7.59 | 15.71 | 40.44 |
| LTCUSDT | 2881 | 7.15 | 12.71 | 26.77 |

## Accese de rețea problematice (fapte verificate)

- Niciun 403/451/eroare de rețea înregistrat în această rulare.

## Limitări

- **Fapt:** barele vin din spot (mirror Binance), execuția presupusă pe perp MEXC; paritatea de mai sus e măsurată doar pe ultimele 30 de zile — pe restul perioadei e presupunere.
- **Fapt:** istoricul de funding MEXC e limitat (vezi tabelul); înainte de primul settle funding-ul e ESTIMAT cu rata mediană a simbolului (numărul de trade-uri cu estimare e raportat mai sus).
- **Presupunere:** slippage 0,02%/leg fix pentru toate simbolurile (spread istoric indisponibil); pe altcoins ilichide (ARB, NEAR, DOT) poate fi subestimat.
- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu (corelația între altcoins nu e modelată; clusterele pe zi o acoperă parțial).
- Interpretările din docstring-uri (armare după breakout, `range_invalid`, `tp1_behind_entry`, SL la entry aplicat de la bara următoare, granițe înghețate la bara de sweep) sunt alegeri ale implementării, nu ale brief-ului.
- Modulele v2 și codul PB2 au fost reutilizate fără modificări de comportament.

## Verdict față de porți (varianta principală)

1. expectancy>0 și CI95 cluster-zi jos>0: **EȘUAT** (media -0.269, CI jos -0.417)
2. efect observat > MDE: **EȘUAT** (MDE_R la n=674: 0.178; n necesar pentru +0,15R: 955)
3. n ≥ 100 trade-uri OOS: **TRECUT** (n=674)

**Verdict final: SUB-POWERED.**

**Observație (nu modifică verdictul, scrisă pe regula pre-înregistrată):** verdictul oficial rămâne SUB-POWERED pentru că n < n necesar. Totuși CI95 al expectancy-ului OOS e în întregime sub zero ([-0.417; -0.121]) — datele resping o expectancy pozitivă, nu doar nu o confirmă. Motivul „sub-powered” e cerința de a detecta +0,15R, nu lipsa de informație asupra semnului.

