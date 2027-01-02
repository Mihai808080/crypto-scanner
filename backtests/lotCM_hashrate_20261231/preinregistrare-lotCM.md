# Lot CM — preînregistrare: hashrate și ajustarea de dificultate Bitcoin (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare pe BTCUSDT perpetual.

## Verificarea registrului
- Hashrate-ul și dificultatea n-au fost testate. BT (congestie on-chain) și BV (adrese active) sunt alte metrici
  on-chain. Ideea vine de la Mihai (31 dec.). **Mihai a cerut explicit: întâi puterea, și se sare dacă nu trece.**

## Datele
- blockchain.info charts: `hash-rate` și `difficulty`, valori zilnice (`sampled=false`). Cache în `.cache/lotCM/`.

## Semnalul (fără privire în viitor)
- **H1:** hr7(D) = media hashrate-ului pe D−6..D / media pe D−13..D−7 − 1. p(D) = proporția din cele 365 de zile
  anterioare (minimum 180) cu hr7 mai mic. p ≤ 0,10 (scădere mare, capitulare de mineri) → **LONG BTC**.
- **H2:** ajustare de dificultate ≤ −5% față de valoarea zilei anterioare → **LONG BTC**.
- Intrarea e la D+1 06:00 UTC, **ieșirea după 168h (primar, „săptămâna următoare”)**; 72h descriptiv. Pauza e de
  7 zile. Fereastra: 1 ian. 2020 – 22 nov. 2026. Null-urile și criteriile sunt ca la CK; Holm cumulat pe 230.

## Puterea testului
MDE 168h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat): AMBELE FĂRĂ PUTERE → SĂRITE, nenumărate
| Ipoteza | evenimente | σ 168h | MDE 168h | decizie |
|---|---|---|---|---|
| H1 scădere mare de hashrate pe 7 zile → long | 80 (12/8/10/9/15/13/13) | 8,0% | 4,77% | **sărit** |
| H2 ajustare de dificultate ≤ −5% → long | 13 | 5,0% | 7,43% | **sărit** |

- Ajustările de dificultate ≤ −5% din 2020 sunt doar 15 (13 după pauza de 7 zile): 5 în 2020, 4 în 2021 (interdicția
  din China), 1 în 2022, 1 în 2025, 4 în 2026.
- La H1, o săptămână de BTC are σ ≈ 8%; pentru MDE 2% ar trebui ~460 de evenimente independente, adică de ~6 ori mai
  multe decât există în 7 ani.
- Rularea cu semn nu s-a făcut. Contorul rămâne **213**.
