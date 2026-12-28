# Lot S — revenire după lichidare forțată pe 5 minute (2026-12-28)

**Contor 115 → 117.**

**Pre-înregistrare:** `backtests/lotS_cascada5m_20261228/preinregistrare-lotS.md`,
publicată în commit `4877c41` (23:46 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotS_A.json`.
- În loc de aggTrades (zeci de GB pe monedă) am folosit bare de 5 minute și
  open interest la 5 minute din arhiva publică Binance. Abaterea e declarată
  în pre-înregistrare.

## Verdict: RESPINS (S1 și S2)

| | n | brut | net | CI net (G=1.760 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| S1 (1h) | 15.749 | −0,00% | **−0,27%** | [−0,42%; −0,12%] | 0,0006 | nu (47%) | 0/6 | −0,83% | −0,53% |
| S2 (4h) | 15.749 | +0,16% | **−0,10%** | [−0,29%; +0,09%] | 0,29 | da (100%) | 3/6 | −0,94% | −0,36% |

- **În prima oră nu există nicio revenire:** brutul e zero, iar netul e
  negativ semnificativ (doar costul de 0,26%).
- **În 4 ore revenirea e de +0,16% brut** (p=0,08), aceeași mărime ca la lotul
  J pe 1h (+0,10…0,22%), tot sub cost.
  - De aceea S2 bate null-ul cu direcție aleatorie, dar nu e tranzacționabil.
- **Intrarea mai aproape de capătul cascadei nu mărește revenirea.** Ipoteza
  lotului (pe 5m revenirea ar fi mai mare decât pe 1h) e infirmată.
- **Pe direcții (fără vot):**
  - long după o cascadă de vânzare (12.964): −0,12% net pe 1h, +0,03% pe 4h;
  - short după o urcare cu OI în scădere, adică short squeeze (2.785):
    −0,95% pe 1h, −0,70% pe 4h. Squeeze-urile continuă, nu revin.
- **Ani:** inconsecvent (2023, 2024, 2026 plus pe 4h; 2021, 2022, 2025 minus).
- **Coada:** fără cele mai bune 5% din tranzacții, media scade la −0,8…−0,9%.
  Puținul plus vine din câteva reveniri foarte mari.

**Concluzie:** după o lichidare în cascadă văzută pe 5 minute, prețul nu
revine mai mult decât pe 1h. Revenirea în 4 ore (~0,16%) rămâne sub costul
taker de ~0,26%. Nu se păstrează.

Familia „revenire după mișcare mare” (J, L, V, W, acum și S pe 5m) rămâne
închisă. Observația despre squeeze-uri nu e votată. Continuarea după o
mișcare cu OI în **creștere** se testează separat în lotul AA, pre-înregistrat
înainte de citirea acestor rezultate.

## Ce rămâne pentru 4 ianuarie
Tot doar **M1** (PR #71, confirmat pe seif în PR #74).
