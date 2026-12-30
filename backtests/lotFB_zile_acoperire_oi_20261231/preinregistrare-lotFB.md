# Lot FB — preînregistrare: „zilele de acoperire” pe perpetue = open interest / volum (31 dec. 2026)

Regulile au fost fixate în cod (`lotfb.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_FB.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- S și AA au folosit OI-ul pe 5 minute pentru revenirea după lichidări. CQ a folosit divergența OI pe 4h, fără putere.
- EW a folosit creșterea OI plus funding-ul, fără putere. EX a folosit ponderea OI pe burse. ER a folosit rulajul
  volum / capitalizare, nu OI.
- **Nivelul OI raportat la volumul zilnic** (analogul „days to cover” de pe acțiuni) n-a fost testat. FB e nou și se
  socotește: 2 ipoteze, contorul ajunge de la 345 la 347.

## Mecanismul invocat
Pe acțiuni (Hong, Li, Ni, Scheinkman, Yan, 2016), pozițiile mari raportate la lichiditate, adică greu de închis, prevăd
randamente mai slabe. Direcția e declarată dinainte: DTC mare → **SHORT**, DTC mic → **LONG**.

## Date
- OI Binance zilnic în USD (Coinalyze, 447 de monede, cache `lotEV/oi.jsonl`).
- Volumul zilnic în dolari al perpetuei, intrările și costurile vin din cache-ul CS.

## Regula
- La fiecare formare F, D = ziua lui F − 1.
- DTC = media OI la închiderea zilelor D−6..D / media volumului zilnic pe D−6..D (≥ 6 zile pentru fiecare).
- Monedele se împart în decile la fiecare formare (≥ 50 de monede).
- **H1:** decila de sus → **SHORT**. **H2:** decila de jos → **LONG**.
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200.
- **Null C:** decilele 4 și 5.
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
447 de monede, 476 de formări, 9.970 de evenimente.

| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere |
|---|---|---|---|---|---|
| H1 DTC mare → short | 4.769 | 476 | 11,8% | **0,92%** | 0,94% |
| H2 DTC mic → long | 5.201 | 476 | 25,0% | **1,85%** | 1,53% |

Ambele trec, deci **rulează**.
