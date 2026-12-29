# Lot AP — DW3 și DCA-1H față de null-ul de REGIM: TREC pe A și pe seif (2026-12-29)

Pre-înregistrarea e în `backtests/lotAP_dw3_nullregim_20261229/preinregistrare-lotAP.md`,
commit `22520cb`, publicată înainte de rulare. Contorul rămâne 151: testul
putea doar să retrogradeze.

## Întrebarea
DW3 și DCA-1H sunt lane-urile live ale lui Mihai. În lotul AD (#95) au fost
pozitive pe 613 monede nevăzute, dar au bătut doar null-ul cu direcție
aleatorie.

**Declanșatorul adaugă ceva peste „intră în direcția trendului (EMA200 4h),
cu stopul și ținta asta”?**

Null-ul B are 200 de replici pentru fiecare tranzacție:
- aceeași direcție;
- același stop și aceeași țintă în % față de intrarea medie;
- intrare pe o bară 1h aleatorie, din aceeași monedă și același an, de
  aceeași parte a EMA200 4h;
- ieșire la TP, la stop sau la durata tranzacției reale;
- aceleași costuri: intrarea taxată maker, ca umplerile reale.

## Rezultat
Tranzacțiile reale sunt identice cu cele din lotul AD (n verificat): DCA-1H
14.526 / 12.605, DW3 14.524 / 12.605.

| | real | null B (media / p95) | bate | diferență pereche (cluster zi) | null B0 (fără filtrul EMA) |
|---|---:|---:|---:|---|---:|
| **DW3 A** | +0,127R | −0,066R / −0,049R | 100% | **+0,199R** [+0,169; +0,228] | −0,057R |
| **DW3 B (seif)** | +0,116R | −0,061R / −0,043R | 100% | **+0,183R** [+0,154; +0,212] | −0,054R |
| **DW3 A+B** | | | | **+0,191R** [+0,165; +0,218], p=1e-44 | |
| **DCA-1H A** | +0,100R | −0,064R / −0,048R | 100% | **+0,168R** [+0,139; +0,197] | −0,055R |
| **DCA-1H B** | +0,089R | −0,059R / −0,042R | 100% | **+0,153R** [+0,125; +0,181] | −0,051R |
| **DCA-1H A+B** | | | | **+0,161R** [+0,136; +0,187], p=2e-34 | |

**Pe direcție (real vs. null B):**
| | long | short |
|---|---|---|
| DW3 A | +0,140R vs. −0,098R | +0,115R vs. −0,034R |
| DW3 B | +0,119R vs. −0,092R | +0,113R vs. −0,030R |

## Ce înseamnă
- **Amândouă TREC null-ul de regim, pe ambele jumătăți**, cu o marjă mare:
  ~+0,16…+0,20R peste o intrare aleatorie cu aceeași geometrie, în același
  trend. Asta e mult peste MDE-ul pre-înregistrat (~0,03R).
- **Setup-ul (MSS 1h după un picior 4h + scara Fibonacci) are valoare reală**,
  nu doar beta de regim. Seamănă cu M1, care a trecut același test (AO, AQ).
- **Geometria singură (stop strâns, TP ~1,5R) pierde ~−0,06R.** Fără
  declanșator, regula ar fi negativă după costuri.

**Ce NU se schimbă:** DW3 rămâne **NECONFIRMAT formal** (#95). Pe seif pică la
coadă: fără top 5%, media e −0,009R. Câștigul depinde de o parte mică din
tranzacții (TP fix ~1,47R).

**Pentru 4 ianuarie:**
- M1 e CONFIRMAT și robust (#71, #74, #104, #106).
- DW3/DCA-1H rămân **informație**. Acum însă au și dovada că declanșatorul
  bate regimul. Asta e un argument pentru a le continua forward, nu pentru a
  le mări.

## Fișiere
- `lotap.py`;
- `run_lot.py`;
- `results_lotAP.json`;
- `run_lot.log`.

Funding-ul și simularea null-ului sunt verificate față de funcțiile motorului
(0 diferențe din 2.000, respectiv din 3.000).
