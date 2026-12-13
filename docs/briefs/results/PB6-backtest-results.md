# PB6-backtest — rezultate

## Rezumat

**Verdict varianta principală: RESPINS.** Proiecția din etapa MDE (înghețată înainte de OOS): 1448.0 trade-uri OOS așteptate vs 1288 necesare. Rezultat OOS agregat: n=1441 trade-uri, expectancy net 0.182 R, CI95 cluster-robust pe zi [-0.030; 0.394] (472 zile-clustere). MDE: 1288 trade-uri pentru +0,15R (σ=1.92R); la n=1441 efectul minim detectabil e 0.142 R. Ponderea top-5 trade-uri în rezultat: 44.6% din ΣR (116.89R din 262.11R). Variante încercate în proiect: 15 (PB2–PB5: câte 3; PB6: 3); verdictul oficial e al variantei principale, rafinările (a)/(b) sunt raportate separat.

## Metodă

- Simboluri (12, fixe): BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT, NEARUSDT, ARBUSDT, LTCUSDT. Perioadă evaluată: 2023-12-13 00:00 → 2026-12-13 00:00 UTC (36 luni) + 100 de zile de încălzire înainte (≈600 bare 4h; brief cere ≥220; nefolosite pentru semnale).
- Sursa barelor (`src`), amprentă sha256 scurtă și acoperirea funding-ului per simbol:

| simbol | src 4h | bare 4h | amprentă 4h | settle-uri funding MEXC | primul settle |
|---|---|---|---|---|---|
| BTCUSDT | binance_spot | 7176 | a0890694a705d23c | 1620 | 2025-06-21 |
| ETHUSDT | binance_spot | 7176 | ebcb845c724bc994 | 1620 | 2025-06-21 |
| SOLUSDT | binance_spot | 7176 | 421a75eb57bc087b | 1620 | 2025-06-21 |
| DOGEUSDT | binance_spot | 7176 | 9015532697db2d63 | 1620 | 2025-06-21 |
| XRPUSDT | binance_spot | 7176 | c3ad5fe07a882e93 | 1620 | 2025-06-21 |
| ADAUSDT | binance_spot | 7176 | 06e48f41aae88b78 | 1620 | 2025-06-21 |
| LINKUSDT | binance_spot | 7176 | 81244d480507a113 | 1620 | 2025-06-21 |
| AVAXUSDT | binance_spot | 7176 | 8e4f7fa41a9cde90 | 1620 | 2025-06-21 |
| DOTUSDT | binance_spot | 7176 | b4d4b1f8ff1f5763 | 1620 | 2025-06-21 |
| NEARUSDT | binance_spot | 7176 | 36ccdac9ffb9d86b | 1620 | 2025-06-21 |
| ARBUSDT | binance_spot | 7176 | a26398719a9b8d28 | 1620 | 2025-06-21 |
| LTCUSDT | binance_spot | 7176 | 5160322d4eb7c91d | 1620 | 2025-06-21 |

- Comandă: `python3 -m backtests.pb6.run --stage mde` apoi `--stage oos` (vezi `backtests/pb6/README.md`).
- Reguli: brief §3 integral; interpretările alese sunt în docstring-urile `backtests/pb6/signals.py` și `backtests/pb6/sim.py`. Parametri înghețați: canal intrare 20 / ieșire 10 (pe high/low ale barelor închise i−N…i−1), EMA200 4h cauzală pe close, stop 2×ATR(14,4h) de la entry, stop minim 0,15%, fără TP/time-stop, poartă cost 0,25R. Entry = open bara i+1; stop intrabar câștigă; ieșire pe canal = open bara următoare.
- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix (2 leg-uri), funding −dir·Σrate/slPct pe settle-uri în (entryTs, exitTs] (real MEXC unde istoricul acoperă intrarea, altfel estimare `journal2._funding_r` cu rata mediană a simbolului — marcată). exitTs la ieșire pe stop = închiderea barei (limită superioară).
- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ și proiecția de frecvență, nimic retunat), blocurile 2–5 = 4 fold-uri OOS. Atribuire după entry, purge dacă exit-ul trece o graniță, embargo 1 zi. Excluse (varianta principală): 16 purge, 15 embargo — deținerile lungi fac purge-ul netrivial; trade-urile purge-uite nu intră în nicio cifră.
- Etapa `mde` a rulat pe seria TĂIATĂ la granița antrenare/OOS (nicio bară OOS vizibilă); `PB6-mde.json` e comis înainte de raportul OOS.

## MDE și proiecție de eșantion (înghețate în `PB6-mde.json`, înainte de cifrele OOS)

n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Proiecție = rata de trade-uri/zi din antrenare (toate simbolurile) × zilele OOS (877); antrenare = 219 zile. Proiecția nu scade purge/embargo.

