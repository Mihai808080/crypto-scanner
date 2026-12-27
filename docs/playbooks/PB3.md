# PB3 — Range mean-reversion cu sweep (brief pre-înregistrat)

> **Stare la 2026-12-27:** testat, formal **SUB-POWERED**, cu efect negativ clar (−0,269R); respins decizional.
> Raport: [`PB3-backtest-results.md`](../briefs/results/PB3-backtest-results.md).
> Textul de mai jos e cel original.

Data pre-înregistrării: 13 decembrie 2026. Stare: ipoteză, fără cod de
detector încă. Execuția backtestului e specificată executabil în
[docs/briefs/PB3-backtest.md](../briefs/PB3-backtest.md).

Context: PB2 (trend continuation SMC) a fost testat primul și a ieșit
**sub-powered** (PR #5: n=21 OOS, CI95 [−0,46, +1,12], 503 trade-uri
necesare) — semnalul era prea rar pentru un verdict. PB3 e ales următor
tocmai pentru frecvență: în regim de range, atingerile granițelor sunt
evenimente dese, deci eșantionul poate atinge puterea statistică cerută.

## Ipoteză

În regim de range HTF (4h), un sweep al graniței range-ului (wick
dincolo de graniță, urmat de închidere înapoi în interior pe M15 —
„reclaim") marchează epuizarea mișcării spre graniță; prețul revine
spre mijlocul range-ului mai des decât baza, cu expectancy net pozitiv
după costuri complete (fees + slippage + funding), măsurat
out-of-sample.

## Regim permis

Doar `range` din `regime.classify_regime` pe bare 4h închise. În trend
și tranziție PB3 nu rulează — acolo trăiesc PB2 (trend) și PB1 (SFP).

## Entry / invalidare / ieșire

- **Range:** granițele sunt ultimele pivoturi 4h confirmate (k=3):
  granița superioară = ultimul swing high confirmat, granița inferioară
  = ultimul swing low confirmat. Range valid doar dacă înălțimea e între
  1,5× și 6× ATR(14) 4h (sub 1,5× e zgomot, peste 6× nu mai e range
  strâns). Granițele se recalculează doar din pivoturi confirmate.
- **Sweep + reclaim:** o bară M15 își depășește granița cu wick-ul
  (extremul dincolo de graniță cu cel puțin 0,05% din preț) și închide
  înapoi în interiorul range-ului în aceeași bară sau în următoarele
  2 bare M15. Direcția trade-ului e spre interior (sweep sus → short,
  sweep jos → long).
- **Entry:** open-ul barei M15 următoare după închiderea de reclaim
  (preț executabil).
- **Invalidare:** extremul sweep-ului + buffer 0,1×ATR(14) M15 dincolo
  de el. Stop minim 0,15% din preț (sub el, costurile domină —
  semnalul se loghează ca suprimat).
- **Ieșire:** TP1 la mijlocul range-ului (50% din înălțime) închide
  50% și mută SL la entry; restul la granița opusă minus 10% din
  înălțime; time-stop 48 de bare M15 (12h); worst-case la atingere
  dublă SL/TP pe aceeași bară (SL câștigă).

## Costuri așteptate

Fee 0,05%/leg, slippage 0,02% fix documentat (sau jumătate din spread
estimat, aceeași convenție pentru toate simbolurile), funding taxat pe
deținere. Poarta de cost (cost_R ≤ 0,25) rămâne activă; rata de
suprimare se raportează.

## Plan MDE (lecția PB2: puterea se proiectează înainte)

Înainte de cifrele OOS se calculează câte trade-uri trebuie pentru a
distinge +0,15R de 0 la putere 80% (α=0,05, bilateral), cu σ estimat
din blocul de antrenare (fallback documentat dacă antrenarea are <30
de trade-uri). Etapa MDE raportează și **proiecția de frecvență**:
trade-uri OOS așteptate = rata din antrenare × lungimea OOS. Dacă
proiecția e sub MDE, raportul o declară explicit înainte de rezultate —
verdictul sub-powered nu mai vine ca surpriză. Universul (12 simboluri)
și perioada (36 de luni) sunt dimensionate dinainte ca proiecția să
aibă șanse reale să treacă pragul.

## Porți de validare

1. Backtest walk-forward cu split-uri purged (purge pe trade-uri
   suprapuse + embargo 1 zi), minim 4 fold-uri OOS.
2. Acceptare: expectancy OOS >0 cu limita inferioară CI95
   (cluster-robust pe zi) >0, efect observat > MDE, n ≥100 trade-uri
   OOS.
3. Dacă trece: forward journal v2 (bandă confirmatorie), sizing doar
   prin poarta bayesiană din `measure.py` (pauză la P(edge>0)<0,6 după
   ≥30 de trade-uri).
4. Dacă nu trece: playbook-ul se oprește sau se reformulează ca ipoteză
   nouă, pre-înregistrată separat — nu se retunează pe aceleași date.

## Criteriu de oprire

În forward: dacă CI95 al expectancy-ului live exclude valoarea din
backtest după n fill-uri, sau regula de pauză din `measure.py` se
declanșează, PB3 se pauzează automat pentru revizuire.

## Ce NU se optimizează pe datele de evaluare

- Definiția range-ului (pivoturi k=3, bandă ATR 1,5–6×), pragul de
  sweep (0,05%), fereastra de reclaim (2 bare), buffer-ul de stop
  (0,1×ATR), TP-urile (mijloc / graniță opusă −10%) și time-stop-ul
  (48 de bare) sunt înghețate în acest brief.
- Maxim 2 iterații de rafinare pre-declarate în brief-ul de backtest,
  fiecare raportată cu numărul total de variante încercate. Contorul
  de variante e cumulativ pe playbook-uri (PB2: 3 variante; PB3 adaugă
  ale lui) — raportul PB3 îl declară.
- Nicio selecție de simboluri/perioade după rezultate: simbolurile și
  perioada sunt fixe în brief. Extinderea universului după un verdict
  sub-powered cere brief nou, nu editarea acestuia.
