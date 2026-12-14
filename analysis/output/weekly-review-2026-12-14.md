# Raport săptămânal — jurnal forward test

Generat: 2026-12-14 23:51 UTC

## Eșantion

- Rânduri în jurnal: 8000 (strat conf: 8000)
- Duplicate pe id eliminate (păstrat primul): 0
- Rezolvate (rMultiple prezent, scoreAdj ≥ 60): **7954**
- Nerezolvate: 46

## R pe bucket-uri de scor

Bucket-uri pe scoreAdj (scor ajustat la cost): [60,75) / [75,85) / [85,∞).

| Grup | n | WR | R mediu | PF | ΣR |
|---|---|---|---|---|---|
| 60-74 | 6559 | 43.8% | -0.011 | 0.97 | -74.84 |
| 75-84 | 1087 | 47.1% | 0.023 | 1.05 | 24.99 |
| 85+ | 308 | 35.7% | -0.142 | 0.71 | -43.66 |

## R pe simbol (doar n ≥ 5)

### Top 10 după R mediu

| Grup | n | WR | R mediu | PF | ΣR |
|---|---|---|---|---|---|
| EDENUSDT | 6 | 66.7% | 0.968 | 3.85 | 5.81 |
| MVLLBUSDT | 15 | 93.3% | 0.964 | 15.29 | 14.46 |
| WOOUSDT | 7 | 71.4% | 0.907 | 4.11 | 6.35 |
| ESPUSDT | 7 | 57.1% | 0.832 | 2.89 | 5.83 |
| WINUSDT | 10 | 80.0% | 0.769 | 6.11 | 7.69 |
| CKBUSDT | 10 | 70.0% | 0.717 | 3.33 | 7.17 |
| ACTUSDT | 15 | 80.0% | 0.692 | 5.47 | 10.38 |
| QTUMUSDT | 6 | 66.7% | 0.610 | 4.22 | 3.66 |
| SOMIUSDT | 6 | 66.7% | 0.591 | 2.72 | 3.55 |
| SENTUSDT | 23 | 56.5% | 0.535 | 2.23 | 12.31 |

### Bottom 10 după R mediu

| Grup | n | WR | R mediu | PF | ΣR |
|---|---|---|---|---|---|
| PNUTUSDT | 6 | 0.0% | -0.970 | 0.00 | -5.82 |
| DUSKUSDT | 6 | 0.0% | -0.955 | 0.00 | -5.73 |
| NEARUSDT | 12 | 8.3% | -0.892 | 0.05 | -10.70 |
| TWTUSDT | 6 | 0.0% | -0.878 | 0.00 | -5.27 |
| DYDXUSDT | 7 | 0.0% | -0.877 | 0.00 | -6.14 |
| SAGAUSDT | 16 | 6.2% | -0.851 | 0.06 | -13.61 |
| AAPLBUSDT | 5 | 20.0% | -0.817 | 0.04 | -4.09 |
| NIGHTUSDT | 8 | 12.5% | -0.799 | 0.07 | -6.39 |
| OGNUSDT | 5 | 0.0% | -0.776 | 0.00 | -3.88 |
| MEMEUSDT | 5 | 20.0% | -0.764 | 0.07 | -3.82 |

## R pe sesiune

Sesiunea e derivată din ora UTC a barTs, cu aceeași definiție ca `is_good_session_at` din scanner: bună 08–22 UTC (Londra + New York), slabă în rest.

| Grup | n | WR | R mediu | PF | ΣR |
|---|---|---|---|---|---|
| bună (08–22 UTC) | 7806 | 44.1% | -0.007 | 0.98 | -53.98 |
| slabă (22–08 UTC) | 148 | 32.4% | -0.267 | 0.46 | -39.54 |

## R pe direcție

| Grup | n | WR | R mediu | PF | ΣR |
|---|---|---|---|---|---|
| LONG | 1332 | 31.4% | -0.245 | 0.60 | -326.49 |
| SHORT | 6622 | 46.4% | 0.035 | 1.09 | 232.97 |

## Cost drag

| Bucket | n cu costR | costR mediu |
|---|---|---|
| 60-74 | 6559 | 0.0417 |
| 75-84 | 1087 | 0.0395 |
| 85+ | 308 | 0.0363 |

R net total (rezolvate): **-93.52R** (R e net de fee+slippage, din resolver).

**funding: neînregistrat în v1** — jurnalul v1 nu loghează funding-ul, deci drag-ul de funding nu poate fi calculat din datele existente (vine cu instrumentul v2).

## Suprimări

Jurnalul v1 nu înregistrează suprimările (blackout de știri, cost peste prag, dedupe) — ele trăiesc doar în logurile GitHub Actions. Dacă numărătorile sunt extrase din loguri, rulează cu `--suppressions <fisier.json>`.

## Nerezolvate pe vechime

Vechime = acum − barTs.

| Vechime | n |
|---|---|
| <1d | 22 |
| 1-7d | 23 |
| 7-30d | 0 |
| >30d | 1 |

## Metodă și limite

- Descriptiv, fără inferență: comparația între bucket-uri cu SE grupat pe bară și MDE e treaba testului de separare (separation_test.py). Cifrele pe simbol/sesiune/direcție sunt pentru orientare de trader, nu pentru concluzii — n mic = zgomot.
- WR = fracția cu R > 0; PF = ΣR⁺ / |ΣR⁻|; R net de fee+slippage (50% la TP1 1,5R, restul TP2 3R / SL / time-stop 6 bare, worst-case).
- Sesiunea e derivată din barTs (ora UTC de deschidere a barei), nu logată separat — aceeași convenție ca multiplicatorul de sesiune din scor.
- Limite v1 cunoscute: entry = close-ul barei de semnal (optimist), funding absent din R, suprimări neînregistrate în jurnal.
