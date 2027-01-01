# Lot C — short pe listările noi de perpetue (2026-12-28)

**Contor 90 → 91.**

**Pre-înregistrare:** `backtests/lotC_listari_20261228/preinregistrare-lotC.md`,
publicată în commit `91825fc` (12:12 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotC.json`.
- Niciun parametru nu a fost schimbat după rezultate.

## Verdict
**RESPINS.** Listările noi nu scad sistematic între ziua 7 și ziua 60, după
costuri și funding.

| | n | randament net mediu | CI 95% (cluster pe luna listării) | p |
|---|---:|---:|---|---:|
| **C1: short ziua 7 → 60** | 308 | **+0,24%** | [−9,6%; +10,0%], G=63 | **0,96** |
| short pe monede vechi, aceleași ferestre (descriptiv) | 283 | +0,46% | [−8,2%; +9,1%] | 0,91 |
| diferența listare nouă − monede vechi | 283 | +1,8% | [−10,7%; +14,3%] | 0,78 |

**Criteriile:**
- Holm (m=1 și m=91): nu respinge.
- Peste shorturile pe monede vechi: da, cu +1,8%, dar nesemnificativ.
- Anii pozitivi: 4 din 7 cu ≥ 10 listări, sub pragul de 2/3.
- Fără cele mai bune 5% din trade-uri, media e −4,1%.

## Ce s-a văzut
- **Majoritatea listărilor chiar scad:** 64% din shorturi câștigă, cu mediana
  **+17,5%**.
- **Coada le anulează:** 62 din 308 (20%) ating stopul de urgență de +100%.
  Câteva squeeze-uri uriașe șterg câștigul celorlalte, motiv pentru care
  media e zero.
- **Pe ani:**
  - 2020: −4,5% (20 de listări);
  - 2021: +9,0% (33);
  - 2022: +15,5% (7);
  - 2023: +2,1% (46);
  - 2024: +5,9% (73);
  - 2025: −6,9% (107);
  - 2026: −1,5% (22).
- **Costurile sunt mici față de mișcări:** funding −0,2% și execuție −0,2% pe
  trade, în medie.
- Nicio monedă nu a fost delistată în fereastra de 60 de zile.

## Lecția
Deriva negativă a listărilor e reală în mediană, dar ca strategie de short
cu ponderi egale e o vânzare de opțiuni: câștiguri mici și dese, plus
pierderi rare și uriașe.
- O variantă cu stop mai strâns sau cu o poziție dimensionată pe
  volatilitate ar fi **o ipoteză nouă**, aleasă după aceste rezultate.
- Ar cere o pre-înregistrare separată pe seif, nu ajustare aici.
- Nu o propun activ.

## Reproducere
Rulezi `python backtests/lotC_listari_20261228/mde.py`, apoi `run_lot.py`.
Datele vin din `backtests/perp_univ/` (cache gitignored).
