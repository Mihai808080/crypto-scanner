# Preînregistrare lot IK — EUR/USD mișcare zilnică extremă (z față de 90 de zile) → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #3, lista a noua).** O zi extremă a EUR/USD (dolarul slăbește/se întărește brusc) → BTC urmează (dolar slab = risk-on) sau merge invers.

**Registru.** Nu e duplicat: ET-H1 și IE = yenul (USD/JPY), ET-H2 = HYG, HG = cupru/aur, FY = yuanul; HD = încrucișarea DXY cu media de 200 de zile și regimul permanent, IG = distanța DXY față de MA200, CN-H1/H2 = DXY **împreună** cu randamentul 10 ani. Mișcarea zilnică extremă a EUR/USD (sau a DXY) nu a fost testată.

**Date.** Yahoo `EURUSD=X` (cache lotII). Bara Yahoo FX începe la 00:00 Londra (23:00 UTC vara, 00:00 UTC iarna), deci data D = data de la Londra (marca de timp + 1 oră); închiderea e la sfârșitul zilei de Londra. BTC perpetua Binance BTCUSDT.

**Semnal.** x(D) = ln(EURUSD D / D−1); z(D) = (x(D) − media) / abaterea standard a lui x din cele 90 de zile calendaristice anterioare (minimum 50 de valori). Intrare D+1 01:00 UTC, pauză 1 zi, de la 2019-01-01, până la 2026-12-01.

| Ipoteză | Eveniment | Direcție BTC | Orizont |
|---|---|---|---|
| H1 | z ≥ +2 (euro urcă, dolarul slăbește brusc) | LONG (risk-on) | 24h |
| H2 | z ≥ +2 | SHORT (contrarian) | 24h |
| H3 | z ≤ −2 (dolarul se întărește brusc) | SHORT | 24h |
| H4 | z ≤ −2 | LONG (contrarian) | 24h |

72h descriptiv. m_lot = 4, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat. **Criterii (toate 6)** ca la IF; null C = zile cu |z| ≤ 0,5.
