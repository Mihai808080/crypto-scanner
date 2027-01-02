# Lot EH — preînregistrare: volatilitatea volumului (Chordia, Subrahmanyam și Anshuman 2001), transversal (31 dec. 2026)

Regulile au fost fixate în cod (`loteh.py`, mecanica DX/DQ pe cache-ul CS) înainte de orice rulare cu semn. S-a rulat doar
etapa de putere, fără semn (`mde_EH.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- DQ a testat volatilitatea **volatilității prețului** (vol-of-vol), coasimetria și beta în scădere.
- DE a testat **tendința** volumului (VTR, volumul în creștere pe o lună), iar BN șocul de volum (Gervais et al.).
- **Variabilitatea** volumului (cât de neregulat se tranzacționează o monedă) nu apare în registru, pentru nicio
  piață. EH e nou și se socotește (2 ipoteze).

## Mecanismul invocat
Chordia et al. (2001) au găsit pe acțiuni că titlurile cu volum mai variabil au randamente viitoare **mai mici**, deși
teoria lichidității prezicea opusul. Explicația propusă e cererea pentru titluri „de poveste”, tranzacționate în valuri de
atenție.

Pe crypto, monedele cu volum în valuri (pump-uri, știri, listări) ar trebui să coboare după valul de atenție. Monedele cu
volum constant ar trebui să aibă o primă mică.

## Regula
- La fiecare formare F (la 3 zile, aceleași formări ca la CS, DQ și DX; universul A + B, 613 perpetue, din care
  monedele majore deja „văzute” sunt excluse):
  - VV = abaterea standard a lui ln(volumul quote zilnic) pe cele 30 de zile dinaintea zilei lui F (≥ 25 de zile cu
    volum > 0);
  - decilele se fac pe secțiune, cu ≥ 50 de monede.
- **H1:** decila de sus (volum cel mai neregulat) → **SHORT**.
- **H2:** decila de jos (volum cel mai constant) → **LONG**.
- Intrarea e la deschiderea barei de 1h de la F, **ieșirea la 72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii, contor
- **Null B:** 100 de formări aleatoare ale aceleiași monede, din același an, la > 14 zile, de aceeași parte a EMA200.
- **Null C:** monedele din decilele 5–6 la aceeași formare, în aceeași direcție.
- Câștigător = toate cele 6 criterii (Holm m = 2). Holm cumulat pe 320 (contorul e 308 înainte de EH; EG e în
  descărcare și se numără separat).

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere | Pe ani (2021–2026) |
|---|---|---|---|---|---|---|
| H1 VV sus → short | 8.043 | 704 | 21,3% | **1,27%** | 1,21% | 946, 1.206, 1.334, 1.932, 1.925, 700 |
| H2 VV jos → long | 8.675 | 704 | 10,5% | **0,60%** | 0,97% | 1.049, 1.313, 1.445, 2.041, 2.034, 793 |

Ambele trec, deci **rulează**. Contorul urcă cu 2.
