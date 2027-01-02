# Lot BY — preînregistrare: atenția publicului (vizualizări Wikipedia) pe BTC și ETH (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
- Nicio ipoteză testată până acum (registry, loturile A–BX, rundele „ochi noi”) nu folosește date de atenție a
  publicului: Wikipedia, Google Trends sau căutări.
- BN (șocul de volum) măsoară tranzacționarea, nu atenția. Null C de mai jos controlează mișcarea de preț din ziua
  semnalului.
- BY e o ipoteză nouă și se socotește în contor.

## Ideea (idee proprie)
Când un subiect ajunge la publicul larg, oamenii caută pe Wikipedia ce e Bitcoin sau Ethereum. Vârfurile de atenție
coincid cu euforia sau panica retailului. Ipoteza contrariană clasică („când toată lumea vorbește de el, vârful e
aproape”): după o zi cu atenție anormal de mare, moneda **scade** în următoarele 24h.

## Datele
- Sursa e Wikimedia REST API (public, fără cheie): vizualizări zilnice ale articolelor en.wikipedia „Bitcoin” și
  „Ethereum”, doar utilizatori (fără roboți), toate accesele, 1 iun. 2019 – 30 nov. 2026.
- Altcoin-urile nu intră: din lista Wikipedia a criptomonedelor doar 9 monede au articol și perpetual în univers,
  deci nu ar avea putere.
- Datele orare de vizualizări apar la 1–2 ore după fiecare oră, deci totalul zilei D se cunoaște la D+1 dimineața.

## Semnalul (fără privire în viitor)
- x(D) = log(vizualizări(D)).
- p(D) = proporția din cele 90 de zile anterioare (D−90 … D−1, minimum 60 valide) cu x < x(D). Ziua D nu intră
  în propria fereastră.
- **H1:** Bitcoin, p(D) ≥ 0,90 → **SHORT BTC** (perpetual Binance BTCUSDT).
- **H2:** Ethereum, p(D) ≥ 0,90 → **SHORT ETH** (ETHUSDT).
- Intrarea e la **D+1 06:00 UTC**. **Ieșirea e după 24h (primar)**; 72h și 168h se raportează descriptiv.
- Pauza e de 1 zi, deci tranzacțiile de 24h nu se suprapun.
- Fereastra semnalului e 1 mar. 2020 – 23 nov. 2026, cu costurile din evkit.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, de aceeași parte a
  EMA200 orare, aceeași direcție, aceeași oră de intrare.
- **Null C (potrivit):** până la 20 de zile cu atenție normală (0,25 ≤ p ≤ 0,75), la mai mult de 7 zile distanță,
  cu randament în ziua D apropiat (bandă max(1%, 25% din |ret D|)), aceeași direcție. Null C separă efectul
  atenției de efectul mișcării mari de preț care o provoacă.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%).
- Holm se raportează și pe contorul cumulat, **195** (conservator; contorul real e 185 înainte de BU și BY).
- BTC și ETH nu fac parte din universul A/seif. Atenția nu a fost măsurată niciodată pe ele, deci nu e o
  reutilizare.

## Puterea testului
MDE 24h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
| Ipoteza | evenimente | σ 24h | MDE 24h (deff 3, m = 2) | decizie |
|---|---|---|---|---|
| H1 BTC atenție mare → short | 329 | 3,6% | 1,05% | se rulează |
| H2 ETH atenție mare → short | 306 | 4,7% | 1,44% | se rulează |

- Evenimentele sunt pe toți anii 2020–2026 (BTC 20–75 pe an, ETH 13–75 pe an). MDE pe 72h e 1,7% / 2,4%, deci
  72h rămâne descriptiv.

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 BTC → short | 329 | −0,22% | 0,26 | +0,13% (p 0,51) | +0,20% (p 0,32) | 4/7 | −0,67% | **RESPINS** |
| H2 ETH → short | 306 | −0,56% | 0,038 | −0,21% (p 0,44) | −0,29% (p 0,29) | 2/7 | −1,11% | **RESPINS**, semn opus |

- După vârfurile de atenție prețul tinde să **urce**: short-ul pierde −1,7% (BTC) și −2,5% (ETH) pe 168h.
- Asta **nu** e un efect al atenției. Zilele aleatoare din același regim (null B) și zilele cu aceeași mișcare de preț
  (null C) urcă aproape la fel; niciuna dintre diferențe nu e semnificativă (p 0,12–0,96 pe toate orizonturile).
  Vârfurile de atenție vin în perioade de piață bullish, iar deriva e a regimului. Un long „pe atenție” nu se
  propune.
- Contorul cumulat de ipoteze testate: 185 → **187** (fără BU, încă în descărcare).
