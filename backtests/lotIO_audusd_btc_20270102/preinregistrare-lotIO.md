# Preînregistrare lot IO — AUD/USD, mișcare zilnică extremă → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul suprapunerii, al MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #1, lista a unsprezecea).** Dolarul australian e o monedă „risk-on” (legată de mărfuri și China). După o zi extremă a AUD/USD, BTC urmează (continuare) sau merge invers.

**Registru și regula de duplicat (fixată acum).** Familia FX: ET-H1 (USD/JPY ≤ p10 pe 252 de zile → short), IE (USD/JPY ≥ p80 → long), FY (USD/CNY ≥ p90 / ≤ p10, 72h), IK (EUR/USD z ± 2, sărit fără putere), toate cu data corectă de la Londra. Pe fiecare parte se măsoară ce fracție din zilele AUD sunt și zile-eveniment ale fiecărui lot anterior, cu semnul corespunzător (AUD sus ↔ USD/JPY sus, USD/CNY jos, EUR/USD sus; AUD jos ↔ invers). **Dacă fracția față de un singur lot anterior e > 50% pe o parte, ipotezele acelei părți sunt duplicate, sărite nenumărate.**

**Date.** Yahoo `AUDUSD=X` (cache comun lotII); data D = data de la Londra (bara începe la 00:00 Londra, 23:00 UTC vara). BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(AUDUSD D / D−1); p(D) = percentila față de zilele din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC, pauză 1 zi, de la 2019-01-01 până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (AUD urcă brusc) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (invers) | 24h |
| H3 | p ≤ 0,20 (AUD scade brusc) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (invers) | 24h |

72h descriptiv. m_lot = 4. **Pragul cumulat: contorul e 497, lotul îl trece de 500 → M_CUM = 600** (regula din registru: lotul care trece un prag rulează cu pragul următor).

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6)** ca la II/IL (null B = zile aleatoare din același regim, null C = zile cu 0,3 ≤ p ≤ 0,7).
