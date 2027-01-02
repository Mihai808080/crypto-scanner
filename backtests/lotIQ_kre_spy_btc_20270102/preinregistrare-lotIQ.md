# Preînregistrare lot IQ — băncile regionale SUA (KRE) în exces față de SPY, zi extremă → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul suprapunerii, al MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #3, lista a unsprezecea).** Băncile regionale sunt un termometru al stresului bancar (martie 2023). După o zi în care KRE bate sau pierde extrem față de piață, BTC urmează (continuare) sau merge invers.

**Registru și regula de duplicat (fixată acum).** HC a testat spread-ul de credit HYG/LQD (Δ zilnic, percentila pe 252 de zile: ≤ p10 lărgire, ≥ p90 îngustare). Pe fiecare parte se măsoară ce fracție din zilele KRE sunt și zile HC cu sensul corespunzător (KRE jos ↔ lărgire p ≤ 0,10, KRE sus ↔ îngustare p ≥ 0,90). **Dacă fracția e > 50% pe o parte, ipotezele acelei părți sunt duplicate ale HC, sărite nenumărate.** Nu e GX (gap SPY) sau GB (short volume).

**Date.** Yahoo `KRE` și `SPY` ajustate (cache comun lotII), D = data de la New York. BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(KRE D / D−1) − ln(SPY D / D−1) (excesul băncilor regionale); p(D) = percentila față de zilele din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC, pauză 1 zi, de la 2019-01-01 până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (KRE bate piața extrem) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (invers) | 24h |
| H3 | p ≤ 0,20 (KRE pierde extrem față de piață) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (invers) | 24h |

72h descriptiv. m_lot = 4. **Pragul cumulat M_CUM = 600**: contorul trece de 500 în acest set (de la lotul IO), deci de acum se aplică pragul următor.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6)** ca la II/IL (null B = zile aleatoare din același regim, null C = zile cu 0,3 ≤ p ≤ 0,7).
