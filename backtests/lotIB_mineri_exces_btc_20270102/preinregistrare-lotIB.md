# Preînregistrare lot IB — minerii MARA+RIOT+CLSK în exces față de BTC → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #3).** Acțiunile minerilor sunt BTC cu levier, tranzacționate de alt public (bursa SUA). Dacă într-o zi minerii bat mult BTC, piața de acțiuni „știe” ceva → BTC recuperează în 24h; dacă rămân mult în urmă → BTC scade.

**Registru — de ce nu e duplicat FH.** FH-H2 a testat mișcarea **brută** a COIN (|r| ≥ p80) → coșul larg în aceeași direcție (respins). Aici semnalul e **excesul** față de BTC în aceeași fereastră (partea din mișcarea acțiunilor pe care BTC n-a făcut-o), ținta e BTC, iar acțiunile sunt altele (mineri). GB a folosit MARA/RIOT doar prin vânzările în lipsă FINRA. GX = gap SPY. Familia e apropiată (lead-lag acțiuni → crypto, declarat).

**Date.** Yahoo, închideri zilnice ajustate la split, MARA, RIOT, CLSK, 2020–2026. BTC: perpetua Binance BTCUSDT (evkit), prețul la 16:00 New York.

**Semnal.** s(D) = media egală a randamentelor închidere/închidere ale celor 3 acțiuni; b(D) = randamentul BTC de la 16:00 NY din ziua de tranzacționare anterioară la 16:00 NY în ziua D; x(D) = s − b. q(D) = percentila lui x în cele 252 de zile de tranzacționare anterioare (minimum 120).

| Ipoteză | Eveniment | Direcție | Orizont |
|---|---|---|---|
| H1 | q ≥ 0,80 (minerii bat BTC) | LONG BTC | 24h (72h descriptiv) |
| H2 | q ≤ 0,20 (minerii rămân în urmă) | SHORT BTC | 24h (72h descriptiv) |

Intrare la închiderea SUA + 1h (ora întreagă UTC), pauză 1 zi. m_lot = 2, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 2) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat: randament net după cost și funding, poziție întreagă pe eveniment.

**Criterii (toate 6):** Holm în lot și medie > 0; percentila ≥ 95 față de null B; −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = zile cu 0,40 ≤ q ≤ 0,60, potrivite pe randamentul BTC); ≥ 2/3 din anii cu ≥ 20 de evenimente pozitivi; media fără top 5% > 0.

**Semn opus** (ex. H1 negativ puternic) → nu se promovează; ar cere confirmare preînregistrată separată.
