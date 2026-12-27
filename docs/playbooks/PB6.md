# PB6 — Donchian HTF breakout cu filtru de trend (brief pre-înregistrat)

> **Stare la 2026-12-27:** testat, **RESPINS** (+0,182R, CI95 atinge zero). A rulat pe hârtie, retras pe 2026-12-25
> (vezi [`PB6-live.md`](PB6-live.md)).
> Raport: [`PB6-backtest-results.md`](../briefs/results/PB6-backtest-results.md).
> Textul de mai jos e cel original.

Data pre-înregistrării: 13 decembrie 2026. Stare: ipoteză, fără cod de
detector încă. Execuția backtestului e specificată executabil în
[docs/briefs/PB6-backtest.md](../briefs/PB6-backtest.md).

Context: PB2 sub-powered, PB3 respins decizional, PB4 respins (efect
~0 după costuri), PB5 sub-powered cu efect negativ. PB6 e familia
clasică de trend-following (Turtle), ortogonală PB4 (fără cerință de
compresie) și mult mai frecventă decât PB2.

## Ipoteză

Un breakout 4h dincolo de canalul Donchian de 20 de bare, luat doar
în direcția trendului mare (EMA200 4h), cu stop 2×ATR și ieșire pe
canalul invers de 10 bare, are expectancy net pozitiv după costuri
complete, măsurat out-of-sample pe 36 de luni.

## Entry / invalidare / ieșire

- **Semnal:** închidere 4h peste maximul ultimelor 20 de bare 4h
  închise anterioare (long) sau sub minimul lor (short).
- **Filtru de trend (pre-înregistrat):** long doar dacă închiderea e
  peste EMA200 4h; short doar dacă e sub. Fără filtru = varianta (a),
  raportată separat.
- **Entry:** open-ul barei 4h următoare. O singură poziție per simbol;
  reintrare doar după ieșire + un nou breakout.
- **Invalidare:** stop la 2×ATR(14,4h) de la entry; stop minim 0,15%.
- **Ieșire:** închidere 4h dincolo de canalul invers de 10 bare
  (long: sub minimul ultimelor 10; short: peste maximul ultimelor
  10), executată la open-ul barei următoare. Fără TP fix, fără
  time-stop — canalul invers e politica de ieșire (stil Turtle).
  Stopul intrabar are prioritate (worst-case, convenția PB3–PB5).

## Costuri așteptate

Fee 0,05%/leg, slippage 0,02% fix. Stopurile largi (2×ATR) țin
cost_R mic. Funding-ul pe dețineri lungi (zile–săptămâni) e costul
care contează la PB6 și se taxează complet.

## Plan MDE

Etapa MDE îngheață σ, n necesar pentru +0,15R și proiecția OOS
înainte de rezultate, ca PB3–PB5. Cu 36 de luni și 12 simboluri,
frecvența așteptată e mult peste PB5 — proiecția o confirmă sau o
infirmă înainte de cifrele OOS.

## Porți de validare

1. Walk-forward purged (purge + embargo 1 zi), minim 4 fold-uri OOS.
2. Acceptare: expectancy OOS >0 cu CI95 jos >0, efect > MDE, n ≥100.
3. Dacă trece: forward journal v2, sizing doar prin poarta bayesiană
   din `measure.py` (pauză la P(edge>0)<0,6 după ≥30 de trade-uri).
4. Dacă nu trece: oprire sau reformulare ca ipoteză nouă.

## Criteriu de oprire

În forward: CI95 live exclude valoarea din backtest sau pauza din
`measure.py` se declanșează → PB6 se pauzează pentru revizuire.

## Ce NU se optimizează pe datele de evaluare

- Lungimile canalelor (20/10), filtrul EMA200, multiplul de stop
  (2×ATR) și absența TP-ului/time-stop-ului sunt înghețate.
- Maxim 2 iterații pre-declarate în brief-ul de backtest. Contor
  cumulativ de variante: PB2–PB5 câte 3 + PB6 3 = 15.
- Nicio selecție de simboluri/perioade după rezultate.
