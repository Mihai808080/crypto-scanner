# PB2 — Trend continuation SMC (brief pre-înregistrat)

> **Stare la 2026-12-27:** testat, **SUB-POWERED** (n=21). Reluat ca PB2b.
> Raport: [`PB2-backtest-results.md`](../briefs/results/PB2-backtest-results.md).
> Textul de mai jos e cel original.

Data pre-înregistrării: 13 decembrie 2026. Stare: ipoteză, fără cod de
detector încă. Execuția backtestului e specificată executabil în
[docs/briefs/PB2-backtest.md](../briefs/PB2-backtest.md).

## Ipoteză

În regim de trend HTF (4h), un pullback la EMA21 / Fibonacci 0,618–0,786
urmat de BOS (break of structure) pe M15 cu confirmare CVD continuă
trendul mai des decât baza, cu expectancy net pozitiv după costuri
complete (fees + slippage + funding).

## Regim permis

Doar `trend_up` / `trend_down` din `regime.classify_regime` (ADX ≥25,
pantă EMA21 consistentă, close de aceeași parte a EMA50). În range și
tranziție PB2 nu rulează — acolo trăiesc alte playbook-uri (PB3, PB1).

## Entry / invalidare / ieșire

- **Setup:** în trend, prețul face pullback spre EMA21 sau zona Fib
  0,618–0,786 a ultimului impuls, fără să închidă dincolo de invalidare.
- **Entry:** închiderea barei M15 de BOS/CHoCH după pullback (pivot
  confirmat depășit în direcția trendului), cu confirmare CVD (semnul
  delta CVD pe fereastra de confirmare = direcția trade-ului).
  Prețul de intrare măsurat = open-ul barei următoare (executabil).
- **Invalidare:** sub minimul pullback-ului (long) / peste maximul
  pullback-ului (short).
- **Ieșire:** TP1 la 1,5R închide 50%; restul la pool-ul opus de
  lichiditate sau 3R; SL inițial la invalidare; time-stop 24 de bare M15;
  worst-case la atingere dublă SL/TP pe aceeași bară (SL câștigă).

## Costuri așteptate

Fee 0,05%/leg, slippage jumătate din spread (sau 0,02% fix documentat),
funding taxat pe deținere. Stopurile M15 sunt mai strânse decât cele 4h,
deci cost_R va fi mai mare — poarta de cost (≤0,25R) rămâne activă și
poate respinge o parte din semnale; rata de respingere se raportează.

## Plan MDE

Înainte de backtest se calculează câte trade-uri trebuie pentru a
distinge +0,15R de 0 la putere 80% (α=0,05, bilateral), cu deviația
standard a R-ului estimată din distribuția de referință a resolverului
v1. Dacă eșantionul out-of-sample nu atinge MDE-ul, verdictul e
„sub-powered", nu „respins" și nu „validat".

## Porți de validare

1. Backtest walk-forward cu split-uri purged (purge pe trade-uri
   suprapuse + embargo 1 zi), minim 4 fold-uri.
2. Acceptare: expectancy OOS >0 cu limita inferioară CI95 (cluster-robust
   pe zi) >0, efect observat > MDE, n ≥100 trade-uri OOS.
3. Dacă trece: forward journal v2 (bandă confirmatorie), sizing doar
   prin poarta bayesiană din `measure.py` (pauză la P(edge>0)<0,6 după
   ≥30 de trade-uri).
4. Dacă nu trece: playbook-ul se oprește sau se reformulează ca ipoteză
   nouă, pre-înregistrată separat — nu se retunează pe aceleași date.

## Criteriu de oprire

În forward: dacă CI95 al expectancy-ului live exclude valoarea din
backtest după n fill-uri, sau regula de pauză din `measure.py` se
declanșează, PB2 se pauzează automat pentru revizuire.

## Ce NU se optimizează pe datele de evaluare

- Pragurile de regim (ADX 25/20), zona Fib, fereastra CVD, multiplii
  TP (1,5R/3R) și time-stop-ul sunt înghețate în acest brief.
- Maxim 2 iterații de rafinare pre-declarate în brief-ul de backtest,
  fiecare raportată cu numărul total de variante încercate.
- Nicio selecție de simboluri/perioade după rezultate: simbolurile și
  perioada sunt fixe în brief.
