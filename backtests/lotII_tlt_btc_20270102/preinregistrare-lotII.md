# Preînregistrare lot II — mișcarea zilnică extremă a TLT (obligațiuni SUA 20+ ani) → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #1, lista a noua).** O zi extremă a obligațiunilor lungi (randamentele scad/urcă brusc) mută apetitul de risc; BTC urmează (lichiditate) sau merge invers (fuga spre siguranță).

**Registru.** Nu e duplicat: CN-H1/H2 = DXY și randamentul 10 ani urcă/scad **împreună** pe 2 zile (sărite); HZ = randamentul **real** (TIPS), schimbare pe 5 zile (sărit); FW = cererea la licitații; HF = volatilitatea MOVE. Mișcarea zilnică a TLT singură nu a fost testată.

**Date.** Yahoo `TLT` ajustat la dividende (cache lotII, `fetch_ii.py`), BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(TLT D / D−1), D = data de la New York (închidere 16:00 NY); p(D) = percentila față de zilele de tranzacționare din cele 90 de zile calendaristice anterioare (minimum 50). Intrare D+1 01:00 UTC (după închidere), pauză 1 zi, de la 2019-01-01, până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (TLT urcă brusc, randamentele scad) | LONG (lichiditate) | 24h |
| H2 | p ≥ 0,80 | SHORT (fuga spre siguranță) | 24h |
| H3 | p ≤ 0,20 (TLT scade brusc, randamentele urcă) | SHORT | 24h |
| H4 | p ≤ 0,20 | LONG (contrarian) | 24h |

72h descriptiv. m_lot = 4, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat: randament net după cost și funding, poziție întreagă pe eveniment.

**Criterii (toate 6):** Holm în lot și medie > 0; percentila ≥ 95 față de null B; −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = zile cu 0,3 ≤ p ≤ 0,7); ≥ 2/3 din anii cu ≥ 20 de evenimente pozitivi; media fără top 5% > 0. H1/H2 și H3/H4 sunt oglinzi (același set de evenimente).
