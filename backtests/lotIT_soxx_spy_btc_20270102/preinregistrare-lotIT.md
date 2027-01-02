# Preînregistrare lot IT — semiconductoarele (SOXX) în exces față de SPY, zi extremă → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul suprapunerii, al MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #3, lista a douăsprezecea).** Semiconductoarele sunt sectorul cel mai „risk-on” al bursei (AI, ciclu tehnologic). După o zi în care SOXX bate sau pierde extrem față de piață, BTC urmează (continuare) sau merge invers.

**Registru și regula de duplicat (fixată acum).** IQ a testat același lucru pe băncile regionale (KRE − SPY), respins; DU = zilele de șoc |S&P| ≥ 2%; NVDA→AI (FJ) a fost sărit fără să ruleze. Pe fiecare parte se măsoară fracția zilelor SOXX care sunt și zile extreme IQ pe aceeași parte și zile cu |SPY| ≥ 2% (aproximarea DU). **Dacă una din fracții e > 50% pe o parte, ipotezele acelei părți sunt duplicate, sărite nenumărate.**

**Date.** Yahoo `SOXX` și `SPY` ajustate (cache comun lotII), D = data de la New York. BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(SOXX D / D−1) − ln(SPY D / D−1) (excesul semiconductoarelor). p(D) = percentila față de zilele din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC (după închiderea de la New York), pauză 1 zi, de la 2019-01-01 până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (SOXX bate piața extrem) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (invers) | 24h |
| H3 | p ≤ 0,20 (SOXX pierde extrem față de piață) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (invers) | 24h |

72h descriptiv. m_lot = 4. **Pragul cumulat M_CUM = 600** (contorul e 509, trecut de 500 la lotul IO; dacă trece de 600, loturile de după rulează cu 700).

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6)** ca la II/IO (null B = zile aleatoare din același regim, null C = zile cu 0,3 ≤ p ≤ 0,7).
