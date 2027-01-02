# Lot DO — preînregistrare: expirarea lunară a opțiunilor Deribit, pe BTC și ETH (31 dec. 2026)

**Unitatea:** bani, % din notional pe tranzacție, net de comision, slippage și funding real (perpetue Binance). Null-urile
sunt în aceeași unitate.

## Verificarea registrului
- CI a testat skew-ul Deribit înainte de expirarea **zilnică**. Pinning-ul la max-pain a fost sărit, fiindcă nu există OI
  istoric pe strike.
- CK a folosit scadența CME doar ca să calculeze basis-ul.
- V2 (efectul de început de lună) și BZ (lunea) sunt alte zile ale calendarului.
- Nimic n-a testat **mișcarea prețului în jurul expirării lunare** (ultima vineri a lunii, 08:00 UTC), unde e concentrat
  cel mai mare open interest pe opțiuni. DO e nou și se socotește.

## Ideea
- Dealerii care își acoperă pozițiile în jurul expirării ar apăsa prețul în zilele dinainte. Varianta populară e „prețul
  cade spre expirare”.
- După expirare, acoperirea dispare și prețul ar reveni.

## Regula
- Expirarea = ultima vineri din fiecare lună, 08:00 UTC, ian. 2020 – nov. 2026. Pentru BTCUSDT și ETHUSDT (perpetue
  Binance, bare orare, costuri din evkit):
  - **H1:** **SHORT** de miercuri 08:00 până vineri 08:00 (48h, primar), înaintea expirării.
  - **H2:** **LONG** de vineri 08:00 până sâmbătă 08:00 (24h, primar), după expirare.
- Expirările trimestriale (mar., iun., sep., dec.) sunt doar descriptive.

## Null-uri, criterii, contor, putere
- **Null B:** aceeași fereastră în 100 de vineri aleatoare **fără** expirare lunară, aceeași monedă, același an. Separă
  expirarea de efectul de vineri / weekend.
- **Null C:** aceeași fereastră exact cu o săptămână înainte.
- Câștigător = toate 6 (Holm m = 2; ani pozitivi socotiți doar cei cu ≥ 10 evenimente). Holm cumulat pe 320 (contorul e
  283 înainte de DO).
- Clusterele sunt expirările: BTC și ETH în aceeași zi formează un cluster.
- **Poarta:** MDE ≤ 2% pe orizontul primar, în ambele variante (deff 3 și pe clustere-expirări).

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | expirări | σ | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 short 48h înainte | 166 | 83 | 4,56% | 1,89% | 1,48% | **rulează** |
| H2 long 24h după | 166 | 83 | 3,07% | 1,27% | 0,99% | **rulează** |

- Ambele trec poarta, H1 la limită. Contorul urcă de la 283 la 285.

## Rezultat (rulare cu semn, după publicarea etapei de putere): AMBELE RESPINSE
| Ipoteza | net / tranzacție | p | brut / cost | față de null B | față de null C | fără top 5% |
|---|---|---|---|---|---|---|
| H1 short 48h înainte | +0,27% | 0,58 | +0,41% / 0,14% | +0,68% (p 0,18) | +0,82% (p 0,31) | −0,36% |
| H2 long 24h după | +0,04% | 0,90 | +0,18% / 0,14% | +0,18% (p 0,58) | +0,38% (p 0,42) | −0,32% |

- H1: 5 ani din 7 sunt pozitivi, dar 2022 (−1,86%) și 2023 (−1,49%) sunt negativi. Fără primele 5% iese −0,36%, iar față
  de null B ajunge doar la 94% (sub 95%).
- La expirările trimestriale: H1 +0,03%, H2 −0,68%.
- Concluzie: nu există o mișcare a prețului legată de expirarea lunară care să se poată exploata.
