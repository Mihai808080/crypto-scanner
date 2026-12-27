# Trailing stop DCA-1H — variante pre-înregistrate 2026-12-26

Origine: Mihai, 26 dec 2026: „Dacă am încercat să punem după ce ajunge la
Take Profit să punem un trailing stop loss…?" → „Testează amândouă variantele."

Bază (de reprodus exact înainte de orice comparație): DCA-1H lot 6, OOS
n=1002, +0,120R, CI [0,030;0,211], PF 1,28, 4,19 R/lună. Picior 4h, armare
0,786, MSS intern 1h, scară 0,5/0,618/0,786 ponderi 1/2/3, stop origine
∓0,1×ATR14(1h la semnal), invalidare close dincolo de origine, țintă extremul
piciorului, convenții SEARCH (SL-first, fee maker 0,02% intrare/TP, taker
0,05%+slippage 0,02% stop/invalid, funding în (entry,exit], cost_R>0,25
suprimat, cluster-day CI95), univers 12 core, fereastra lot 6.

Metodă: aceleași 1002 setup-uri OOS ca baza (potrivire setup-cu-setup);
se re-simulează DOAR ieșirea. Efectul de blocare (poziție ținută mai mult →
setup-uri următoare sărite pe același simbol) NU e modelat — declarat.
Distanța trailing: 1×ATR14(1h) la bara de semnal, fixă pe durata trade-ului.

- **Varianta A (trailing după țintă):** până la țintă identic cu baza
  (umpleri, stop, invalidare, superseded). La atingerea țintei (trecere
  strictă, ca baza): jumătate din poziție iese la țintă (maker). Restul:
  trailing activ din bara următoare, extrem favorabil inițial = ținta,
  stop trailing = extrem ∓ 1×ATR, urcă doar în favoare; pe fiecare bară
  stopul (din extremul barelor anterioare) se verifică înainte de
  actualizarea extremului cu bara curentă (conservator); ieșire taker +
  slippage la prețul stopului. Invalidarea (close dincolo de origine →
  open următor) rămâne activă și pentru rest. Fără cap de superseded după
  țintă (poziția e deja în câștig; declarat). Funding pe fiecare jumătate
  până la ieșirea ei.
- **Varianta B (trailing de la intrare, fără țintă fixă):** scara se umple
  ca în bază până la ieșire; extremul favorabil se urmărește de la bara
  primei umpleri (actualizat la final de bară); stop efectiv = cel mai
  strâns dintre stopul inițial (origine ∓0,1×ATR) și trailing-ul
  (extrem ∓1×ATR); pe bară: umpleri întâi (ca baza), apoi verificarea
  stopului efectiv calculat din barele anterioare, apoi actualizarea
  extremului. Invalidarea și superseded ca în bază. Ieșire trailing/stop:
  taker + slippage.

Comparație decisivă vs bază: expectancy ȘI R/lună. Raport: n, win%, PF,
expectancy [CI95], ΣR, R/lună, maxDD, long/short, fold-uri, descompunere
pe motiv de ieșire. Fără tuning după rezultate (nicio a doua distanță
trailing în acest test).

Onestitate: 2 variante noi; contorul SEARCH ar crește la înregistrare
formală (78 + 15 M1/MM/M2/variante + 2 MSS extern + 2 stop-buffer +
2 SFP-origin + 2 aici = 101 dacă s-ar înregistra toate). Nimic pentru
capital real; maxim candidat lane pe hârtie sizing 0, decizia lui Mihai.
Nimic spre Claude/GitHub/producție fără decizia lui.
