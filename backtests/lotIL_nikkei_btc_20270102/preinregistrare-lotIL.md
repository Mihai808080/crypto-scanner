# Preînregistrare lot IL — mișcarea zilnică extremă a Nikkei 225 → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul suprapunerii, al MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #1, lista a zecea).** După o zi extremă a bursei japoneze, BTC urmează (continuare) sau merge invers.

**Registru și regula de duplicat (fixată acum).** FP-H1 = șocul KOSPI (|r| ≥ p80 pe 252 de zile) → BTC+ETH în aceeași direcție, intrare 07:00 UTC, 24h (respins, semn opus), FQ = confirmarea contrarianului pe 2016–2020 (picată); GZ = gap-ul de deschidere Nikkei 4h (respins); ID = Hang Seng în exces față de BTC (respins). Nikkei și KOSPI sunt corelate, deci întâi se măsoară suprapunerea: pentru fiecare parte (Nikkei p ≥ 0,80 sus / p ≤ 0,20 jos), fracția din zilele-eveniment Nikkei (de la 2020-06-01, startul FP) care sunt și zile-șoc FP KOSPI **cu același semn**. **Dacă fracția ≥ 50% pe ambele părți → duplicat FP, sărit nenumărat.**

**Date.** Yahoo `^N225` (ora Tokyo; închidere 15:00 JST = 06:00 UTC, din 5 nov. 2024 15:30 JST = 06:30 UTC), BTC perpetua Binance.

**Semnal.** x(D) = ln(N225 D / D−1), D = data de la Tokyo; p(D) = percentila față de zilele de tranzacționare din cele 90 de zile calendaristice anterioare (minimum 50). Intrare **D 07:00 UTC** (după închidere, ca FP), pauză 1 zi, de la 2019-01-01 până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (Nikkei urcă brusc) | LONG (continuare) | 24h |
| H2 | p ≥ 0,80 | SHORT (contrarian) | 24h |
| H3 | p ≤ 0,20 (Nikkei scade brusc) | SHORT (continuare) | 24h |
| H4 | p ≤ 0,20 | LONG (contrarian) | 24h |

72h descriptiv. m_lot = 4, M_CUM = 500. **Poarta de putere:** MDE (deff 3, Holm m = 4) ≤ 2% la 24h. Rezultate în bani pe riscul total; criteriile (toate 6) ca la IF; null C = zile cu 0,3 ≤ p ≤ 0,7.
