# PB4 — Volatility expansion după compresie (brief pre-înregistrat)

> **Stare la 2026-12-27:** testat, **RESPINS** (+0,027R).
> Raport: [`PB4-backtest-results.md`](../briefs/results/PB4-backtest-results.md).
> Textul de mai jos e cel original.

Data pre-înregistrării: 13 decembrie 2026. Stare: ipoteză, fără cod de
detector încă. Execuția backtestului e specificată executabil în
[docs/briefs/PB4-backtest.md](../briefs/PB4-backtest.md).

Context: PB2 (trend continuation) a ieșit sub-powered (n=21), PB3
(range mean-reversion) a fost respins decizional (expectancy −0,27R,
CI integral sub zero). PB4 testează direcția opusă PB3: în loc să
parieze pe revenirea în range, pariază pe **continuarea mișcării**
când prețul iese dintr-o compresie de volatilitate cu volum.

## Ipoteză

După o compresie de volatilitate pe 4h (ATR în percentila joasă a
propriului istoric, susținută), un breakout M15 din cutia de compresie
confirmat de volum expandat și CVD în direcția mișcării continuă în
direcția breakout-ului cu expectancy net pozitiv după costuri
complete (fees + slippage + funding), măsurat out-of-sample.

## Regim permis

Compresie definită mecanic (vezi mai jos), indiferent de eticheta de
regim, dar **nu** în trend puternic deja instalat: ADX(14) 4h < 25 la
momentul semnalului. PB4 prinde *începutul* mișcării, nu continuarea
unui trend matur (acela era PB2).

## Entry / invalidare / ieșire

- **Compresie:** ATR(14) pe 4h la percentila ≤20% din ultimele 180 de
  bare 4h (percentilă cauzală, doar bare închise), susținută cel puțin
  6 bare 4h consecutive. Cutia de compresie = max(high)/min(low) pe
  ultimele 12 bare 4h închise.
- **Breakout:** închiderea unei bare M15 dincolo de granița cutiei cu
  cel puțin 0,1×ATR(14,M15), cu volum M15 ≥1,5× mediana volumului pe
  ultimele 48 de bare M15 și semnul delta CVD pe 12 bare =
  direcția breakout-ului.
- **Entry:** open-ul barei M15 următoare (executabil), în direcția
  breakout-ului.
- **Invalidare:** mijlocul cutiei de compresie (prețul revine în
  cutie dincolo de mijloc = breakout eșuat). Stop minim 0,15% din
  preț; sub el semnalul se loghează ca suprimat.
- **Ieșire:** TP1 la 1,5R închide 50% și mută SL la entry (de la bara
  următoare); restul la 3R; time-stop 32 de bare M15 (expansiunea
  trebuie să miște repede; dacă nu o face, setup-ul e mort);
  worst-case la atingere dublă SL/TP pe aceeași bară (SL câștigă).

## Costuri așteptate

Fee 0,05%/leg, slippage 0,02% fix documentat, funding taxat pe
deținere. Breakout-urile au stopuri mai largi decât PB3 (cutia întreagă
până la mijloc), deci poarta de cost (≤0,25R) ar trebui să suprime mai
puțin; rata se raportează oricum.

## Plan MDE

Ca PB3: etapa MDE îngheață σ (din blocul de antrenare; fallback
documentat la <30 de trade-uri), n necesar pentru +0,15R la putere 80%
(α=0,05 bilateral) și **proiecția de eșantion OOS** înainte de
rezultate. Univers 12 simboluri, 36 de luni — aceleași ca PB3, pentru
comparabilitate între playbook-uri.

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
declanșează, PB4 se pauzează automat pentru revizuire.

## Ce NU se optimizează pe datele de evaluare

- Pragul de compresie (percentila 20%, fereastra 180, minim 6 bare),
  cutia (12 bare 4h), pragul de breakout (0,1×ATR M15), multiplicatorul
  de volum (1,5×), fereastra CVD (12), stopul (mijlocul cutiei),
  multiplii TP (1,5R/3R) și time-stop-ul (32 de bare) sunt înghețate
  în acest brief.
- Maxim 2 iterații de rafinare pre-declarate în brief-ul de backtest.
  Contorul de variante e cumulativ pe playbook-uri (PB2: 3, PB3: 3,
  PB4: 3 → total 9) — raportul PB4 îl declară.
- Nicio selecție de simboluri/perioade după rezultate.
