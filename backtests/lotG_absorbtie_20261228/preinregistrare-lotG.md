# Pre-înregistrare — Lot G: absorbția pe 1h (2026-12-28)

**Contor cumulat: 96 → 98** (două variante, G1 și G2).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a calculat doar numărul de evenimente și dispersia randamentelor
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** punctul (3) din lista lui Muse/Mihai. Confirmarea MSS pe 1h nu e
inclusă: ar fi o a treia variantă, care împarte puterea.

## Ipoteza economică
O bară cu volum mare, cu agresiune puternică într-o singură direcție, dar cu
prețul aproape nemiscat, arată un participant mare cu ordine limită care a
absorbit toată agresiunea.
- Absorbantul e de obicei mai bine informat sau are o poziție de construit.
- Prețul ar trebui să meargă **în direcția absorbantului**: cumpărare
  agresivă absorbită → short; vânzare agresivă absorbită → long.

## Evenimentul (bare 1h, jumătatea A — 320 de contracte perpetue nevăzute)
- **Volum:** volumul barei ≥ **2 ×** mediana volumului din ultimele 24 de
  bare.
- **Flux:** cota de cumpărare agresivă (`taker_buy_quote / quote_vol`) ≥
  **0,60** (semnal de short) sau ≤ **0,40** (semnal de long).
- **Preț nemișcat:** |close − open| ≤ **0,5 ×** ATR mediu pe ultimele 24 de
  bare.
- **Lichiditate:** mediana volumului zilnic pe 30 de zile încheiate trebuie
  să fie ≥ **$10 mil**.
  - Pragul e fixat din costuri: sub $10 mil, costul dus-întors trece de 0,5%.
- **Fără suprapunere:** o singură poziție pe monedă; un eveniment nou pe
  aceeași monedă e ignorat 24h după intrare.
- **Intrare:** la deschiderea barei următoare.
  - **G1:** ieșire la deschiderea de după **24h**.
  - **G2:** ieșire la deschiderea de după **4h**.
- **Costuri:**
  - comision 2 × 0,05%;
  - slippage la intrare și la ieșire, pe benzile planului;
  - funding real pe durata deținerii.

**Notă despre praguri:** prima definiție (3×, 0,65/0,35, 0,25 ATR) a dat
doar 147 de evenimente, cu MDE de 1,4–2,5%, adică fără putere. Am relaxat
pragurile **doar după numărul de evenimente**, fără niciun randament calculat.
Definiția de mai sus e cea finală.

## Statistica și criteriile (pe variantă; toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** net mediu > 0.
   - CI 95% grupat pe ziua UTC, t.
   - **Holm m=2** în lot; se raportează și Holm m=98 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie pe aceleași evenimente.
   Varianta trebuie să depășească ≥ 95% din ele.
3. **Ani:** net > 0 în ≥ 2/3 din anii cu ≥ 30 de evenimente.
4. **Coada:** > 0 și fără cele mai bune 5% din evenimente.

**Raportat fără vot:** brutul, long/short, benzile de lichiditate și stresul
cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | σ 24h | σ 4h | MDE G1 (efect de design 3 / ICC 0,2) | MDE G2 | cost mediu |
|---:|---:|---:|---:|---:|---:|---:|
| 4.600 | 1.726 | 6,3% | 2,7% | 0,50% / 0,33% | 0,22% / 0,14% | 0,29% |

## Confirmare
O variantă câștigătoare rulează o dată pe seiful B, cu `run_lot.py B` și
aceleași reguli, înainte să fie păstrată pentru discuția din 4 ianuarie.
