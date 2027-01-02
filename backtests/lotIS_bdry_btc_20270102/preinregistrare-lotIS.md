# Preînregistrare lot IS — transportul maritim vrac (BDRY, Baltic Dry), mișcare zilnică extremă → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul suprapunerii, al MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #2, lista a douăsprezecea).** BDRY urmărește futures-urile pe navlul navelor vrac (indicele Baltic Dry), un termometru al cererii globale de materii prime. După o zi extremă, BTC urmează (continuare) sau merge invers.

**Registru și regula de duplicat (fixată acum).** Nu există lot pe transport maritim. Cele mai apropiate: FP (petrol) și IP (gaz UNG, aceeași fereastră de 90 de zile). Pe fiecare parte se măsoară fracția zilelor BDRY care sunt și zile de șoc al petrolului cu același semn (de la 2020-06) și zile extreme ale gazului pe aceeași parte. **Dacă una din fracții e > 50% pe o parte, ipotezele acelei părți sunt duplicate, sărite nenumărate.**

**Date.** Yahoo `BDRY` ajustat (cache comun lotII), din martie 2018, D = data de la New York. ETF mic, cu volum redus — prețul de închidere poate fi zgomotos. BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(BDRY D / D−1). p(D) = percentila față de zilele din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC (după închiderea de la New York), pauză 1 zi, de la 2019-01-01 până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (BDRY urcă brusc) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (invers) | 24h |
| H3 | p ≤ 0,20 (BDRY scade brusc) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (invers) | 24h |

72h descriptiv. m_lot = 4. **Pragul cumulat M_CUM = 600** (contorul e 509, trecut de 500 la lotul IO; dacă trece de 600, loturile de după rulează cu 700).

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6)** ca la II/IO (null B = zile aleatoare din același regim, null C = zile cu 0,3 ≤ p ≤ 0,7).
