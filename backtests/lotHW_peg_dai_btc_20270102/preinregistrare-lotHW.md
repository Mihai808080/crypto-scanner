# Lot HW — preînregistrare: abaterea DAI de la 1 $ (Coinbase) → BTC 24h / 72h (2 ian. 2027)

Idee Mihai #1 din lista a treia din 2 ian. Scrisă **înainte** de descărcarea orară, de MDE și de orice rezultat.

## Verificarea registrului
- Nicio ipoteză nu folosește peg-ul DAI, USDC sau USDe. Cea mai apropiată este **EC** (prima USDT față de dolar pe
  Coinbase → BTC 24h, respins). Alt activ (DAI e colateralizat on-chain, reacționează la levierul DeFi și la
  lichidări, nu la intrările de dolari pe bursele offshore). Suprapunerea pe zile cu EC se raportează descriptiv.
- DV (rotația USDC), BW (mint stablecoin) și HH (oferta USDT+USDC) măsoară cantitatea, nu prețul. Nu sunt duplicate.
- **USDe** are istoric doar din 2024, iar **USDC** nu are piață în dolari pe Coinbase (e chiar moneda de decontare);
  pe Binance USDC/USDT amestecă abaterea USDT. Rămâne doar DAI-USD.

## Datele
- Coinbase Exchange API public, lumânări 1h `DAI-USD`, de la 30 apr. 2020 până la delistare (mai 2026).
- BTC: perpetua Binance BTCUSDT (evkit/sig2), bani = % din notional, net de comision, slippage și funding real.

## Semnalul (fără privire în viitor)
- p(D) = media închiderilor orare DAI-USD din ziua D (UTC, ≥ 20 de ore) − 1.
- z(D) față de cele 90 de zile anterioare (≥ 60 valide), fără ziua D (`S.z_prior`).
- Prag **|z| ≥ 2**. Pragul absolut de 0,3% din idee dă prea puține zile; numărul zilelor cu |p| > 0,3% se
  raportează descriptiv.
- Intrare D+1 01:00 UTC. Pauza = orizontul (1 zi la 24h, 3 zile la 72h).

## Ipoteze (m = 8)
| | coadă | poziție BTC | orizont | mecanism |
|---|---|---|---|---|
| H1 | DAI peste peg (z ≥ 2) | SHORT | 24h | fugă în stablecoin / delevier continuă |
| H2 | DAI peste peg | LONG | 24h | revenire după panică |
| H3 | DAI sub peg (z ≤ −2) | SHORT | 24h | stres pe colateral se extinde |
| H4 | DAI sub peg | LONG | 24h | revenire |
| H5–H8 | la fel ca H1–H4 | | 72h | |

Holm pe 8 în lot; contorul cumulat crește doar cu ipotezele care trec poarta (M_CUM 500).

## Poarta de putere (fixată acum)
MDE pe orizontul primar al fiecărei ipoteze, deff 3, lot: **≤ 2,00%**. Ce nu trece se sare și nu se numără.
Designul nu se schimbă după MDE.

## Null-uri (motorul sig2)
- **Null B:** zile aleatorii din același an, de aceeași parte a EMA200, la distanță de eveniment, aceeași direcție.
- **Null C:** zile cu DAI normal (|z| < 1) cu randament BTC în ziua D apropiat.

## Criteriul de câștigător (toate 6)
Holm pe lot cu media netă > 0; bate percentila 95 a null B; diferența față de null B > 0 cu p < 0,05; față de
null C > 0 cu p < 0,05; ≥ 2/3 din ani pozitivi; media fără top 5% > 0.
