# Flip la Take Profit — variantă pre-înregistrată 2026-12-26

Cerută de Mihai 2026-12-26: „încă o variantă dacă în momentul în care
ajunge la take profit dacă deschizi poziția exact invers încearcă și
varianta asta". Scrisă înainte de orice cifră. Fără ajustări după rezultate.

## Cadru

Același backtest ca testul trailing din aceeași zi: aceleași 1002
setup-uri OOS DCA-1H (lot 6, 12 monede core), aceleași costuri
(fee taker 0,05%/leg, slippage 0,02%/leg, maker 0,02%/leg, funding în
(entry,exit]), SL-first, cluster-day CI95. Baza: +0,120R, PF 1,28,
4,19 R/lună. Varianta A trailing: +0,141R, 4,92 R/lună (referință).

## Regula flip (exactă)

- Trade-ul original identic cu baza. Flip-ul există doar pe setup-urile
  unde baza iese TP (ținta = extremul piciorului atins).
- La TP: poziția originală se închide integral (ca în bază, maker la
  extrem) ȘI se deschide imediat poziția inversă, aceeași mărime totală
  ca poziția DCA închisă (cantitate = suma ponderilor umplute).
  Intrarea flip: la prețul țintei, taker (fee+slippage), activă din bara
  următoare (conservator, ca trailing-ul variantei A).
- Stop flip: dincolo de extremul atins la flip + 0,1×ATR14(1h) la semnal
  (simetric cu stopul DCA-1H față de origine), ieșire taker+slippage.
- Țintă flip: originea piciorului original, maker, fără slippage.
- Ordine pe bară: SL-first (stopul înaintea țintei dacă bara le atinge
  pe amândouă). Fără invalidare separată, fără cap superseded, fără
  flip înapoi: un singur flip per setup; la finalul datelor ieșire la
  close, taker.
- Funding pe durata flip-ului, direcția inversă.
- R-ul flip-ului raportat în unitatea R a trade-ului original
  (P&L flip / riscul total inițial Σ w·risc_i), ca totalul
  original+flip să fie comparabil cu baza și varianta A. Secundar:
  R-ul propriu al flip-ului (față de riscul lui, 0,1×ATR × cantitate).

## Criterii

Decisive: expectancy și R/lună ale totalului vs bază (+0,120R / 4,19)
și vs varianta A (+0,141R / 4,92). Contribuția flip-ului separat:
număr, câștigătoare/pierzătoare, expectancy, motive de ieșire.
Blocarea setup-urilor următoare de către flip-ul ținut deschis nu e
modelată (declarat, ca la trailing).
