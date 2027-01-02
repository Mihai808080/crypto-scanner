# Lot DT — preînregistrare: „Judas swing” (ICT) — mișcarea de dimineață e falsă, ziua o inversează (31 dec. 2026)

**Unitatea:** bani, % din notional pe tranzacție, net de comision 2 × 0,05%, slippage după lichiditate și funding real
(decontarea de la 16:00 cade în fereastră). Null-urile sunt în aceeași unitate.

## Verificarea registrului
- DF a folosit diferența dintre orele SUA și cele din Asia ca *trăsătură a monedei* pe 30 de zile, într-un clasament
  transversal.
- DM a testat ultima jumătate de oră, iar M12 spargerea intervalului Asiei la Londra (continuare).
- Nimic n-a testat ideea ICT că **mișcarea de la deschiderea zilei până la Londra e falsă și se inversează în aceeași
  zi**. DT e nou și se socotește (2 ipoteze).

## Regula (fără privire în viitor)
- Bare orare Binance USDT-M, universul A ∪ seif, mar. 2020 – nov. 2026. Lichiditatea mediană pe 30 de zile trebuie să
  fie ≥ 10 mil. USDT/zi (evkit).
- Semnalul: s = open(09:00 UTC) / open(00:00 UTC) − 1. Zilele cu s = 0 se sar.
- Poziția e în **sensul opus lui s**, de la open-ul barei de 09:00 până la open-ul barei de 21:00 UTC (12h).
- **H1:** toate perpetuele lichide din A ∪ seif. BTC și ETH nu sunt în acest univers, deci intră doar în H2.
- **H2:** doar BTCUSDT și ETHUSDT, piața pe care se predă conceptul.

## Null-uri, criterii, contor
- **Null B:** 100 de zile aleatoare ale monedei, din același an, același sens, aceeași fereastră 09:00–21:00.
- **Null C:** 20 de zile ale monedei din același an cu |s| în treimea de jos, același sens.
- Câștigător = toate 6 (Holm m = 2). Holm cumulat pe 320 (contorul e 293 înainte de DT). Clusterele sunt zilele.

## Poarta de putere (fixată înainte de calcul)
- Ținerea durează 12h, deci poarta de 2% a orizonturilor de 72h nu are sens.
- Poarta: **MDE ≤ 0,15% pe tranzacție**, în ambele variante (deff 3 și pe clustere-zile).

## Etapa MDE (nesemnat), înainte de rularea cu semn — SĂRIT FĂRĂ PUTERE
| Ipoteza | tranzacții | monede | zile | σ 12h | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|---|
| H1 A ∪ seif | 260.283 | 553 | 2.506 | 5,58% | 0,058% | **0,206%** | sărită (> 0,15%) |
| H2 BTC + ETH | 5.010 | 2 | 2.506 | 2,68% | **0,202%** | 0,156% | sărită (> 0,15%) |

- La H1, monedele se mișcă împreună în aceeași zi, deci clusterele-zile cântăresc cât ~2.500 de observații, nu 260.000.
- La H2 sunt doar două serii.
- **DT e sărit**: etapa cu semn nu se rulează, iar contorul nu crește.
