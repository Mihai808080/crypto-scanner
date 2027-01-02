# Preînregistrare lot IG — DXY întins extrem față de media de 200 de zile → BTC 72h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #2).** Un dolar extrem de întins în sus față de trendul lung apasă pe BTC; unul extrem de întins în jos îl ajută.

**Registru — de ce nu e duplicat HD.** HD a testat (a) încrucișarea mediei de 200 de zile (H1/H2, sărite fără putere: 31 / 33 de evenimente) și (b) regimul permanent după semnul distanței (H3, respins). Aici evenimentul e **mărimea extremă** a distanței față de medie, z ≥ 2 față de ultimele 90 de zile — alt eveniment pe aceeași serie. Familia e aceeași (declarat).

**Date.** Yahoo `DX-Y.NYB` (cache lotHD, aceeași serie), BTC perpetua Binance BTCUSDT.

**Semnal.** dist(D) = DXY / MA200 − 1; z(D) = z față de dist din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC, 72h, pauză 3 zile, de la 2019-01-01.

| Ipoteză | Eveniment | Direcție BTC |
|---|---|---|
| H1 | z ≥ +2 (dolarul întins în sus) | SHORT |
| H2 | z ≤ −2 (dolarul întins în jos) | LONG |

m_lot = 2, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 2) ≤ 2% la 72h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat; criteriile standard (toate 6): Holm în lot și medie > 0; percentila ≥ 95 față de null B; −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = |z| < 1, potrivit pe randamentul BTC); ≥ 2/3 ani pozitivi; media fără top 5% > 0.
