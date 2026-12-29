# Lot AM — finalistele „ochi noi” pe universul nevăzut: RESPINSE toate (2026-12-29)

Pre-înregistrarea e în `backtests/lotAM_ochinoi_20261229/preinregistrare-lotAM.md`,
commit `43e3946`, publicată înainte de rulare. **Contor 145.**

## Ce s-a testat
Cele cinci finaliste pe 4h din căutarea „ochi noi” (22 dec. 2026):
- **sursa:** 27.648 de variante pe 10 monede, alese în 2026;
- **regulile:** copiate exact din `trader-lab`;
- **universul:** jumătatea A, 320 de perpetue Binance nevăzute, cu delistate, 2020 → 2026-11;
- **costurile:** reale (comision, slippage după lichiditate, funding).

F5 și F7 (zilnice) au fost sărite înainte de rezultate, fără putere.

## Rezultat (net, pe tranzacție)
| | n | net | CI 95% (săpt.) | p | brut | rata de câștig | PF | null A (direcție) | null B (regim) | ani > 0 | fără top 5% | înainte de 2024 | 2024+ | verdict |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| F1 RSI pullback short | 5.927 | −0,12% | [−0,53; +0,29] | 0,56 | +0,16% | 46% | 0,96 | 95% | 46% | 5/7 | −0,81% | −0,39% | +0,09% | **RESPINS** |
| F2 sweep short | 7.732 | −0,03% | [−0,56; +0,50] | 0,92 | +0,23% | 51% | 0,99 | 99% | 63% | 3/7 | −0,89% | −0,25% | +0,15% | **RESPINS** |
| F3 breakout 40 short | 9.073 | −0,09% | [−0,75; +0,57] | 0,79 | +0,21% | 59% | 0,98 | 98% | **1%** | 2/7 | −0,87% | −0,53% | +0,26% | **RESPINS** |
| F4 RSI pullback ambele | 5.992 | −0,15% | [−0,69; +0,39] | 0,58 | +0,14% | 50% | 0,95 | 93% | 82% | 4/7 | −0,94% | −0,14% | −0,16% | **RESPINS** |
| F8 Bollinger ambele | 11.885 | −0,20% | [−0,55; +0,15] | 0,25 | +0,08% | 50% | 0,93 | 94% | 74% | 3/7 | −0,79% | −0,08% | −0,31% | **RESPINS** |

- **Pe 10 monede, la selecție, efectul pretins era +0,9% … +2,4% pe tranzacție.**
  Pe universul nevăzut, brutul e +0,08% … +0,23%. Costul mediu e 0,27% plus
  funding, așa că netul iese negativ la toate.
- **Niciuna nu trece vreun criteriu esențial:**
  - Holm: niciuna.
  - Null-ul B: niciuna.
  - Fără top 5%: toate negative.
  - Înainte de 2024: toate negative.

## Ce spun cele două null-uri
- **Null-ul A:** strategiile doar-short bat direcția aleatorie la limită
  (95–99%).
- **Null-ul B:** dacă intrăm short la un moment aleatoriu, în același regim de
  trend (sub EMA), cu aceleași reguli de ieșire, rezultatul e la fel de bun sau
  mai bun:
  - F1: 46%;
  - F2: 63%;
  - **F3: 1%.** Breakout-ul în jos e mai prost decât un short aleatoriu în
    trend descendent.
- **Concluzie:** „avantajul” acestor reguli era deriva în jos a universului
  (monede care se prăbușesc și ies de pe listă) plus filtrul de trend, nu
  declanșatorul. Exact capcana din forward test-ul din noiembrie, unde
  „tot short” bătea semnalul.

## Ce spune împărțirea în timp
- **2024+, perioada din care s-a ales:** F1, F2 și F3 sunt ușor pozitive
  (+0,09%, +0,15%, +0,26%).
- **2020–2023, timp nevăzut:** toate cinci sunt negative (−0,08% … −0,53%).

E aceeași lecție ca la efectul lunar: alegerea dintre zeci de mii de variante
într-o piață în scădere găsește regimul, nu un avantaj.

## Descriptiv
- **Long vs. short:**
  - F4: short −0,23%, long +0,04%;
  - F8: short +0,01%, long −0,62%.
- **Doar monedele lichide (≥ $50 mil.):** F3 +0,20% (n=2.369, singurul
  pozitiv), F1 −0,17%, F2 −0,03%, F4 −0,35%, F8 −0,32%. Nu are vot și nu se
  adoptă după rezultat.
- **Rata de câștig, criteriul lui Mihai (> 50%):** 46–59%, dar PF < 1 la toate.
- **Funding:** neglijabil, între −0,03% și +0,01% pe tranzacție.

## Ce se închide
- **Lista „pozitivelor de revăzut” din 22 dec.** (finalistele 4h F1–F4, F8)
  nu se replică pe universul nevăzut. Nu se reiau.
- **F5 și F7** (zilnice) nu pot fi testate cu puterea necesară pe 320 de
  monede: 2.259 și 1.525 de tranzacții, MDE ≥ efectul pretins.

**Pentru 4 ianuarie rămâne:**
- M1 confirmat (PR #71, #74);
- DW3 ca informație (PR #95).

## Fișiere
- `lotam.py`: reguli și simulator.
- `mde.json`: numărători, fără semn, de dinainte de rulare.
- `run_lot.py`.
- `results_lotAM_A.json`.
- `run_A.log`.

Notă tehnică: în JSON câteva criterii apar ca text `"False"` (bool din numpy
serializat cu `default=str`). Verdictul a fost calculat corect, pe valorile
booleene.
