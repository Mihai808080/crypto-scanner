# Lot BZ — preînregistrare: efectul zilei de luni (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare pe zi. Null-urile
sunt în aceeași unitate.

## Verificarea registrului
- Nicio ipoteză testată până acum nu compară zilele săptămânii. Registrul, loturile A–BY și rundele „ochi noi”
  (trader-lab) nu au o asemenea variabilă.
- Loturile de calendar testate sunt altele: faza lunii (lot 6, 28 dec.), ora de deschidere US (AE), gap-ul CME (O),
  ponderea volumului din weekend (BP, sărit) și orele asiatice (BS). Lunea apare doar ca zi de rebalansare în
  rotații (BR, C1), nu ca efect.
- BZ e o ipoteză nouă și se socotește în contor.

## Ideea (din literatură)
Studiile pe BTC (Caporale și Plastun 2019; Aharon și Qadan 2019, date 2013–2017) au găsit randamente mai mari lunea.
Explicația propusă: după weekendul cu lichiditate mică, banii instituționali și știrile acumulate intră lunea.
Testez dacă efectul există în afara perioadei acelor studii (2020–2026), net de costuri.

## Semnalul (calendar, cunoscut dinainte)
- **H1:** **LONG BTC** (perpetual Binance BTCUSDT) în fiecare luni: intrare luni 00:00 UTC, ieșire marți 00:00 UTC
  (24h, primar).
- **H2:** **LONG pe coșul egal ponderat** al perpetuelor din universul A∪B (613 monede, cele cu lichiditate ≥ 10M în
  ziua respectivă, minimum 50), cu aceleași ore.
- Fereastra e 2 mar. 2020 – 23 nov. 2026, cu costurile din evkit (o intrare și o ieșire pe zi). Fiecare luni e un
  singur eveniment și un singur cluster.

## Null-uri
- **Null B (regim):** 100 de alte zile (marți–duminică) aleatoare din același an, la mai mult de 7 zile distanță,
  cu BTC de aceeași parte a EMA200 orare la 00:00, aceeași direcție, aceleași ore. Întrebarea e chiar asta: lunea
  față de celelalte zile, în același regim.
- **Null C (potrivit):** până la 20 de alte zile cu randamentul zilei precedente apropiat de cel al duminicii
  (bandă max(1%, 25% din |ret|); pe BTC pentru H1, pe coș pentru H2), la mai mult de 7 zile distanță. Controlează
  revenirea sau continuarea după ziua precedentă.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%).
- Holm se raportează și pe contorul cumulat, **195** (conservator; contorul real e 187 înainte de BU și BZ).
- Descriptiv, după rezultatul primar: tabelul tuturor zilelor săptămânii (brut și net, coș și BTC). Nu se aleg alte
  zile din el.

## Puterea testului
MDE 24h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
| Ipoteza | zile de luni | σ 24h | MDE 24h (deff 3, m = 2) | decizie |
|---|---|---|---|---|
| H1 BTC long luni | 352 (2020–2026) | 3,8% | 1,07% | se rulează |
| H2 coș A∪B long luni | 302 (2021–2026) | 5,3% | 1,64% | se rulează |

- Coșul începe în 2021: în 2020 nu există încă 50 de monede lichide în ziua respectivă.

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 BTC long luni | 352 | +0,26% | 0,19 | +0,35% (p 0,08) | +0,31% (p 0,13) | 3/7 | −0,26% | **RESPINS** |
| H2 coș long luni | 302 | −0,41% | 0,18 | −0,25% (p 0,41) | −0,13% (p 0,69) | 1/6 | −1,03% | **RESPINS** |

- BTC lunea bate media zilelor aleatoare (percentila 100% față de null B), dar diferența nu e semnificativă
  (p 0,08), vine din 2020 și 2024 și dispare fără primele 5% din zile. Pică 4 din 6 criterii.
- Descriptiv, toate zilele (net 24h, BTC / coș): luni +0,26% / −0,41%, marți −0,17% / −0,35%, miercuri +0,31% /
  −0,05%, joi −0,37% / −0,44%, vineri −0,10% / +0,05%, sâmbătă −0,10% / −0,04%, duminică −0,11% / −0,37%.
  Lunea nu iese în evidență: miercurea face cât ea pe BTC, iar pe coș nicio zi nu acoperă costul (0,27% pe zi).
  Nu se aleg alte zile din tabel.
- Contorul cumulat de ipoteze testate: 187 → **189** (fără BU, încă în descărcare).
