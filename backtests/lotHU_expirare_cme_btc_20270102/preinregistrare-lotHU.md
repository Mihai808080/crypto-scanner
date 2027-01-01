# Lot HU — preînregistrare: expirarea lunară a futures-urilor CME Bitcoin → revenirea / continuarea mișcării din săptămâna expirării (2 ian. 2027)

Idea 2 a lui Mihai (lista din 2 ian.). Regulile sunt fixate aici și în `lothu.py` (motorul orar `sigh.py` din lotul HO, neschimbat)
înainte de orice rulare cu semn. Prima etapă e doar puterea (`mde_HU.json`).

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision 2 × 0,05%, slippage și funding real. O singură intrare.

## Verificarea registrului (înainte de MDE), pentru toate cele 3 idei
- **Ideea 1 (spike Google Trends „bitcoin”, z pe 90 de zile → short BTC 72h): sărită, nenumărată.**
  - Registrul o are deja (rândul de după GT: „vârfuri Google Trends → short BTC 7 zile”, sărită ca familia BY/GC, fără API public stabil).
  - Date: Google Trends dă serie zilnică doar pe ferestre ≤ 9 luni și numai prin extragere neoficială, cu limite anti-bot pe care nu le
    ocolesc. Peste 9 luni rezoluția e săptămânală.
  - Putere: chiar cu o serie zilnică completă, același design aplicat pe vizualizările Wikipedia „Bitcoin” (lotul BY, zilnic din 2019) dă
    86 de evenimente și **MDE 72h 3,27%** (`putere_trends_proxy.py`, `mde_trends_proxy.json`), peste poarta de 2%. Google Trends, cu
    rezoluție mai slabă, nu poate avea mai multă putere.
- **Ideea 3 (coada validatorilor Ethereum → ETH vs BTC 7 zile): sărită, nenumărată = duplicat al lui GT.** Aceeași sursă gratuită
  (validatorqueue.com, istoric doar săptămânal până în mai 2025; beaconcha.in cere cont). GT n-a avut putere nici pe 72h
  (MDE 2,43% / 3,35%, 135 / 115 ev.). Pe 7 zile, cu pauză de 7 zile, evenimentele scad și dispersia crește, deci MDE e și mai mare.
- **Ideea 2 (acest lot)** față de loturile apropiate:
  - **DO** = expirarea lunară Deribit (ultima vineri, 08:00 UTC): deriva necondiționată, short 48h înainte / long 24h după — respins.
    Datele coincid aproape mereu cu expirarea CME (tot ultima vineri). Aici nu se testează deriva, ci **revenirea sau continuarea
    mișcării din săptămâna expirării**, la ora decontării CME, cu control pe celelalte vineri. Legătura cu DO e declarată.
  - **CK** = basis-ul CME; **DW** = gap-ul CME de weekend; **GS** = turn-of-month. Niciunul nu e condiționat de mișcarea săptămânii de expirare.
  - Nu e duplicat; se numără ce trece poarta.

## Regula
- Expirarea CME BTC: ultima vineri a lunii, 16:00 Londra. Dacă ziua nu e lucrătoare și la Londra, și în SUA, se ia ziua lucrătoare anterioară
  (în fereastră: 24 dec. 2020, 28 mar. 2024, 24 dec. 2025).
- Bara-semnal = ora care se închide la 16:00 Londra (15:00 UTC iarna, 14:00 UTC vara). Intrarea la 16:00 Londra, la open-ul barei următoare.
- r = randamentul perpetuei pe cele 112 ore până la decontare (luni 00:00 → vineri 16:00, iarna).

| | 24h | 72h |
|---|---|---|
| Revenire (contra lui r) | H1 | H3 |
| Continuare (în sensul lui r) | H2 | H4 |

- Holm m = 4 (ambele sensuri, ca sensul să nu fie ales după rezultat). Fereastra: oct. 2019 – nov. 2026.
- Null B: ore din același an, aceeași parte a EMA200 orare, la > 3 zile (100 de extrageri).
- **Null C: celelalte vineri (fără expirare), la aceeași oră Londra, cu r apropiat** (banda max(0,25%, 25% din |r|)), același sens.
  Separă efectul expirării de simpla revenire de vineri.
- Câștigător = cele 6 criterii sig2 plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 4). Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HU.json`)
| Ipoteze | Expirări | σ primar | MDE deff 3 (m = 4) | Decizie |
|---|---|---|---|---|
| H1 / H2 revenire / continuare 24h | 83 (ian. 2020 – nov. 2026; datele orare ale perpetuei încep în 2020) | 2,24% | **1,42%** | **rulează** |
| H3 / H4 revenire / continuare 72h | 83 | 4,21% | 2,67% | **sărite** fără putere (peste 2%) |

Rulează H1 și H2 (Holm rămâne m = 4). Contorul urcă cu 2: 470 → **472**. Ideile 1 și 3 nu se numără.
