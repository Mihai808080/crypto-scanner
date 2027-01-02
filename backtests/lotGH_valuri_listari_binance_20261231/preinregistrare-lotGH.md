# Preînregistrare — lot GH (31 dec. 2026): valuri de listări spot pe Binance → BTC/ETH

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgh.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- Ideea a fost **sărită pe 30 dec. doar pentru date incomplete** („valuri de listări pe Binance futures", cache-ul perp nu avea monedele delistate din 2021–22). Nu s-a calculat atunci niciun rezultat și nici MDE.
- CT a testat altceva: short pe **moneda** nou listată (per monedă, fără putere). AY/AZ/BA = listări Upbit/Coinbase, tot per monedă.
- Aici semnalul e **agregat** (cât de multe listări face Binance), iar ținta e BTC/ETH. Nu e duplicat.

## Sursă
- Binance CMS, catalogul 48 „New Cryptocurrency Listing": 2.326 de anunțuri, iulie 2017 – decembrie 2026, complet (API public, aceeași sursă descărcată pentru lotul GF).
- Se numără anunțurile „Binance Will List …" / „Binance Lists …" de listare spot. Numărul de tokeni = tickerele din paranteze, minimum 1. Excluse: Futures, Margin, Earn, Convert, Pre-Market, Alpha, Options, Loan, Launchpool, Megadrop, HODLer, Copy Trading.
- 452 de tokeni anunțați în total.

## Semnal
- L(D) = numărul de tokeni anunțați în ultimele 30 de zile (D inclus).
- p(D) = procentila lui L față de cele 365 de zile anterioare (minimum 300).

## Ipoteze (BTCUSDT + ETHUSDT, intrare D+1 01:00 UTC, primar 72h, 24h descriptiv, răcire 3 zile)
- **H1:** p ≥ 0,9 (val de listări: euforie și diluarea atenției) → **SHORT**.
- **H2:** p ≤ 0,1 (secetă de listări) → **LONG**.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = numărul de ipoteze care trec poarta) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_GH.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 148 | 74 | 2,59% | 1,97% |
| H2 | 406 | 203 | 1,64% | 1,28% |

- **H1** nu trece poarta, deci e **sărită, nenumărată**.
- **H2** trece poarta → contor +1. Rulez doar H2 (m = 1 în lot): `lotgh.py run H1`.
