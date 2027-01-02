# Lot BS — preînregistrare: ponderea volumului din orele asiatice (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Ideea
Între 00:00 și 08:00 UTC e zi în Asia (Coreea, China, Japonia, Asia de Sud-Est) și noapte în Europa și SUA. O zi în
care volumul unei monede se mută anormal spre aceste ore (față de celelalte monede și de propria istorie) e un val
de retail asiatic. Presupun că valul e urmat de scădere, adică mecanismul lui BC.

BS e măsurat **doar pe Binance**, prin ora din zi, și e o ipoteză nouă, socotită în contor. Nu confirmă BC.

## Semnalul (fără privire în viitor)
- x(i,D) = log(volumul quote 00–08 UTC / volumul quote 08–24 UTC), doar zile complete.
- y = x − mediana zilei (≥ 20 de monede). z = standardizare pe 30 de zile anterioare (≥ 20 valide).
- **H1:** z ≥ 2,5 → **SHORT**. **H2:** z ≤ −2,5 → **LONG**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**, cu pauză de 3 zile.
- Universul A ∪ seif, lichiditate ≥ 10 mil. USDT/zi, fereastra 1 mar. 2020 – 23 nov. 2026, costurile din evkit.

## Null-uri, criterii, contor
- Null B (regim) și null C (același randament în ziua D, pondere normală), ca la BN.
- Criteriul de câștigător are cele 6 condiții, cu Holm pe 2 în lot. Contorul cumulat e **189** (conservator).

## Puterea testului
MDE 72h (deff 3, lot), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: CU PUTERE
- 612 monede, 9.149 de evenimente.
- **H1 (SHORT):** 2.906 evenimente în 1.366 de zile-cluster, σ 72h 10,9%, **MDE 1,08%**, deci se rulează.
- **H2 (LONG):** 6.243 de evenimente în 1.906 zile-cluster, σ 72h 21,5%, **MDE 1,45%**, deci se rulează.
