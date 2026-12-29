# Lot AO — M1 față de null-ul de REGIM: TRECE pe A și pe seif (2026-12-29)

Pre-înregistrarea e în `backtests/lotAO_m1_nullregim_20261229/preinregistrare-lotAO.md`,
commit `0c70c12`, publicată înainte de rulare. Contorul rămâne 146: testul
putea doar să retrogradeze M1.

## Întrebarea
În loturile AM (#102) și AN (#103), strategiile băteau null-ul cu direcție
aleatorie, dar nu și null-ul „de regim”: un short la întâmplare, în același
trend EMA, cu aceeași ieșire. **Este și M1 doar „intră în direcția EMA200”?**

Null-ul B, pentru fiecare tranzacție M1 reală, are 200 de replici:
- aceeași direcție;
- același stop și aceeași țintă în % față de intrare;
- intrare la piață pe o bară 8h aleatorie, din aceeași monedă și același an,
  cu închiderea de aceeași parte a EMA200;
- aceleași reguli de ieșire și aceleași costuri reale.

## Rezultat
| | n | M1 net | null B (media / p95) | M1 bate | diferență pereche (cluster lună) |
|---|---:|---:|---|---:|---|
| **A** (320 de monede) | 11.546 | **+0,189R** | +0,016R / +0,037R | **100%** | **+0,173R** [+0,065; +0,281], p=0,0020 |
| **Seif B** (293 de monede) | 9.682 | **+0,176R** | +0,010R / +0,030R | **100%** | **+0,164R** [+0,064; +0,265], p=0,0016 |
| **A+B** | 21.228 | | | | **+0,169R** [+0,066; +0,272], p=0,0016 |

Tranzacțiile reale sunt identice cu cele din loturile A și Z: același n,
aceeași medie. Motorul e neschimbat.

**Pe direcție (descriptiv):**
| | M1 | null B | M1 bate |
|---|---:|---:|---:|
| long A | +0,127R | −0,077R | 100% |
| short A | +0,230R | +0,076R | 100% |
| long B | +0,095R | −0,097R | 100% |
| short B | +0,226R | +0,077R | 100% |

## Ce înseamnă
- **M1 TRECE. Setup-ul (ruperea structurii + retragerea Fibonacci în trei
  trepte) adaugă ~0,17R pe tranzacție peste regim**, pe ambele jumătăți
  independente. Asta e mult peste MDE-ul pre-înregistrat (~0,11R).
- **Regimul singur valorează puțin:** ~+0,01R în total.
  - **Short:** în trend descendent, un short la întâmplare cu aceeași geometrie
    face ~+0,08R. Asta e deriva universului, aproximativ o treime din
    rezultatul short al M1.
  - **Long:** un long la întâmplare în trend ascendent **pierde** (−0,08R /
    −0,10R), dar M1 long rămâne pozitiv.
- **Contrast cu AM/AN:** acolo declanșatorul nu adăuga nimic peste regim, iar
  la S2 chiar scădea. M1 e singura strategie din tot programul care trece
  ambele null-uri, pe ambele jumătăți.

**Pentru 4 ianuarie:** M1 rămâne **CONFIRMAT**, acum și față de null-ul de
regim. DW3 rămâne ca informație (#95).

Problemele practice rămân aceleași:
- până la 169 de poziții simultane;
- umplerea limitelor (cu umplere pesimistă: +0,166R pe seif, lot Z);
- Holm cumulat.

## Fișiere
- `lotao.py`;
- `run_lot.py`;
- `results_lotAO.json`;
- `run_lot.log`.
