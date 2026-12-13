# PB4-backtest — rezultate

## Rezumat

**Verdict varianta principală: RESPINS.** Proiecția din etapa MDE (înghețată înainte de OOS): 348.0 trade-uri OOS așteptate vs 269 necesare. Rezultat OOS agregat: n=393 trade-uri, expectancy net 0.027 R, CI95 cluster-robust pe zi [-0.078; 0.132] (197 zile-clustere). MDE: 269 trade-uri pentru +0,15R (σ=0.88R); la n=393 efectul minim detectabil e 0.124 R. Variante încercate în proiect: 9 (PB2: 3; PB3: 3; PB4: 3); verdictul oficial e al variantei principale, rafinările (a)/(b) sunt raportate separat.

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

- Comandă: `python3 -m backtests.pb4.run --stage mde` apoi `--stage oos` (vezi `backtests/pb4/README.md`).
- Reguli: brief §3 integral; interpretările alese sunt în docstring-urile `backtests/pb4/signals.py` și `backtests/pb4/sim.py`. Parametri înghețați: ATR(14,4h) percentila ≤20% pe 180 bare, ≥6 bare susținut, ADX(14,4h)<25, cutie 12 bare 4h, breakout close ± 0,1×ATR(14,M15), volum ≥1,5× mediana a 48 bare, CVD 12 bare, stop = mijlocul cutiei, stop minim 0,15%, TP1 1,5R (50%) + SL la entry, TP2 3R, time-stop 32 bare M15, poartă cost 0,25R.
- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix, funding −dir·Σrate/slPct (real MEXC unde istoricul acoperă intrarea, altfel estimare `journal2._funding_r` cu rata mediană a simbolului — marcată).
- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ și proiecția de frecvență, nimic retunat), blocurile 2–5 = 4 fold-uri OOS. Purge pe trade-uri care traversează o graniță, embargo 1 zi. Excluse (varianta principală): 0 purge, 7 embargo.

## MDE și proiecție de eșantion (înghețate în `PB4-mde.json`, înainte de cifrele OOS)

n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Proiecție = rata de trade-uri/zi din antrenare (toate simbolurile) × zilele OOS (877); antrenare = 219 zile. Proiecția nu scade purge/embargo (efect mic).

| variantă | n antrenare | σ (R) | sursă σ | n necesar (+0,15R) | n necesar pt. verdict (max cu 100) | rată/zi | proiecție OOS | proiecția trece? |
|---|---|---|---|---|---|---|---|---|
| main | 87 | 0.877 | bloc antrenare | 269 | 269 | 0.3969 | 348.0 | da |
| a_nocvd | 102 | 0.862 | bloc antrenare | 260 | 260 | 0.4653 | 408.0 | da |
| b_p10 | 77 | 0.763 | bloc antrenare | 204 | 204 | 0.3513 | 308.0 | da |

Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, n necesar); altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.

## Cifre OOS

### Varianta principală — agregat și per fold

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 393 | 0.027 | [-0.078; 0.132] | 1.09 | 49.1% | 24.33 |
| fold 1 (2024-07-19 → 2025-02-23) | 90 | 0.098 | [-0.087; 0.284] | 1.42 | 50.0% | 4.77 |
| fold 2 (2025-02-23 → 2025-09-30) | 100 | 0.173 | [-0.008; 0.353] | 1.75 | 56.0% | 3.85 |
| fold 3 (2025-09-30 → 2026-05-07) | 111 | -0.002 | [-0.223; 0.218] | 0.99 | 52.3% | 15.96 |
| fold 4 (2026-05-07 → 2026-12-13) | 92 | -0.165 | [-0.408; 0.078] | 0.61 | 37.0% | 18.20 |

### Per simbol (OOS agregat, varianta principală)

| simbol | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT | 35 | 0.104 | [-0.201; 0.410] | 1.34 | 54.3% | 2.23 |
| ETHUSDT | 36 | 0.025 | [-0.287; 0.337] | 1.07 | 52.8% | 5.84 |
| SOLUSDT | 34 | -0.128 | [-0.428; 0.173] | 0.67 | 32.4% | 7.80 |
| DOGEUSDT | 33 | -0.053 | [-0.345; 0.239] | 0.85 | 45.5% | 6.00 |
| XRPUSDT | 33 | -0.031 | [-0.352; 0.289] | 0.92 | 42.4% | 4.53 |
| ADAUSDT | 36 | -0.018 | [-0.270; 0.233] | 0.94 | 47.2% | 3.83 |
| LINKUSDT | 28 | 0.119 | [-0.176; 0.413] | 1.54 | 50.0% | 1.49 |
| AVAXUSDT | 31 | 0.090 | [-0.154; 0.334] | 1.41 | 58.1% | 2.23 |
| DOTUSDT | 35 | -0.072 | [-0.289; 0.145] | 0.72 | 40.0% | 4.27 |
| NEARUSDT | 30 | -0.009 | [-0.265; 0.247] | 0.97 | 53.3% | 3.49 |
| ARBUSDT | 34 | 0.147 | [-0.190; 0.484] | 1.51 | 52.9% | 3.01 |
| LTCUSDT | 28 | 0.200 | [-0.085; 0.485] | 2.08 | 64.3% | 1.54 |

