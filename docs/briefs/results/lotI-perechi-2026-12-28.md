# Lot I — perechi cointegrate (2026-12-28)

**Contor 99 → 100.**

**Pre-înregistrare:** `backtests/lotI_perechi_20261228/preinregistrare-lotI.md`,
publicată în commit `1586da4` (18:35 CET), înainte de rulare.
- Rezultatele brute sunt în `results_lotI_A.json`.

## Verdict: RESPINS

| | n | brut | net | CI net (G=67 luni) | p | bate null-ul | ani + | fără top 5% |
|---|---:|---:|---:|---|---:|---|---|---:|
| I1 | 4.502 | −0,06% (p=0,65) | **−0,32%** | [−0,58%; −0,07%] | 0,014 | nu (23%) | 0/5 | −1,1% |

- **De ce pică:** 3.374 din cele 4.502 tranzacții (75%) ies pe stop, la
  |z| ≥ 4. Spreadurile care par cointegrate pe 90 de zile **se rup** în
  afara perioadei de formare, în loc să revină.
- **Ieșirile pe stop:** pierd în medie −2,0% fiecare.
- **Puținele reveniri complete** (438, ieșite la z = 0) câștigă +9,7% fiecare,
  dar nu acoperă stopurile.
- **Restul:** brutul e zero și nu există informație de direcție (sub null).
  Lichiditatea nu ajută: banda $50–200 mil are tot net negativ.

**Concluzie:** perechile cointegrate pe daily, la altcoins perpetue, nu revin
în medie. Cointegrarea găsită pe 90 de zile e în mare parte zgomot de
selecție. Nu se păstrează și nu merge pe seif.
