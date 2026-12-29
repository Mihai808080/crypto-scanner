# Lot AT — numere rotunde (Osler) pe perpetuele nevăzute — 2026-12-29

**Preînregistrare:** `backtests/lotAT_numere_rotunde_20261229/preinregistrare-lotAT.md`, commit `1b413e2`,
urcată înainte de orice rezultat cu semn. Cod: `lotat.py`; rezultate: `results_lotAT_A.json`.
**Contor:** 152 → **154**. Seiful nu s-a atins.

## Verdict: RESPINS (R1 și R2)
**Rotunjimea prețului nu contează pe perpetuele crypto.** La prima atingere, un nivel rotund (0,43; 1,4;
48.000) se comportă exact ca un nivel placebo de la aceeași distanță (0,433; 0,437). Diferența e de
~0,01%, cu CI care cuprinde zero.

| 8h (primar) | n | brut | **net** | placebo net | rotund − placebo | bate direcția aleatorie |
|---|---:|---:|---|---:|---|---|
| **R1 respingere** (contra atingerii) | 95.814 | +0,07% | **−0,20%** [−0,30; −0,10] | −0,19% | +0,01% [−0,03; +0,05], p=0,76 | da (100%) |
| **R2 trecere** (cu trecerea) | 53.464 | −0,04% | **−0,31%** [−0,46; −0,17] | −0,32% | −0,01% [−0,08; +0,06], p=0,72 | nu (3%) |

- **R1:** brutul mic (+0,07%) e o revenire generică după prima atingere a unui maxim/minim de 24h. Apare
  identic și la placebo, deci nu e efect de rotunjime. E mult sub costul de 0,27%. Negativ net în toți cei
  7 ani.
- **R2:** după trecerea unui nivel nu urmează nicio accelerare (brut −0,04%). Negativ în toți anii.
- **Nivelurile „de rang 5”** (0,45; 1,5; 7,5; descriptiv): R1 −0,21% (n=19.013), R2 −0,26% (n=10.607).
  Nici cele mai vizibile niveluri nu se deosebesc.
- Celelalte orizonturi (1/4/24h): aceeași imagine. Diferența rotund − placebo e între −0,02% și +0,02% la
  toate, fără niciun p < 0,1.

Puterea a fost mare: MDE 0,13–0,17% la 8h. Un efect de rotunjime de mărimea costului s-ar fi văzut.

## De ce contează
Ordinele grupate la prețuri rotunde, documentate în FX, nu lasă urme măsurabile în prețul perpetuelor
altcoin la 1h–24h. Pe crypto, nivelurile „psihologice” nu sunt un semnal în sine. Asta închide și
varianta „rotund ca nivel de lichiditate” pentru orice idee viitoare de tip sweep/respingere.

## Pentru 4 ianuarie
Nimic de păstrat din acest lot.
