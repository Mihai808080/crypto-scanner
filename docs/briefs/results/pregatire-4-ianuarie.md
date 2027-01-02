# Pregătire pentru 4 ianuarie: ce a rămas din cercetare (30 dec. 2026)

Rezumat pentru discuția cu Mihai. Detaliile fiecărui lot sunt în `loturi-BG-BM-2026-12-30.md` și în folderele
`backtests/lot*`.

## Pe scurt
- Sunt **521 de ipoteze** rulate cu semn, după poarta de putere. Contorul a început la 166 pe 29 dec.
- Ideile fără putere au fost sărite și nu se socotesc. Duplicatele au fost oprite înainte de date.
- Niciun lot din 30–31 dec. nu e câștigător după toate criteriile și după Holm cumulat. GK-K1 (Nasdaq) trece toate criteriile din lot, dar nu Holm cumulat.
- 31 dec. seara: GX a găsit, în afara ipotezei, că BTC merge **contra** gap-ului SPY în primele 4h ale sesiunii SUA (2020–2026, t ≈ 4 brut). Confirmarea pe 2015–2019 (GX2) a picat, iar Tokyo/Frankfurt (GZ) nu arată același lucru. În bani era oricum +0,03% net pe 4h. **Nu intră** pe listă. Confirmarea lui K1 pe DAX (HA) a picat și ea. 1 ian.: banda de zgomot originală și ORB-ul pe prima bară 5m din videoclipurile Algovibes (lotul HK, Nasdaq 2010–2026) au brut pozitiv peste permutări, dar costul îl mănâncă: respinse.
- Concluzia veche rămâne: singurul avantaj real, măsurat în bani, e **funding carry**.

## Ce se păstrează pentru 4 ianuarie
| Candidat | Ce face | Rezultat în bani | De ce e NECONFIRMAT |
|---|---|---|---|
| **BC** (#117) | Short 72h pe perpetua Binance după un salt al ponderii volumului Upbit (z ≥ 2,5) | **+1,26% net pe tranzacție**, 1.144 de tranzacții în 6 ani; toți anii pozitivi; portofoliu +14,4 N, scădere maximă −2,5 N | Nu trece Holm pe contorul cumulat. Fără primele 5% din tranzacții rămâne +0,05%. Cea mai rea tranzacție: −81% fără stop. |
| **GK-K1** (Nasdaq, nu crypto) | Long intraday pe indicele Nasdaq 100: banda de zgomot de la 09:30 + breakout 8 bare + SMA16 crescătoare + ER20 > 0,40, stop 2×ATR, trailing 3,5×ATR, flat la 16:00 | +0,088R net (p 0,009), 1.520 de tranzacții 2010–2026, adică +0,035% pe tranzacție; 12 din 16 ani pozitivi | Nu trece Holm cumulat. Avantajul e subțire: dispare la cost ≥ 2,5 bp pe picior (pe hârtie am pus 1,5 bp). Aproape tot câștigul vine după 2019. Datele sunt un CFD (HistData), nu QQQ/NQ real. Confirmarea preînregistrată pe alt indice, **DAX (lotul HA, 31 dec.), a picat**: −0,039R net (p 0,22), brut +0,098R mâncat de cost, din 2018 −0,106R. Rămâne neconfirmat și mai slab. |
| **GO** (trend BTC, lucrarea Zarattini–Pagani–Barbon 2025) | Long BTC când close-ul atinge maximul pe 5–360 de zile (9 modele, medie egală), stop care doar urcă pe mijlocul canalului, mărime pentru volatilitate 25%/an, rebalansare zilnică | 2012–2026: CAGR +36%, Sharpe 1,81, DD 19% net de 10 bp; bate null-ul de expunere; trece și Holm cumulat (M_CUM 500) | Pică la limită criteriul anilor (9 din 14 pozitivi). Partea nevăzută pozitivă vine din 2012–2014; de la publicare (mar. 2025) e −3%/an. E cel mai solid rezultat statistic din program, dar ultimii 2 ani sunt plați/negativi. |
| **CH-H3** | Short BTC 24h când soldurile USDT+USDC de pe burse scad (≤ p10) | +0,33% net (p 0,045), 5 din 6 condiții | Pică la Holm. Confirmarea preînregistrată CJ (semnal fără Binance) dă −0,03%. |

## Încercările de confirmare pe istoric s-au epuizat
BC a fost încercat pe toate piețele de retail separate cu date gratuite:

| Piață | Lot | Rezultat |
|---|---|---|
| Bithumb (Coreea) | BD | fără putere |
| monedele mari „văzute” (Upbit) | BE | fără putere |
| Coinbase (SUA) | BF | fără putere |
| Bybit | BI | nimic |
| BtcTurk (Turcia) | CE | cât controlul |
| Indodax (Indonezia) | EG | fără putere |
| bitbank (Japonia) | EI | fără putere |

Pe celelalte burse volumul e concentrat pe monedele mari, care sunt în afara universului „nevăzut”. **Nu mai există o
piață istorică independentă pe care să se poată confirma BC.**

## O confirmare înainte (forward) ar dura ani
- **BC** dă ~16 semnale pe lună, cu σ 72h 10,5%. Ca efectul de +1,26% să fie detectat cu 80% putere trebuie **~760 de
  tranzacții noi, adică ~4 ani**. Chiar și cu 50% putere sunt ~2 ani.
- **CH-H3** dă ~40 de semnale pe an, iar efectul e mic (+0,33%). Ar trebui **peste 10 ani**.
- Deci pe 4 ian. decizia nu e „confirmăm și apoi tranzacționăm”. Variantele sunt:
  1. **Doar urmărire pe hârtie**, cu regula înghețată, fără bani. E cea mai sigură, dar nu decide nimic curând.
  2. **Sumă foarte mică pe BC**, cu stop de siguranță: de exemplu 1–2% din cont pe tranzacție și stop 25–40%. Stopul e
     ales după date (post-hoc), deci nu e o regulă validată. Riscul e că BC să fie noroc pe 1 din ~521 de încercări.
  3. **Nimic.**
- Aceasta e **decizia lui Mihai**. Nu am pornit niciun lane și nicio postare.

## Ce rulează și ce trebuie curățat
- **Colectorul de ziduri false** (`D:\FalseWalls`) rulează din 30 dec. 09:36 pe BTC și ETH. La ultima verificare era
  live, cu ~69 MB RAM.
- **Cache-uri de șters după 4 ian.** (`backtests/perp_univ/.cache/`): lotDM, lotDP, lotDT, lotDR, lotDU, lotDY,
  lotDZ, lotEA–lotEM, indodax, bitbank, k5_* (1 GB). Lista completă e în raport, la „Date descărcate”.
- **PR-uri deschise, fără merge** (doar Mihai face merge): #119 (loturile), #120 (linia de log la livrarea Telegram).

## Contorul și Holm cumulat
Loturile au folosit M_CUM = 320 pentru Holm cumulat. Contorul e 521 (lotul GK a trecut de 400 → M_CUM = 500; lotul IO a trecut de 500 → de la IO se rulează cu M_CUM = 600). Orice lot nou de acum se rulează cu
**M_CUM = 400**, un prag mai strict, fixat aici înainte de date. Dacă contorul trece de 400, loturile de după se rulează cu
**M_CUM = 500** (fixat pe 31 dec., înainte de orice astfel de lot).
