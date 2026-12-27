# PB1X — Extinderea SFP pe 12 monede, long și short (brief pre-înregistrat)

> **Stare la 2026-12-27:** testat, **niciun simbol acceptat** (6 respinse, 6 sub-powered; agregat −0,547R).
> Alertele SFP sunt oprite, jurnalul continuă la sizing 0.
> Raport: [`PB1X-backtest-results.md`](../briefs/results/PB1X-backtest-results.md).
> Textul de mai jos e cel original.

Data pre-înregistrării: 13 decembrie 2026. Stare: ipoteză de
extindere a PB1. Execuția e specificată executabil în
[docs/briefs/PB1X-backtest.md](../briefs/PB1X-backtest.md).

## De ce PB1X

SFP (PB1) e singurul edge validat, dar validarea inițială (12 luni
M5) a găsit edge doar pe perechile meme (DOGE +0,29R/trade, PF 1,81;
BTC negativ) — de aceea universul live a rămas DOGE/SOL. Testul
inițial a fost mic. PB1X întreabă, cu reguli înghețate și 36 de
luni: **pe care monede merge SFP, pe long și pe short separat?**

## Ipoteză

Detectorul SFP înghețat (parametrii din `sfp.py`, ferestrele
Londra/NY) produce expectancy net pozitiv pe un subset identificabil
al universului de 12 monede, judecat **per simbol și per direcție**
(long: sweep de low; short: sweep de high).

## Reguli înghețate (fără retunare)

- Parametrii SFP: `BUFFER=0,0005`, `TOL=0,0008`, `PIVOT_K=2`,
  `EQ_LOOKBACK=150`, `CVD_WIN=12`, `MIN_STOP_PCT=0,0015`,
  `FUNDING_PCTILE=0,80` (grad A: |funding| top 20% din ultimele ~91
  de settle-uri, pe partea aglomerată).
- Ferestre: 07:00–08:30 și 13:00–14:30 UTC.
- Ambele direcții: sweep de low → long; sweep de high → short.
- Entry: limit la nivel, fill simulat în 30 de minute (logica PB1
  din `journal2`); stop = wick ± BUFFER; TP1 1R + SL→entry; TP2 =
  pool opus (minim 1,5R, altfel 2R); time-stop conform resolverului
  PB1.
- `ROUND_STEP`: BTC 1000, ETH 100, SOL 5, DOGE 0,01 (înghețate din
  validare). Pentru simbolurile noi: regulă mecanică pre-înregistrată
  — pasul din mulțimea {1,2,5}×10^k cel mai apropiat (logaritmic) de
  3% din prețul median al primelor 30 de zile ale perioadei.

## Verdicte per simbol × direcție

- Porțile se aplică per simbol (agregat long+short) ȘI se raportează
  per direcție: expectancy long și short separat, cu CI95.
- **Multiplicitate declarată:** 12 simboluri testate → la α=0,05 ne
  așteptăm la ~0,6 pozitive false. Promovarea unui simbol nou în
  universul live cere CI95 jos >0 ȘI efect > MDE_R(n) ȘI n ≥100 —
  plus decizia lui Mihai. Nicio monedă nu intră în live doar pentru
  că „arată bine".
- Replicarea DOGE/SOL pe 36 de luni e raportată explicit: edge-ul
  original supraviețuiește pe o perioadă de 3× mai lungă?

## Plan MDE

Etapa MDE (forma PB3–PB6) îngheață σ și proiecția per simbol
înainte de rezultate. Simbolurile proiectate sub-powered se
declară ca atare înainte de cifrele OOS.

## Porți de validare

1. Walk-forward purged (purge + embargo 1 zi), minim 4 fold-uri OOS.
2. Per simbol: expectancy >0, CI95 jos >0, efect > MDE_R(n), n ≥100.
3. Simbolurile care trec devin candidați pentru universul live PB1
   (decizie Mihai + notă de eră în jurnalul v2).
4. Dacă DOGE/SOL nu replică pe 36 de luni, se raportează ca atare —
   consecința asupra PB1 live e o decizie separată, informată de
   datele forward v2.

## Contor de variante

PB2–PB6 câte 3 (15) + PB2b 3 (18) + PB1X 3 = **21**, plus
multiplicitatea per-simbol declarată mai sus.
