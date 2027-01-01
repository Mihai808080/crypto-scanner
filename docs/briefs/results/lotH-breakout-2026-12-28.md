# Lot H — breakout de volum pe daily, cu retest (2026-12-28)

**Contor 98 → 99.**

**Pre-înregistrare:** `backtests/lotH_breakout_20261228/preinregistrare-lotH.md`,
publicată în commit `be20696` (15:46 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotH_A.json`.

## Verdict: NECONCLUDENT, și pică la coadă — nu se păstrează

| | n | R net | CI 95% (cluster pe lună, G=80) | p | bate null-ul | ani + | fără top 5% |
|---|---:|---:|---|---:|---|---|---:|
| H1 | 2.740 | **+0,10R** | [−0,10; +0,31] | 0,31 | da (100%; null −0,02R) | 5/7 | **−0,20R** ✗ |

- **Gruparea pe săptămână (fără vot):** p=0,17.
- **Long și short:** long +0,14R (n=2.188), short −0,04R (n=552). 80% din
  semnale sunt long, deci rezultatul ține mult de piața bull.
- **Pe ani:**
  - 2020: +0,63R;
  - 2021: +0,32R;
  - 2022: −0,16R;
  - 2023: +0,38R;
  - 2024: +0,09R;
  - 2025: −0,13R;
  - 2026: +0,05R.
- **Alte cifre:** PF net 1,18; win rate 39%; costurile sunt mici
  (−0,02R pe trade).

**Concluzie:** direcția spargerii conține ceva informație (null-ul e
depășit), dar câștigul mediu e mic, instabil de la an la an și vine din
câteva trade-uri mari. Nu trece criteriile, deci nu se păstrează și nu
merge pe seif.
