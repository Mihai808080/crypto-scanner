# Preînregistrare lot IE — USD/JPY urcă brusc (yen slab, risk-on) → LONG BTC 24h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #1).** Mișcarea zilnică extremă a USD/JPY, ambele direcții: yen puternic = lichidarea carry-trade-ului (risk-off), yen slab = risk-on.

**Registru.** Direcția „yenul se apreciază brusc → SHORT BTC 24h” e **ET-H1** (USD/JPY ≤ p10, respins −0,22%); pragul p20 în loc de p10 ar fi doar o variantă a unui test respins → **nerulată, nenumărată**. 72h = duplicat ET (deja notat). Direcția **yen slab → LONG** nu a fost testată → singura ipoteză.

**Date.** Yahoo `JPY=X` (cache-ul lotului ET, aceeași serie), BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(închidere D / D−1) USD/JPY (bara zilei UTC); p(D) = percentila față de cele 252 de zile de tranzacționare anterioare (minimum 200).

| Ipoteză | Eveniment | Direcție | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,80 (USD/JPY urcă brusc) | LONG BTC | 24h (72h descriptiv) |

Intrare D+1 01:00 UTC, pauză 1 zi, de la 2019-01-01. m_lot = 1, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, m = 1) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat: randament net după cost și funding, poziție întreagă pe eveniment.

**Criterii (toate 6):** test în lot (p < 0,05) și medie > 0; percentila ≥ 95 față de null B; −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul BTC); ≥ 2/3 din anii cu ≥ 20 de evenimente pozitivi; media fără top 5% > 0.

**Semn opus** → nu se promovează; ar cere confirmare preînregistrată separată.