### Variante (fiecare separat; variante PB4: 3, total proiect: 9)

| variantă | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| main: varianta principală (compresie ≤20%, volum + CVD) | 393 | 0.027 | [-0.078; 0.132] | 1.09 | 49.1% | 24.33 |
| a_nocvd: (a) fără confirmare CVD (doar volum) | 465 | 0.022 | [-0.076; 0.120] | 1.07 | 48.6% | 23.98 |
| b_p10: (b) compresie mai strictă: percentila ≤10% | 317 | 0.034 | [-0.088; 0.156] | 1.11 | 46.7% | 17.16 |

| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) | proiecție vs n OOS |
|---|---|---|---|---|---|---|
| main | RESPINS | eșuează | eșuează | trece | 0.124 | 348.0 vs 393 |
| a_nocvd | RESPINS | eșuează | eșuează | trece | 0.112 | 408.0 vs 465 |
| b_p10 | RESPINS | eșuează | eșuează | trece | 0.120 | 308.0 vs 317 |

## Costuri (OOS, varianta principală, medie per trade în R)

- R brut: 0.091; fees: −0.045; slippage: −0.018; funding: -0.001 (semn + = încasat); R net: 0.027.
- Trade-uri OOS cu funding ESTIMAT (nu real): 139 din 393.

## Rata de conversie și suprimări (OOS, jurnal complet)

Episod de compresie → breakout (eveniment de preț) → trece volum → trece CVD → tranzacționat. Un rând de jurnal poate avea mai multe motive de suprimare.

| variantă | episoade | cu breakout | fără breakout (închise) | deschise la final | breakout-uri | fără motiv de volum | fără motiv volum/CVD | tranzacționate |
|---|---|---|---|---|---|---|---|---|
| main | 740 | 526 | 209 | 5 | 526 | 474 | 402 | 400 |
| a_nocvd | 740 | 526 | 209 | 5 | 526 | 474 | 474 | 472 |
| b_p10 | 601 | 435 | 165 | 1 | 435 | 394 | 324 | 323 |

### Suprimări per poartă (varianta principală; 526 breakout-uri OOS)

| motiv | rânduri | % din breakout-uri |
|---|---|---|
| volume | 52 | 9.9% |
| cvd_contra | 78 | 14.8% |
| cost | 1 | 0.2% |
| unresolved_end | 1 | 0.2% |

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
- **Presupunere:** slippage 0,02%/leg fix pentru toate simbolurile (spread istoric indisponibil); pe altcoins ilichide (ARB, NEAR, DOT) poate fi subestimat, iar un breakout cu volum 1,5× are slippage probabil mai mare decât media.
- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu (breakout-urile pe altcoins sunt corelate cu BTC; clusterele pe zi acoperă parțial corelația).
- Interpretările din docstring-uri (percentilă = % ≤ curent pe 180 valori; resetare doar prin percentilă; episod deschis cât ADX ≥ 25; un breakout de preț fără confirmări consumă episodul; gap la intrare ⇒ `invalid_risk`) sunt alegeri ale implementării, nu ale brief-ului.
- Percentila ATR numără pozițiile în serie, nu timpul calendaristic: golurile din barele 4h ale sursei nu sunt compensate.
- Modulele v2 și codul PB2/PB3 au fost reutilizate fără modificări de comportament (`resolve_trade` cu time-stop 32 prin parametrul existent).

## Verdict față de porți (varianta principală)

1. expectancy>0 și CI95 cluster-zi jos>0: **EȘUAT** (media 0.027, CI jos -0.078)
2. efect observat > MDE: **EȘUAT** (MDE_R la n=393: 0.124; n necesar pentru +0,15R: 269)
3. n ≥ 100 trade-uri OOS: **TRECUT** (n=393)

**Verdict final: RESPINS.**