| variantă | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar pt. verdict (max cu 100) | rată/zi | proiecție OOS | proiecția trece? |
|---|---|---|---|---|---|---|---|---|
| main | 362 | 1.921 | bloc antrenare | 1288 | 1288 | 1.6515 | 1448.0 | da |
| a_noema | 451 | 1.802 | bloc antrenare | 1133 | 1133 | 2.0575 | 1804.0 | da |
| b_55_20 | 220 | 2.902 | bloc antrenare | 2939 | 2939 | 1.0036 | 880.0 | NU (sub-powered așteptat) |

Proiecție vs realizat (varianta principală): 1448.0 proiectate vs 1441 realizate (n necesar 1288).

Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, n necesar); altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.

## Cifre OOS

### Varianta principală — agregat și per fold

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 1441 | 0.182 | [-0.030; 0.394] | 1.33 | 33.4% | 118.50 |
| fold 1 (2024-07-19 → 2025-02-23) | 359 | 0.404 | [-0.105; 0.913] | 1.85 | 39.6% | 22.76 |
| fold 2 (2025-02-23 → 2025-09-30) | 373 | 0.043 | [-0.320; 0.406] | 1.08 | 34.3% | 57.16 |
| fold 3 (2025-09-30 → 2026-05-07) | 353 | -0.078 | [-0.406; 0.250] | 0.87 | 29.5% | 104.75 |
| fold 4 (2026-05-07 → 2026-12-13) | 356 | 0.361 | [-0.118; 0.841] | 1.61 | 30.1% | 54.90 |

### Per simbol (OOS agregat, varianta principală)

| simbol | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT | 118 | 0.149 | [-0.289; 0.587] | 1.25 | 28.0% | 12.85 |
| ETHUSDT | 111 | 0.471 | [-0.112; 1.054] | 1.83 | 33.3% | 10.79 |
| SOLUSDT | 128 | 0.020 | [-0.339; 0.378] | 1.04 | 32.8% | 18.60 |
| DOGEUSDT | 113 | 0.278 | [-0.140; 0.695] | 1.50 | 31.0% | 11.96 |
| XRPUSDT | 121 | 0.515 | [-0.366; 1.396] | 1.87 | 27.3% | 12.57 |
| ADAUSDT | 122 | 0.124 | [-0.200; 0.448] | 1.24 | 34.4% | 15.07 |
| LINKUSDT | 132 | 0.019 | [-0.344; 0.383] | 1.03 | 28.8% | 20.84 |
| AVAXUSDT | 124 | 0.062 | [-0.250; 0.374] | 1.11 | 33.1% | 16.71 |
| DOTUSDT | 120 | 0.049 | [-0.212; 0.309] | 1.09 | 36.7% | 11.06 |
| NEARUSDT | 121 | 0.185 | [-0.143; 0.512] | 1.38 | 38.8% | 7.02 |
| ARBUSDT | 102 | 0.454 | [0.078; 0.830] | 1.98 | 44.1% | 8.46 |
| LTCUSDT | 129 | -0.029 | [-0.293; 0.236] | 0.95 | 34.1% | 24.43 |

### Variante (fiecare separat; variante PB6: 3, total proiect: 15)

| variantă | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| main: varianta principală (canale 20/10, filtru EMA200) | 1441 | 0.182 | [-0.030; 0.394] | 1.33 | 33.4% | 118.50 |
| a_noema: (a) fără filtru EMA200 (canale 20/10) | 1859 | 0.071 | [-0.114; 0.256] | 1.12 | 31.0% | 147.26 |
| b_55_20: (b) canale 55/20 cu filtru EMA200 | 882 | 0.232 | [-0.124; 0.587] | 1.37 | 32.1% | 80.99 |

| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) | proiecție vs n OOS | top-5 în ΣR |
|---|---|---|---|---|---|---|---|
| main | RESPINS | eșuează | trece | trece | 0.142 | 1448.0 vs 1441 | 44.6% |
| a_noema | RESPINS | eșuează | eșuează | trece | 0.117 | 1804.0 vs 1859 | 88.6% |
| b_55_20 | SUB-POWERED | eșuează | eșuează | trece | 0.274 | 880.0 vs 882 | 72.3% |

## Distribuția R și concentrarea (OOS, varianta principală)

Trend-following trăiește din coada dreaptă; aici se vede explicit cât din rezultat vine din câteva trade-uri.

- **Ponderea top-5 trade-uri în ΣR: 44.6% din ΣR (116.89R din 262.11R).**
- Expectancy fără top-5: 0.101 R (pe 1436 trade-uri); cu top-5: 0.182 R.
- Top-5 trade-uri: 3 zile calendaristice de intrare distincte, 4 simboluri distincte; intrările se întind pe 652 zile (trade-urile din aceeași mișcare de piață nu sunt independente).

Cele mai bune 5 trade-uri:

