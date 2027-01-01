# Pre-înregistrare — Lot I: perechi cointegrate (2026-12-28)

**Contor cumulat: 99 → 100** (o variantă, I1).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar tranzacțiile și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** de la Mihai („perechi cointegrate”).

## Ipoteza economică
Două monede care s-au mișcat împreună (același sector, același tip de
cumpărători) au un spread care revine la medie: o abatere mare e de obicei
flux temporar, nu informație nouă.
- Strategia e **neutră față de piață** (long pe una, short pe cealaltă), deci
  e o sursă de randament diferită de M1.

## Regula (I1) — daily UTC din bare de 1h, jumătatea A (320 de contracte perpetue nevăzute)
- **Formare la fiecare 30 de zile, pe 90 de zile.**
  - Intră doar monedele cu date complete și cu mediana volumului zilnic pe
    30 de zile ≥ **$20 mil**.
- **Selecția perechilor:**
  - corelația randamentelor zilnice ≥ **0,6**;
  - regresie log A = a + b · log B, cu b între **0,2 și 5** (se testează
    ambele ordini);
  - testul Dickey-Fuller pe rezidu trebuie să dea t < **−2,9**.
  - Se iau cele mai bune **40** după t, iar fiecare monedă apare în cel mult
    **3** perechi.
- **Tranzacționare în următoarele 30 de zile:**
  - **Semnal:** z = rezidu / abaterea standard din formare.
  - **Intrare:** la |z| ≥ **2** la close, cu execuție la open-ul zilei
    următoare. Dacă z > 0, short pe A și long pe B; invers dacă z < 0.
  - **Ieșire, la open-ul zilei următoare:**
    - când z trece prin 0;
    - la |z| ≥ **4** (stop);
    - la sfârșitul ferestrei;
    - la lipsă de date: la ultimul close cunoscut.
- **Mărimea poziției:** $1/(1+b) pe A contra $b/(1+b) pe B (notional brut 1).
- **Costuri:**
  - comision 2 × 0,05% pe notionalul brut;
  - slippage la intrare și la ieșire pe fiecare picior, pe benzile planului;
  - funding real pe ambele picioare.

**Notă despre praguri:** prima definiție (top 20, max. 2 perechi pe monedă,
corelație 0,7, t < −3,37, $50 mil) a dat doar 454 de tranzacții, cu MDE de
1,2–2,0%, deci fără putere. Am relaxat-o **doar după numărul de tranzacții**,
fără vreun randament cu semn calculat.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **luna intrării**.
   - Holm m=1 în lot; se raportează și Holm m=100 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, motivele ieșirilor,
benzile de lichiditate, PF, win rate și stresul cu costuri dublate.

## MDE (`mde.json`)
| n | luni G | perechi distincte | σ fără semn | zile medii | cost mediu | MDE (efect de design 3 / 8) | MDE cumulat m=100 (efect de design 3) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4.502 | 67 | 1.073 | 6,2% | 4,5 | 0,26% | 0,45% / 0,74% | 0,70% |

## Confirmare
Dacă I1 câștigă, rulează o dată pe seiful B (`run_lot.py B`) înainte să fie
păstrat pentru discuția din 4 ianuarie.
