# Lot AQ — robustețea M1 pe 4h, 12h, 1D: ROBUST pe toate, pe A și pe seif (2026-12-29)

Pre-înregistrarea e în `backtests/lotAQ_m1tf_20261229/preinregistrare-lotAQ.md`,
commit `cb953d6`, publicată înainte de rulare. **Contor 151.**

## Ce s-a testat
**M1, neschimbat**, cu aceiași parametri în bare:
- pivoți k=3;
- Fibonacci 0,382 / 0,5 / 0,618;
- stop la baza − 0,3 ATR, țintă la extensia 1,0;
- expirare după 30 de bare, ieșire de timp după 100 de bare;
- EMA200.

Testul rulează pe intervalele vecine de 8h: **4h, 12h și 1D**, cu costurile
reale ale lotului A și null-ul de regim B din lotul AO, pe jumătatea A și pe
seiful B.

## Rezultat
| | n | net | CI 95% (lună) | p | null B | M1 bate | diferență pereche | ani > 0 | fără top 5% | înainte de 2024 | verdict |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| A 4h | 23.839 | **+0,184R** | [+0,099; +0,269] | 4,5e-5 | +0,011R | 100% | +0,173R | 7/7 | +0,047R | +0,193R | TRECE |
| A 12h | 7.309 | **+0,187R** | [+0,053; +0,321] | 0,0067 | +0,014R | 100% | +0,172R | 7/7 | +0,050R | +0,217R | TRECE |
| A 1D | 3.148 | **+0,242R** | [+0,092; +0,392] | 0,0019 | −0,008R | 100% | +0,248R | 6/6* | +0,109R | +0,194R | TRECE |
| B 4h | 19.955 | **+0,167R** | [+0,081; +0,253] | 2,2e-4 | +0,003R | 100% | +0,163R | 7/7 | +0,029R | +0,178R | TRECE |
| B 12h | 6.116 | **+0,189R** | [+0,061; +0,317] | 0,0044 | +0,009R | 100% | +0,177R | 6/7 | +0,053R | +0,198R | TRECE |
| B 1D | 2.572 | **+0,191R** | [+0,050; +0,331] | 0,0086 | −0,022R | 100% | +0,207R | 6/6* | +0,057R | +0,231R | TRECE |

\* Anii cu cel puțin 30 de tranzacții. În 2020, pe 1D, sunt puține
tranzacții: −0,04R pe A și −0,49R pe B.

**Comparație cu 8h:** lotul A a dat +0,189R, lotul Z (seiful) +0,176R.

**Holm cumulat m=151:** trece **4h pe A și pe B**. 12h și 1D nu trec, cum
era de așteptat la puterea lor.

**Pe direcție (descriptiv):**
- **Short:** e pozitiv și semnificativ peste tot, între +0,20R și +0,26R.
- **Long:** e pozitiv peste tot, între +0,11R și +0,20R. Este semnificativ
  doar pe A 4h (p=0,048).

## Ce înseamnă
- **M1 e ROBUST pe interval, după regula pre-înregistrată.** Pe fiecare
  interval vecin trece toate cele cinci criterii, pe ambele jumătăți
  independente ale universului.
- **Efectul e aproape identic peste tot:** ~+0,17…+0,24R pe tranzacție, cu
  ~+0,17R peste null-ul de regim.
- **Nu e o potrivire îngustă pe 8h.** Mecanismul (ruperea structurii +
  retragerea în trei trepte, în direcția EMA200) funcționează de la 4h la 1D.
- **Contrast:** pe 1h, varianta înrudită S2 a eșuat (lotul AN). Probabil
  costul fix devine prea mare față de mișcare sub 4h.

**Avertisment (declarat):** intervalele **nu sunt confirmări independente**.
Aceleași monede și aceeași perioadă dau semnale suprapuse. Rezultatul arată
robustețea regulii, nu că ar exista trei strategii.

**Pentru 4 ianuarie:**
- M1 rămâne CONFIRMAT, iar acum e **și robust pe interval** (4h–1D).
- Conform pre-înregistrării, **nu se alege intervalul „cel mai bun”**:
  intervalul de referință rămâne 8h.
- 4h are mai multe tranzacții (de ~2×) și trece Holm cumulat. E o opțiune de
  discutat cu Mihai, nu o decizie luată de mine.
- Problemele practice nu se schimbă: multe poziții simultane și umplerea
  limitelor.
- DW3 rămâne ca informație (#95).

## Fișiere
- `lotaq.py`;
- `mde.py` / `mde.json`;
- `run_lot.py`;
- `results_lotAQ.json`;
- `run_lot.log`.
