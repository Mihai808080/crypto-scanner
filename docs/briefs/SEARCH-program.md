# Brief executabil — Program de căutare sistematică de strategii (multi-timeframe)

Data: 14 decembrie 2026. Cererea lui Mihai: căutare continuă de
variante profitabile pe toate timeframe-urile (1m, 4h, 1d etc.),
cu scopul explicit: profit fără pierderi, sau pierderi minime.

## Regula de aur a programului (nenegociabilă)

Căutăm larg, judecăm strict. „Căutăm până găsim ceva favorabil"
fără contabilitatea încercărilor produce edge-uri false: cu destule
variante încercate, una trece din noroc, iar pe bani reali pierde.
De aceea fiecare variantă e numărată, declarată înainte de test și
judecată cu corecție pentru numărul total de încercări. Un câștigător
de backtest nu primește niciodată bani direct: intră în lane-ul
exploratoriu v2 și trebuie confirmat pe date forward proaspete.

Starea de pornire: contor cumulativ de variante = 21 (PB1–PB6,
PB2b, PB1X). Niciun playbook validat; PB6 în lane exploratoriu.

## Faza A — Registrul de ipoteze (înainte de orice cifră OOS)

Construiește `docs/search/registry.md` + `docs/search/registry.json`:
o grilă declarată de ipoteze, fiecare cu:

- **Mecanism economic** (de ce ar face bani; cine plătește —
  trend following plătit de cei care intră târziu, mean reversion
  plătit de cei care urmăresc prețul, funding plătit de mulțimea
  aglomerată etc.). Fără mecanism plauzibil, ipoteza nu intră.
- **Reguli înghețate** complete: semnal, filtru, entry executabil
  (open-ul barei următoare sau limit cu simulare de fill), stop,
  ieșire, o poziție per simbol.
- **Timeframe** din {1m, 5m, 15m, 1h, 4h, 1d} și **model de costuri
  declarat**: standard (fee 0,05%/leg + slippage 0,02%/leg) pentru
  toate; pentru 1m/5m se declară separat varianta maker (entry/TP
  limit la fee maker MEXC, SL taker + slippage doar pe leg-urile
  market) — rezultatele maker se raportează separat și nu se amestecă
  cu cele taker. Costul în R (cost_R) se raportează per ipoteză;
  ipotezele cu cost_R median > 0,35 sunt marcate structural
  dezavantajate înainte de test.
- **Univers**: cele 12 simboluri fixe (BTC, ETH, SOL, DOGE, XRP,
  ADA, LINK, AVAX, DOT, NEAR, ARB, LTC — USDT), 36 de luni unde
  datele permit; pentru 1m, fereastra maximă descărcabilă cu
  amprentă declarată.
- Familii candidate (declară grila concretă în registru, max ~24 de
  ipoteze în lotul 1): trend (Donchian pe alte timeframe-uri, MA
  cross cu filtru de volatilitate, momentum de tip time-series),
  breakout/compresie, mean reversion (range, VWAP, extreme RSI cu
  confirmare), funding/crowding, efecte de sesiune (deschideri
  Londra/NY), volatilitate (expansiune ATR). PB7 (lichidări) rămâne
  blocat pe date până la o sursă verificabilă.

Registrul se comite ÎNAINTE de orice rulare OOS. Orice ipoteză
adăugată ulterior intră în lotul următor, cu contorul actualizat.

## Faza B — Screening MDE (înainte de OOS)

Pentru fiecare ipoteză din lot: etapa `mde` ca la PB3–PB6 (σ din
blocul de antrenare, n necesar pentru +0,15R, proiecție OOS).
Ipotezele sub-powered anticipat se marchează și nu consumă OOS
decât dacă proiecția e la limită (declară regula în registru).
`SEARCH-mde.json` se comite înainte de cifrele OOS.

## Faza C — Test OOS cu corecție de multiplicitate

Walk-forward purged (5 blocuri, purge + embargo 1 zi), convențiile
PB2–PB6 (entry executabil, SL-first worst case, funding taxat,
jurnal complet de semnale incl. suprimate, CI95 cluster-zi).

Porți (aceleași ca PB2–PB6) PLUS corecție pentru căutare:
- Raportează N = numărul total de variante încercate în program
  (contor cumulativ de la 21).
- Un „câștigător" trebuie să treacă porțile standard ȘI să rămână
  pozitiv sub corecția Holm–Bonferroni pe familie (α = 0,05 / N_lot
  pentru poarta CI). Raportează fals-pozitivele așteptate.
- Rezultatele pe timeframe-uri scurte (1m/5m) cu model maker se
  judecă separat și se etichetează ca atare.

## Faza D — Confirmare forward (singura cale spre bani)

Orice câștigător de backtest intră DOAR în lane-ul exploratoriu v2
(jurnal forward, sizing 0), cu porțile PB6-live: promovare la
n ≥ 50 + P(edge>0) ≥ 0,90 + expectancy > 0, decizia lui Mihai;
pauză la P(edge>0) < 0,6 după n ≥ 30. Nicio excepție.

## Ritmul programului

Loturi de câte ~12–24 de ipoteze. La finalul fiecărui lot: raport
cu registrul actualizat, contorul de variante, verdict per ipoteză
(acceptat/respins/sub-powered), câștigătorii propuși pentru lane-ul
exploratoriu și recomandarea pentru lotul următor. Mihai decide
continuarea. Programul nu rulează „la infinit" într-o sesiune:
fiecare lot e o sesiune cu livrabil verificabil.

## Livrabil lotul 1

PR către main cu: registrul de ipoteze (comis înainte de OOS),
harness-ul multi-timeframe (reutilizează convențiile existente),
`SEARCH-mde.json`, raportul lotului 1 în
`docs/search/results/lot-1.md` + jurnalele de semnale, teste verzi
(anti-look-ahead pe fiecare timeframe, paritate de rezolvare).
Rezumat pentru Mihai: câte variante încercate, câte au trecut
screening-ul, verdictele, și dacă există vreun candidat real
pentru lane-ul exploratoriu.
