# PB2b-backtest — rezultate

## Rezumat

**Verdict varianta principală: SUB-POWERED.** Proiecția din etapa MDE (înghețată înainte de OOS): 144 trade-uri OOS așteptate vs 272 necesare. Rezultat OOS agregat: n=51 trade-uri, expectancy net 0.283 R, CI95 cluster-robust pe zi [-0.047; 0.614] (32 zile-clustere). MDE: 272 trade-uri pentru +0,15R (σ=0.88R); la n=51 efectul minim detectabil e 0.346 R. Variante încercate în proiect: 18 (PB2b: 3); verdictul oficial e al variantei principale, rafinările (a)/(b) sunt raportate separat.

## Metodă

- Simboluri (12, fixe): BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT, NEARUSDT, ARBUSDT, LTCUSDT. Perioadă evaluată: 2023-12-13 00:00 → 2026-12-13 00:00 UTC (36 luni) + 75 zile de încălzire înainte (nefolosite pentru semnale).
- Sursa barelor (`src`), amprente sha256 scurte și acoperirea funding-ului per simbol:

| simbol | src M15 | src 4h | bare M15 | amprentă M15 | amprentă 4h | settle-uri funding MEXC | primul settle |
|---|---|---|---|---|---|---|---|
| BTCUSDT | binance_spot | binance_spot | 112417 | 92606fb0d36622da | 2602b998216e4065 | 1618 | 2025-06-22 |
| ETHUSDT | binance_spot | binance_spot | 112417 | d8b31a46089be7e1 | 7950caaee6cea8a9 | 1618 | 2025-06-22 |
| SOLUSDT | binance_spot | binance_spot | 112417 | 2be6aa80c7c59ffc | b628959cb7520fef | 1618 | 2025-06-22 |
| DOGEUSDT | binance_spot | binance_spot | 112417 | 2805f5b2e90e3415 | e3e281e8fc7d27ea | 1618 | 2025-06-22 |
| XRPUSDT | binance_spot | binance_spot | 112417 | 291e3097100c0cac | 10a7ff8a7bb80524 | 1618 | 2025-06-22 |
| ADAUSDT | binance_spot | binance_spot | 112417 | 31cbbb7374143d82 | 5985fc3ebd498ad6 | 1618 | 2025-06-22 |
| LINKUSDT | binance_spot | binance_spot | 112417 | 6a1459b3a2bf71b0 | 2067f7a22c03cc47 | 1618 | 2025-06-22 |
| AVAXUSDT | binance_spot | binance_spot | 112417 | e6221ed17c43bab3 | 4d461b05dd063779 | 1618 | 2025-06-22 |
| DOTUSDT | binance_spot | binance_spot | 112417 | 5a7e34c2b748d63d | c5a4a4594a297c96 | 1618 | 2025-06-22 |
| NEARUSDT | binance_spot | binance_spot | 112417 | d7a72fd637110700 | bc5c29dc2bda3d10 | 1618 | 2025-06-22 |
| ARBUSDT | binance_spot | binance_spot | 112417 | 8b3e97ecd42c6a52 | d11d9a3e3d4933cb | 1618 | 2025-06-22 |
| LTCUSDT | binance_spot | binance_spot | 112417 | 5a56face51dd122c | 755720337ebf13bf | 1618 | 2025-06-22 |

- Comandă: `python3 -m backtests.pb2b.run --stage mde` apoi `--stage oos` (vezi `backtests/pb2b/README.md`).
- Reguli: brief §3 integral, înghețate din PB2 (`backtests/pb2/signals.py`, `backtests/pb2/sim.py`): k=3, Fib 0,618/0,786, EMA21, CVD 12 bare, entry open M15 următor, stop la extrema pullback-ului fără buffer, TP1 1,5R (50%), TP2 pool/3R, time-stop 24 bare, poartă cost 0,25R, SL-first worst-case. Schimbat față de PB2 doar: univers, perioadă, etapa MDE.
- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix, funding −dir·Σrate/slPct (real MEXC unde istoricul acoperă intrarea, altfel estimare cu rata mediană a simbolului — marcată; convenția PB3–PB6).
- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ și proiecția de frecvență, nimic retunat), blocurile 2–5 = 4 fold-uri OOS. Purge pe trade-uri care traversează o graniță, embargo 1 zi. Excluse (varianta principală): 0 purge, 0 embargo. Etapa `mde` a rulat pe date tăiate mecanic la granița antrenare/OOS.

