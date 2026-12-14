# SEARCH lotul 6 — scara DCA Fibonacci (designul lui Mihai) — rezultate

**Data:** 14 decembrie 2026 · **Contor variante:** 69 → 72 · **Raport complet:** `docs/search/results/lot-6.md`

## Verdict pe scurt

**DCA-1H câștigă — primul câștigător din 72 de variante încercate.** Scara lui Mihai (intrări la 0,5 / 0,618 / 0,786 cu sume 1/2/3, după MSS pe 1h) produce +0,120R pe trade în afara eșantionului, cu toate cele 4 perioade pozitive. Intră în lane-ul exploratoriu (pe hârtie, sizing 0) pentru confirmare pe date viitoare — nu direct pe bani reali.

| variantă | n OOS | expectancy net | CI95 | brut | win | maxDD | verdict |
|---|---|---|---|---|---|---|---|
| DCA-1H (1h) | 1002 | **+0,120R** | [0,030; 0,211] | +0,173R | 50,2% | 17,65R | **CÂȘTIGĂTOR (lane exploratoriu)** |
| DCA-15 (15m) | 2695 | +0,042R | [−0,026; 0,111] | +0,112R | 45,3% | 75,93R | RESPINS |
| DCA-4H (4h) | — | 1 trade în antrenare | — | — | — | — | SUB-POWERED ANTICIPAT |

## De ce funcționează scara unde limitul singur a eșuat

Limitul singur la 0,786 (lotul 5) cumpăra doar eșecul MSS-ului (−0,034R brut). Scara intră și la 0,5 și 0,618 — prinde reluările care nu se mai întorc la 0,786 — iar unitățile mari (3) la 0,786 țin prețul mediu aproape de zona bună. Brut: +0,173R pe 1h.

## Avertismentul onest

La 72 de variante încercate, statistica așteaptă ~1,8 câștigători falși din pur noroc; sensibilitatea cumulativă (m=72) respinge DCA-1H. Corecția pe lot (regula pre-angajată) îl acceptă. Adevărul îl decide testul forward: jurnal pe hârtie, sizing 0, promovare doar la n≥50 + P(edge>0)≥0,90 (~6 săptămâni la ~35 trade-uri/lună).

Verificare independentă din jurnale: DCA-1H +0,121R, DCA-15 +0,042R — reproduc raportul.
