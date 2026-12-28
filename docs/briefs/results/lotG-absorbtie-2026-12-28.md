# Lot G — absorbția pe 1h (2026-12-28)

**Contor 96 → 98.**

**Pre-înregistrare:** `backtests/lotG_absorbtie_20261228/preinregistrare-lotG.md`,
publicată în commit `41c76e1` (15:43 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotG_A.json`.

## Verdict: RESPINS (ambele variante, toate criteriile)

| | n | brut | net | CI net (G=1.726 zile) | p | bate null-ul | ani + |
|---|---:|---:|---:|---|---:|---|---|
| G1: 24h | 4.600 | −0,17% (p=0,18) | **−0,46%** | [−0,71%; −0,21%] | 0,0003 | nu (2,5%) | 0/7 |
| G2: 4h | 4.600 | −0,07% (p=0,15) | **−0,36%** | [−0,45%; −0,27%] | 5×10⁻¹⁴ | nu (3,5%) | 0/7 |

- **Nu există informație de direcție.** Brutul e zero sau ușor negativ, iar
  ambele variante sunt **sub** media rulărilor cu direcție aleatorie.
- **Long și short:** ambele negative. Lichiditatea nu salvează nimic: peste
  $200 mil sunt doar 35 de evenimente.
- **Pragurile:** prima definiție (3×/0,65/0,25) avea doar 147 de evenimente,
  deci n-avea putere. Am relaxat-o doar după numărul de evenimente, înainte
  de orice randament; e documentat în pre-înregistrare.

**Concluzie:** absorbția măsurată din barele de 1h (volum + flux taker +
corp mic) nu prezice prețul. Varianta cu confirmare MSS pe 1h nu mai are
sens: o confirmare nu poate salva un semnal de bază cu brut zero. Seiful B
rămâne neatins pentru G.
