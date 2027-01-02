# Preînregistrare lot IF — mișcarea zilnică extremă a aurului → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #1).** Aurul și BTC sunt ambele „active anti-dolar / anti-fiat”; după o zi extremă a aurului, BTC urmează (continuare) sau merge invers (rotație, contrarian).

**Registru.** Nu e duplicat: DU = direcția aurului doar în zilele de șoc S&P (|S&P| ≥ 2%), GL = strategie tehnică pe aur însuși, HG = raportul cupru/aur. Mișcarea zilnică a aurului în toate zilele nu a fost testată.

**Date.** Yahoo `GLD` ajustat la dividende (cache lotHG), BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(GLD D / D−1), bara zilei UTC; p(D) = percentila față de cele 252 de zile de tranzacționare anterioare (minimum 200). Intrare D+1 01:00 UTC, pauză 1 zi, de la 2019-01-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (aurul urcă brusc) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (contrarian) | 24h |
| H3 | p ≤ 0,20 (aurul scade brusc) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (contrarian) | 24h |

72h descriptiv. m_lot = 4, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat: randament net după cost și funding, poziție întreagă pe eveniment.

**Criterii (toate 6):** Holm în lot și medie > 0; percentila ≥ 95 față de null B; −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul BTC); ≥ 2/3 din anii cu ≥ 20 de evenimente pozitivi; media fără top 5% > 0. H1/H2 și H3/H4 sunt oglinzi (același set de evenimente).
