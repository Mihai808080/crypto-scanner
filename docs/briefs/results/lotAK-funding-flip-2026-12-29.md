# Lot AK — întoarcerea funding-ului / squeeze (2026-12-29)

**Contor 136 → 138.**

**Pre-înregistrare:** `backtests/lotAK_funding_flip_20261229/preinregistrare-lotAK.md`,
commit `96d291c`, publicată înainte de rulare.
- Rezultatele brute sunt în `results_lotAK_A.json`.
- **Datele:** jumătatea A, fără BTC și ETH, 2020–2026. Ținere 72h, fără stop.
- **Primarul e doar prețul**, ca să excludă carry-ul. Funding-ul e raportat
  separat.

## Verdict: AMBELE RESPINSE

| | n | brut | net | CI net (G zile) | p | bate null-ul | ani + | fără top 5% |
|---|---:|---:|---:|---|---:|---|---|---:|
| AK1 long după primul funding negativ (≥ 9 pozitive înainte) | 7.835 | −0,28% | −0,55% | [−1,22%; +0,11%] (1.732) | 0,10 | nu (11%) | 4/7 | −2,45% |
| AK2 short după primul funding pozitiv (≥ 9 negative înainte) | 1.909 | −0,20% | −0,47% | [−1,31%; +0,38%] (947) | 0,28 | nu (21%) | 1/6 (n ≥ 30) | −1,89% |

- **Nu există squeeze după întoarcerea funding-ului în negativ.** În
  următoarele 3 zile, prețul tinde mai degrabă să scadă:
  - −0,28% brut, nesemnificativ;
  - când funding-ul e extrem de negativ (|rată| ≥ 0,03%, 931 de cazuri), net
    −1,95% (p=0,08);
  - short-urile aglomerate par să aibă de obicei dreptate, nu să fie strânse.
- **Funding-ul, descriptiv:**
  - AK1 încasează +0,08% funding. Și cu el inclus, rezultatul rămâne −0,48%
    net.
  - AK2 plătește −0,41% funding. Cu el inclus, rezultatul net e −0,87%.
- **Semnul opus nu se adoptă,** conform regulii: ar fi o ipoteză nouă,
  formulată după rezultat.
- **Concluzie:** nu se păstrează nimic.

## Pentru 4 ianuarie, neschimbat
- **M1** (PR #71, confirmat pe seif în PR #74);
- **DW3** doar ca informație (PR #95).
