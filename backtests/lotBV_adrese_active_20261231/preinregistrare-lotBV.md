# Lot BV — preînregistrare: activitatea rețelei (adrese active) ca semnal de cerere (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
- Singurul test on-chain este BT (comisionul mediu pe tranzacție, doar ETH și BTC, respins).
- BV folosește altă măsură (numărul de adrese active, adică utilizatori, nu prețul spațiului în bloc) și alt univers
  (alt-uri din universul nevăzut A ∪ seif). Este o ipoteză nouă și se socotește în contor.

## Ideea
O zi în care o rețea are anormal de multe adrese active (față de propria istorie și de celelalte rețele) înseamnă
utilizatori noi sau mutări masive: cerere pentru token. Presupun că este urmată de **creștere**. Simetric, o zi
cu activitate anormal de mică precede **scăderea**.

## Datele
- Sursa e Coin Metrics Community API, metrica `AdrActCnt`, zilnic, 1 iun. 2019 – 30 nov. 2026.
- Lista activelor (fixă) e numele nativ sau principal, mapat la perpetua Binance `<SIMBOL>USDT`:
  1inch aave ada algo alpha ant avaxc bal bat bch bnb comp crv dash dgb doge dot eos etc flow_native ftt icp knc ldo
  link lpt lrc_eth ltc mana matic_eth mkr neo omg perp pol_eth qnt ren snx srm sushi trx uma uni xem xlm xrp xtz
  yfi zec zrx.
  - `shib_eth` se mapează la 1000SHIBUSDT.
  - Copiile împachetate (`*_eth` ale unor lanțuri native, de ex. `zil_eth`, `vet_eth`) și stablecoin-urile nu se
    folosesc.
- **Se păstrează doar perpetuele din universul A ∪ seif.** BTC și ETH nu sunt în el.

## Semnalul (fără privire în viitor)
- x(i,D) = log AdrActCnt. y = x − mediana zilei (≥ 15 rețele). z = standardizarea lui y pe cele 30 de zile
  anterioare (≥ 20 valide).
- **H1:** z ≥ 2,5 → **LONG**. **H2:** z ≤ −2,5 → **SHORT**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**. 24h și 168h se raportează descriptiv.
- Pauza e de 3 zile pe monedă și ipoteză.
- Fereastra e 1 mar. 2020 – 23 nov. 2026, lichiditate ≥ 10 mil. USDT/zi, costurile din evkit.

## Null-uri, criterii, contor
- Null B (regim) și null C (|z| < 1, randament apropiat în ziua D), ca la BS.
- Criteriul de câștigător are cele 6 condiții, cu Holm pe 2 în lot. Contorul cumulat se raportează pe **192**
  (conservator).

## Puterea testului
MDE 72h (deff 3, lot), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat): FĂRĂ PUTERE, SĂRIT
- Sunt 33 de rețele din universul A ∪ seif, cu 1.425 de evenimente.
- **H1 (LONG):** 1.054 de evenimente în 801 zile-cluster, σ 72h 13,5%, **MDE 2,22%**, deci nu se rulează.
- **H2 (SHORT):** 371 de evenimente în 263 de zile-cluster, σ 72h 8,9%, **MDE 2,46%**, deci nu se rulează.
- Etapa cu semn nu s-a rulat, iar contorul nu crește. Pragul nu se relaxează după vederea MDE.
