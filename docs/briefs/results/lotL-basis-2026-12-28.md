# Lot L — basis spot–perp (2026-12-28)

**Contor 100 → 102.**

**Pre-înregistrare:** `backtests/lotL_basis_20261228/preinregistrare-lotL.md`,
publicată în commit `2dd5c37` (20:13 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotL_A.json`.

## Verdict: nu se păstrează (L1 NECONCLUDENT, L2 RESPINS)

| | n | brut (din care funding) | net | CI net (G=2.229 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| L1 (24h) | 13.518 | +0,44% (+0,39%) | **+0,17%** | [−0,21%; +0,55%] | 0,38 | da | 5/7 | **−1,46%** | −0,10% |
| L2 (4h) | 13.518 | +0,19% (+0,08%) | **−0,08%** | [−0,26%; +0,10%] | 0,39 | da | 2/7 | −0,89% | −0,35% |

- **L1, de ce nu se păstrează:**
  - p = 0,38, deci nu trece Holm. În plus, fără cele mai bune 5% din tranzacții
    media e −1,46%: tot plusul vine din câteva mișcări extreme.
  - **Aproape tot brutul e funding încasat** (+0,39% din +0,44%). Prețul
    singur aduce doar ~+0,05% în 24h. Asta e de fapt carry de funding (P5),
    pe care planul îl exclude, nu o predicție de preț.
- **Pe direcții (L1):** long-urile (perpetuu sub spot) +0,68%, p=0,046;
  short-urile (perpetuu peste spot) −0,50%. Lotul a fost pre-înregistrat pe
  ambele direcții; partea long nu se testează separat după rezultate.
- **L2 (4h):** brutul nu acoperă costul de 0,27%; doar 2 din 7 ani pozitivi.
- Bate null-ul cu direcție aleatorie pentru că acolo jumătate din tranzacții
  plătesc fundingul mare în loc să-l încaseze.

**Concluzie:** un premium mare al perpetuului față de spot nu prezice prețul
peste costuri. Ce rămâne e fundingul, deja exclus. Nu merge pe seif.
