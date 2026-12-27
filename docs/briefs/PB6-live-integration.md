# Brief executabil — PB6 live: integrare în jurnalul exploratoriu v2

> **Stare la 2026-12-27:** **RETRAS** pe 2026-12-25, prin decizia lui Mihai. Forward: PB6 1 câștigată din 18
> (−14,6R), PB6X 9 din 63 (−43,3R). `V2_PB6` și `V2_PB6X` sunt oprite implicit; repornirea
> cere decizia lui Mihai.
> Textul de mai jos e cel original.

Data: 14 decembrie 2026. Decizia lui Mihai (14 decembrie 2026):
„Repornește Donchian" — PB6 intră în lane-ul exploratoriu v2
(jurnal forward, sizing 0), deși verdictul formal de backtest a fost
RESPINS (poarta 1: CI95 jos −0,030 < 0; expectancy +0,182R,
CI95 [−0,030; +0,394], n=1441, PF 1,33). Lane-ul exploratoriu e
exact mecanismul measurement-v2 pentru candidați promițători dar
nedovediți: dovada vine din date forward, nu din backtest.

## Reguli înghețate (identice cu backtestul PB6)

Detectorul din `backtests/pb6/signals.py` se reutilizează ca logică,
fără modificări de reguli:

- Semnal pe bară 4h închisă: close peste maximul ultimelor 20 de
  bare 4h închise anterioare (long) sau sub minimul lor (short).
- Filtru EMA200 4h pre-înregistrat: long doar cu close > EMA200;
  short doar cu close < EMA200. EMA = `features.ema(closes, 200)`,
  ATR = `features.atr(bars, 14)`; `MIN_BARS = 220`.
- Entry: open-ul barei 4h următoare (`entryExec`).
- Stop: 2×ATR(14,4h) de la entry, minim 0,15%.
- Ieșire: close 4h dincolo de canalul invers de 10 bare, executată
  la open-ul barei următoare. Fără TP, fără time-stop. Stopul
  intrabar are prioritate (worst-case).
- O singură poziție per simbol; reintrare doar după ieșire + nou
  breakout.

## Integrare live (v2)

- Adaptor PB6 în `playbooks.py`, evaluat la fiecare închidere 4h
  pentru cele 12 simboluri (BTC, ETH, SOL, DOGE, XRP, ADA, LINK,
  AVAX, DOT, NEAR, ARB, LTC — toate USDT), configurabile prin
  `V2_PB6_SYMBOLS`; comutator `V2_PB6` (implicit activ).
- Date prin `data2.py` (perp MEXC, fallback cu `src` jurnalizat),
  istoric suficient pentru EMA200 + canale (≥ 260 bare 4h).
- Jurnalizare v2 oarbă și completă: fiecare semnal PB6 devine rând
  `v=2`, `playbook=PB6`, inclusiv cele suprimate de porți, cu motiv
  (`cost_gate` la cost_R > 0,25; `position_open`; porți de risc din
  `risk.py` la nivel de alertă, nu de jurnal).
- **Sizing 0, fără alerte** cât timp PB6 e în lane-ul exploratoriu.
  Niciun mesaj Telegram pentru PB6 în această fază.
- Resolver PB6 în `journal2.py`: ieșiri CHANNEL / STOP cu
  convențiile de mai sus, `fundingR` cu formula existentă
  (−dir·Σrate/slPct pe settle-uri în (entryTs, exitTs], fallback
  estimat marcat), MFE/MAE, `exitReason`.
- Era PB6 începe la deploy; fără backfill.

## Porți pre-angajate (forward)

- **Promovare:** sizing rămâne 0 până când, pe date forward:
  n ≥ 50 ȘI P(edge>0) ≥ 0,90 (posteriorul din `measure.py`) ȘI
  expectancy > 0. Atunci decizia de sizing confirmatoriu (≤ 0,5%)
  îi aparține lui Mihai.
- **Pauză/oprire:** P(edge>0) < 0,6 la n ≥ 30 → PB6 se pauzează și
  se raportează lui Mihai (regula existentă din measurement-v2).
- Rata așteptată din backtest: ~50 trade-uri/lună pe 12 simboluri
  → n=50 în aproximativ o lună.

## Teste obligatorii

- Paritate detector live vs backtest: aceleași semnale, bară cu
  bară, pe o fereastră istorică fixă (fixture).
- Anti-look-ahead: semnale pe serie trunchiată = semnale pe serie
  completă.
- Resolver: ieșire pe canal la open-ul următor; stop intrabar
  câștigă în fața ieșirii pe canal în aceeași bară; fundingR cu
  semne corecte.
- Jurnalizare: semnalele suprimate apar cu motiv; la sizing 0 nu
  pleacă nicio alertă PB6.
- Suita completă verde; v1 neatins (fără diff pe scanner/sfp/fmt).

## Livrabil

PR către main cu: adaptor PB6 + resolver + jurnalizare + teste +
`docs/playbooks/PB6-live.md` (stare, porți, cum se citește
posteriorul). Rezumat pentru Mihai: rata de semnal observată în
testul uscat, confirmarea sizing 0 / fără alerte, și ce se va
întâmpla la n=30 / n=50.
