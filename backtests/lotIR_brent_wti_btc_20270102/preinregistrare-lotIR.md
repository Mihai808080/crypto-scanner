# Preînregistrare lot IR — spread-ul Brent − WTI, mișcare zilnică extremă → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul suprapunerii, al MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #1, lista a douăsprezecea).** Diferența Brent − WTI reflectă tensiuni de aprovizionare (geopolitică, transport, stocuri SUA). După o zi extremă a spread-ului, BTC urmează (continuare) sau merge invers.

**Registru și regula de duplicat (fixată acum).** FP a testat șocurile petrolului (`CL=F`, |r| ≥ p80 pe 252 de zile) → BTC, respinse; IP = gazul. Spread-ul nu are o direcție naturală față de petrol, deci se măsoară, de la 2020-06-01 (începutul FP), ce fracție din zilele spread-ului sunt zile de șoc al petrolului **de oricare semn** (varianta mai strictă). **Dacă fracția e > 50% pe o parte, ipotezele acelei părți sunt duplicate ale FP, sărite nenumărate.**

**Date.** Yahoo `BZ=F` și `CL=F`, contractul din față, neajustat (cache comun lotII), D = data de la New York. **Limită cunoscută, acceptată înainte:** cele două contracte se schimbă (roll) în zile diferite ale lunii, deci unele zile extreme ale spread-ului sunt salturi de roll, nu știri — asta doar diluează semnalul, nu aduce privire în viitor. BTC perpetua Binance BTCUSDT.

**Semnal.** s(D) = Brent − WTI în dolari; x(D) = s(D) − s(D−1) (în dolari, pentru că WTI a fost negativ pe 20.04.2020 și logaritmul nu există). p(D) = percentila față de zilele din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC (după închiderea de la New York), pauză 1 zi, de la 2019-01-01 până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (spread-ul se lărgește brusc) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (invers) | 24h |
| H3 | p ≤ 0,20 (spread-ul se strânge brusc) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (invers) | 24h |

72h descriptiv. m_lot = 4. **Pragul cumulat M_CUM = 600** (contorul e 509, trecut de 500 la lotul IO; dacă trece de 600, loturile de după rulează cu 700).

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6)** ca la II/IO (null B = zile aleatoare din același regim, null C = zile cu 0,3 ≤ p ≤ 0,7).
