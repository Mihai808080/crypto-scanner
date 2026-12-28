# Lot E — UT Bot pe daily (2026-12-28)

**Contor 91 → 92.**

**Pre-înregistrare:** `backtests/lotE_utbot_20261228/preinregistrare-lotE.md`,
publicată în commit `1ecdf4a` (12:18 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotE.json`.
- Niciun parametru nu a fost schimbat după rezultate.

## Verdict
**RESPINS.** Versiunea daily a UT Bot nu are edge după costurile reale, pe
monede nevăzute.

| | n | R net mediu | CI 95% (cluster pe lună, G=76) | p | PF net | win |
|---|---:|---:|---|---:|---:|---:|
| **E1 UT Bot daily** | 3.960 | **+0,023R** | [−0,105; +0,152] | **0,72** | 1,05 | 46% |

**Criteriile:**
- Holm (m=1 și m=92): nu respinge.
- Bate null-ul de 95%: **da**, dar null-ul are media −0,025R.
- Anii pozitivi: 3 din 6 cu ≥ 30 de trade-uri, sub pragul de 2/3.
- Fără cele mai bune 5% din trade-uri, media e −0,12R.

## Ce s-a văzut
- **Componente pe trade:**
  - brut +0,061R;
  - comision −0,006R;
  - slippage −0,015R;
  - **funding −0,017R**;
  - **net +0,023R**.
  Costurile, mai ales funding-ul pe trade-urile ținute mult, mănâncă două
  treimi din brut.
- **Stres cu costuri dublate:** +0,003R.
- **Pe direcție:** long −0,011R (n=1.090), short +0,036R (n=2.870), ambele
  nesemnificative.
- **Pe ani:**
  - 2021: +0,02R;
  - 2022: +0,27R;
  - 2023: −0,01R;
  - 2024: +0,04R;
  - 2025: −0,01R;
  - 2026: −0,03R.
  Doar 2022, anul bear cu trend lung, iese clar pozitiv.
- **Ieșiri:** 1.441 pe stop, 2.517 pe semnal opus. Jumătatea la +1R s-a luat
  în 46% din trade-uri.
- **Despre null:** UT Bot depășește 100% din rulările cu direcție aleatorie,
  deci semnalul are ceva informație de direcție. Câștigul e însă prea mic ca
  să acopere costurile.

## Comparație cu videoclipul
Ei arătau PF 1,50 pe daily, pe 231 de trade-uri. Pe 3.960 de trade-uri, pe
monede nevăzute, cu funding real, PF-ul e 1,05: același nivel ca intraday-ul
lor (1,06–1,19). Cele 231 de trade-uri erau un eșantion prea mic, iar
rezultatul lor era probabil selectat.

## Notă despre putere
- Efectul de design măsurat aici e ~6,4; la pre-înregistrare presupusesem 3.
- MDE-ul real a fost ~0,18R, puțin peste ținta de 0,15R. Concluzia nu se
  schimbă: estimarea punctuală (+0,02R) e aproape de zero, nu doar
  nesemnificativă.
