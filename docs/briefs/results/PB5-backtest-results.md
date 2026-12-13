# PB5-backtest — rezultate

## Rezumat

**Verdict varianta principală: SUB-POWERED.** Proiecția din etapa MDE (înghețată înainte de OOS): 192.0 trade-uri OOS așteptate vs 379 necesare (n necesar pentru +0,15R: 379, σ=1.04R, bloc antrenare). Rezultat OOS agregat: n=131 trade-uri, expectancy net -0.221 R, CI95 cluster-robust pe zi [-0.433; -0.008] (94 zile-clustere); la n=131 efectul minim detectabil e 0.255 R. Fapt de interpretat: 2569 din 2668 settle-uri „≥95%” (toate simbolurile, toată fereastra) stau pe o rată saturată (baza 0,0001), nu pe un extrem real; vezi diagnosticul de saturare. Varianta (a) cu OI: NERULABILĂ pe date (acoperire OI ≥80% la 0 din 12 simboluri; poartă: ≥8). Variante declarate în proiect: 12 (PB2–PB5 câte 3); verdictul oficial e al variantei principale.

## Acoperirea datelor (măsurată ÎNAINTE de cifrele OOS)

### Funding real MEXC (fapt măsurat, per simbol)

Doar settle-uri reale intră în percentilă, semnal și taxare. Eligibil = ≥ 540 + 1080 settle-uri reale (540 încălzire + 12 luni × 30 zile × 3/zi; interpretare a brief-ului, scrisă înainte de rezultate). Start = al 541-lea settle real (primul settle + 540 de settle-uri); end = începutul zilei UTC a rulării.

| simbol | settle-uri reale | primul settle (UTC) | ultimul settle (UTC) | start evaluare (UTC) | end (UTC) | zile evaluare | eligibil |
|---|---|---|---|---|---|---|---|
| BTCUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| ETHUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| SOLUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| DOGEUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| XRPUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| ADAUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| LINKUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| AVAXUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| DOTUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| NEARUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| ARBUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |
| LTCUSDT | 1620 | 2025-06-21 16:00 | 2026-12-13 08:00 | 2025-12-18 16:00 | 2026-12-13 00:00 | 359.3 | da |

Fereastra de evaluare comună: 2025-12-18 16:00 → 2026-12-13 00:00 UTC (359.3 zile). Simboluri eligibile: 12 din 12.

### Diagnostic de saturare a percentilei de funding (fapt măsurat, descriptiv; nu schimbă definiția din brief)

Percentila e fracția ratelor ≤ curentă (brief). O rată aflată pe un mod repetat (ex. baza 0,0001) primește percentilă mare fără a fi un extrem real. „Saturat” = rata curentă apare de ≥27 ori (≥5%) în fereastra de 540.

| simbol | settle-uri cu percentilă | ≥95% | din care saturate | ≤5% | din care saturate | modul cel mai frecvent (rată; % din settle-uri) |
|---|---|---|---|---|---|---|
| BTCUSDT | 1080 | 110 | 68 | 74 | 0 | 0.000100; 12.6% |
| ETHUSDT | 1080 | 68 | 34 | 57 | 0 | 0.000100; 10.1% |
| SOLUSDT | 1080 | 168 | 168 | 53 | 0 | 0.000100; 18.3% |
| DOGEUSDT | 1080 | 220 | 220 | 47 | 0 | 0.000100; 17.0% |
| XRPUSDT | 1080 | 141 | 119 | 51 | 0 | 0.000100; 11.2% |
| ADAUSDT | 1080 | 305 | 305 | 72 | 0 | 0.000100; 33.6% |
| LINKUSDT | 1080 | 287 | 287 | 40 | 0 | 0.000100; 32.9% |
| AVAXUSDT | 1080 | 227 | 227 | 29 | 0 | 0.000100; 27.1% |
| DOTUSDT | 1080 | 294 | 294 | 64 | 0 | 0.000100; 31.1% |
| NEARUSDT | 1080 | 406 | 405 | 27 | 0 | 0.000100; 40.3% |
| ARBUSDT | 1080 | 270 | 270 | 42 | 0 | 0.000100; 29.8% |
| LTCUSDT | 1080 | 172 | 172 | 59 | 0 | 0.000100; 21.6% |

### Open interest (varianta (a)) — acoperire istorică măsurată

Sondă: o încercare per simbol per sursă (Binance `openInterestHist` zilnic; MEXC `ticker`/holdVol). Poartă (brief §2): acoperire ≥80% din zilele perioadei la ≥8 simboluri; altfel varianta (a) = „nerulabilă pe date”, fără proxy-uri.

