# Lot AA — impuls cu open interest în creștere pe 5 minute (2026-12-28)

**Contor 117 → 119.**

**Pre-înregistrare:** `backtests/lotAA_oi_impuls_20261228/preinregistrare-lotAA.md`,
publicată în commit `a5ebcf1` (23:51 CET), înainte de rulare și înainte de
citirea rezultatelor lotului S.
- Rezultatele brute sunt în `results_lotAA_A.json`.

## Verdict: RESPINS (AA1 și AA2), cu semn opus

| | n | brut | net | CI net (G=1.797 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AA1 (1h) | 15.520 | −0,22% | **−0,50%** | [−0,63%; −0,36%] | < 0,0001 | nu (0%) | 0/6 | −1,10% | −0,77% |
| AA2 (4h) | 15.520 | −0,28% | **−0,55%** | [−0,70%; −0,40%] | < 0,0001 | nu (0%) | 1/6 | −1,46% | −0,82% |

- **Nu există continuare.** După o mișcare extremă pe 5 minute cu open
  interest în creștere, prețul **revine**: −0,22% brut în prima oră, −0,28%
  în 4 ore, semnificativ (p ≤ 0,001) și în aproape toți anii.
- Regula de la traderi „preț sus + OI sus = trend puternic” e **falsă** la
  această scară. Pozițiile noi deschise agresiv în vârful mișcării sunt mai
  degrabă FOMO decât flux informat.
- **Pe direcții:** ambele pierd. Long după urcare (12.201): −0,39% net pe 1h.
  Short după cădere (3.319): −0,90% net pe 1h.
- **Semnul opus nu se adoptă.** O revenire de ~0,28% brut abia acoperă
  costul taker de ~0,27%, deci fade-ul ar da ~0 net. Ar fi și o idee aleasă
  după rezultat, pe aceleași date. Lotul W a arătat deja că intrarea cu ordin
  limita (cost mai mic) pierde prin selecție adversă.

## S și AA împreună (descriptiv, fără vot)

| după o mișcare extremă pe 5m | revenire brută în 1h | revenire brută în 4h |
|---|---:|---:|
| cu OI în scădere (lichidări, lotul S) | 0,00% | +0,16% |
| cu OI în creștere (poziții noi, lotul AA) | +0,22% | +0,28% |

- Contrar intuiției, mișcările cu poziții **noi** revin mai mult decât cele
  cu lichidări.
- În ambele cazuri revenirea rămâne sub sau la nivelul costului taker, deci
  niciuna nu e tranzacționabilă.

**Concluzie:** pe 5 minute, open interest-ul nu separă mișcările care
continuă de cele care revin într-un mod care să bată costurile. Nu se
păstrează.

## Ce rămâne pentru 4 ianuarie
Tot doar **M1** (PR #71, confirmat pe seif în PR #74).
