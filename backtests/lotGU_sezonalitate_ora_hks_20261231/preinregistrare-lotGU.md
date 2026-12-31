# Preînregistrare — lot GU (31 dec. 2026): periodicitatea intraday Heston–Korajczyk–Sadka, idee proprie

Scrisă și urcată **înainte** de MDE și de rularea cu semn. Cod: `lotgu.py`, `run_gu.py`.

## Registru
- **DF** a testat sezonalitatea zilei din săptămână transversal (pe zile), diferența ore SUA − Asia și CLV.
- **DM** a testat momentumul intraday (prima ½ h → ultima ½ h).
- **Lotul F** a testat deriva la decontarea funding-ului.
- Niciunul nu folosește **aceeași oră din zilele trecute** ca predictor pentru ora curentă, transversal (HKS 2010: efect persistent zeci de zile în acțiuni). **Nou → se numără.**

## Design (fixat acum)
- **Date:** perpetuele universului A (`perp_univ`, fără core-12), bare de 1h, de la listare până în nov. 2026.
  - Lichiditate: mediana volumului zilnic pe cele 30 de zile anterioare ≥ $10M.
  - Minimum 30 de monede eligibile pe oră.
  - Barele cu |randament orar| > 50% se exclud (date corupte).
- **Scor:** media randamentelor monedei la aceeași oră UTC din ultimele 20 de zile (minimum 15 valori).
- **Portofoliu:** în fiecare oră, long pe decila de sus și short pe decila de jos, ponderi egale, ținute 1h.
- **Ipoteza:** H1, m = 1. Măsura e randamentul net pe oră al portofoliului long−short. Costul e 0,28%/oră: recompunere completă, 2 picioare × dus-întors × (0,05% + 0,02%).
- **Poarta (procente intraday):** MDE ≤ 0,05%/oră, cu deff = 1 + (24 − 1) × 0,2 pe zi (ICC 0,2), putere 80%, α 0,05.
- **Criterii de câștigător (toate):**
  - p ≤ 0,05 (SE grupat pe zile) și medie netă > 0;
  - bate null-ul: același portofoliu cu scorul de la ora opusă (t + 12h), adică diferența H1 − null > 0 cu p ≤ 0,05;
  - ≥ 2/3 dintre ani pozitivi;
  - ambele jumătăți pozitive;
  - fără cel mai bun 1% din ore încă pozitivă.
- Holm cumulat cu M_CUM = 500.
- **Descriptiv (fără verdict):** brutul înainte de cost, și ce cost ar suporta strategia (ex. doar maker).

## Așteptare declarată
- În acțiuni, efectul brut e de câțiva bp pe jumătate de oră, deci un cost de 0,28%/oră e foarte probabil prea mare.
- Testul răspunde dacă efectul brut există în crypto și dacă e destul de mare ca să plătească execuția taker.