## MDE și proiecție de eșantion (înghețate în `PB2b-mde.json`, înainte de cifrele OOS)

n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Proiecție = rata de trade-uri/zi din antrenare (toate simbolurile) × zilele OOS (877); antrenare = 219 zile. Proiecția nu scade purge/embargo (efect mic).

| variantă | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar pt. verdict (max cu 100) | rată/zi | proiecție OOS | proiecția trece? |
|---|---|---|---|---|---|---|---|---|
| main | 36 | 0.883 | bloc antrenare | 272 | 272 | 0.164 | 144 | NU (sub-powered așteptat) |
| a_bos_only | 34 | 0.750 | bloc antrenare | 197 | 197 | 0.155 | 136 | NU (sub-powered așteptat) |
| b_cvd6 | 41 | 0.855 | bloc antrenare | 255 | 255 | 0.187 | 164 | NU (sub-powered așteptat) |

Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, n necesar); altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.

## Cifre OOS

### Varianta principală — agregat și per fold

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 51 | 0.283 | [-0.047; 0.614] | 1.87 | 47.1% | 5.57 |
| fold 1 (2024-07-19 → 2025-02-23) | 26 | 0.344 | [-0.021; 0.709] | 1.97 | 46.2% | 1.76 |
| fold 2 (2025-02-23 → 2025-09-30) | 6 | -0.329 | [-1.084; 0.427] | 0.23 | 33.3% | 2.06 |
| fold 3 (2025-09-30 → 2026-05-07) | 1 | 0.158 | [—; —] | ∞ | 100.0% | 0.00 |
| fold 4 (2026-05-07 → 2026-12-13) | 18 | 0.406 | [-0.428; 1.241] | 2.50 | 50.0% | 2.86 |

### Per simbol (OOS agregat, varianta principală)

| simbol | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT | 6 | 0.271 | [-0.858; 1.400] | 2.11 | 50.0% | 1.46 |
| ETHUSDT | 3 | 0.739 | [-8.743; 10.221] | 37.09 | 66.7% | 0.06 |
| SOLUSDT | 2 | -1.047 | [-1.137; -0.957] | 0.00 | 0.0% | 2.09 |
| DOGEUSDT | 5 | 0.894 | [-0.868; 2.656] | 4.11 | 60.0% | 1.05 |
| XRPUSDT | 8 | 0.597 | [-0.260; 1.454] | 4.70 | 62.5% | 1.13 |
| ADAUSDT | 7 | 0.448 | [-0.788; 1.685] | 2.45 | 42.9% | 1.71 |
| LINKUSDT | 4 | 0.239 | [-1.844; 2.321] | 1.54 | 50.0% | 1.76 |
| AVAXUSDT | 2 | 0.181 | [-5.020; 5.382] | 2.02 | 50.0% | 0.35 |
| DOTUSDT | 5 | -0.087 | [-1.227; 1.052] | 0.78 | 40.0% | 1.34 |
| NEARUSDT | 0 | — | [—; —] | — | — | 0.00 |
| ARBUSDT | 5 | -0.222 | [-1.662; 1.218] | 0.61 | 20.0% | 2.88 |
| LTCUSDT | 4 | 0.136 | [-2.481; 2.754] | 1.47 | 50.0% | 1.16 |

### BOS vs CHoCH (descriptiv, în afara verdictului; OOS, varianta principală)

| tip | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BOS | 20 | 0.313 | [-0.378; 1.004] | 1.82 | 45.0% | 6.95 |
| CHoCH | 31 | 0.264 | [-0.220; 0.748] | 1.92 | 48.4% | 3.72 |

### Variante (fiecare separat; variante PB2b: 3, total proiect: 18)

