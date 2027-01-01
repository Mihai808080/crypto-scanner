# Index — ce s-a testat și ce a ieșit

Actualizat: 2026-12-28. Cifrele sunt copiate din rapoarte, care rămân sursa adevărului.

**Pe scurt:** 86 de variante numărate (78 după lotul 8 + 3 variante de ieșire pe 2026-12-26 + 3 variante de calendar pe 2026-12-28 + P1/P2 lunare pe istoric nevăzut pe 2026-12-28, respinse — raport în PR #63). Nimic nu e validat pentru bani reali.
Singurele care trec porțile și corecția pe lot sunt scările DCA pe 1h: DCA-1H,
DW1, DW2 și DW3. Niciuna nu trece corecția cumulativă. Confirmarea vine doar
din testul forward, pe hârtie.

**Înainte să propui o idee, caut-o aici.** Aceeași idee sub alt nume nu e nouă.

## Active acum, pe hârtie (sizing 0)

Numele clare de mai jos sunt cele afișate în alertele Telegram din
2026-12-27 (cererea lui Mihai); codul tehnic din paranteze rămâne în
jurnal/rapoarte.

| Lane | Ce e | Backtest | Documente |
|---|---|---|---|
| DCA bază (DCA1H) | Scară 0,5 / 0,618 / 0,786, ponderi 1/2/3, 12 monede | +0,120R (n=1002) | [playbook](playbooks/DCA1H-live.md) · [raport](briefs/results/SEARCH-lot6-results.md) |
| DCA 38 monede (DCA1HX) | Aceeași scară, 38 de monede | netestat pe acest univers | [brief](briefs/DCA1HX-lane.md) |
| DCA ponderi mari (DW3) | Aceeași scară, ponderi 1/2/5 | +0,162R (n=994) | [brief](briefs/DW3-lane.md) · [raport](search/results/lot-8.md) |
| DCA trailing (DCA1HT) | DCA1H cu jumătate la țintă + trailing | +0,130R corectat 2026-12-27 (inițial +0,141R, greșit), pe date deja văzute | [raport](briefs/results/trailing-stop-2026-12-26.md) · [script + pre-înregistrare](../backtests/exits20261226/) · [sync, 26 dec.](briefs/CRYPTO-INTEL-SYNC.md) |
| DCA lună (DCA1HM) | DCA1H doar ±3 zile de lună plină (long) / lună nouă (short) — **RETRAS 2026-12-28, decizia lui Mihai**, după respingerea P1/P2 pe istoric nevăzut (P1 2020–2023: în fereastră +0,064R vs în afară +0,055R, p=0,91; P2 2017–2023: efect invers, p=0,38; contor 86, raport PR #63) | +0,445R pe 2024–2026 (n=201) — selecție pe date văzute, nu efect real; implicit oprit (V2_DCA1HM), fără detector/alerte/rânduri noi, istoricul păstrat, rândurile deschise se rezolvă silențios, rollback doar V2_DCA1HM=1 la decizia lui Mihai | [raport](briefs/results/calendar-2026-12-28.md) · [script + pre-înregistrare](../backtests/calendar20261228/) · [sync, 28 dec.](briefs/CRYPTO-INTEL-SYNC.md) |
| DCA1HF | DCA1H cu flip la țintă — **RETRAS 2026-12-27, decizia lui Mihai** | +0,090R corectat 2026-12-27 (inițial +0,154R, greșit) — pierde față de bază (+0,120R); implicit oprit (V2_DCA1HF), fără detector/alerte/rânduri noi, istoricul păstrat, rândurile deschise se rezolvă silențios, rollback doar V2_DCA1HF=1 la decizia lui Mihai | [raport](briefs/results/flip-tp-2026-12-26.md) · [script + pre-înregistrare](../backtests/exits20261226/) · [sync, 27 dec.](briefs/CRYPTO-INTEL-SYNC.md) |
| PB1 | SFP pe DOGE și SOL — **jurnal OPRIT 2026-12-27, decizia lui Mihai** (PB1X a respins toate simbolurile; alerte deja oprite din 2026-12-14) | vezi PB1X | implicit oprit (`V2_PB1`), fără detector/rânduri noi, istoricul păstrat, rândurile deschise se rezolvă silențios, reactivare doar `V2_PB1=1` la decizia lui Mihai · [raport PB1X](briefs/results/PB1X-backtest-results.md) |

DCA1H, DW3 și DCA1HT folosesc aceleași setup-uri, deci nu sunt dovezi
independente. DCA1HF (aceleași setup-uri) e retras din 2026-12-27;
DCA1HM (submulțime filtrată pe calendar) e retras din 2026-12-28.
**Rezultatele forward DCA1HF de până la oprire (27 dec. 2026) sunt
NEVALIDE** — stopul flip nu era verificat în bara țintei (aceeași eroare
ca în testul inițial); nu se folosesc în nicio statistică sau verdict.

## N1: M1 + lățimea pieței — 2026-12-28 (1 variantă; contor 88 → 89)

Notă: contorul 86 → 88 vine din lotul P3+P4 (PR #66), încă nemerge-uit la data acestui raport.

| Variantă | Ce testează | Rezultat decisiv (12 monede 2020–2023 + 32 monede nevăzute) | Verdict | Fișiere |
|---|---|---|---|---|
| N1 | M1 neschimbat, păstrat doar în acord cu lățimea pieței (cota din 12 monede peste EMA50 daily > 0,5 long / < 0,5 short) | păstrate +0,267R vs excluse +0,304R; diferență −0,037R [−0,262; +0,187], p=0,74 (MDE 0,187R); excluse ΣR +214R | **RESPINS** | [raport](briefs/results/n1-m1-latime-2026-12-28.md) · [script + pre-înregistrare](../backtests/n1m1_20261228/) |

Descriptiv, fără vot (nu e test pre-înregistrat): M1 de bază pe cele 32 de monede nevăzute =
+0,270R [+0,169; +0,370], n=2.120, toți anii 2020–2026 pozitivi, 28/32 monede pozitive.
Indiciu de replicare, nu verdict; testul formal al lui M1 e o decizie a lui Mihai.

## Filtru de calendar DCA-1H — 2026-12-28 (3 variante; contor 81 → 84)

Ideea din videoclipul Trade Travel Chill (primele 12 zile ale lunii +
cicluri lunare), aprobată de Mihai, pre-înregistrată înainte de rezultate.
Aceleași 1002 setup-uri OOS ca baza (+0,120R, 4,19 R/lună); filtrele sunt
submulțimi după declanșatorul MSS (UTC). Criteriu de câștigător declarat:
bate baza pe expectancy ȘI pe R/lună după Holm m=3.

| Variantă | Filtru | n | Expectancy | R/lună | p | Verdict |
|---|---|---:|---:|---:|---:|---|
| V1 | zilele 1–12 ale lunii | 349 | +0,215R | 2,60 | 0,0099 | Nu câștigător (R/lună sub bază); diferența vs complement nedistinctă de zero |
| V2 | ±3 zile lună plină (long) / nouă (short) | 201 | +0,445R | 3,10 | 0,000087 | Nu câștigător după criteriu (R/lună sub bază), dar trece Holm cumulat m=84; 74% din ΣR cu 20% din trade-uri; **lane exploratoriu DCA1HM aprobat de Mihai 2026-12-28, apoi RETRAS tot pe 2026-12-28 după P1/P2 respinse pe istoric nevăzut; implicit oprit, rollback doar V2_DCA1HM=1** |
| V3 | V1 ∩ V2 | 74 | +0,618R | 1,59 | 0,0015 | Nu câștigător (R/lună sub bază); n mic, sub-putere |

Raport: [calendar](briefs/results/calendar-2026-12-28.md) · script +
pre-înregistrare: [`backtests/calendar20261228/`](../backtests/calendar20261228/).
Lane-ul DCA1HM a fost aprobat de Mihai pe 2026-12-28 (exploratoriu,
sizing 0, porțile obișnuite n≥50 + P(edge>0)≥0,90 + expectancy>0;
setup-urile în afara ferestrei lunii se jurnalizează SUPPRESSED
„moon_window", fără alertă/posterior; blocare pe simbol cu poziție
deschisă ca la celelalte lane-uri DCA — diferență declarată față de
backtest, care nu modela blocarea).

## Variante de ieșire DCA-1H — 2026-12-26 (3 variante; contor 78 → 81)

Aceleași 1002 setup-uri OOS ca lotul 6, baza reprodusă exact (+0,120R,
4,19 R/lună). Date deja văzute de multe variante: exploratoriu, nu confirmare.

| Variantă | Regula de ieșire | n | R net | R/lună | Verdict | Raport |
|---|---|---:|---:|---:|---|---|
| A → lane DCA1HT | jumătate la țintă + trailing 1×ATR pe rest | 1002 | +0,130 | 4,53 | Corectat 2026-12-27 (gap la open; inițial +0,141/4,92, greșit): diferență față de bază +0,010R, CI [−0,006; 0,026] — nedistinctă de zero; lane pe hârtie sizing 0 | [trailing](briefs/results/trailing-stop-2026-12-26.md) |
| B | trailing 1×ATR de la intrare, fără țintă | 1002 | +0,078 | 2,70 | RESPINS (taie câștigătorii mari) | [trailing](briefs/results/trailing-stop-2026-12-26.md) |
| Flip → lane DCA1HF | la țintă închizi și deschizi invers, stop dincolo de extrem +0,1×ATR, țintă originea | 1002 | +0,090 | 3,13 | Corectat 2026-12-27 (stop verificat și în bara țintei; inițial +0,154/5,36, greșit): pierde față de bază (+0,120R), 5/333 flip-uri câștigă; **lane RETRAS 2026-12-27, decizia lui Mihai** (implicit oprit, rollback V2_DCA1HF=1) | [flip](briefs/results/flip-tp-2026-12-26.md) |

Notă de contor: 84 numără variantele formale SEARCH (78) plus 3 variante de
ieșire (26 dec.) și 3 de calendar (28 dec.). Testele informale din 24–25 dec. (M1/MM/M2 + 12 variante, MSS extern ×2,
stop-buffer ×2, SFP-pe-origine ×2 = 21) nu sunt în contorul formal; dacă s-ar
număra tot ce s-a încercat după lotul 8, totalul ar fi 105.

Reproductibilitate: scripturile și pre-înregistrările din 26 dec. sunt în
[`backtests/exits20261226/`](../backtests/exits20261226/README.md); verificarea
M1/MM/M2 (24 dec., PF 1,32/1,29/1,21) în
[`backtests/m1mm2/`](../backtests/m1mm2/README.md).

**Retrase:** PB6 (forward 1 din 18, −14,6R) și PB6X (9 din 63, −43,3R), pe 2026-12-25.

## Cum citești verdictele

- **RESPINS** — date destule, fără edge dovedit.
- **SUB-POWERED** — prea puține tranzacții pentru un verdict. Nu înseamnă „promițător”.
- **SUB-POWERED ANTICIPAT** — se știa dinainte că n-ar ajunge datele, deci testul nu s-a rulat.
- **CÂȘTIGĂTOR pe lot** — trece porțile și corecția în lotul lui. Merge pe hârtie, nu pe bani.
- **R net** — rezultatul mediu pe tranzacție, după costuri, în unități de risc, pe date nevăzute.

## Playbook-uri (21 de variante; mai jos, varianta principală)

| ID | Strategie | n | R net | Verdict | Documente |
|---|---|---|---|---|---|
| PB1X | SFP pe 12 monede | 5940 | −0,547 | Niciun simbol acceptat (6 respinse, 6 sub-powered) | [brief](briefs/PB1X-backtest.md) · [raport](briefs/results/PB1X-backtest-results.md) |
| PB2 | Trend continuation SMC | 21 | +0,330 | SUB-POWERED | [brief](briefs/PB2-backtest.md) · [raport](briefs/results/PB2-backtest-results.md) |
| PB2b | PB2 pe univers extins | 51 | +0,283 | SUB-POWERED | [brief](briefs/PB2b-backtest.md) · [raport](briefs/results/PB2b-backtest-results.md) |
| PB3 | Range mean-reversion cu sweep | 674 | −0,269 | SUB-POWERED, efect negativ clar | [brief](briefs/PB3-backtest.md) · [raport](briefs/results/PB3-backtest-results.md) |
| PB4 | Expansiune de volatilitate după compresie | 393 | +0,027 | RESPINS | [brief](briefs/PB4-backtest.md) · [raport](briefs/results/PB4-backtest-results.md) |
| PB5 | Contra mulțimii pe funding extrem | 131 | −0,221 | SUB-POWERED, efect negativ | [brief](briefs/PB5-backtest.md) · [raport](briefs/results/PB5-backtest-results.md) |
| PB6 | Donchian 20/10 pe 4h + EMA200 | 1441 | +0,182 | RESPINS (CI95 atinge zero) | [brief](briefs/PB6-backtest.md) · [raport](briefs/results/PB6-backtest-results.md) |

## MSS, Fibonacci și DCA — loturile 2–8 (16 variante)

| ID | Strategie | TF | Lot | n | R net | Verdict |
|---|---|---|---|---|---|---|
| MSS1 | MSS după retragere 50% (video): picior 4h, MSS 15m | 15m | [2](search/results/lot-2.md) | 3914 | −0,098 | RESPINS |
| MSS2 | MSS din zona Fibonacci 0,68–0,70 (Mihai): picior 4h, MSS 15m | 15m | [2](search/results/lot-2.md) | 3012 | −0,098 | RESPINS |
| MSS3 | MSS pe 1h din zona Fibonacci 0,68–0,70: picior 4h, MSS 1h | 1h | [3](search/results/lot-3.md) | 1434 | −0,051 | RESPINS |
| MSS4 | MSS pe 4h din zona Fibonacci 0,68–0,70: picior 4h, MSS 4h | 4h | [4](search/results/lot-4.md) | — | — | SUB-POWERED ANTICIPAT |
| MSS-L15 | MSS 15m + intrare limit la 0,786 (armare 0,786) | 15m | [5](search/results/lot-5.md) | 1602 | −0,123 | RESPINS |
| MSS-L1H | MSS 1h + intrare limit la 0,786 (armare 0,786) | 1h | [5](search/results/lot-5.md) | — | — | SUB-POWERED ANTICIPAT |
| MSS-L4H | MSS 4h + intrare limit la 0,786 (armare 0,786) | 4h | [5](search/results/lot-5.md) | — | — | SUB-POWERED ANTICIPAT |
| DCA-15 | DCA Fibonacci 15m: MSS + scară 0,5/0,618/0,786 (1/2/3) | 15m | [6](search/results/lot-6.md) | 2695 | +0,042 | RESPINS |
| DCA-1H | DCA Fibonacci 1h: MSS + scară 0,5/0,618/0,786 (1/2/3) | 1h | [6](search/results/lot-6.md) | 1002 | +0,120 | **CÂȘTIGĂTOR pe lot**, pică pe cumulativ |
| DCA-4H | DCA Fibonacci 4h: MSS + scară 0,5/0,618/0,786 (1/2/3) | 4h | [6](search/results/lot-6.md) | — | — | SUB-POWERED ANTICIPAT |
| CF1 | Confluență de stare: DCA-1H doar cu poziție PB6 deschisă în aceeași direcție | 1h | [7](search/results/lot-7.md) | — | — | SUB-POWERED ANTICIPAT |
| CF2 | Confluență de eveniment 24h: DCA-1H doar după breakout PB6 (ema_ok) în aceeași direcție | 1h | [7](search/results/lot-7.md) | — | — | SUB-POWERED ANTICIPAT |
| CF3 | Confluență de eveniment 7 zile: DCA-1H doar după breakout PB6 (ema_ok) în aceeași direcție | 1h | [7](search/results/lot-7.md) | 500 | +0,067 | RESPINS |
| DW1 | Scară DCA 1h mai puțin adâncă: 0,382/0,5/0,618 (1/2/3), armare 0,618 | 1h | [8](search/results/lot-8.md) | 1738 | +0,061 | **CÂȘTIGĂTOR pe lot**, pică pe cumulativ |
| DW2 | Scară DCA 1h cu patru niveluri: 0,5/0,618/0,786/0,886 (1/2/3/4), armare 0,886 | 1h | [8](search/results/lot-8.md) | 696 | +0,176 | **CÂȘTIGĂTOR pe lot**, pică pe cumulativ |
| DW3 | Scară DCA 1h cu ponderi grele la adâncime: 0,5/0,618/0,786 (1/2/5), armare 0,786 | 1h | [8](search/results/lot-8.md) | 994 | +0,162 | **CÂȘTIGĂTOR pe lot**, pică pe cumulativ |

## Căutare sistematică — lotul 1 (24 de variante)

Raport: [`lot-1.md`](search/results/lot-1.md)

| ID | Strategie | TF | n | R net | Verdict |
|---|---|---|---|---|---|
| T1 | Donchian 20/10 pe 1d + EMA100 | 1d | — | — | SUB-POWERED ANTICIPAT |
| T2 | Donchian 55/20 pe 1d + EMA200 (Turtle S2) | 1d | — | — | SUB-POWERED ANTICIPAT |
| T3 | Donchian 96/48 pe 1h + EMA288 | 1h | 2259 | +0,156 | SUB-POWERED |
| T4 | Cross EMA20/EMA50 pe 4h + filtru de volatilitate | 4h | 473 | +0,477 | RESPINS |
| T5 | Momentum time-series 30 zile pe 1d | 1d | 861 | +0,094 | RESPINS |
| T6 | Momentum time-series 90 bare (15 zile) pe 4h | 4h | 2618 | +0,134 | Trece standard, **pică corecția** |
| T7 | Cross EMA20/EMA60 pe 1d | 1d | — | — | SUB-POWERED ANTICIPAT |
| T8 | Cross EMA50/EMA200 pe 1h + filtru de volatilitate | 1h | — | — | SUB-POWERED ANTICIPAT |
| B1 | Squeeze → expansiune pe 1h | 1h | 3890 | −0,062 | RESPINS |
| B2 | Squeeze → expansiune pe 4h | 4h | 1065 | +0,238 | SUB-POWERED |
| B3 | Squeeze → expansiune pe 15m | 15m | 12117 | −0,217 | RESPINS |
| M1 | RSI(14) extrem + confirmare pe 1d | 1d | — | — | SUB-POWERED ANTICIPAT |
| M2 | RSI(14) extrem + confirmare pe 4h | 4h | 338 | −0,035 | RESPINS |
| M3 | RSI(14) extrem + confirmare pe 1h | 1h | 1322 | −0,085 | RESPINS |
| M4 | Revenire BB(20,2.5) în regim de range (ADX<20) pe 1h | 1h | 2821 | −0,139 | RESPINS |
| M5 | Revenire la VWAP zilnic pe 15m (taker) | 15m | 21980 | −0,140 | RESPINS |
| M6 | Revenire la VWAP zilnic pe 5m — MAKER | 5m | 15896 | −0,141 | RESPINS |
| X1 | Revenire la VWAP zilnic pe 1m — MAKER | 1m | 4351 | −0,194 | RESPINS |
| F1 | Funding extrem la settle nou, contrarian (4h) | 4h | 807 | −0,052 | RESPINS |
| F2 | Funding extrem + pierdere de impuls (EMA20, 4h) | 4h | — | — | SUB-POWERED ANTICIPAT |
| S1 | Breakout de range Asia la deschiderea Londrei (15m) | 15m | 5414 | −0,200 | RESPINS |
| S2 | Momentum primele 30 min la deschiderea NY (15m) | 15m | 3654 | −0,212 | RESPINS |
| V1 | Expansiune ATR + breakout pe 1h | 1h | 1000 | −0,093 | RESPINS |
| V2 | Expansiune ATR + breakout pe 4h | 4h | 285 | −0,055 | RESPINS |

## Strategii publice de pe GitHub (17 variante)

Raport: [`mining-results.md`](search/results/mining-results.md). Strategiile
excluse înainte de test: [`mining-lot-1.md`](search/mining-lot-1.md).
Atenție: M01–M17 de aici sunt altceva decât M1–M6 din lotul 1.

| ID | Strategie | TF | n | R net | Verdict |
|---|---|---|---|---|---|
| M01 | Turtle 20/10 | 1d | — | — | SUB-POWERED ANTICIPAT |
| M02 | Turtle 55/20 | 1d | — | — | SUB-POWERED ANTICIPAT |
| M03 | Supertrend 10/3 | 4h | 1426 | +0,072 | RESPINS |
| M04 | Supertrend 10/3 | 1h | 5999 | +0,011 | RESPINS |
| M05 | HLHB | 4h | 765 | +0,163 | SUB-POWERED |
| M06 | EMA20/50 + Heikin Ashi | 1h | 4292 | +0,009 | RESPINS |
| M07 | EMA9/21 + ADX | 4h | — | — | SUB-POWERED ANTICIPAT |
| M08 | EWMA 16/48 | 1d | — | — | SUB-POWERED ANTICIPAT |
| M09 | Parabolic SAR | 4h | 5113 | +0,052 | RESPINS |
| M10 | ADX + DI | 4h | 924 | +0,236 | RESPINS |
| M11 | Breakout ziua precedentă | 1h | 6202 | −0,033 | RESPINS |
| M12 | Range Asia, breakout Londra | 1h | 4515 | −0,088 | RESPINS |
| M13 | Connors RSI2 | 1d | 527 | −0,009 | RESPINS |
| M14 | RSI14, reintrare | 4h | 1549 | −0,047 | RESPINS |
| M15 | Bollinger, reintrare | 4h | 3354 | −0,047 | RESPINS |
| M16 | VWAP reclaim | 1h | 4776 | −0,070 | RESPINS |
| M17 | EMA20/50 + Heikin Ashi | 5m | 32055 | −0,224 | RESPINS |

## Destinație alerte Telegram

Din 2026-12-28 (decizia lui Mihai): alertele lane-urilor și Smart Money merg
doar în grupul Telegram „Crypto Intel" (Mihai + prietenul lui), nu în chatul
privat. Codul citește `TG_GROUP_CHAT_ID` cu prioritate, fallback `TG_CHAT_ID`
(secrete GitHub; ID-ul grupului nu se scrie în repo). Alarmele personale de
preț rămân private, separate, în Netlify.

## Alte documente

- [`CLAUDE.md`](../CLAUDE.md) — regulile de lucru.
- [`CRYPTO-INTEL-SYNC.md`](briefs/CRYPTO-INTEL-SYNC.md) — starea curentă și
  schimbările recente; [arhiva](briefs/CRYPTO-INTEL-SYNC-arhiva.md) — cele vechi.
- [`registry.md`](search/registry.md) — regulile exacte ale variantelor SEARCH.
- [`SEARCH-program.md`](briefs/SEARCH-program.md) — cum se fac loturile.
- [`SMART-MONEY-collector.md`](briefs/SMART-MONEY-collector.md) — colectorul Hyperliquid.
- [`briefs/README.md`](briefs/README.md) — cum se scrie un brief.

## Întreținere

La fiecare lot sau lane nou: adaugă rândul, actualizează contorul și data. Nu
șterge strategiile respinse, ele arată ce nu merită retestat.
