# Lot AC — volatilitate scăzută → breakout cu volum, pe 4h (2026-12-29)

**Contor 121 → 123.**

**Pre-înregistrare:** `backtests/lotAC_squeeze4h_20261229/preinregistrare-lotAC.md`,
publicată în commit `4fb1f33` (00:10 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotAC_A.json`.
- Pragurile au fost relaxate față de lotul Q (compresie 30% în loc de 20%,
  volum 1,5× în loc de 2×), doar după numărul de evenimente. Relaxarea e
  declarată în pre-înregistrare.

## Verdict: RESPINS (AC1 și AC2)

| | n | brut | net | CI net (G=1.604 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AC1 (24h) | 9.831 | −0,04% | **−0,31%** | [−0,71%; +0,09%] | 0,13 | nu (28%) | 1/7 | −1,33% | −0,58% |
| AC2 (48h) | 9.831 | +0,01% | **−0,26%** | [−0,79%; +0,27%] | 0,34 | nu (54%) | 2/7 | −1,57% | −0,53% |

- **Breakout-ul după compresie nu continuă.** Brutul e zero pe ambele
  orizonturi, iar rezultatul e în mijlocul null-ului cu direcție aleatorie.
- **Pe direcții (fără vot):**
  - breakout-urile în sus (5.100): −0,73% net pe 24h, p=0,002. Cumpărarea
    breakout-ului pierde;
  - breakout-urile în jos (4.731): +0,14% net, p=0,69. Nesemnificativ, în
    linie cu deriva generală în jos a altcoin-urilor.
- **Ani:** doar 2024 (și 2022 pe 48h) pe plus.

**Concluzie:** nici pe 4h, cu putere suficientă, compresia de volatilitate
urmată de breakout cu volum nu dă un avantaj. Ideea lui Mihai e acum testată
pe ambele scări: pe daily (lotul Q) nu avea putere, pe 4h e respinsă. Nu se
păstrează.

## Ce rămâne pentru 4 ianuarie
Tot doar **M1** (PR #71, confirmat pe seif în PR #74).
