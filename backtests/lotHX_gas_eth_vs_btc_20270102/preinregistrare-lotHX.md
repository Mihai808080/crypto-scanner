# Lot HX — preînregistrare: comision ETH extrem → ETH față de BTC, 72h / 7 zile (2 ian. 2027)

Idee Mihai #3 din lista a treia din 2 ian. Scrisă **înainte** de MDE și de orice rezultat.

## Verificarea registrului
- **BT** (31 dec.) a testat comisionul mediu ETH (Coin Metrics, percentila ≥ 90 pe 90 de zile) → **LONG ETH** outright
  24h (respins; descriptiv 168h +2,2%, cât null B). Ținta de aici e **relativă**: ETH față de BTC, care n-a fost
  măsurată pe aceste zile. Declar contaminarea parțială: rezultatul ETH outright la 72h/168h a fost văzut în BT.
- HM (ETH/BTC extrem) condiționează pe preț, nu pe comisioane. EA (comisioane DeFi) e transversal pe protocoale.
- Ideea #2 (comision BTC / mempool → BTC 24–72h) = **dup BT-H2** (aceeași serie Coin Metrics, 24h respins, 72h văzut
  descriptiv acolo); sărită, nenumărată.

## Datele
- Coin Metrics Community (cache-ul BT): `FeeTotNtv` / `TxCnt` pentru ETH, zilnic. Base fee/blob fee separat nu e
  gratuit pe istoric lung; comisionul mediu pe tranzacție îl conține.
- Perpetuele Binance ETHUSDT și BTCUSDT (evkit).

## Semnalul (fără privire în viitor)
- x(D) = log(FeeTotNtv(D) / TxCnt(D)) pentru ETH. z(D) față de cele 90 de zile anterioare (≥ 60), fără ziua D.
- Eveniment: **z ≥ 2** (pragul din idee). Intrare D+1 01:00 UTC. Pauza = orizontul.
- Perechea: u = 0,5·r(ETH) − 0,5·r(BTC), bani = % din notionalul total, cost 0,14% pe notional (evkit pe fiecare picior).

## Ipoteze (m = 4)
| | poziție | orizont | mecanism |
|---|---|---|---|
| H1 | long ETH / short BTC | 72h | cerere on-chain reală pentru ETH |
| H2 | short ETH / long BTC | 72h | congestie din panică, ETH pierde |
| H3 | long ETH / short BTC | 168h | |
| H4 | short ETH / long BTC | 168h | |

## Poarta de putere (fixată acum)
MDE pe orizontul ipotezei, deff 3, Holm m = 4: **≤ 2,00%**. Ce nu trece se sare și nu se numără.

## Null-uri și criteriu (dacă ceva trece poarta)
Null B: zile aleatorii din același an, la > 14 zile de eveniment, aceeași poziție. Null C: zile cu |z| < 1 și
randament al perechii în ziua D apropiat. Criteriul de câștigător: cele 6 condiții standard.