| simbol | Binance OI hist: status | zile OI în perioadă | MEXC ticker: status | MEXC = doar snapshot curent | acoperire |
|---|---|---|---|---|---|
| BTCUSDT | exc | 0 | 200 | True | 0.0% |
| ETHUSDT | exc | 0 | 200 | True | 0.0% |
| SOLUSDT | exc | 0 | 200 | True | 0.0% |
| DOGEUSDT | exc | 0 | 200 | True | 0.0% |
| XRPUSDT | exc | 0 | 200 | True | 0.0% |
| ADAUSDT | exc | 0 | 200 | True | 0.0% |
| LINKUSDT | exc | 0 | 200 | True | 0.0% |
| AVAXUSDT | exc | 0 | 200 | True | 0.0% |
| DOTUSDT | exc | 0 | 200 | True | 0.0% |
| NEARUSDT | exc | 0 | 200 | True | 0.0% |
| ARBUSDT | exc | 0 | 200 | True | 0.0% |
| LTCUSDT | exc | 0 | 200 | True | 0.0% |

**Poarta OI: ESUATĂ** — 0 simboluri cu acoperire ≥80% (necesar 8). Varianta (a) **nu a rulat** (nerulabilă pe date); nu s-a folosit nicio aproximare/proxy. Ea rămâne în contorul cumulativ declarat (12).

## Metodă

- Simboluri (12, fixe): BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT, NEARUSDT, ARBUSDT, LTCUSDT. Bare: binance_spot (`src` per simbol mai jos); 75 zile de încălzire pentru ATR/pivoturi (nefolosite pentru semnale).

| simbol | src M15 | src 4h | bare M15 | amprentă M15 | amprentă 4h | settle-uri funding (≤ end) |
|---|---|---|---|---|---|---|
| BTCUSDT | binance_spot | binance_spot | 41697 | 42ca2bf38760884c | 82033c573accbc4d | 1619 |
| ETHUSDT | binance_spot | binance_spot | 41697 | 34bec42f1ac479dd | 4d9c694b6c9f892f | 1619 |
| SOLUSDT | binance_spot | binance_spot | 41697 | cf6cb0016c0400ae | d78f93b1b373cf9b | 1619 |
| DOGEUSDT | binance_spot | binance_spot | 41697 | 33a7903a02482af0 | 4f293d6b7b91e12e | 1619 |
| XRPUSDT | binance_spot | binance_spot | 41697 | 7c6238e90f93e977 | 940a6911cdde0b46 | 1619 |
| ADAUSDT | binance_spot | binance_spot | 41697 | c1fc1a5e5fffc9d3 | ae055ea6d231c961 | 1619 |
| LINKUSDT | binance_spot | binance_spot | 41697 | 7685cf357d6370e5 | 15762207e318a8f2 | 1619 |
| AVAXUSDT | binance_spot | binance_spot | 41697 | 3b2ca950a7461621 | 1f1b55511e7c2e45 | 1619 |
| DOTUSDT | binance_spot | binance_spot | 41697 | 048b6956d5488f9a | b9f9d5a0782f2546 | 1619 |
| NEARUSDT | binance_spot | binance_spot | 41697 | 75a0a08437b7a9a7 | 7ebc78b9846fe761 | 1619 |
| ARBUSDT | binance_spot | binance_spot | 41697 | 0ac0bfb25ca5c5f5 | 3d0fc2c27951dfce | 1619 |
| LTCUSDT | binance_spot | binance_spot | 41697 | b6470a0a461764f5 | 7770efd20b42ef6f | 1619 |

- Comandă: `python3 -m backtests.pb5.run --stage mde` apoi `--stage oos` (vezi `backtests/pb5/README.md`).
- Parametri înghețați: percentila pe 540 settle-uri reale (rang cauzal, ≤ curentă), intrare ≥95%/≤5%, ieșire <90%/>10% la 3 settle-uri consecutive, pivoturi 4h k=3, sweep ≥0,05%, reclaim ≤2 bare, stop = extrem sweep ± 0,1×ATR(14,M15), stop minim 0,15%, TP1 1R (50%) + SL la entry, TP2 3R, time-stop 48 bare, poartă cost 0,25R. Interpretările alese sunt în docstring-urile `backtests/pb5/signals.py`, `sim.py` și `data.py`.
- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix, funding −dir·Σrate(settle ∈ (entry, exit])/slPct, doar real.
- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ și proiecția de frecvență), blocurile 2–5 = 4 fold-uri OOS. Purge pe trade-uri care traversează o graniță, embargo 1 zi. Excluse (principală): 0 purge, 3 embargo; trade-uri excluse pentru funding în afara acoperirii reale: 0.

## MDE și proiecție de eșantion (înghețate în `PB5-mde.json`, înainte de cifrele OOS)

