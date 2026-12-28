# Lot J — lichidare în cascadă + revenire (2026-12-28)

**Contor 102 → 104.**

**Pre-înregistrare:** `backtests/lotJ_cascada_20261228/preinregistrare-lotJ.md`,
publicată în commit `56f230b` (20:13 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotJ_A.json`.

## Verdict: RESPINS (J1 și J2)

| | n | brut | net | CI net (G=1.625 zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| J1 (24h) | 10.257 | +0,22% | **−0,05%** | [−0,46%; +0,37%] | 0,83 | da (97%) | 2/6 | −1,33% | −0,31% |
| J2 (4h) | 10.257 | +0,10% | **−0,16%** | [−0,34%; +0,01%] | 0,07 | da (98%) | 1/6 | −0,74% | −0,43% |

- **Revenirea există, dar e mică:** +0,10% în 4h și +0,22% în 24h brut, sub
  costul de 0,27%.
  - De aceea bate null-ul cu direcție aleatorie, dar nu e tranzacționabilă.
- **Pe direcții (J1):**
  - long după cascadă de vânzare (8.359): +0,13% net, p=0,64;
  - short după short squeeze (1.898): −0,82%.
- **Ani:** inconsecvent (2023–2024 plus, 2022, 2025, 2026 minus).

**Concluzie:** după o cascadă de lichidări văzută în open interest, prețul
revine puțin, dar nu cât să acopere costurile. Nu se păstrează.

## Lot K — divergență open interest / preț: sare peste (fără putere)
Nu a fost rulat; contorul nu crește.
- K1 (mișcare mare cu OI în scădere → contra) și K2 (cu OI în creștere → în
  direcția mișcării), daily, ieșire după 72h.
- Cu pragurile inițiale (mișcare ≥ 2σ, OI ±10%): 1.051 / 1.850 evenimente,
  MDE 2,3% pe 72h.
- Relaxat doar după numărul de evenimente (1,5σ și ±5%): 3.106 / 4.130
  evenimente, MDE 1,25–1,37%. Chiar la 1σ, MDE rămâne 0,9–1,0%.
- Un efect realist pe 72h e sub acest prag, deci testul nu ar putea decide.
