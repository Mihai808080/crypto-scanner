# Preînregistrare lot ID — Hang Seng în exces față de BTC → BTC 24h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #2).** Dacă bursa din Hong Kong face într-o zi o mișcare mult mai mare decât BTC în aceeași fereastră asiatică, BTC recuperează în următoarele 24h (ambele direcții).

**Registru — de ce nu e duplicat FP/FQ.** FP-H1 a testat mișcarea **brută** a KOSPI → crypto în aceeași direcție (semn opus, neconfirmat în FQ). Aici semnalul e **excesul** față de BTC în aceeași fereastră, ca la IB (mineri), pe altă piață (Hong Kong). Familia e apropiată (lead-lag acțiuni asiatice → crypto, declarat).

**Date.** Yahoo `^HSI`, închideri zilnice 2019–2026. **CSI 300 nu are istoric gratuit accesibil** (Yahoo întoarce un singur punct pentru `000300.SS` și `399300.SZ`, Stooq cere verificare de browser — nu ocolim), deci doar Hang Seng. BTC: perpetua Binance BTCUSDT (evkit).

**Semnal.** s(D) = randamentul HSI închidere/închidere; b(D) = randamentul BTC între 08:00 UTC (16:00 HKT, închiderea HK) din ziua de tranzacționare anterioară și 08:00 UTC în ziua D; x = s − b. q(D) = percentila lui x în cele 252 de zile de tranzacționare anterioare (minimum 120).

| Ipoteză | Eveniment | Direcție | Orizont |
|---|---|---|---|
| H1 | q ≥ 0,80 (Hong Kong bate BTC) | LONG BTC | 24h (72h descriptiv) |
| H2 | q ≤ 0,20 (Hong Kong rămâne în urmă) | SHORT BTC | 24h (72h descriptiv) |

Intrare D 09:00 UTC, pauză 1 zi, de la 2019-01-01. m_lot = 2, M_CUM = 500.

**Poarta de putere.** MDE (deff 3, Holm m = 2) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat: randament net după cost și funding, poziție întreagă pe eveniment.

**Criterii (toate 6):** Holm în lot și medie > 0; percentila ≥ 95 față de null B; −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = zile cu 0,40 ≤ q ≤ 0,60, potrivite pe randamentul BTC); ≥ 2/3 din anii cu ≥ 20 de evenimente pozitivi; media fără top 5% > 0.

**Semn opus** → nu se promovează; ar cere confirmare preînregistrată separată.
