# Test de separare — jurnal forward test

Generat: 2026-12-13 08:50 UTC

## Eșantion

- Rânduri în jurnal: 8000 (strat conf: 8000)
- Duplicate pe id eliminate (păstrat primul): 0
- Rezolvate (rMultiple prezent, scoreAdj ≥ 60): **7963**
- Nerezolvate / fără scor: 37
- Rezolvate cu scoreAdj < 60 (excluse, nu ar trebui să existe): 0
- Bare 4h distincte (clustere): 260

Distribuția scoreAdj (rezolvate): min 60.0, mediană 66.2, max 97.1.

| Interval scor | n |
|---|---|
| 60-65 | 3646 |
| 65-70 | 1405 |
| 70-75 | 1507 |
| 75-80 | 772 |
| 80-85 | 319 |
| 85-90 | 209 |
| 90-95 | 79 |
| 95-100 | 26 |

## Pe bucket-uri (scoreAdj)

| Bucket | n | WR | R mediu | PF | R median | ΣR |
|---|---|---|---|---|---|---|
| 60-74 | 6558 | 43.9% | -0.008 | 0.98 | -0.189 | -54.86 |
| 75-84 | 1091 | 47.4% | 0.027 | 1.06 | -0.096 | 28.98 |
| 85+ | 314 | 36.3% | -0.128 | 0.74 | -0.358 | -40.06 |

## Comparații (SE grupat pe bară 4h)

**Primar (pre-înregistrat): 75+ vs 60–74:** diferență R mediu = **0.000R** (SE grupat 0.043, SE naiv 0.031; t = 0.01, df = 259, p bilateral = 0.9912; n = 7963, bare G = 260).
MDE (putere 80%, α = 0,05 bilateral, pe varianța grupată): **0.121R**. Dacă diferența e sub MDE, testul nu are putere să o distingă de zero — concluzia corectă e „nedecis", nu „nu separă".

**Secundar: 85+ vs 60–74:** diferență R mediu = **-0.119R** (SE grupat 0.072, SE naiv 0.060; t = -1.65, df = 259, p bilateral = 0.0994; n = 6872, bare G = 260).
MDE (putere 80%, α = 0,05 bilateral, pe varianța grupată): **0.203R**. 

**Trend pe bucket-uri** (pantă R per treaptă 60–74 → 75–84 → 85+): **-0.019R/treaptă** (SE grupat 0.031; t = -0.60, p = 0.5506).

## Robustete pe ere (cutoff 2026-12-13 08:29 UTC)

Primarul rămâne eșantionul întreg (instrumentul jurnalului e neschimbat de P0); împărțirea pre/post e doar verificare de robustete.

**Pre-P0 (n = 7963): 75+ vs 60–74:** diferență R mediu = **0.000R** (SE grupat 0.043, SE naiv 0.031; t = 0.01, df = 259, p bilateral = 0.9912; n = 7963, bare G = 260).
MDE (putere 80%, α = 0,05 bilateral, pe varianța grupată): **0.121R**. 

**Post-P0 (n = 0): 75+ vs 60–74:** date insuficiente (grup gol).

## Breakdown lunar (UTC, după barTs)

| Lună | n | R mediu | 60–74 | 75–84 | 85+ |
|---|---|---|---|---|---|
| 2026-10 | 2239 | -0.142 | 1834 | 338 | 67 |
| 2026-11 | 4459 | 0.124 | 3697 | 583 | 179 |
| 2026-12 | 1265 | -0.239 | 1027 | 170 | 68 |

## Metodă și limite

- Bucket-uri pe scoreAdj (scor ajustat la cost): [60,75), [75,85), [85,∞). Pragurile 60/75 au fost alese înainte de rezultate.
- Diferența de R mediu e coeficientul unei regresii OLS pe dummy de grup; SE e cluster-robust (CR1) cu cluster = bară 4h (barTs), df = G−1.
- MDE = (t₀,₉₇₅ + t₀,₈₀) × SE grupat — depinde de numărul de bare și de corelația intra-bară, nu de N-ul brut de semnale.
- WR = fracția cu R > 0; PF = ΣR⁺ / |ΣR⁻|; R e net de fee+slippage, din resolver (50% la TP1 1,5R, restul TP2 3R / SL / time-stop 6 bare, worst-case).
- Limite cunoscute ale instrumentului (din analiza 2026-12-13): entry = close-ul barei de semnal (optimist față de execuția după alertă), funding absent din R, simbolurile MEXC fără CVD real. Ele afectează nivelul absolut al R-ului; comparația între bucket-uri rămâne validă în măsura în care afectează bucket-urile similar.
- CSV-ul alăturat (agregate per bară×bucket) permite re-analiza completă fără rândurile brute.
