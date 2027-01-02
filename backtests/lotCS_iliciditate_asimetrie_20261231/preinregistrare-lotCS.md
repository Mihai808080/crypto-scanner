# Lot CS — preînregistrare: iliciditatea Amihud și asimetria randamentelor (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare pe monedă și
formare (risc total alocat = notionalul). Null-urile sunt în aceeași unitate.

## Verificarea registrului
- Testele transversale de până acum au sortat monedele după: momentum săptămânal (BR, sărit), efectul MAX (lotul X),
  volatilitatea idiosincratică (CC), beta (CD), recordul pe 365 de zile (BO), șocul de volum (BN), decalajul față de
  grup (BK), rotația forței relative și ziua extremă.
- **Nimic nu a sortat după iliciditate (Amihud) sau după asimetria randamentelor.** Inversarea pe termen scurt nu o iau,
  pentru că e prea apropiată de „ziua extremă” deja testată.
- CS e nou și se socotește în contor.

## Ideile (anomalii clasice din acțiuni)
- **Iliciditatea (Amihud 2002):** monedele la care un dolar tranzacționat mișcă mult prețul ar trebui să aibă
  randamente viitoare **mai mari** (prima de iliciditate). Cele mai lichide, mai mici.
- **Asimetria (Boyer, Mitton, Vorkink 2010; Amaya et al. 2015):** monedele cu asimetrie pozitivă mare (salturi rare în
  sus, „bilete de loterie”) au randamente viitoare **mai mici**. Cele cu asimetrie negativă, mai mari.

## Datele și semnalul (fără privire în viitor)
- Universul e A ∪ seif (613 perpetue Binance USDT-M), din lumânările orare din cache-ul evkit.
- r(d) = open(d+1, 00:00 UTC) / open(d, 00:00 UTC) − 1; volum(d) = suma volumului în USDT al celor 24 de bare orare
  ale zilei d (doar zile complete).
- **Formarea** e la fiecare 3 zile (F = 1 iun. 2020 + 3k zile), la 00:00 UTC, pe zilele F−30 … F−1 (minimum 25 valide):
  - ILLIQ = media lui |r(d)| / volum(d);
  - SKEW = momentul de ordinul 3 standardizat al lui r(d).
- Eligibile: lichiditate ≥ 10M la intrare (filtrul evkit). Formarea e valabilă cu cel puțin 50 de monede. Decile pe
  fiecare variabilă, separat.
- **H1:** ILLIQ decila de sus (cele mai ilichide dintre cele eligibile) → **LONG**.
- **H2:** ILLIQ decila de jos (cele mai lichide) → **SHORT**.
- **H3:** SKEW decila de sus → **SHORT**.
- **H4:** SKEW decila de jos → **LONG**.
- Intrarea e la F 01:00 UTC. **Ieșirea e după 72h (primar)**, deci formările consecutive nu se suprapun. 24h și 168h
  se raportează descriptiv. Fereastra e 1 iun. 2020 – 23 nov. 2026, cu costurile din evkit.
- Mecanica (formări, null-uri, statistica pe clustere) e copiată fără schimbări din lotul CC; codul e `lotcs.py`.

## Null-uri
- **Null B (regim):** 100 de alte formări ale aceleiași monede din același an, la mai mult de 14 zile distanță, de
  aceeași parte a EMA200 orare, aceeași direcție.
- **Null C (piața din aceeași zi):** media monedelor din decilele 5–6 ale aceleiași variabile, la aceeași formare,
  aceeași direcție.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 4 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%). Clusterele sunt formările.
- Holm se raportează și pe contorul cumulat, **260** (conservator: contorul e 227 înainte de CQ și CS).

## Puterea testului
MDE 72h nesemnat, în două variante, ca la CC: (a) deff 3; (b) pe clustere (formări). **O ipoteză se rulează doar dacă
AMBELE variante dau MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | formări (clustere) | σ 72h | MDE 72h deff 3 | MDE 72h clustere | decizie |
|---|---|---|---|---|---|---|
| H1 ILLIQ mare → long | 8.043 | 704 | 15,7% | 1,01% | 1,26% | **rulează** |
| H2 ILLIQ mic → short | 8.675 | 704 | 17,3% | 1,07% | 1,13% | **rulează** |
| H3 SKEW mare → short | 8.043 | 704 | 20,1% | 1,29% | 1,20% | **rulează** |
| H4 SKEW mic → long | 8.675 | 704 | 12,6% | 0,78% | 1,10% | **rulează** |

Toate patru au putere → rulează cu semn, Holm m = 4; contorul urcă de la 248 la 252.

## Rezultatul (rulare cu semn): RESPINSE TOATE PATRU
| Ipoteza | n (formări) | net 72h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 ILLIQ mare → long | 8.043 (704) | +0,25% | 0,50 | +1,30% (p 0,0008) | +0,75% (p 0,00002) | ≥ 2/3 | −1,95% | **RESPINS** (media nesemnificativă, coada) |
| H2 ILLIQ mic → short | 8.675 (704) | +0,19% | 0,61 | +0,76% (p 0,04) | +0,28% (p 0,15) | < 2/3 | −1,12% | **RESPINS** |
| H3 SKEW mare → short | 8.043 (704) | −0,20% | 0,59 | +0,27% (p 0,48) | −0,05% (p 0,81) | < 2/3 | −1,74% | **RESPINS** |
| H4 SKEW mic → long | 8.675 (704) | −0,41% | 0,22 | +0,06% (p 0,87) | −0,04% (p 0,80) | < 2/3 | −2,04% | **RESPINS** |

- **Asimetria nu contează deloc**: decilele extreme fac cât mijlocul pieței (null C ≈ 0 pe toate orizonturile).
- **Iliciditatea are un efect relativ real, dar nu se poate încasa simplu.** Cele mai ilichide 10% bat decilele 5–6
  din aceeași zi cu +0,33% (24h), +0,75% (72h) și +1,83% (168h), toate cu p < 0,002. Long-ul simplu e însă
  nesemnificativ în bani (+0,25% net pe 72h, +0,94% pe 168h, p 0,09) și negativ fără cele mai bune 5% din tranzacții:
  câștigul vine din puține monede care explodează, iar restul pierd odată cu piața.
- Observație descriptivă, **nepromovată** (perechea long ilichid / short mijloc și orizontul de 168h sunt alese după
  ce am văzut cifrele): o pereche ar încasa aproximativ +1,83% − 2 × 0,25% cost ≈ +1,3% pe săptămână brut de risc de
  coadă. S-ar putea confirma doar pe date viitoare (după 30 nov. 2026), cu preînregistrare separată.
- Contorul cumulat de ipoteze testate: 248 → **252**.
