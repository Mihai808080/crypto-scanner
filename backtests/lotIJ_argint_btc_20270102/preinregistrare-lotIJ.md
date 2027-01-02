# Preînregistrare lot IJ — mișcarea zilnică extremă a argintului (SLV) → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul suprapunerii, al MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #2, lista a noua).** Ca la aur (lotul IF), dar pe argint: după o zi extremă a argintului, BTC urmează sau merge invers.

**Registru și regula de duplicat (fixată acum).** DU = aurul doar în zilele de șoc S&P; IF = mișcarea zilnică a aurului (GLD, percentila pe 252 de zile de tranzacționare), toate 4 respinse. Argintul e corelat cu aurul, așa că întâi se măsoară suprapunerea: pentru fiecare parte (sus p ≥ 0,80 / jos p ≤ 0,20) se calculează ce fracție din zilele-eveniment ale argintului sunt și zile-eveniment IF pe aceeași parte (definiția IF exactă). **Dacă fracția ≥ 50% pe ambele părți → duplicat al IF, sărit nenumărat.** Altfel lotul merge mai departe la MDE.

**Date.** Yahoo `SLV` ajustat (cache lotII), BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(SLV D / D−1), D = data de la New York; p(D) = percentila față de zilele de tranzacționare din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC, pauză 1 zi, de la 2019-01-01, până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (argintul urcă brusc) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (contrarian) | 24h |
| H3 | p ≤ 0,20 (argintul scade brusc) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (contrarian) | 24h |

72h descriptiv. m_lot = 4, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6)** identice cu IF (null C = zile cu 0,3 ≤ p ≤ 0,7).
