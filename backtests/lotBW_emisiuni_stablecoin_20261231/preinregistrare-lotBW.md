# Lot BW — preînregistrare: emisiunile nete de stablecoin ca bani noi intrați în piață (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
Nicio ipoteză testată (registry, loturile A–BV, runda „ochi noi” din 22 dec.) nu folosește oferta de stablecoin.
Este nouă și se socotește în contor. Pe drum am verificat și am respins două idei:
- **Fear & Greed** e duplicat: a fost testat negativ pe 22 dec. Nu se numără.
- **Deribit DVOL** nu are date: API-ul e oprit.

## Ideea
Când Tether și Circle emit mult într-o zi, intră dolari noi în cripto, de regulă pentru a cumpăra. Presupun că o
zi cu emisiune netă anormal de mare e urmată de **creștere** în următoarele 24h.

## Datele
- Sursa e DeFiLlama Stablecoins API (public): `stablecoincharts/all`, USDT (id 1) și USDC (id 2), oferta
  circulantă zilnică în USD.
- S(D) = USDT + USDC. Doar zilele care au ambele valori.

## Semnalul (fără privire în viitor)
- x(D) = S(D) / S(D−1) − 1, adică emisiunea netă relativă a zilei.
- z(D) = standardizarea lui x(D) față de cele 90 de zile anterioare (≥ 60 valide).
- **Eveniment:** z(D) ≥ 2.
- **H1:** LONG BTC (perpetual Binance). **H2:** LONG ETH.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**. 72h și 168h se raportează descriptiv.
- Pauza e de 1 zi. Fereastra e 1 mar. 2020 – 23 nov. 2026, cu costurile din evkit.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, de aceeași parte a
  EMA200 orare.
- **Null C (potrivit):** zile cu |z| < 1 și randament în ziua D apropiat (bandă max(1%, 25% din |ret D|)).
- Criteriul de câștigător are cele 6 condiții, cu Holm pe 2 în lot. Holm cumulat se raportează pe **192**.

## Puterea testului
MDE 24h (deff 3, lot), nesemnat. **Se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn
- Sunt 92 de zile cu emisiune anormală (z ≥ 2) în fereastră, câte 7–27 pe an.
- **H1 (BTC):** σ 24h 3,1%, **MDE 1,71%**, deci se rulează.
- **H2 (ETH):** σ 24h 4,9%, **MDE 2,71%**, deci **sărit**.
- Holm în lot rămâne pe m = 2, conservator. Contorul real crește cu 1.
- Doar 2 ani au ≥ 20 de evenimente, deci criteriul „ani pozitivi ≥ 2/3” se judecă pe acei 2 ani.

## Rezultatul (rulare cu semn): RESPINS
| Ipoteza | n | net 24h | p | − null B | − null C | mediana | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 BTC long | 92 | −0,35% | 0,29 | −0,26% | −0,25% | −0,31% | −0,69% | **RESPINS** |

- Descriptiv: la 72h și 168h rezultatul e ușor pozitiv (+0,59% / +0,82%), dar cât null B (p ≥ 0,37).
- Contorul cumulat de ipoteze testate: 180 → **181**.
