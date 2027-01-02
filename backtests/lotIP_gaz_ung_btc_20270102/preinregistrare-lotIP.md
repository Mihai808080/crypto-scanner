# Preînregistrare lot IP — gazul natural (UNG), mișcare zilnică extremă → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul suprapunerii, al MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #2, lista a unsprezecea).** Gazul natural e o marfă energetică foarte volatilă. După o zi extremă a UNG, BTC urmează (continuare) sau merge invers.

**Registru și regula de duplicat (fixată acum).** FP a testat șocurile petrolului (Yahoo `CL=F`, |r| ≥ p80 pe 252 de zile, H2 sus → short, H3 jos → long, respinse). Pe fiecare parte se măsoară, de la 2020-06-01 (începutul FP), ce fracție din zilele UNG sunt și zile de șoc al petrolului cu același semn. **Dacă fracția e > 50% pe o parte, ipotezele acelei părți sunt duplicate ale FP, sărite nenumărate.** Nici DU/IF/HG (aur, cupru) nu sunt energie.

**Date.** Yahoo `UNG` ajustat (cache comun lotII), D = data de la New York (închidere 20:00/21:00 UTC). BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(UNG D / D−1); p(D) = percentila față de zilele din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC, pauză 1 zi, de la 2019-01-01 până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (gazul urcă brusc) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (invers) | 24h |
| H3 | p ≤ 0,20 (gazul scade brusc) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (invers) | 24h |

72h descriptiv. m_lot = 4. **Pragul cumulat M_CUM = 600**: contorul trece de 500 în acest set (de la lotul IO), deci de acum se aplică pragul următor.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6)** ca la II/IL (null B = zile aleatoare din același regim, null C = zile cu 0,3 ≤ p ≤ 0,7).
