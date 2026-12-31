# Preînregistrare — lot GM (31 dec. 2026): regula calendaristică Larry Williams pe Nasdaq (video Algovibes, piața originală)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgm.py`, `run_gm.py`.

## Verificare în registru
- BZ (efectul de luni), DK (weekend) și „efectul lunar V2" au fost pe **crypto**. Pe Nasdaq nu există nimic. **Nu e duplicat.**

## Date și design
- **QQQ:** Yahoo zilnic, 10 mar. 1999 – 30 dec. 2026, 6.996 de zile.
- **Poziție:** open → close în aceeași zi (flat la închidere, ca la Williams, pe sesiunea de zi). Futures NQ de pe Yahoo n-au open-ul de la 09:30, deci am folosit QQQ.
- **Costuri:** 1,5 bp pe picior, adică 3 bp pe fiecare zi tranzacționată.
- Zilele exacte nu sunt date în video, deci testez filtrul sezonier **generic**, învățat doar din trecut:
  - **H1, ziua săptămânii (walk-forward):** semnul mediei open→close a aceleiași zile a săptămânii pe ultimii 3 ani (min. 100 de observații) → long sau short.
  - **H2, ziua de tranzacționare din lună (TDOM, walk-forward):** același lucru, pe ultimii 5 ani (min. 40 de observații).
  - **H3, turnul de lună clasic:** long în ultima zi de tranzacționare a lunii și în primele 3.

## Testare
- **Null:** 1.000 de permutări ale pozițiilor între zilele tranzacționate (același număr de long și short).
- **Criterii de câștigător (toate):**
  - Holm în lot și medie > 0;
  - peste percentila 95 a permutărilor;
  - ≥ 2/3 dintre anii cu ≥ 30 de zile pozitivi;
  - fără top 1% încă pozitivă;
  - pozitiv înainte de 2014 și din 2014 încoace.
- Holm cumulat cu M_CUM = 500.
- **Poarta:** MDE ≤ 0,05% pe tranzacție, ca la lotul intraday DM, cu m = 3 planificat.

## MDE (`mde_GM.json`)
| Ipoteză | Zile | Long | rms | MDE (m = 3) |
|---|---|---|---|---|
| H1 ziua săptămânii | 6.496 | 57% | 1,27% | **0,0511%** → sărit (la limită) |
| H2 TDOM | 5.967 | 53% | 1,16% | **0,0486%** → rulează |
| H3 turnul de lună | 1.336 | 100% | 1,49% | **0,132%** → sărit |

- H1 pică poarta la limită. **Nu** recalculez cu m mai mic ca să-l salvez: poarta se aplică cu m-ul planificat, ca la loturile anterioare.
- **H2 rulează, contor +1** (403 → 404), m = 1 în lot. Rulare: `python run_gm.py H1 H3`.