| variantă | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| main: BOS+CHoCH, CVD 12 bare (varianta principală) | 51 | 0.283 | [-0.047; 0.614] | 1.87 | 47.1% | 5.57 |
| a_bos_only: (a) doar BOS, CVD 12 bare | 41 | 0.090 | [-0.287; 0.467] | 1.25 | 39.0% | 9.71 |
| b_cvd6: (b) BOS+CHoCH, CVD 6 bare | 53 | 0.297 | [-0.088; 0.682] | 1.94 | 52.8% | 3.32 |

| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) | proiecție vs n OOS |
|---|---|---|---|---|---|---|
| main | SUB-POWERED | eșuează | eșuează | eșuează | 0.346 | 144 vs 51 |
| a_bos_only | SUB-POWERED | eșuează | eșuează | eșuează | 0.328 | 136 vs 41 |
| b_cvd6 | SUB-POWERED | eșuează | eșuează | eșuează | 0.329 | 164 vs 53 |

## Suprimări (jurnal orb complet — `PB2b-signal-log.csv`)

Motivele nu sunt exclusive (un semnal poate avea mai multe). Numărate pe semnalele din fereastra OOS.

| variantă | semnale | tranzacționate | regime | cvd_missing | cvd_contra | cost | open_trade | invalid_risk | no_entry_bar | unresolved_end |
|---|---|---|---|---|---|---|---|---|---|---|
| main | 96 | 51 | 12 | 0 | 29 | 0 | 11 | 0 | 0 | 0 |
| a_bos_only | 62 | 41 | 7 | 0 | 10 | 0 | 5 | 0 | 0 | 0 |
| b_cvd6 | 96 | 53 | 12 | 0 | 30 | 0 | 11 | 0 | 0 | 0 |

## Costuri (OOS, varianta principală, medie per trade în R)

- R brut: 0.330; fees: −0.032; slippage: −0.013; funding: -0.001 (semn + = încasat); R net: 0.283.
- σ observat al R net OOS: 1.13 (față de σ=0.88 din antrenare, folosit pentru MDE).
- Trade-uri OOS cu funding ESTIMAT (nu real): 29 din 51.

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

- Niciun 403/451/eroare de rețea înregistrat în această rulare (cache-ul poate ascunde accesele din etapa mde).

## Limitări

- **Fapt:** barele vin din spot (mirror Binance), execuția presupusă pe perp MEXC; paritatea de mai sus e măsurată doar pe ultimele 30 de zile — pe restul perioadei e presupunere.
- **Fapt:** istoricul de funding MEXC e limitat (vezi tabelul, coloana „primul settle”); înainte de el funding-ul e ESTIMAT cu rata mediană a simbolului (numărul de trade-uri cu estimare e raportat mai sus).
- **Presupunere:** slippage 0,02%/leg fix pentru toate simbolurile; pe altcoins ilichide (ARB, NEAR, DOT) poate fi subestimat.
- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu (corelația între altcoins nu e modelată; clusterele pe zi o acoperă parțial).
- Impulsul/pullback-ul nu au expirare în timp (regulă PB2 înghețată); nivelurile de lichiditate se calculează pe fereastră de 400 bare M15.
- Modificare tehnică față de codul PB2: `sim.resolve_trade/run_symbol` primesc un parametru opțional `funding_fn` (implicit comportamentul PB2 neschimbat) ca să se aplice convenția de funding PB3–PB6; detectorul (`signals.py`) e neatins.

## Proiecție vs realizat (varianta principală)

- Proiecția înghețată: 144 trade-uri OOS; realizat: 51 (0.35× din proiecție). Trade-uri per fold OOS: 26, 6, 1, 18.
- **Fapt:** frecvența din antrenare nu s-a menținut în OOS (rata de trade-uri variază mult între fold-uri). Cauza nu e testată aici; orice explicație e presupunere.

## Verdict față de porți (varianta principală)

1. expectancy>0 și CI95 cluster-zi jos>0: **EȘUAT** (media 0.283, CI jos -0.047)
2. efect observat > MDE: **EȘUAT** (MDE_R la n=51: 0.346; n necesar pentru +0,15R: 272)
3. n ≥ 100 trade-uri OOS: **EȘUAT** (n=51)

**Verdict final: SUB-POWERED.**

Conform §6: un verdict sub-powered la PB2b închide familia PB2 (fără a treia încercare pe aceleași reguli).

