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

---

## F3 pe SEIF — rezultat (contor 95 → 96)
**Pre-înregistrare:** `preinregistrare-F3.md`, publicată în commit `3f58477`
(13:28 CET), înainte de rulare.
- Rezultatele brute sunt în `results_F3_seif.json`.

**Verdict: NU e câștigător.** Trece 3 din cele 4 criterii și pică la coadă.

| | n | brut | net | CI net 95% (G=988 zile) | p | ani net > 0 | fără top 5% |
|---|---:|---:|---:|---|---:|---|---:|
| **F3 pe seif** | 4.264 | +0,60% (p=1×10⁻⁹) | **+0,25%** | [+0,06%; +0,45%] | **0,011** | **7/7** | **−0,37%** ✗ |

**Criteriile:**
- p < 0,05: da.
- Null: depășit 100% (null −0,36%).
- Anii: 7 din 7 pozitivi.
- **Fără top 5%: −0,37%. Pică.**
- Holm cumulat m=96: nu trece.

**Ce înseamnă:**
- **Revenirea brută se confirmă pe date nevăzute** (+0,60% față de +0,67% pe
  A). E un fenomen real.
- **Profitul net vine din câteva mișcări mari.** Fără ele, costul de ~0,35%
  câștigă. Cu costuri dublate, media e −0,10%.
- **Descriptiv:**
  - 87% din evenimente sunt cu funding foarte negativ, adică shorturi
    aglomerate (squeeze) urmate de short după decontare;
  - pe lichiditate: sub $10 mil netul e −0,25%; între $10–50 mil e +0,45%;
    între $50–200 mil e +0,68%; peste $200 mil e +0,95% (n=331).
- **Benzile de lichiditate s-au văzut acum și pe seif.** Un filtru „≥ $10 mil”
  ar fi ales după rezultate pe ambele jumătăți, deci **nu se mai poate
  confirma pe istoric**. Singurul test cinstit care a rămas ar fi forward, pe
  hârtie. **Nu-l propun ca lane**: criteriile pre-înregistrate au picat.

**Familia F (decontarea funding-ului) e închisă pe istoric.**
