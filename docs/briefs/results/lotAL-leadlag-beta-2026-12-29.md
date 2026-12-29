# Lot AL — recuperarea întârzierii față de beta, BTC → altcoin pe 1h (2026-12-29)

**Contor 138 → 140.**

**Pre-înregistrare:** `backtests/lotAL_leadlag_beta_20261229/preinregistrare-lotAL.md`,
publicată în commit `bd5f48f`, înainte de rulare.
- Rezultatele brute sunt în `results_lotAL_A.json`.

## Verdict: RESPINS (AL1 și AL2)
Evenimentele sunt altcoin-urile care, în ora unei mișcări BTC de ≥ ±2%, au
făcut mai puțin de jumătate din mișcarea așteptată după beta lor. Intrarea e
în direcția BTC, pe jumătatea A.

| | n | brut | net | CI net (G=465 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AL1 (1h) | 8.438 | +0,06% (p=0,61) | **−0,20%** | [−0,43%; +0,03%] | 0,09 | da (98%)* | 2/7 | −0,53% | −0,46% |
| AL2 (4h) | 8.438 | −0,02% (p=0,93) | **−0,28%** | [−0,64%; +0,09%] | 0,13 | nu (37%) | 2/7 | −0,81% | −0,54% |

\* Null-ul are direcție aleatorie, dar plătește aceleași costuri, deci media
lui e −0,26%. AL1 îl bate doar pentru că pierde puțin mai puțin decât costul.
Media rămâne negativă, așa că criteriul Holm cade.

- **Monedele rămase în urmă nu recuperează diferența.** Întârzierea mediană
  în ora semnalului e de 2,55%. În ora următoare se recuperează în medie doar
  **2%** din ea (+0,06% brut). Pe 4h recuperarea e zero.
- **Rămasele în urmă nu se comportă diferit de control** (monedele care au
  ținut pasul cu BTC):
  - diferența brută pe zi e +0,00% pe 1h (p=0,98) și +0,07% pe 4h (p=0,56);
  - controlul are brut +0,01% pe 1h și −0,21% pe 4h.
- **Descriptiv:**
  - pe monedele lichide (≥ $50 mil): −0,16% / −0,31% net;
  - după căderile BTC, pe 4h: −0,97% net (p=0,01), deci după scădere urmează
    mai degrabă o revenire decât o continuare;
  - după urcările BTC, pe 4h: +0,11% net (p=0,55), nesemnificativ.
- **Pe ani:** doar 2022 și 2023 sunt pozitivi pe 1h.

**Concluzie:** ce rămâne în urmă față de beta în ora mișcării BTC are motive
proprii, nu e întârziere de ajustare. Rezultatul confirmă lotul N: piața
aliniază altcoin-urile în aceeași oră. Nu se păstrează.

## Ideile (2) și (3) din aceeași cerere: sărite, fără rulare
Motivele sunt scrise în pre-înregistrare:
- **(2) Momentum 14z → 7z, doar partea long:** lotul P a raportat-o deja,
  +0,03% pe săptămână net. Un test nou pe aceleași date ar fi o alegere făcută
  după rezultat.
- **(3) Fade la gap-ul CME:** lotul O a calculat 183 de gap-uri și un MDE de
  ≈ 0,94% pe 24h, fără putere. Numărul de gap-uri nu s-a schimbat.
