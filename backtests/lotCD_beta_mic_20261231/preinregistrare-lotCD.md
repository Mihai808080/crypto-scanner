# Lot CD — preînregistrare: anomalia „betting against beta” (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare pe monedă și
formare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- Nicio ipoteză testată până acum nu sortează monedele după beta față de piață.
- AL (lead-lag pe beta) a testat altceva: altcoin-urile **rămase în urmă** față de mișcarea pe care beta-ul lor o
  prezicea după o mișcare a BTC, adică recuperarea întârzierii. Aici sortarea e necondiționată.
- CC (rezultat cunoscut: respins) a sortat după volatilitatea **reziduală**. CD sortează după **beta**, din aceeași
  regresie. Cele două sunt corelate (monedele cu beta mare sunt adesea agitate), dar sunt anomalii publicate separat.
  Raportez descriptiv cât se suprapun decilele.
- CD se socotește în contor.

## Ideea (anomalie clasică din acțiuni)
Frazzini și Pedersen (2014): activele cu beta mic au randamente ajustate la risc mai mari decât cele cu beta mare,
pentru că investitorii care nu se pot îndatora cumpără beta mare ca să obțină expunere. Pe crypto, perpetuele dau
pârghie ieftin, deci efectul ar putea lipsi. Testez ambele capete.

## Semnalul (fără privire în viitor)
- Identic cu CC: univers A∪B, formare la fiecare 3 zile la 00:00 UTC, regresie r(d) = α + β·m(d) + e(d) pe zilele
  F−30 … F−1 (minimum 25 valide), lichiditate ≥ 10M, cel puțin 50 de monede eligibile.
- Se sortează după **β** în decile.
- **H1:** decila de sus (β mare) → **SHORT**.
- **H2:** decila de jos (β mic) → **LONG**.
- Intrarea e la F 01:00 UTC, **ieșirea după 72h (primar)**; 24h și 168h descriptiv.

## Null-uri, criterii, contor
- Null B și null C exact ca la CC (alte formări ale aceleiași monede în același regim; decilele 5–6 la aceeași
  formare).
- Cele 6 condiții, Holm pe 2 în lot; Holm cumulat pe **200** (conservator; contorul real e 193 înainte de BU, CA și CD).

## Puterea testului
MDE 72h nesemnat, în cele două variante de la CC (deff 3 și clustere pe formare). **O ipoteză se rulează doar dacă
AMBELE variante dau MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
| Ipoteza | evenimente | formări | σ 72h | MDE 72h deff 3 | MDE 72h clustere | decizie |
|---|---|---|---|---|---|---|
| H1 β mare → short | 8.054 | 704 | 16,8% | 1,00% | 1,25% | se rulează |
| H2 β mic → long | 8.688 | 704 | 19,8% | 1,13% | 1,00% | se rulează |

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n (formări) | net 72h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 β mare → short | 8.054 (704) | −0,29% | 0,50 | +0,06% (p 0,89) | −0,09% (p 0,67) | 2/6 | −1,79% | **RESPINS** |
| H2 β mic → long | 8.688 (704) | −0,11% | 0,73 | −0,29% (p 0,37) | +0,22% (p 0,36) | 4/6 | −2,36% | **RESPINS** |

- Nici beta mare, nici beta mic nu fac mai bine decât mijlocul pieței din aceeași zi (null C ≈ 0 la 24h și 72h).
  Pe crypto pârghia e ieftină, deci nu există cererea forțată de beta mare care produce anomalia pe acțiuni.
- Descriptiv: H2 pe 168h bate null C (+0,91%, p 0,028), dar e sub null B, are mediana −1,7% și nu e orizontul primar.
  Nu se reia.
- Suprapunerea cu decilele IVOL din CC: 33% pentru β mare, 7% pentru β mic. CD e deci în mare parte un test separat,
  cu același rezultat.
- Contorul cumulat de ipoteze testate: 193 → **195** (fără BU și CA, încă în descărcare).
