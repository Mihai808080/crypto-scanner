# Lot BT — preînregistrare: congestia on-chain ca semnal de cerere (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
Nicio ipoteză testată până acum (registry, loturile A–BS) nu folosește date on-chain de comisioane, gas sau mempool.
BT e o ipoteză nouă și se socotește în contor.

## Ideea (de la Mihai)
Când rețeaua e congestionată, oamenii plătesc mai mult ca să tranzacționeze on-chain. Asta e cerere reală pentru
monedă (mutări spre burse, DeFi, mint-uri). Presupun că o zi cu comision anormal de mare e urmată de **creșterea**
monedei rețelei în următoarele 24h.

## Datele
- Sursa e Coin Metrics Community API (public, fără cheie), zilnic, din 1 iun. 2019 până în 30 nov. 2026.
- Metricile sunt `FeeTotNtv` (comisioanele totale ale zilei, în unități native) și `TxCnt` (numărul de tranzacții).
- Metricile medii (`FeeMeanNtv`, `FeeMedNtv`) și cele în USD nu sunt disponibile gratuit, deci folosesc raportul.

## Semnalul (fără privire în viitor)
- x(D) = log(FeeTotNtv(D) / TxCnt(D)), adică comisionul mediu pe tranzacție, în ETH, respectiv BTC.
- p(D) = proporția din cele 90 de zile anterioare (D−90 … D−1, minimum 60 valide) cu x < x(D).
  Este percentila mobilă și nu folosește ziua D în propria fereastră.
- **Eveniment:** p(D) ≥ 0,90.
- **H1:** comision ETH anormal → **LONG ETH** (perpetual Binance ETHUSDT).
- **H2:** comision BTC anormal → **LONG BTC** (perpetual Binance BTCUSDT).
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**. 72h și 168h se raportează descriptiv.
- Pauza e de 1 zi, deci tranzacțiile de 24h nu se suprapun.
- Fereastra semnalului e 1 mar. 2020 – 23 nov. 2026, cu costurile din evkit.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, de aceeași parte a
  EMA200 orare, aceeași direcție.
- **Null C (potrivit):** până la 20 de zile cu comision normal (p < 0,5), la mai mult de 7 zile distanță, cu
  randament în ziua D apropiat (bandă max(1%, 25% din |ret D|)). Null C controlează faptul că zilele cu comisioane
  mari sunt adesea zile cu mișcări mari de preț.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%).
- Holm se raportează și pe contorul cumulat, **190** (conservator).
- BTC și ETH nu fac parte din universul A/seif (au fost monedele de selecție ale cercetării vechi). Semnalul
  on-chain nu a fost niciodată măsurat pe ele, deci nu e o reutilizare.

## Puterea testului
MDE 24h (deff 3, lot), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: CU PUTERE
- **H1 (ETH):** 372 de evenimente, σ 24h 5,4%, **MDE 1,49%**, deci se rulează.
- **H2 (BTC):** 294 de evenimente, σ 24h 4,3%, **MDE 1,33%**, deci se rulează.
- Evenimentele sunt pe toți anii 2020–2026 (ETH: 20–101 pe an; BTC: 16–72 pe an).

## Rezultatul (rulare cu semn): RESPINS, ambele ipoteze
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 ETH long | 372 | +0,32% | 0,26 | +0,20% (p 0,46) | +0,35% (p 0,19) | 3/7 | −0,39% | **RESPINS** |
| H2 BTC long | 294 | −0,14% | 0,57 | −0,12% | −0,22% | 4/7 | −0,64% | **RESPINS** |

- Descriptiv: ETH pe 168h face +2,2%, dar null B (zile aleatoare de același regim) face aproape la fel
  (diferență +0,68%, p 0,31). Este deriva ETH din perioadele cu comisioane mari, nu efectul comisionului.
  Orizontul nu e cel primar și nu se reia.
- Contorul cumulat de ipoteze testate: 176 → **178**.