| simbol | dir | intrare (UTC) | R net | ieșire | zile deținere |
|---|---|---|---|---|---|
| XRPUSDT | long | 2024-11-06 04:00 | 47.32 | CHANNEL | 18.3 |
| ETHUSDT | long | 2026-08-17 04:00 | 20.29 | CHANNEL | 11.7 |
| SOLUSDT | long | 2026-08-17 16:00 | 18.54 | CHANNEL | 13.3 |
| BTCUSDT | long | 2026-08-17 16:00 | 15.88 | CHANNEL | 5.7 |
| XRPUSDT | long | 2026-08-19 16:00 | 14.87 | CHANNEL | 6.3 |

Cele mai proaste 5 trade-uri:

| simbol | dir | intrare (UTC) | R net | ieșire | zile deținere |
|---|---|---|---|---|---|
| BTCUSDT | long | 2026-01-04 04:00 | -1.12 | STOP | 4.2 |
| BTCUSDT | long | 2026-10-11 16:00 | -1.10 | STOP | 1.0 |
| BTCUSDT | long | 2025-07-02 20:00 | -1.10 | STOP | 1.8 |
| BTCUSDT | long | 2025-09-09 08:00 | -1.09 | STOP | 0.3 |
| BTCUSDT | long | 2025-12-29 04:00 | -1.09 | STOP | 0.3 |

- Durata mediană de deținere: 2.83 zile; ieșiri: CHANNEL 868, PERIOD_END 7, STOP 566.
- Poziții închise artificial la sfârșitul perioadei (`period_end`, incluse în metrici): 7 (R net total 1.15).

## Costuri (OOS, varianta principală, medie per trade în R)

- R brut: 0.220; fees: −0.024; slippage: −0.010; funding: -0.004 (semn + = încasat); R net: 0.182.
- Trade-uri OOS cu funding ESTIMAT (nu real): 570 din 1441.

## Suprimări și jurnal de semnale (OOS, jurnal orb complet)

Un rând de jurnal poate avea mai multe motive de suprimare. Jurnalul complet (doar perioada evaluată, antrenare + OOS; încălzirea nu se loghează) e în `PB6-signal-log.csv`; tabelul de mai jos numără doar semnalele OOS.

| variantă | semnale OOS | tranzacționate | ema_filter | position_open | stop_too_tight | cost | no_entry_bar |
|---|---|---|---|---|---|---|---|
| main | 6072 | 1468 | 1357 | 3408 | 0 | 0 | 1 |
| a_noema | 6072 | 1896 | 0 | 4175 | 0 | 0 | 1 |
| b_55_20 | 3246 | 895 | 223 | 2138 | 0 | 0 | 1 |

Notă: semnalele din zona de embargo/purge apar aici (jurnal complet), dar trade-urile lor nu intră în metrici.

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

- **Fapt:** barele vin din spot (mirror Binance), execuția presupusă pe perp MEXC; paritatea de mai sus e măsurată doar pe ultimele 30 de zile — pe restul perioadei e presupunere.
- **Fapt:** istoricul de funding MEXC e limitat (vezi tabelul); înainte de primul settle funding-ul e ESTIMAT cu rata mediană a simbolului (numărul de trade-uri cu estimare e raportat mai sus). La dețineri de zile–săptămâni, funding-ul e costul care contează la PB6.
- **Presupunere:** slippage 0,02%/leg fix pentru toate simbolurile; un breakout 4h pe altcoins ilichide (ARB, NEAR, DOT) poate avea slippage mai mare. Ieșirea pe stop se presupune executată exact la nivelul stopului (fără gap-uri/slippage suplimentar).
- Poarta de cost folosește formula `features.cost_r(2·slip, fee, sl_pct)` (convenția PB3–PB5), care diferă puțin de costul efectiv din R net (fee 2 leg-uri + slippage 2 leg-uri); la stopuri 2×ATR pe 4h poarta nu are efect practic.
- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu (trendurile pe altcoins sunt puternic corelate cu BTC; clusterele pe zi acoperă doar parțial corelația, iar deținerile lungi suprapuse între simboluri nu sunt independente).
- Cu dețineri lungi, purge-ul la graniță elimină trade-uri (vezi numărul); eșantionul efectiv e mai mic decât numărul de semnale tranzacționabile.
- Interpretări de implementare (nu ale brief-ului): canale pe high/low; verificarea ieșirii pe canal și pe bara de intrare; semnalul din bara de ieșire pe canal e `position_open`; exitTs la stop = sfârșitul barei.
- Modulele v2 și codul PB2–PB5 au fost reutilizate fără modificări de comportament.

## Verdict față de porți (varianta principală)

1. expectancy>0 și CI95 cluster-zi jos>0: **EȘUAT** (media 0.182, CI jos -0.030)
2. efect observat > MDE: **TRECUT** (MDE_R la n=1441: 0.142; n necesar pentru +0,15R: 1288)
3. n ≥ 100 trade-uri OOS: **TRECUT** (n=1441)

**Verdict final: RESPINS.**

