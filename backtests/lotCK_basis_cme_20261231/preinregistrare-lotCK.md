# Lot CK — preînregistrare: basis-ul anualizat CME BTC (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare pe BTCUSDT perpetual.

## Verificarea registrului
- Basis-ul futures CME n-a fost testat. Din familia CME s-a testat doar gap-ul de weekend (lotul O); funding-ul
  perpetualelor (F1/F2, BJ, BL) e alt instrument. Ideea vine de la Mihai (31 dec.) și se socotește în contor.

## Datele
- Yahoo Finance `BTC=F` (contractul CME front-month continuu, bare zilnice din 2018). **Verificare empirică:** prețul
  barei e prețul de decontare de la 15:00 ora Chicago. Cu spotul luat la 15:00 Chicago, diferența mediană de la o zi la
  alta a basis-ului brut e 0,13%, față de 0,51% la 16:00 și 0,54% la 14:00. Cache în `.cache/lotCK/yahoo_btcf.json`.
- Spot = open-ul orei de la 15:00 Chicago a aceleiași zile, de pe BTCUSDT perpetual Binance (evkit).

## Semnalul (fără privire în viitor)
- Scadența front-month = ultima vineri a lunii. În ziua expirării și după ea se trece pe luna următoare. dte = zile
  până la scadență; **zilele cu dte < 7 se exclud**, fiindcă anualizarea explodează aproape de expirare.
- basis(D) = (F/S − 1) · 365 / dte.
- dev(D) = basis(D) − mediana celor 30 de zile de tranzacționare anterioare (minimum 20).
- p(D) = proporția din cele 120 de valori dev anterioare (minimum 60) mai mici decât dev(D).
- **H1:** p ≥ 0,90 (basis umflat anormal, piață supraîncălzită) → **SHORT BTC** (contrarian).
- **H2:** p ≤ 0,10 (basis comprimat anormal) → **LONG BTC** (contrarian).
- Decontarea e la 15:00 Chicago (20:00–21:00 UTC). **Intrarea e la D+1, 01:00 UTC** (≥ 4h după decontare), **ieșirea
  după 24h (primar)**; 72h descriptiv. Pauza e de 1 zi. Fereastra: 1 ian. 2020 – 23 nov. 2026. CME nu tranzacționează
  în weekend, deci nu există semnale sâmbăta și duminica.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, cu BTC de aceeași parte a
  EMA200 orare, aceeași direcție și aceeași oră (01:00).
- **Null C (potrivit):** până la 20 de zile cu basis normal (0,25 ≤ p ≤ 0,75), la mai mult de 7 zile distanță, cu
  randamentul BTC din ziua D apropiat (bandă max(1%, 25% din |ret|)), aceeași direcție.

## Criterii, contor
- Cele 6 condiții, Holm pe 2 în lot. Holm cumulat pe **230** (contorul real e 209 înainte de CK).

## Puterea testului
MDE 24h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
- 1.426 de zile cu basis valid (2020–2026). Basis-ul anualizat median pe ani: 2020 12,2%, 2021 4,6%, 2022 −0,5%,
  2023 9,0%, 2024 10,5%, 2025 8,5%, 2026 4,7%. 1.346 de zile cu percentilă.

| Ipoteza | evenimente | σ 24h | MDE 24h | decizie |
|---|---|---|---|---|
| H1 basis umflat → short | 142 (2020: 11 … 2026: 21) | 3,0% | 1,34% | se rulează |
| H2 basis comprimat → long | 146 (2020: 8 … 2026: 21) | 3,3% | 1,47% | se rulează |

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 basis umflat → short | 142 | −0,21% | 0,40 | −0,07% (p 0,80) | −0,21% (p 0,42) | 3/7 | −0,61% | **RESPINS** |
| H2 basis comprimat → long | 146 | −0,15% | 0,59 | −0,11% (p 0,70) | −0,19% (p 0,49) | 3/7 | −0,55% | **RESPINS** |

- Brutul e aproape zero pe ambele (−0,07% și −0,01%), iar costul de 0,14% îl duce pe minus.
- **Observație descriptivă, nepromovată:** pe 72h, H1 are semn opus și puternic: −1,55% pentru short (p 0,001; −1,26%
  față de null B, −1,40% față de null C). Adică după un basis umflat anormal BTC a continuat să urce 3 zile (momentum,
  nu revenire). E 72h, nu orizontul primar, iar direcția e opusă celei preînregistrate: ar fi o ipoteză nouă aleasă
  după date. Nu intră pe lista de 4 ianuarie.
- Contorul cumulat de ipoteze testate: 209 → **211**.
