# Lot BX — preînregistrare: fluxurile nete BTC/ETH spre burse (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Verificarea registrului
- Nicio ipoteză testată până acum (registry, loturile A–BW, rundele „ochi noi”) nu folosește fluxuri on-chain
  spre sau dinspre burse, nici rezervele de pe burse.
- BT a folosit comisioanele, BV adresele active, BW emisiunile de stablecoin. Sunt alte date și alt mecanism.
- BX e o ipoteză nouă și se socotește în contor.

## Ideea (idee proprie, după lista lui Mihai)
Cine trimite monede pe bursă le trimite de obicei ca să le vândă; cine le scoate le ține. Este afirmația clasică a
analizei on-chain: „intrări mari pe burse = presiune de vânzare”, „ieșiri mari = acumulare”. Testez dacă o zi cu
flux net anormal spre burse e urmată de **scăderea** monedei în următoarele 24h, iar o zi cu flux net anormal
dinspre burse de **creșterea** ei.

## Datele
- Sursa e Coin Metrics Community API (public, fără cheie), zilnic, din 1 iun. 2019 până în 30 nov. 2026, doar
  pentru btc și eth (singurele active cu aceste metrici gratuite).
- Metricile sunt `FlowInExNtv` (monede intrate pe burse în ziua D), `FlowOutExNtv` (monede ieșite) și
  `SplyExNtv` (rezerva de pe burse la sfârșitul zilei), în unități native.
- **Limită cunoscută, în favoarea semnalului:** Coin Metrics revizuiește retroactiv lista adreselor de bursă
  (valorile au statut „flash”, revizuite până în 2026). Istoricul nu e exact ce se vedea în ziua respectivă.
  Dacă testul pică, concluzia e solidă. Dacă trece, rămâne neconfirmat până la un test pe date în timp real.

## Semnalul (fără privire în viitor)
- x(D) = (FlowInExNtv(D) − FlowOutExNtv(D)) / SplyExNtv(D−1), adică fluxul net al zilei ca fracție din rezerva
  bursei din ziua precedentă.
- p(D) = proporția din cele 90 de zile anterioare (D−90 … D−1, minimum 60 valide) cu x < x(D). Ziua D nu intră
  în propria fereastră.
- **H1:** BTC, p(D) ≥ 0,90 (intrare netă anormală) → **SHORT BTC** (perpetual Binance BTCUSDT).
- **H2:** ETH, p(D) ≥ 0,90 → **SHORT ETH** (ETHUSDT).
- **H3:** BTC, p(D) ≤ 0,10 (ieșire netă anormală) → **LONG BTC**.
- **H4:** ETH, p(D) ≤ 0,10 → **LONG ETH**.
- Intrarea e la **D+1 06:00 UTC**: 6 ore de rezervă pentru publicarea datelor zilei D. **Ieșirea e după 24h
  (primar)**; 72h și 168h se raportează descriptiv.
- Pauza e de 1 zi, deci tranzacțiile de 24h nu se suprapun.
- Fereastra semnalului e 1 mar. 2020 – 23 nov. 2026, cu costurile din evkit.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, de aceeași parte a
  EMA200 orare, aceeași direcție, aceeași oră de intrare.
- **Null C (potrivit):** până la 20 de zile cu flux normal (0,25 ≤ p ≤ 0,75), la mai mult de 7 zile distanță, cu
  randament în ziua D apropiat (bandă max(1%, 25% din |ret D|)), aceeași direcție. Null C controlează faptul că
  fluxurile mari apar adesea în zilele cu mișcări mari de preț.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 4 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%).
- Holm se raportează și pe contorul cumulat, **195** (conservator; contorul real e 181 înainte de BU și BX).
- BTC și ETH nu fac parte din universul A/seif. Fluxurile spre burse nu au fost măsurate niciodată pe ele, deci
  nu e o reutilizare.

## Puterea testului
MDE 24h (deff 3, lot, m = 4), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.** Ipotezele fără putere se
sar și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn: TOATE CU PUTERE
| Ipoteza | evenimente | σ 24h | MDE 24h (deff 3, m = 4) | decizie |
|---|---|---|---|---|
| H1 BTC intrare → short | 271 | 3,1% | 1,08% | se rulează |
| H2 ETH intrare → short | 268 | 5,0% | 1,76% | se rulează |
| H3 BTC ieșire → long | 259 | 2,9% | 1,05% | se rulează |
| H4 ETH ieșire → long | 262 | 4,0% | 1,42% | se rulează |

- Evenimentele sunt pe toți anii 2020–2026, 29–47 pe an. `RUN_HYPS` rămâne toate patru.
- MDE pe 72h e 1,9–2,9%, deci 72h rămâne doar descriptiv, cum s-a declarat.

## Rezultatul (rulare cu semn): RESPINS, toate patru
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 BTC intrare → short | 271 | −0,07% | 0,70 | +0,16% (p 0,39) | +0,41% (p 0,034) | 3/7 | −0,48% | **RESPINS** |
| H2 ETH intrare → short | 268 | +0,03% | 0,92 | +0,31% (p 0,31) | +0,24% (p 0,44) | 5/7 | −0,65% | **RESPINS** |
| H3 BTC ieșire → long | 259 | 0,00% | 0,99 | +0,01% | −0,01% | 3/7 | −0,40% | **RESPINS** |
| H4 ETH ieșire → long | 262 | +0,02% | 0,92 | +0,06% | +0,10% | 5/7 | −0,46% | **RESPINS** |

- Brutul la 24h e +0,07–0,17%, adică exact cât costul: fluxurile spre burse nu mută prețul în ziua următoare.
- Descriptiv: H1 bate null C (p 0,034), dar e sub zero în bani și pică 4 din 6 criterii. H2 pe 72h face +0,54%
  (p 0,29) și H3 pe 168h +1,22% (p 0,02), dar nu bat null B, cad fără primele 5% și nu sunt orizontul primar.
  Nu se reiau.
- Revizuirea retroactivă a adreselor ar fi trebuit să ajute semnalul. Chiar și așa nu apare nimic, deci tema e
  închisă.
- Contorul cumulat de ipoteze testate: 181 → **185** (fără BU, încă în descărcare).