n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Proiecție = rata de trade-uri/zi din antrenare (toate simbolurile) × zilele OOS (287); antrenare = 72 zile. Proiecția nu scade purge/embargo.

| variantă | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar pt. verdict (max cu 100) | rată/zi | proiecție OOS | proiecția trece? |
|---|---|---|---|---|---|---|---|---|
| main | 48 | 1.042 | bloc antrenare | 379 | 379 | 0.6679 | 192.0 | NU (sub-powered așteptat) |
| b_p90 | 64 | 1.070 | bloc antrenare | 400 | 400 | 0.8905 | 256.0 | NU (sub-powered așteptat) |

Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, n necesar); altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.

## Cifre OOS

### Varianta principală — agregat și per fold

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 131 | -0.221 | [-0.433; -0.008] | 0.65 | 46.6% | 30.85 |
| fold 1 (2026-02-28 → 2026-05-11) | 39 | -0.213 | [-0.619; 0.193] | 0.68 | 43.6% | 10.41 |
| fold 2 (2026-05-11 → 2026-07-22) | 23 | -0.103 | [-0.689; 0.482] | 0.82 | 52.2% | 8.06 |
| fold 3 (2026-07-22 → 2026-10-02) | 31 | -0.072 | [-0.601; 0.457] | 0.85 | 58.1% | 6.33 |
| fold 4 (2026-10-02 → 2026-12-13) | 38 | -0.422 | [-0.771; -0.073] | 0.43 | 36.8% | 17.32 |

### Per simbol (OOS agregat, varianta principală)

| simbol | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT | 9 | 0.277 | [-0.664; 1.217] | 1.69 | 66.7% | 1.27 |
| ETHUSDT | 3 | -1.233 | [-1.272; -1.193] | 0.00 | 0.0% | 3.70 |
| SOLUSDT | 6 | -0.453 | [-1.312; 0.407] | 0.25 | 50.0% | 3.60 |
| DOGEUSDT | 14 | 0.355 | [-0.242; 0.951] | 2.40 | 78.6% | 2.11 |
| XRPUSDT | 5 | -0.930 | [-1.744; -0.116] | 0.05 | 20.0% | 4.65 |
| ADAUSDT | 9 | -0.300 | [-1.156; 0.556] | 0.54 | 44.4% | 4.39 |
| LINKUSDT | 13 | 0.311 | [-0.337; 0.960] | 2.11 | 76.9% | 2.44 |
| AVAXUSDT | 12 | 0.333 | [-0.441; 1.108] | 1.87 | 66.7% | 2.29 |
| DOTUSDT | 17 | -0.555 | [-1.115; 0.006] | 0.33 | 29.4% | 13.21 |
| NEARUSDT | 21 | -0.688 | [-1.194; -0.181] | 0.29 | 19.0% | 15.75 |
| ARBUSDT | 18 | -0.374 | [-0.928; 0.179] | 0.48 | 38.9% | 8.84 |
| LTCUSDT | 4 | -0.021 | [-2.336; 2.294] | 0.97 | 50.0% | 2.47 |

### Per direcție de aglomerare (OOS, varianta principală)

| aglomerare | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| long aglomerat → short | 93 | -0.266 | [-0.527; -0.005] | 0.60 | 44.1% | 28.97 |
| short aglomerat → long | 38 | -0.112 | [-0.536; 0.313] | 0.80 | 52.6% | 6.25 |

### Defalcare EXPLORATORIE post-hoc după saturarea percentilei (nu intră în verdict, nu e variantă; saturat = ≥27 egalități în fereastră)

| subset | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| long aglomerat, saturat | 56 | -0.304 | [-0.593; -0.014] | 0.54 | 44.6% | 20.61 |
| long aglomerat, nesaturat | 37 | -0.208 | [-0.721; 0.305] | 0.69 | 43.2% | 10.38 |
| short aglomerat, saturat | 2 | -1.187 | [-2.281; -0.093] | 0.00 | 0.0% | 2.37 |
| short aglomerat, nesaturat | 36 | -0.052 | [-0.478; 0.374] | 0.90 | 55.6% | 6.25 |

### Variante (declarate: 2 + contor cumulativ 12; (a) OI: nerulabilă pe date)

| variantă | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| main: varianta principală (funding ≥95% / ≤5%) | 131 | -0.221 | [-0.433; -0.008] | 0.65 | 46.6% | 30.85 |
| b_p90: (b) praguri mai largi: percentila ≥90% / ≤10% | 161 | -0.286 | [-0.480; -0.092] | 0.57 | 44.1% | 47.49 |
| a_oi: (a) + confirmare OI în creștere 24h | — | — | — | — | — | — |

| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) | proiecție vs n OOS |
|---|---|---|---|---|---|---|
| main | SUB-POWERED | eșuează | eșuează | trece | 0.255 | 192.0 vs 131 |
| b_p90 | SUB-POWERED | eșuează | eșuează | trece | 0.236 | 256.0 vs 161 |

## Costuri (OOS, varianta principală, medie per trade în R)

- R brut: -0.040; fees: −0.131; slippage: −0.052; funding: 0.002 (semn + = încasat); R net: -0.221.
- Trade-uri OOS cu funding ESTIMAT (nu real): 0 din 131 (așteptat 0).
- long aglomerat (fade short): n=93, funding mediu 0.003 R/trade.
- short aglomerat (fade long): n=38, funding mediu 0.001 R/trade.

## Conversie episod → trigger → trade și suprimări (OOS, jurnal complet)

Episod de aglomerare → sweep (setup) → reclaim → tranzacționat. `breakout`, `no_reclaim`, `episode_ended` invalidează trigger-ul curent, episodul rămâne activ (nu se consumă); un reclaim consumă episodul chiar dacă o poartă îl suprimă.

| variantă | episoade (start OOS) | cu ≥1 sweep | cu reclaim | sweep-uri | breakout | no_reclaim | episode_ended | reclaim-uri | tranzacționate (înainte de purge/embargo) |
|---|---|---|---|---|---|---|---|---|---|
| main | 752 | 387 | 299 | 651 | 348 | 2 | 1 | 300 | 134 |
| b_p90 | 918 | 481 | 370 | 806 | 431 | 2 | 1 | 372 | 165 |

### Suprimări per poartă (varianta principală; 651 trigger-e OOS)

| motiv | rânduri | % din trigger-e |
|---|---|---|
| breakout | 348 | 53.5% |
| no_reclaim | 2 | 0.3% |
| episode_ended | 1 | 0.2% |
| stop_too_tight | 5 | 0.8% |
| cost | 166 | 25.5% |

### Distribuția percentilei de funding la entry (OOS, varianta principală; extremitate: pct pentru long aglomerat, 1−pct pentru short aglomerat)

| bandă | trade-uri |
|---|---|
| [0.00; 0.90) (episod activ, percentila curentă a ieșit din bandă) | 52 |
| [0.90; 0.95) | 4 |
| [0.95; 0.97) | 8 |
| [0.97; 0.99) | 8 |
| [0.99; 1.00] | 59 |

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

- **Fapt:** istoricul real de funding MEXC e de 1620 de settle-uri/simbol (≈540 de zile): după 540 de încălzire rămân ≈360 de zile de evaluare (≈72 antrenare + ≈287 OOS). Perioada e mult mai scurtă decât la PB2–PB4 (36 de luni) și acoperă un singur regim de piață; verdictul nu se extinde dincolo de el.
- **Interpretare:** „12 luni de evaluare” = 360 de zile (1080 settle-uri); cu luni calendaristice (365 de zile) niciun simbol n-ar fi eligibil (1620 < 1635). Interpretarea e scrisă înainte de rezultate și semnalată în PR.
- **Fapt:** barele vin din spot (mirror Binance), execuția presupusă pe perp MEXC; paritatea e măsurată doar pe ultimele 30 de zile — pe restul perioadei e presupunere.
- **Presupunere:** slippage 0,02%/leg fix pentru toate simbolurile (poate fi subestimat pe altcoins ilichide la sweep-uri cu aglomerare, unde lichidările lărgesc spread-ul).
- **Fapt:** funding-ul e identic ca ciclu (8h) la toate cele 12 simboluri în datele descărcate; simbolurile sunt puternic corelate (aglomerarea funding apare simultan pe mai multe), iar clusterele pe zi acoperă doar parțial această corelație.
- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu.
- Armarea sweep-ului (dezarmare la close dincolo de nivel, urmărită pe toate barele) e o strângere față de PB3, declarată în `signals.py`.
- Modulele v2 și codul PB2–PB4 au fost reutilizate fără modificări de comportament.

## Verdict față de porți (varianta principală)

1. expectancy>0 și CI95 cluster-zi jos>0: **EȘUAT** (media -0.221, CI jos -0.433)
2. efect observat > MDE: **EȘUAT** (MDE_R la n=131: 0.255; n necesar pentru +0,15R: 379)
3. n ≥ 100 trade-uri OOS: **TRECUT** (n=131)

**Verdict final: SUB-POWERED.**

**Observație (nu modifică verdictul, scrisă pe regula pre-înregistrată):** CI95 al expectancy-ului OOS e în întregime sub zero ([-0.433; -0.008]) — datele resping o expectancy pozitivă, nu doar nu o confirmă. Verdictul formal rămâne cel de mai sus.

