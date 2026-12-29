# Lot CC — preînregistrare: anomalia volatilității idiosincratice (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare pe monedă și
formare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- Nicio ipoteză testată până acum (registry, loturile A–CB, rundele „ochi noi”) nu sortează monedele după
  volatilitatea lor proprie (idiosincratică) sau după volatilitate în general.
- Testele transversale anterioare au folosit altceva: momentum săptămânal (BR, sărit), rotația după forța relativă
  („ochi noi”), decalajul față de grup (BK), beta (AL, lead-lag) și ziua extremă (mișcarea unei zile).
- CC e o ipoteză nouă și se socotește în contor.

## Ideea (anomalie clasică din acțiuni)
Ang, Hodrick, Xing și Zhang (2006): acțiunile cu volatilitate idiosincratică mare (mișcări proprii mari, separate de
piață) au randamente viitoare **mai mici**, iar cele cu volatilitate mică au randamente mai mari. Explicația propusă:
cererea de „bilete de loterie” umflă prețul monedelor agitate. Testez dacă efectul există pe perpetuele crypto.

## Datele și semnalul (fără privire în viitor)
- Universul e A∪B (613 perpetue Binance), din lumânările orare din cache-ul evkit.
- Randamentul zilnic al monedei: r(d) = open(d+1, 00:00 UTC) / open(d, 00:00 UTC) − 1. Piața m(d) e media egal
  ponderată a lui r(d) pe toate monedele cu date în ziua d.
- **Formarea** se face la fiecare 3 zile (F = 1 iun. 2020 + 3k zile), la 00:00 UTC. Pentru fiecare monedă:
  regresie r(d) = α + β·m(d) + e(d) pe zilele F−30 … F−1 (minimum 25 valide). IVOL(F) = abaterea standard a lui e(d).
- Monedele eligibile au lichiditate ≥ 10M la intrare (filtrul evkit). Formarea e valabilă cu cel puțin 50 de monede
  eligibile. Se sortează după IVOL în decile.
- **H1:** decila de sus (IVOL mare) → **SHORT**.
- **H2:** decila de jos (IVOL mic) → **LONG**.
- Intrarea e la F 01:00 UTC. **Ieșirea e după 72h (primar)**, deci formările consecutive nu se suprapun. 24h și 168h
  se raportează descriptiv.
- Fereastra e 1 iun. 2020 – 23 nov. 2026, cu costurile din evkit.

## Null-uri
- **Null B (regim):** pentru fiecare eveniment, 100 de alte formări ale aceleiași monede din același an, la mai mult de
  14 zile distanță, de aceeași parte a EMA200 orare, aceeași direcție.
- **Null C (piața din aceeași zi):** media monedelor din decilele 5–6 la aceeași formare, aceeași direcție. Scoate
  mișcarea pieței: întrebarea e dacă decila extremă face mai bine decât mijlocul.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%). Clusterele sunt formările (toate
  monedele de la aceeași formare au aceeași zi de intrare).
- Holm se raportează și pe contorul cumulat, **200** (conservator; contorul real e 191 înainte de BU, CA și CC).

## Puterea testului
MDE 72h nesemnat, în două variante, ca la BR: (a) deff 3, m = 2; (b) pe clustere: abaterea pătratică a mediilor pe
formare în jurul lui 0, × (z(1 − 0,05/4) + z(0,8)) / √G. **O ipoteză se rulează doar dacă AMBELE variante dau
MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
| Ipoteza | evenimente | formări (clustere) | σ 72h | MDE 72h deff 3 | MDE 72h clustere | decizie |
|---|---|---|---|---|---|---|
| H1 IVOL mare → short | 8.054 | 704 | 26% | 1,57% | 1,38% | se rulează |
| H2 IVOL mic → long | 8.688 | 704 | 9,4% | 0,54% | 0,93% | se rulează |

- Formările valide încep în 2021 (în 2020 nu există încă 50 de monede eligibile). Evenimente pe ani: 703–2.044.

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n (formări) | net 72h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 IVOL mare → short | 8.054 (704) | −0,44% | 0,33 | +0,54% (p 0,23) | −0,31% (p 0,34) | 2/6 | −2,24% | **RESPINS** |
| H2 IVOL mic → long | 8.688 (704) | −0,37% | 0,25 | +0,25% (p 0,44) | +0,03% (p 0,82) | 2/6 | −1,55% | **RESPINS** |

- Decila extremă nu face mai bine decât mijlocul pieței din aceeași zi (null C ≈ 0 pe toate orizonturile, p 0,25–0,89):
  anomalia din acțiuni nu există pe perpetuele crypto, nici într-o direcție, nici în cealaltă.
- H1 are profilul de loterie: short-ul câștigă des (mediana +1,6%, 56% câștigătoare), dar pierde mult în puținele
  cazuri în care moneda agitată explodează, deci media e negativă. E același profil de coadă ca la BC, dar aici fără
  avantaj față de piață.
- Ambele bat null B (percentila ≥ 99%) doar pentru că regimul 2021–2026 a fost slab pentru altcoin-uri. Diferența nu
  e semnificativă (p 0,23 / 0,44).
- Contorul cumulat de ipoteze testate: 191 → **193** (fără BU și CA, încă în descărcare).
