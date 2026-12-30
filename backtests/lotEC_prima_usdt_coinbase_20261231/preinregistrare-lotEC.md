# Lot EC — preînregistrare: prima USDT față de dolar pe Coinbase → BTC (31 dec. 2026, idee proprie)

Regulile au fost fixate în cod (`lotec.py`, `sig2.py` = copia motorului din DU) înainte de orice rulare cu semn. S-a rulat
doar etapa de putere, fără semn (`mde_EC.json`).

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision 2 × 0,05%, slippage și funding real, o singură
intrare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- BA și BB au folosit prima de preț a **BTC** pe Coinbase față de Binance.
- BB menționează abaterile USDT/USD doar ca zgomot în măsura lui, nu ca semnal.
- DV a folosit cota USDC în ofertă, nu prețul.
- Prețul USDT în dolari pe o bursă americană n-a fost testat. EC e nou și se socotește (2 ipoteze).

## Mecanismul invocat
Când banii americani intră repede în cripto, USDT se cumpără cu dolari peste 1 $ (prima). Când ies sau e frică, USDT se
vinde sub 1 $ (discount). Prima ar anunța cumpărături de BTC, iar discountul vânzări.

## Date (gratuite)
Coinbase Exchange API public, lumânări de 1h `USDT-USD`, mai 2021 – nov. 2026 (49.095 de ore). Coinbase a listat perechea
în apr./mai 2021.

## Regula (fără privire în viitor)
- p(D) = media închiderilor orare din ziua D (UTC) − 1, cu ≥ 20 de ore.
- q(D) = percentila lui p(D) față de cele 180 de zile anterioare (≥ 120).
- **H1:** q ≥ 0,9 → **LONG** BTCUSDT.
- **H2:** q ≤ 0,1 → **SHORT** BTCUSDT.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**; 72h e descriptiv. Pauză de 3 zile.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de zile aleatoare din același an, la > 14 zile, de aceeași parte a EMA200 orare, același sens.
- **Null C:** zile cu q între 0,40 și 0,60, potrivite pe randamentul BTC în ziua D, până la 20, același sens.
- Câștigător = toate cele 6 criterii (Holm m = 2; ani pozitivi doar cei cu ≥ 20 de evenimente). Holm cumulat pe 320
  (contorul e 302 înainte de EC).

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | Pe ani |
|---|---|---|---|---|
| H1 primă → long | 90 | 2,32% | **1,30%** | 2021: 8, 2022: 6, 2023: 26, 2024: 22, 2025: 22, 2026: 6 |
| H2 discount → short | 110 | 3,02% | **1,54%** | 2021: 7, 2022: 24, 2023: 17, 2024: 22, 2025: 17, 2026: 23 |

Ambele trec, deci **rulează**. Contorul urcă de la 302 la 304.
