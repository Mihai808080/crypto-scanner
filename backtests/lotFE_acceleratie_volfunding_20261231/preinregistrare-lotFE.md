# Lot FE — preînregistrare: accelerarea momentumului și volatilitatea funding-ului (31 dec. 2026)

Regulile au fost fixate în cod (`lotfe.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_FE.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Momentumul simplu și rezidual (P, DJ, DG, FD) a fost testat. **Accelerarea** (diferența dintre două ferestre
  consecutive de 7 zile) nu a fost.
- Nivelul funding-ului (F, F3, AK, EW, BJ, BL) a fost testat. **Volatilitatea funding-ului** nu a fost.
- FE e nou și se socotește: 4 ipoteze, contorul ajunge de la 350 la 354.

## Regula
- La fiecare formare F a grilei CS, D = ziua lui F − 1. Închiderile zilnice vin din lumânările orare evkit (613 monede).
- acc = ln(c_D / c_{D−7}) − ln(c_{D−7} / c_{D−14}).
- fv = abaterea standard a funding-ului Binance însumat pe zi, pe D−29..D (≥ 25 de zile).
- Monedele se împart în decile (≥ 50 de monede).
- **H1:** acc în decila de sus → **LONG**. **H2:** acc în decila de jos → **SHORT**.
- **H3:** fv în decila de sus → **SHORT** (poziționare speculativă, instabilă). **H4:** fv în decila de jos → **LONG**.
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200.
- **Null C:** decilele 4–5.
- Câștigător = toate cele 6 criterii (Holm m = 4), plus Holm cumulat pe **M_CUM = 400**.

## Etapa MDE (nesemnat), înainte de rularea cu semn
613 monede, 704 formări, 33.628 de evenimente.

| Ipoteză | Evenimente | σ 72h | MDE deff 3 | MDE clustere |
|---|---|---|---|---|
| H1 accelerare sus → long | 8.135 | 21,8% | **1,40%** | 1,30% |
| H2 accelerare jos → short | 8.757 | 20,0% | **1,24%** | 1,25% |
| H3 funding volatil → short | 8.050 | 22,7% | **1,46%** | 1,25% |
| H4 funding stabil → long | 8.686 | 11,2% | **0,69%** | 1,05% |

Toate patru trec, deci **rulează**.
