# Lot F — deriva prețului în jurul decontării funding-ului (2026-12-28)

**Contor 93 → 95.**

**Pre-înregistrare:** `backtests/lotF_decontare_20261228/preinregistrare-lotF.md`,
publicată în commit `346577a` (13:26 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotF.json`.
- Niciun parametru nu a fost schimbat după rezultate.

**Notă:** nu e carry. Nicio poziție nu e ținută peste decontare.

## Verdict
**Ambele variante sunt RESPINSE** ca strategii: netul e negativ, cu p mic.
**F2 e un semnal real, dar neprofitabil.**

| | n | brut mediu | net mediu | CI net 95% (cluster pe zi, G=2.366) | p net | ani net > 0 |
|---|---:|---:|---:|---|---:|---|
| F1: împotriva celor aglomerați, T−2h → T | 59.665 | +0,05% (p=0,10) | **−0,29%** | [−0,35%; −0,23%] | 5×10⁻²⁰ | 1/7 |
| F2: cu cei aglomerați, T → T+2h | 59.664 | **+0,17% (p=3×10⁻⁹)** | **−0,17%** | [−0,23%; −0,12%] | 1×10⁻⁹ | 0/7 |

- **Costul mediu e 0,34% pe trade.** Evenimentele cu funding extrem sunt mai
  ales pe monede puțin lichide: 33% au lichiditate sub $10 mil.
- **Null-ul:** ambele variante depășesc 100% din rulările cu direcție
  aleatorie (null −0,34%). Direcția conține deci informație, în special la
  F2.

## Ce s-a văzut (descriptiv, fără vot)
- **F1:** nu există o presiune de închidere măsurabilă înainte de decontare.
  Brutul e +0,05%, aproape zero.
- **F2:** după decontare, prețul revine în direcția celor aglomerați. Efectul
  crește cu cât funding-ul anterior e mai extrem:

| |funding anterior| | n | brut F2 | net F2 |
|---|---:|---:|---:|
| 0,05–0,1% | 36.114 | +0,10% | −0,24% |
| 0,1–0,3% | 18.306 | +0,16% | −0,18% |
| **≥ 0,3%** | 5.244 | **+0,67%** | **+0,31%** |

- **Pe lichiditate (F2):**
  - sub $10 mil: brut +0,18%, net −0,32%;
  - $50–200 mil: net −0,02%;
  - ≥ $200 mil: net +0,04% (n=2.397).
- **Concluzie:** cel mai probabil e o revenire după squeeze-ul de dinaintea
  decontării, cea mai puternică acolo unde aglomerarea e extremă.

## Ce urmează
Banda „funding ≥ 0,3%” e aleasă **după** ce am văzut aceste rezultate, deci
nu se poate testa tot pe jumătatea A.
- O pre-înregistrez separat ca **F3**: aceleași reguli ca F2, doar pentru
  |funding anterior| ≥ 0,3%.
- O rulez **o singură dată** pe seiful B, care nu a fost folosit pentru
  nicio ipoteză F.
- **Contor 95 → 96.**
