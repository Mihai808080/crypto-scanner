# PB5 — Crowding fade pe funding extrem (brief pre-înregistrat)

> **Stare la 2026-12-27:** testat, **SUB-POWERED**, cu efect negativ (−0,221R).
> Raport: [`PB5-backtest-results.md`](../briefs/results/PB5-backtest-results.md).
> Textul de mai jos e cel original.

Data pre-înregistrării: 13 decembrie 2026. Stare: ipoteză, fără cod de
detector încă. Execuția backtestului e specificată executabil în
[docs/briefs/PB5-backtest.md](../briefs/PB5-backtest.md).

Context: PB2 sub-powered, PB3 respins decizional, PB4 respins (efect
indistinct de zero după costuri). PB5 e prima ipoteză cu mecanism
**structural**, nu pattern grafic: poziționarea aglomerată măsurată
prin funding, lichidată forțat la sweep.

## Ipoteză

Când funding-ul unui perp e la percentila extremă a propriului istoric
(≥95% — long-urile plătesc scump, mulțimea e long; ≤5% — mulțimea e
short), un sweep al lichidității împotriva părții aglomerate urmat de
reclaim declanșează unwind-ul pozițiilor aglomerate; fade-ul (contra
mulțimii) are expectancy net pozitiv după costuri complete, măsurat
out-of-sample. Bonus structural: fade-ul primește funding cât timp
ține poziția (short-ul în funding pozitiv e plătit de long-uri).

## Semnal de aglomerare

- Percentila funding-ului curent (ultimul settle real) în distribuția
  ultimelor 540 de settle-uri reale (180 de zile × 3/zi), cauzală.
- Aglomerare long: percentila ≥95%. Aglomerare short: percentila ≤5%.
- Episodul de aglomerare se termină când percentila iese din banda
  extremă (sub 90% / peste 10%) la 3 settle-uri consecutive. Un singur
  trade per episod per simbol.

## Entry / invalidare / ieșire

- **Trigger:** în episod de aglomerare long, o bară M15 face sweep
  peste ultimul swing high 4h confirmat (k=3) cu ≥0,05% și închide
  înapoi sub el în aceeași bară sau următoarele 2 (reclaim) → short.
  Mirror pentru aglomerare short (sweep sub swing low confirmat,
  reclaim deasupra) → long.
- **Entry:** open-ul barei M15 următoare după reclaim.
- **Invalidare:** extremul sweep-ului + 0,1×ATR(14,M15); stop minim
  0,15% din preț.
- **Ieșire:** TP1 la 1R închide 50% și mută SL la entry (de la bara
  următoare); restul la 3R; time-stop 48 de bare M15 (12h);
  worst-case SL-first la atingere dublă.

## Costuri așteptate

Fee 0,05%/leg, slippage 0,02% fix, funding taxat pe deținere — la PB5
funding-ul e de regulă **venit**, nu cost (fade-ul e contra mulțimii
care plătește). Descompunerea costurilor din raport o va arăta separat.

## Constrângere de date (declarată dinainte)

- Semnalul cere funding **real**. Istoricul MEXC real acoperă ~18 luni
  (1620 settle-uri/simbol la rulările PB2–PB4). Perioada de evaluare e
  deci ancorată la acoperirea reală, nu la 36 de luni: semnalele
  încep după 540 de settle-uri reale de încălzire pentru percentilă.
  Funding estimat nu intră niciodată în semnal.
- Open interest: istoricul lung nu e disponibil gratuit complet.
  Varianta principală e **doar funding**; varianta cu OI rulează doar
  dacă istoricul OI acoperă ≥80% din perioadă (verificat și raportat;
  altfel e declarată nerulabilă, nu aproximată).

## Plan MDE

Etapa MDE îngheață σ, n necesar pentru +0,15R (putere 80%, α=0,05) și
proiecția de eșantion OOS înainte de rezultate, ca PB3/PB4. Episoadele
de funding extrem sunt relativ rare — proiecția e poarta de onestitate
a acestui brief: dacă proiectează sub-powered, verdictul nu va fi o
surpriză.

## Porți de validare

1. Walk-forward purged (purge + embargo 1 zi), minim 4 fold-uri OOS.
2. Acceptare: expectancy OOS >0 cu CI95 jos >0, efect > MDE, n ≥100.
3. Dacă trece: forward journal v2, sizing doar prin poarta bayesiană
   din `measure.py` (pauză la P(edge>0)<0,6 după ≥30 de trade-uri).
4. Dacă nu trece: oprire sau reformulare ca ipoteză nouă — fără
   retunare pe aceleași date.

## Criteriu de oprire

În forward: CI95 live exclude valoarea din backtest sau pauza din
`measure.py` se declanșează → PB5 se pauzează pentru revizuire.

## Ce NU se optimizează pe datele de evaluare

- Pragurile de percentilă (95/5, ieșire 90/10 × 3 settle-uri),
  fereastra de percentilă (540 settle-uri), pragul de sweep (0,05%),
  reclaim (2 bare), buffer-ul de stop (0,1×ATR), TP-urile (1R/3R) și
  time-stop-ul (48 de bare) sunt înghețate.
- Maxim 2 iterații pre-declarate în brief-ul de backtest. Contor
  cumulativ de variante: PB2 3 + PB3 3 + PB4 3 + PB5 3 = 12.
- Nicio selecție de simboluri/perioade după rezultate.
