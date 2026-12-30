# Lot CH — preînregistrare: arderile de stablecoin și soldurile de stablecoin de pe burse (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
- **Emisiunea mare (mint) → long** e **duplicat**: e lotul BW (respins, −0,35%). Nu se mai testează și nu se
  numără.
- **Arderea mare (burn) → short** e coada opusă, netestată. Se socotește.
- **Soldurile de stablecoin de pe burse** n-au fost testate niciodată (BX a folosit BTC/ETH pe burse). Se socotesc.
- Ideea vine de la Mihai (31 dec.).

## Datele
- Oferta USDT+USDC: același fișier ca BW (DeFiLlama `stablecoincharts`, `.cache/lotBW/stable.json`).
- Soldurile burselor: DeFiLlama `api.llama.fi/protocol/<bursă>`, câmpul `tokensInUsd`, doar USDT+USDC, instantaneele
  de la 00:00 UTC. Bursele cu date: Binance, OKX, Bybit, Bitfinex, KuCoin, Gate, HTX, Crypto.com, Bitget (Kraken,
  Coinbase și Deribit n-au date). Istoric din 12 nov. 2022. Cache în `.cache/lotCH/`.
- BTCUSDT perpetual Binance (evkit).

## Semnalele (fără privire în viitor)
- **H1 (arderi):** exact regula BW cu semnul inversat. x(D) = S(D)/S(D−1) − 1, z față de cele 90 de zile anterioare
  (minimum 60). Eveniment: **z ≤ −2** → **SHORT BTC**, intrare la D+1 01:00 UTC, 24h.
- **Soldurile burselor:** pentru ziua D, y(D) = Σ_e [B_e(D+1) − B_e(D)] / Σ_e B_e(D), unde B_e(t) e instantaneul de
  la 00:00 UTC. Suma se ia doar pe bursele cu ambele instantanee, ca să nu apară salturi când o bursă intră în date.
  y(D) se cunoaște în D+1 la 00:00. p(D) = percentila față de cele 90 de zile anterioare (minimum 60).
  - **H2:** p ≥ 0,90 (bani proaspeți pe burse) → **LONG BTC**.
  - **H3:** p ≤ 0,10 (stablecoins retrase de pe burse) → **SHORT BTC**.
  - Intrarea e la D+1 06:00 UTC (marjă pentru întârzierea DeFiLlama), 24h.
- **Ieșirea după 24h (primar)**, 72h descriptiv. Pauza e de 1 zi. Fereastra: H1 din mar. 2020, H2–H3 din
  feb. 2023 (după încălzire), până pe 23 nov. 2026.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, cu BTC de aceeași parte a
  EMA200 orare, aceeași direcție și aceeași oră.
- **Null C (potrivit):** până la 20 de zile normale (H1: |z| < 1; H2–H3: 0,25 ≤ p ≤ 0,75), la mai mult de 7 zile
  distanță, cu randamentul BTC în ziua D apropiat (bandă max(1%, 25% din |ret|)), aceeași direcție.

## Criterii, contor
- Cele 6 condiții, Holm pe 3 în lot. Holm cumulat pe **220** (conservator; contorul real e 201 înainte de CG/CH).

## Puterea testului
MDE 24h (deff 3, lot, m = 3), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | σ 24h | MDE 24h (m = 3) | decizie |
|---|---|---|---|---|
| H1 arderi → short | 50 (2–18 pe an) | 2,6% | 2,07% | **sărită** (nu se numără) |
| H2 bani pe burse → long | 147 (2023–2026: 30 / 46 / 36 / 35) | 2,8% | 1,31% | se rulează |
| H3 retrageri de pe burse → short | 162 (32 / 46 / 38 / 46) | 2,1% | 0,93% | se rulează |
- Holm în lot rămâne pe m = 3, conservator. Contorul real crește cu 2.

## Rezultatul (rulare cu semn): H2 RESPINS, H3 NECONCLUDENT (promițător, pică la Holm)
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H2 bani pe burse → long | 147 | 0,00% | 0,99 | +0,02% (p 0,92) | −0,11% (p 0,67) | 3/4 | −0,38% | **RESPINS** |
| H3 retrageri de pe burse → short | 162 | **+0,33%** | **0,045** | +0,54% (p 0,002), pct 100% | +0,61% (p 0,0002) | **4/4** | +0,05% | **NECONCLUDENT** |

- H3 trece 5 din 6 condiții: bate null B (percentila 100%), diferența față de null B și față de null C e pozitivă
  și semnificativă, toți cei 4 ani sunt pozitivi și rămâne pozitiv fără primele 5%. **Pică la Holm în lot**:
  p 0,045 > 0,05/3. Nu e câștigător.
- Pe 72h (descriptiv): +0,55% (p 0,07), față de null C +1,08% (p 0,0005).
- Ce înseamnă: când stablecoins pleacă anormal de mult de pe burse, BTC tinde să scadă a doua zi față de zilele
  comparabile. Ideea e verosimilă (lichiditate retrasă), dar efectul net e mic (+0,33%, cost 0,14%) și are doar
  4 ani de date. Se cere o confirmare preînregistrată pe date independente (lotul CJ). **Nu e regulă, nu e lane.**
- Contorul cumulat de ipoteze testate: 203 → **205**.
