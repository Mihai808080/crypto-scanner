# Registrul de ipoteze — Programul SEARCH, lotul 1

Brief: `docs/briefs/SEARCH-program.md`. Contor cumulativ de variante: pornește de la **21** (PB1–PB6, PB2b, PB1X); lotul 1 adaugă **24** → **45**. Sursa de adevăr mașină-citibilă: `registry.json` (generat din `backtests/search/hypotheses.py`).

**Acest registru se comite ÎNAINTE de orice cifră OOS.** Regulile de mai jos sunt înghețate; orice schimbare ulterioară = ipoteză nouă în lotul următor, cu contorul actualizat. Etapa `oos` verifică mecanic sha256-ul acestui fișier față de cel înghețat în `SEARCH-mde.json` și refuză dacă diferă.

## Convenții comune (toate ipotezele)

- **Univers:** 12 simboluri fixe (BTC, ETH, SOL, DOGE, XRP, ADA, LINK, AVAX, DOT, NEAR, ARB, LTC — USDT). Bare închise doar; indicatori cauzali (testați prin trunchiere pe fiecare timeframe).
- **Ferestre de date (declarate):** 1d: 36 luni (+400 bare încălzire); 4h: 36 luni (+800 bare încălzire); 1h: 36 luni (+800 bare încălzire); 15m: 36 luni (+800 bare încălzire); 5m: 12 luni (+800 bare încălzire); 1m: 2 luni (+800 bare încălzire). 1m: 2 luni (fereastra practică de descărcare în lotul 1, 12 simboluri); 5m: 12 luni. F1/F2: 17 luni (istoricul de funding MEXC începe la 2025-06-21). Sfârșitul ferestrei = începutul zilei UTC a rulării `mde`, înghețat în `SEARCH-mde.json`.
- **Entry executabil:** open-ul barei următoare (taker) sau, doar la ipotezele maker declarate, ordin limit cu simulare de fill (vezi `engine.py`). O poziție per simbol. Stop = entry ∓ stop_mult×ATR14 (Wilder). SL-first (worst case) când o bară atinge stop și țintă.
- **Costuri:** taker fee 0.05%/leg + slippage 0.02%/leg; **maker** fee 0.02%/leg (presupunere declarată, neverificată pe contul real (MEXC futures standard 0,02% maker)), slippage doar pe leg-urile market (stop, time-stop, semnal, fill marketabil). Funding: taxat pe deținere: real MEXC unde există, estimare marcată altfel.
- **Porți de execuție:** `cost` (cost_R de poartă > 0.25 → suprimat), `stop_too_tight` (< 0.15%), filtre de ipoteză, `position_open`, `no_fill`, `bad_geometry`. Jurnal orb: fiecare semnal logat cu motivul suprimării.
- **Dezavantaj structural:** mediana cost_R complet (pesimist) pe toate semnalele din antrenare > 0.35. Mai jos e o estimare a priori (presupunând ATR/preț tipic per timeframe — presupunere, NU măsurată); marcajul măsurat e în `SEARCH-mde.json`.
- **Walk-forward purged:** 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ, rată, cost_R), 4 fold-uri OOS; purge pe trade-uri care traversează granițe + embargo 1 zi; CI95 cluster-robust pe zi.

## Reguli de decizie (scrise înainte de rezultate)

- **consume_oos_if:** proiecție OOS >= 0.8 × n necesar, n necesar = max(100, ((z.975+z.80)·σ/0,15)²), σ din blocul de antrenare (fallback 1,2R la <30 trade-uri); altfel SUB-POWERED ANTICIPAT, fără cifre OOS
- **structural_flag:** mediana cost_R complet (scenariu pesimist de ieșire) pe TOATE semnalele loggate în antrenare > 0.35; estimarea a priori de mai jos e o presupunere de volatilitate, cea măsurată e în SEARCH-mde.json
- **verdict:** ca PB2–PB6 (stats.decide): SUB-POWERED dacă n_OOS < max(100, n necesar); ACCEPTAT dacă mean>0 ȘI CI95 jos (cluster-zi)>0 ȘI mean > MDE_R(n); altfel RESPINS
- **multiplicity:** CÂȘTIGĂTOR = ACCEPTAT + respins de Holm–Bonferroni pe familia lotului (m = 24, FWER 0,05, p-valori bilaterale din SE cluster-robust pe zi, df=G−1; ipotezele fără OOS au p=1). Se raportează și sensibilitatea la m = 45 (contor cumulativ). Fals-pozitive așteptate raportate.
- **lane:** câștigătorii intră DOAR în lane-ul exploratoriu v2 (sizing 0), porți PB6-live; maker (M6, X1) se judecă și se etichetează separat

## Grila de ipoteze

| id | nume | familie | tf | model | fereastră | stop | cost_R a priori | structural a priori |
|---|---|---|---|---|---|---|---|---|
| T1 | Donchian 20/10 pe 1d + EMA100 | trend | 1d | taker | 36 luni | 2.0×ATR | 0.02 | nu |
| T2 | Donchian 55/20 pe 1d + EMA200 (Turtle S2) | trend | 1d | taker | 36 luni | 2.0×ATR | 0.02 | nu |
| T3 | Donchian 96/48 pe 1h + EMA288 | trend | 1h | taker | 36 luni | 2.0×ATR | 0.12 | nu |
| T4 | Cross EMA20/EMA50 pe 4h + filtru de volatilitate | trend | 4h | taker | 36 luni | 3.0×ATR | 0.04 | nu |
| T5 | Momentum time-series 30 zile pe 1d | trend | 1d | taker | 36 luni | 3.0×ATR | 0.01 | nu |
| T6 | Momentum time-series 90 bare (15 zile) pe 4h | trend | 4h | taker | 36 luni | 3.0×ATR | 0.04 | nu |
| T7 | Cross EMA20/EMA60 pe 1d | trend | 1d | taker | 36 luni | 3.0×ATR | 0.01 | nu |
| T8 | Cross EMA50/EMA200 pe 1h + filtru de volatilitate | trend | 1h | taker | 36 luni | 3.0×ATR | 0.08 | nu |
| B1 | Squeeze → expansiune pe 1h | breakout | 1h | taker | 36 luni | 1.5×ATR | 0.16 | nu |
| B2 | Squeeze → expansiune pe 4h | breakout | 4h | taker | 36 luni | 1.5×ATR | 0.08 | nu |
| B3 | Squeeze → expansiune pe 15m | breakout | 15m | taker | 36 luni | 1.5×ATR | 0.31 | nu |
| M1 | RSI(14) extrem + confirmare pe 1d | mean_reversion | 1d | taker | 36 luni | 2.0×ATR | 0.02 | nu |
| M2 | RSI(14) extrem + confirmare pe 4h | mean_reversion | 4h | taker | 36 luni | 2.0×ATR | 0.06 | nu |
| M3 | RSI(14) extrem + confirmare pe 1h | mean_reversion | 1h | taker | 36 luni | 2.0×ATR | 0.12 | nu |
| M4 | Revenire BB(20,2.5) în regim de range (ADX<20) pe 1h | mean_reversion | 1h | taker | 36 luni | 1.5×ATR | 0.16 | nu |
| M5 | Revenire la VWAP zilnic pe 15m (taker) | mean_reversion | 15m | taker | 36 luni | 2.0×ATR | 0.23 | nu |
| M6 | Revenire la VWAP zilnic pe 5m — MAKER | mean_reversion | 5m | MAKER (se judecă separat) | 12 luni | 3.0×ATR | 0.18 | nu |
| X1 | Revenire la VWAP zilnic pe 1m — MAKER | mean_reversion | 1m | MAKER (se judecă separat) | 2 luni | 4.0×ATR | 0.32 | nu |
| F1 | Funding extrem la settle nou, contrarian (4h) | funding | 4h | taker | 17 luni | 2.0×ATR | 0.06 | nu |
| F2 | Funding extrem + pierdere de impuls (EMA20, 4h) | funding | 4h | taker | 17 luni | 2.0×ATR | 0.06 | nu |
| S1 | Breakout de range Asia la deschiderea Londrei (15m) | session | 15m | taker | 36 luni | 2.0×ATR | 0.23 | nu |
| S2 | Momentum primele 30 min la deschiderea NY (15m) | session | 15m | taker | 36 luni | 2.0×ATR | 0.23 | nu |
| V1 | Expansiune ATR + breakout pe 1h | volatility | 1h | taker | 36 luni | 1.5×ATR | 0.16 | nu |
| V2 | Expansiune ATR + breakout pe 4h | volatility | 4h | taker | 36 luni | 1.5×ATR | 0.08 | nu |

### T1 — Donchian 20/10 pe 1d + EMA100

- **Mecanism economic (cine plătește):** Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari.
- **Reguli înghețate:** Semnal: close_i > max(high[i-20..i-1]) (long) / < min(low[...]) (short). Filtru: long doar dacă close > EMA100(1d), short doar sub. Entry open i+1. Stop 2×ATR14. Ieșire: close dincolo de canalul opus de 10 bare → open următor. Fără TP/time-stop.
- **Parametri:** `{"ema_span": 100, "min_idx": 120, "n_entry": 20, "n_exit": 10}`, stop 2.0×ATR14, ieșire: canal opus 10 bare, time-stop: — bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1d / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 3.50% → stop 7.00%): 0.02.

### T2 — Donchian 55/20 pe 1d + EMA200 (Turtle S2)

- **Mecanism economic (cine plătește):** Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari.
- **Reguli înghețate:** Ca T1 cu canale 55/20 și filtru EMA200(1d). Stop 2×ATR14.
- **Parametri:** `{"ema_span": 200, "min_idx": 250, "n_entry": 55, "n_exit": 20}`, stop 2.0×ATR14, ieșire: canal opus 20 bare, time-stop: — bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1d / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 3.50% → stop 7.00%): 0.02.

### T3 — Donchian 96/48 pe 1h + EMA288

- **Mecanism economic (cine plătește):** Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari.
- **Reguli înghețate:** Ca T1 pe 1h: canal intrare 96 bare (4 zile), ieșire 48 bare (2 zile), filtru EMA288 (12 zile). Stop 2×ATR14.
- **Parametri:** `{"ema_span": 288, "min_idx": 340, "n_entry": 96, "n_exit": 48}`, stop 2.0×ATR14, ieșire: canal opus 48 bare, time-stop: — bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.60% → stop 1.20%): 0.12.

### T4 — Cross EMA20/EMA50 pe 4h + filtru de volatilitate

- **Mecanism economic (cine plătește):** Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari.
- **Reguli înghețate:** Semnal: EMA20 trece peste/sub EMA50 (close-uri 4h). Filtru: rangul percentilic al ATR14/close în ultimele 200 bare >= 50. Entry open i+1. Stop 3×ATR14. Ieșire: încrucișarea opusă (indiferent de filtru) → open următor; poate inversa poziția la același open (stop-and-reverse).
- **Parametri:** `{"fast": 20, "min_idx": 260, "slow": 50, "vol_win": 200}`, stop 3.0×ATR14, ieșire: încrucișare opusă, time-stop: — bare, stop-and-reverse: da.
- **Timeframe / model / fereastră:** 4h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 1.20% → stop 3.60%): 0.04.

### T5 — Momentum time-series 30 zile pe 1d

- **Mecanism economic (cine plătește):** Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari. (TSMOM: autocorelație pozitivă a randamentelor pe orizont lung.)
- **Reguli înghețate:** Starea = semnul lui close_i/close_{i-30}-1. Semnal la schimbarea stării (flip). Entry open i+1. Stop 3×ATR14. Ieșire: starea opusă → open următor (stop-and-reverse). Re-intrare după stop doar la următorul flip.
- **Parametri:** `{"lookback": 30, "min_idx": 60}`, stop 3.0×ATR14, ieșire: flip de stare, time-stop: — bare, stop-and-reverse: da.
- **Timeframe / model / fereastră:** 1d / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 3.50% → stop 10.50%): 0.01.

### T6 — Momentum time-series 90 bare (15 zile) pe 4h

- **Mecanism economic (cine plătește):** Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari.
- **Reguli înghețate:** Ca T5 pe 4h cu lookback 90 bare. Stop 3×ATR14, ieșire la flip.
- **Parametri:** `{"lookback": 90, "min_idx": 120}`, stop 3.0×ATR14, ieșire: flip de stare, time-stop: — bare, stop-and-reverse: da.
- **Timeframe / model / fereastră:** 4h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 1.20% → stop 3.60%): 0.04.

### T7 — Cross EMA20/EMA60 pe 1d

- **Mecanism economic (cine plătește):** Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari.
- **Reguli înghețate:** Ca T4 pe 1d, EMA20/EMA60, fără filtru de volatilitate. Stop 3×ATR14, ieșire la încrucișarea opusă.
- **Parametri:** `{"fast": 20, "min_idx": 100, "slow": 60, "vol_win": null}`, stop 3.0×ATR14, ieșire: încrucișare opusă, time-stop: — bare, stop-and-reverse: da.
- **Timeframe / model / fereastră:** 1d / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 3.50% → stop 10.50%): 0.01.

### T8 — Cross EMA50/EMA200 pe 1h + filtru de volatilitate

- **Mecanism economic (cine plătește):** Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari.
- **Reguli înghețate:** Ca T4 pe 1h: EMA50/EMA200, filtru: rang ATR14/close în ultimele 300 bare >= 50. Stop 3×ATR14, ieșire la încrucișarea opusă.
- **Parametri:** `{"fast": 50, "min_idx": 520, "slow": 200, "vol_win": 300}`, stop 3.0×ATR14, ieșire: încrucișare opusă, time-stop: — bare, stop-and-reverse: da.
- **Timeframe / model / fereastră:** 1h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.60% → stop 1.80%): 0.08.

### B1 — Squeeze → expansiune pe 1h

- **Mecanism economic (cine plătește):** Compresia de volatilitate precede expansiunea (volatility clustering): ordinele se acumulează în range îngust și breakout-ul declanșează stop-uri și intrări de momentum. Plătesc vânzătorii de range și stop-urile din interior.
- **Reguli înghețate:** Squeeze la bara i-1: lățimea BB(20,2)=4σ/SMA20 în percentila <= 20 (fereastră 300). Semnal: close_i dincolo de canalul de 20 bare (i-20..i-1). Entry open i+1. Stop 1,5×ATR14. Ieșire: close înapoi dincolo de SMA20 sau 48 bare.
- **Parametri:** `{"ch": 20, "min_idx": 340, "rank_thr": 20, "rank_win": 300}`, stop 1.5×ATR14, ieșire: close dincolo de SMA20 / 48 bare, time-stop: 48 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.60% → stop 0.90%): 0.16.

### B2 — Squeeze → expansiune pe 4h

- **Mecanism economic (cine plătește):** Ca B1 (volatility clustering), pe 4h.
- **Reguli înghețate:** Ca B1 pe 4h; time-stop 30 bare.
- **Parametri:** `{"ch": 20, "min_idx": 340, "rank_thr": 20, "rank_win": 300}`, stop 1.5×ATR14, ieșire: close dincolo de SMA20 / 30 bare, time-stop: 30 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 4h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 1.20% → stop 1.80%): 0.08.

### B3 — Squeeze → expansiune pe 15m

- **Mecanism economic (cine plătește):** Ca B1 (volatility clustering), pe 15m — sensibil la costuri (stop în % mic).
- **Reguli înghețate:** Ca B1 pe 15m; time-stop 96 bare.
- **Parametri:** `{"ch": 20, "min_idx": 340, "rank_thr": 20, "rank_win": 300}`, stop 1.5×ATR14, ieșire: close dincolo de SMA20 / 96 bare, time-stop: 96 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 15m / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.30% → stop 0.45%): 0.31.

### M1 — RSI(14) extrem + confirmare pe 1d

- **Mecanism economic (cine plătește):** Revenire la medie: după deviații extreme, prețul revine parțial pentru că impulsul e susținut de lichiditate forțată/panică, nu de informație nouă. Plătesc cei care urmăresc prețul (panic sellers/buyers, FOMO) și cei care tranzacționează market în extrem.
- **Reguli înghețate:** Long: RSI14_{i-1} < 25 și close_i > high_{i-1} (bară de întoarcere); short: RSI14_{i-1} > 75 și close_i < low_{i-1}. Entry open i+1. Stop 2×ATR14. Ieșire: RSI14 revine la 50 → open următor, sau 10 bare.
- **Parametri:** `{"hi": 75, "lo": 25, "min_idx": 60, "rsi_n": 14}`, stop 2.0×ATR14, ieșire: RSI 50 / 10 bare, time-stop: 10 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1d / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 3.50% → stop 7.00%): 0.02.

### M2 — RSI(14) extrem + confirmare pe 4h

- **Mecanism economic (cine plătește):** Revenire la medie: după deviații extreme, prețul revine parțial pentru că impulsul e susținut de lichiditate forțată/panică, nu de informație nouă. Plătesc cei care urmăresc prețul (panic sellers/buyers, FOMO) și cei care tranzacționează market în extrem.
- **Reguli înghețate:** Ca M1 pe 4h; time-stop 18 bare.
- **Parametri:** `{"hi": 75, "lo": 25, "min_idx": 100, "rsi_n": 14}`, stop 2.0×ATR14, ieșire: RSI 50 / 18 bare, time-stop: 18 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 4h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 1.20% → stop 2.40%): 0.06.

### M3 — RSI(14) extrem + confirmare pe 1h

- **Mecanism economic (cine plătește):** Revenire la medie: după deviații extreme, prețul revine parțial pentru că impulsul e susținut de lichiditate forțată/panică, nu de informație nouă. Plătesc cei care urmăresc prețul (panic sellers/buyers, FOMO) și cei care tranzacționează market în extrem.
- **Reguli înghețate:** Ca M1 pe 1h; time-stop 24 bare.
- **Parametri:** `{"hi": 75, "lo": 25, "min_idx": 100, "rsi_n": 14}`, stop 2.0×ATR14, ieșire: RSI 50 / 24 bare, time-stop: 24 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.60% → stop 1.20%): 0.12.

### M4 — Revenire BB(20,2.5) în regim de range (ADX<20) pe 1h

- **Mecanism economic (cine plătește):** Revenire la medie: după deviații extreme, prețul revine parțial pentru că impulsul e susținut de lichiditate forțată/panică, nu de informație nouă. Plătesc cei care urmăresc prețul (panic sellers/buyers, FOMO) și cei care tranzacționează market în extrem. Filtrul ADX evită trendurile, unde extremul continuă.
- **Reguli înghețate:** Long: close_i < SMA20 − 2,5σ; short: close_i > SMA20 + 2,5σ; filtru: ADX14_i < 20. Țintă: SMA20_i la semnal (taker: atinsă = high>=tp). Entry open i+1. Stop 1,5×ATR14. Time-stop 24 bare.
- **Parametri:** `{"adx_max": 20, "k": 2.5, "min_idx": 100, "n": 20}`, stop 1.5×ATR14, ieșire: TP SMA20 / 24 bare, time-stop: 24 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.60% → stop 0.90%): 0.16.

### M5 — Revenire la VWAP zilnic pe 15m (taker)

- **Mecanism economic (cine plătește):** Revenire la medie: după deviații extreme, prețul revine parțial pentru că impulsul e susținut de lichiditate forțată/panică, nu de informație nouă. Plătesc cei care urmăresc prețul (panic sellers/buyers, FOMO) și cei care tranzacționează market în extrem. VWAP-ul zilnic e ancora de valoare a flow-ului intraday.
- **Reguli înghețate:** dev=(close−VWAP_zi)/ATR14; semnal la INTRAREA în zona dev<=−2,5 (long) / >=+2,5 (short), după >=16 bare din zi (ziua UTC). Țintă = VWAP la semnal. Entry open i+1 (taker). Stop 2×ATR14. Time-stop 32 bare.
- **Parametri:** `{"dev_thr": 2.5, "maker": false, "min_idx": 100, "min_into_day": 16}`, stop 2.0×ATR14, ieșire: TP VWAP / 32 bare, time-stop: 32 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 15m / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.30% → stop 0.60%): 0.23.

### M6 — Revenire la VWAP zilnic pe 5m — MAKER

- **Mecanism economic (cine plătește):** Revenire la medie: după deviații extreme, prețul revine parțial pentru că impulsul e susținut de lichiditate forțată/panică, nu de informație nouă. Plătesc cei care urmăresc prețul (panic sellers/buyers, FOMO) și cei care tranzacționează market în extrem. Varianta maker încasează spread-ul în loc să-l plătească.
- **Reguli înghețate:** Semnal ca M5 pe 5m (>=48 bare din zi). Entry: ordin limit la close-ul barei de semnal, valabil doar bara i+1, fill doar dacă prețul îl trece strict (marketabil la open → fill taker). TP limit la VWAP (maker, trecut strict). Stop 3×ATR14 (taker+slippage). Time-stop 36 bare. Fee maker 0,02%.
- **Parametri:** `{"dev_thr": 2.5, "maker": true, "min_idx": 100, "min_into_day": 48}`, stop 3.0×ATR14, ieșire: TP VWAP maker / 36 bare, time-stop: 36 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 5m / MAKER (se judecă separat) / 12 luni.
- **cost_R a priori** (ATR/preț presupus 0.17% → stop 0.51%): 0.18.

### X1 — Revenire la VWAP zilnic pe 1m — MAKER

- **Mecanism economic (cine plătește):** Revenire la medie: după deviații extreme, prețul revine parțial pentru că impulsul e susținut de lichiditate forțată/panică, nu de informație nouă. Plătesc cei care urmăresc prețul (panic sellers/buyers, FOMO) și cei care tranzacționează market în extrem. Pe 1m costul domină: ipoteza e inclusă pentru a MĂSURA dezavantajul structural, nu pentru că am avea convingere.
- **Reguli înghețate:** Ca M6 pe 1m (>=240 bare din zi), stop 4×ATR14, time-stop 60 bare, model maker.
- **Parametri:** `{"dev_thr": 2.5, "maker": true, "min_idx": 100, "min_into_day": 240}`, stop 4.0×ATR14, ieșire: TP VWAP maker / 60 bare, time-stop: 60 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1m / MAKER (se judecă separat) / 2 luni.
- **cost_R a priori** (ATR/preț presupus 0.07% → stop 0.28%): 0.32.

### F1 — Funding extrem la settle nou, contrarian (4h)

- **Mecanism economic (cine plătește):** Funding extrem = mulțime aglomerată pe o parte; cei aglomerați plătesc funding și sunt vulnerabili la lichidări în lanț. Contrarianul încasează funding cât ține poziția. Plătesc cei aglomerați.
- **Reguli înghețate:** La un settle NOU (8h): rata curentă strict peste >=95% din ultimele 90 settle-uri anterioare și rata>0 → short; strict sub >=95% și rata<0 → long. Entry open-ul barei 4h următoare. Stop 2×ATR14. Time-stop 6 bare (24h). Fereastră: 17 luni (istoricul de funding MEXC începe la 2025-06-21).
- **Parametri:** `{"min_idx": 60, "pct": 95}`, stop 2.0×ATR14, ieșire: 24h, time-stop: 6 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 4h / taker / 17 luni.
- **cost_R a priori** (ATR/preț presupus 1.20% → stop 2.40%): 0.06.

### F2 — Funding extrem + pierdere de impuls (EMA20, 4h)

- **Mecanism economic (cine plătește):** Mulțimea aglomerată pierde sprijinul prețului: încrucișarea EMA20 contra mulțimii e declanșatorul prin care lichidările în lanț devin probabile. Plătesc cei aglomerați.
- **Reguli înghețate:** Short: close trece sub EMA20 (4h) cât timp ultimul settle e strict peste >=90% din ultimele 90 și rata>0; long: simetric. Semnalele fără funding extrem se loghează (`filter:funding_not_extreme`). Entry open i+1. Stop 2×ATR14. Time-stop 12 bare. Fereastră 17 luni.
- **Parametri:** `{"ema_span": 20, "min_idx": 60, "pct": 90}`, stop 2.0×ATR14, ieșire: 48h, time-stop: 12 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 4h / taker / 17 luni.
- **cost_R a priori** (ATR/preț presupus 1.20% → stop 2.40%): 0.06.

### S1 — Breakout de range Asia la deschiderea Londrei (15m)

- **Mecanism economic (cine plătește):** Range-ul Asiei concentrează ordine; deschiderea Londrei aduce lichiditate și direcție. Plătesc cei plasați în range și stop-urile din partea greșită.
- **Reguli înghețate:** Range = [min low, max high] pe barele 00:00–07:00 UTC. Prima bară cu open în [07:00, 11:00) UTC cu close în afara range-ului → semnal (max. 1/zi/simbol). Entry open i+1. Stop 2×ATR14. Ieșire: 16:00 UTC.
- **Parametri:** `{"min_idx": 100}`, stop 2.0×ATR14, ieșire: 16:00 UTC, time-stop: 48 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 15m / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.30% → stop 0.60%): 0.23.

### S2 — Momentum primele 30 min la deschiderea NY (15m)

- **Mecanism economic (cine plătește):** Fluxul instituțional și datele macro de la deschiderea SUA impun direcția primei jumătăți de oră; continuarea e plătită de cei care fac fade. Ora fixă 13:30 UTC (nu urmărește DST-ul SUA — limitare).
- **Reguli înghețate:** Mișcare = close(13:45)−open(13:30); dacă |mișcare| >= 1,0×ATR14 → direcția ei. Entry open 14:00. Stop 2×ATR14. Ieșire: 17:00 UTC.
- **Parametri:** `{"min_idx": 100, "mult": 1.0}`, stop 2.0×ATR14, ieșire: 17:00 UTC, time-stop: 24 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 15m / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.30% → stop 0.60%): 0.23.

### V1 — Expansiune ATR + breakout pe 1h

- **Mecanism economic (cine plătește):** Șocurile de volatilitate se continuă (clustering + reacție lentă la informație); bara impulsivă marchează intrarea fluxului direcțional. Plătesc cei care fac fade impulsului.
- **Reguli înghețate:** ATR14_i / medie(ATR14[i-100..i-1]) >= 1,5, corp |c−o| >= 1,0×ATR14_{i-1} și close dincolo de canalul de 5 bare → continuare. Entry open i+1. Stop 1,5×ATR14. Time-stop 12 bare.
- **Parametri:** `{"body_mult": 1.0, "ch": 5, "min_idx": 130, "ratio_thr": 1.5, "ratio_win": 100}`, stop 1.5×ATR14, ieșire: 12 bare, time-stop: 12 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 1h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 0.60% → stop 0.90%): 0.16.

### V2 — Expansiune ATR + breakout pe 4h

- **Mecanism economic (cine plătește):** Ca V1, pe 4h.
- **Reguli înghețate:** Ca V1 pe 4h; time-stop 12 bare.
- **Parametri:** `{"body_mult": 1.0, "ch": 5, "min_idx": 130, "ratio_thr": 1.5, "ratio_win": 100}`, stop 1.5×ATR14, ieșire: 12 bare, time-stop: 12 bare, stop-and-reverse: nu.
- **Timeframe / model / fereastră:** 4h / taker / 36 luni.
- **cost_R a priori** (ATR/preț presupus 1.20% → stop 1.80%): 0.08.

## Familii excluse din lotul 1

- **PB7 (lichidări)** — blocat pe date până la o sursă verificabilă (brief SEARCH).
- Strategii minate din GitHub public — brief separat (`SEARCH-public-mining.md`), în afara lotului 1.

---

## Reconciliere lotul 1 + minare (14 decembrie 2026)

Lotul 1 SEARCH (24 variante, contor 21→45) și minarea publică (17 variante,
contor propriu 21→38) au rulat în paralel. **Contorul cumulativ al
programului este 62.** Holm a fost aplicat per lot conform brief-urilor;
0 câștigători în ambele loturi — reconcilierea nu schimbă niciun verdict.
Ipotezele minate (M01–M17) sunt în `registry.json` (secțiunea `mining`
pentru respingeri/blocări) și detaliate mai jos, din registrul de minare.

# Registru de ipoteze SEARCH — lot 1 (minare GitHub)

Pre-înregistrat la 2026-12-14, ÎNAINTE de orice rulare pe datele noastre (OOS sau MDE). Contor cumulativ de variante: **21 → 38** (N_lot = 17). Amprenta specificațiilor: `5d5a2f1de98ce69f` (etapele `mde`/`oos` refuză dacă codul diverge).

Univers: BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT, NEARUSDT, ARBUSDT, LTCUSDT; 36 de luni; model de costuri standard (fee 0,05%/leg + slippage 0,02%/leg + funding).

## Reguli de decizie (scrise înainte de rezultate)

- **walk_forward** — 5 blocuri cronologice egale; blocul 1 = antrenare (doar σ, rata, cost_R), 4 fold-uri OOS; atribuire după entry, purge dacă exit-ul trece o graniță, embargo 1 zi (pb2.stats.assign_folds, nemodificat).
- **mde** — n necesar = ((z_.975+z_.80)·σ/0,15)², σ din blocul de antrenare (fallback 1,2R la <30 trade-uri); proiecție OOS = rata de antrenare × zilele OOS.
- **open_oos_rule** — OOS se deschide DOAR dacă proiecția OOS >= 0.5 × max(100, n necesar). Altfel: SUB-POWERED ANTICIPAT, cifrele OOS nu se calculează în raport.
- **structural_cost** — cost_R median pe semnalele din antrenare (înainte de poarta de cost) > 0.35 => marcată structural dezavantajată (se raportează; regula de deschidere OOS rămâne aceeași).
- **standard_gates** — OOS agregat: (1) expectancy>0 ȘI CI95 cluster-zi jos>0; (2) efect > MDE_R(n_OOS); (3) n >= max(100, n necesar).
- **multiplicity** — N_lot = numărul de ipoteze declarate în lot (toate, inclusiv cele neexecutate => p=1). Holm–Bonferroni pe familia N_lot cu α=0.05 (p bilateral din t cluster-zi, aproximare normală); poarta CI Bonferroni la nivel 1−α/N_lot. Câștigător = porți standard ȘI Holm.
- **winner_path** — Un câștigător intră DOAR în lane-ul exploratoriu v2 (sizing 0); promovare la n>=50 + P(edge>0)>=0,90 + expectancy>0, decizia lui Mihai.
- **costs** — fee 0,05%/leg + slippage 0,02%/leg + funding (real MEXC unde există, altfel estimare marcată); model standard (taker) pentru toate; varianta maker pentru 1m/5m nu se execută în lotul 1.
- **no_retune** — Fără retunare, fără variante în afara celor declarate; parametrii sunt cei canonici scriși în registru.

## Ipoteze

### M01 — turtle_1d_20_10 (1d, trend/Donchian)

- **Surse:** pplonski/turtle-trading-python (50★, MIT); sofus-nl/swing-trading-strategies (28★, MIT)
- **Mecanism economic:** Trend following: breakout-ul de maxim pe 20 de zile e plătit de cei care vând prea devreme/contra-trend și de cei care intră târziu; coada dreaptă a tendințelor plătește pierderile mici repetate.
- **Reguli înghețate:** Long: close > max(high[i-20..i-1]); short: close < min(low[i-20..i-1]). Fără filtru.
- **Ieșire/stop:** Close dincolo de canalul invers de 10 bare -> ieșire la open-ul barei următoare; stop 2×ATR(14).
- **Parametri structurali:** `{'n_entry': 20, 'n_exit': 10}`; stop_k=2.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** PB6 = aceeași regulă pe 4h (cu/fără EMA200). Alt timeframe (1d) => ipoteză nouă (cerută explicit de SEARCH-program).

### M02 — turtle_1d_55_20 (1d, trend/Donchian)

- **Surse:** sofus-nl/swing-trading-strategies (28★, MIT); pplonski/turtle-trading-python (50★, MIT)
- **Mecanism economic:** Idem M01, orizont lung (Turtle System 2): mai puține semnale false, tendințe mai durabile.
- **Reguli înghețate:** Long: close > max(high[i-55..i-1]); short: oglindit.
- **Ieșire/stop:** Close dincolo de canalul invers de 20 de bare; stop 2×ATR(14).
- **Parametri structurali:** `{'n_entry': 55, 'n_exit': 20}`; stop_k=2.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** PB6 variantă (b) = 55/20 pe 4h cu EMA200. 1d fără filtru => distinct.

### M03 — supertrend_4h_10_3 (4h, trend/Supertrend)

- **Surse:** hackingthemarkets/supertrend-crypto-bot (413★, none); kuncle/supertrend-trading (75★, MIT); freqtrade/freqtrade-strategies (5721★, GPL-3.0)
- **Mecanism economic:** Trend following cu stop adaptiv la volatilitate (banda ATR); flip-ul indică ruperea regimului de trend.
- **Reguli înghețate:** Supertrend(ATR Wilder 10, mult 3): flip jos->sus = long, sus->jos = short (semnal la închidere).
- **Ieșire/stop:** Flip opus (la open-ul barei următoare; intră imediat în direcția nouă); stop dur = linia Supertrend la bara semnalului.
- **Parametri structurali:** `{'period': 10, 'mult': 3.0}`; stop_k=None; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nicio ipoteză PB* nu folosește Supertrend.

### M04 — supertrend_1h_10_3 (1h, trend/Supertrend)

- **Surse:** freqtrade/freqtrade-strategies (5721★, GPL-3.0); hackingthemarkets/supertrend-crypto-bot (413★, none)
- **Mecanism economic:** Idem M03 pe 1h (freqtrade Supertrend.py rulează pe 1h).
- **Reguli înghețate:** Idem M03.
- **Ieșire/stop:** Idem M03.
- **Parametri structurali:** `{'period': 10, 'mult': 3.0}`; stop_k=None; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou (alt timeframe decât M03).

### M05 — hlhb_4h (4h, trend/momentum-confluență)

- **Surse:** freqtrade/freqtrade-strategies (5721★, GPL-3.0)
- **Mecanism economic:** Confluență de momentum: încrucișare de EMA scurte + RSI peste 50 + ADX>25 (trend existent) — intrare doar când momentumul și trendul se aliniază pe aceeași bară.
- **Reguli înghețate:** Long: EMA5 crossed_above EMA10 ȘI RSI(10) pe (open+close)/2 crossed_above 50 ȘI ADX(14)>25 pe aceeași bară; short: oglindit.
- **Ieșire/stop:** Semnalul opus (oglinda intrării, ca în repo); stop 2×ATR(14).
- **Parametri structurali:** `{'fast': 5, 'slow': 10, 'rsi': 10, 'adx_min': 25.0}`; stop_k=2.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** PB2 = pullback SMC; aici încrucișări EMA/RSI/ADX — distinct.

### M06 — ema2050_ha_1h (1h, trend/MA-cross)

- **Surse:** freqtrade/freqtrade-strategies (5721★, GPL-3.0)
- **Mecanism economic:** MA cross confirmat de lumânare Heikin-Ashi (filtru de zgomot): intră când trendul scurt depășește pe cel mediu și lumânarea netezită confirmă direcția.
- **Reguli înghețate:** Long: EMA20 crossed_above EMA50 ȘI HA_close>EMA20 ȘI HA verde (ha_close>ha_open); short: oglindit.
- **Ieșire/stop:** Încrucișarea opusă EMA20/50 (abatere declarată: repo ieșea pe EMA50×EMA100 + HA roșu — regulă tunată); stop 2×ATR(14).
- **Parametri structurali:** `{'fast': 20, 'slow': 50}`; stop_k=2.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou. Strategy001 rulează pe 5m în repo; 1h aici (aceeași regulă pe timeframe-ul sursei: M17).

### M07 — ema921_adx_4h (4h, trend/MA-cross)

- **Surse:** sofus-nl/swing-trading-strategies (28★, MIT)
- **Mecanism economic:** MA cross filtrat de trend de fond (SMA50 în direcție), forță de trend (ADX>20) și participare (volum>media 20).
- **Reguli înghețate:** Long: EMA9 crossed_above EMA21 ȘI close>SMA50 ȘI SMA50 nedescrescătoare ȘI ADX14>20 ȘI volum>SMA20(volum); short: oglindit.
- **Ieșire/stop:** Încrucișarea opusă EMA9/21; stop 1,5×ATR(14) (valoarea din sursă).
- **Parametri structurali:** `{'fast': 9, 'slow': 21, 'sma': 50, 'adx_min': 20.0}`; stop_k=1.5; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou. Filtrul RSI 50–70 și 'rezistență majoră' din sursă omise (neexprimabile fără parametri aleși).

### M08 — ewma_16_48_1d (1d, momentum/time-series)

- **Surse:** OctopusTakopi/crypto-trend-following (35★, MIT)
- **Mecanism economic:** Momentum time-series (CTA): semnul diferenței EWMA rapid−lent pe log-preț; tendințele crypto persistă (subreacție la informație, flux de retail cu întârziere).
- **Reguli înghețate:** Long când EWMA16(log close) trece peste EWMA48 (flip de semn); short la flip invers.
- **Ieșire/stop:** Flip de semn opus; stop 3×ATR(14). (Normalizarea cu volatilitatea nu schimbă semnul; sizing-ul de portofoliu din sursă nu e exprimabil per-trade.)
- **Parametri structurali:** `{'fast': 16, 'slow': 48}`; stop_k=3.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou: MA cross pe log-preț 1d; PB6 = breakout Donchian.

### M09 — psar_4h (4h, trend/SAR)

- **Surse:** je-suis-tm/quant-trading (11465★, Apache-2.0)
- **Mecanism economic:** Trend following cu stop-and-reverse accelerat: întoarcerea SAR marchează ruperea tendinței.
- **Reguli înghețate:** Parabolic SAR Wilder (AF 0,02 pas 0,02 max 0,20): flip -> semnal în direcția nouă.
- **Ieșire/stop:** Flip opus la open-ul barei următoare; stop 2×ATR(14).
- **Parametri structurali:** `{'af0': 0.02, 'step': 0.02, 'afmax': 0.2}`; stop_k=2.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou.

### M10 — adx_di_trend_4h (4h, trend/ADX)

- **Surse:** sofus-nl/swing-trading-strategies (28★, MIT)
- **Mecanism economic:** Intrare doar când trendul e deja direcțional și în accelerare (ADX>25 în creștere, DI dominant și crescând).
- **Reguli înghețate:** Long (front crescător al condiției): ADX14>25 ȘI ADX>ADX[-3] ȘI +DI>−DI cu diferența crescând ȘI close>SMA50 ȘI close în jumătatea superioară a barei ȘI volum>SMA20; short oglindit.
- **Ieșire/stop:** DI opus domină SAU ADX<20; stop 1,5×ATR(14).
- **Parametri structurali:** `{'adx_min': 25.0, 'adx_exit': 20.0, 'sma': 50}`; stop_k=1.5; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou (PB6 nu folosește ADX/DI).

### M11 — prevday_breakout_1h (1h, sesiuni/breakout-zi)

- **Surse:** SC4RECOIN/simple-crypto-breakout-strategy (28★, none); je-suis-tm/quant-trading (11465★, Apache-2.0)
- **Mecanism economic:** Volatility breakout (Williams/Dual Thrust): o mișcare de peste jumătate din intervalul zilei precedente față de deschiderea zilei semnalează continuare intrazilnică; ieșirea la sfârșitul zilei limitează expunerea la reversie peste noapte.
- **Reguli înghețate:** Zi UTC; prag = open_zi ± 0,5×(high−low al zilei anterioare); primul close de oră (00:00–21:00) dincolo de prag = semnal (max 1/zi).
- **Ieșire/stop:** Close-ul barei 23:00 -> ieșire la 00:00; stop 2×ATR(14,1h).
- **Parametri structurali:** `{'k': 0.5, 'last_entry_hour': 21}`; stop_k=2.0; max_hold=None; ora-limită=23; max/zi=1
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou (PB4 = compresie ATR; aici interval al zilei anterioare).

### M12 — asia_range_london_breakout_1h (1h, sesiuni/Londra)

- **Surse:** je-suis-tm/quant-trading (11465★, Apache-2.0)
- **Mecanism economic:** Efect de sesiune: lichiditatea Londrei rupe intervalul comprimat al Asiei; direcția primei rupturi tinde să continue până la mijlocul zilei.
- **Reguli înghețate:** Interval Asia = high/low al barelor 1h deschise 00:00–07:00 UTC; primul close 1h (barele 08:00–11:00) dincolo de interval = semnal (max 1/zi).
- **Ieșire/stop:** Close-ul barei 19:00 UTC -> ieșire la 20:00; stop 2×ATR(14,1h).
- **Parametri structurali:** `{'range_end_hour': 8, 'last_signal_hour': 11}`; stop_k=2.0; max_hold=None; ora-limită=19; max/zi=1
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou. Abatere declarată: sursa (FX) folosește ora dinaintea Londrei; aici intervalul Asiei 00–08 UTC (fără DST în crypto).

### M13 — connors_rsi2_1d (1d, mean-reversion/RSI)

- **Surse:** sofus-nl/swing-trading-strategies (28★, MIT); je-suis-tm/quant-trading (11465★, Apache-2.0)
- **Mecanism economic:** Mean reversion de scurtă durată: supravânzarea extremă (RSI2<10) într-un trend de fond ascendent e plătită de vânzătorii forțați; reversie rapidă la medie.
- **Reguli înghețate:** Long: RSI(2) Wilder<10 ȘI close>SMA200; short oglindit (RSI2>90 ȘI close<SMA200). Filtrele pentru acțiuni (gap pe știri, 52w low) omise.
- **Ieșire/stop:** RSI2>70 (long) / <30 (short) SAU close de partea greșită a SMA200 SAU 5 bare (time-stop); stop 2×ATR(14).
- **Parametri structurali:** `{'rsi': 2, 'sma': 200, 'lo': 10.0, 'hi': 90.0, 'exit_hi': 70.0, 'exit_lo': 30.0}`; stop_k=2.0; max_hold=5; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** PB3 = range mean-reversion cu sweep (structură de preț), aici oscilator RSI(2) + filtru SMA200 — distinct.

### M14 — rsi14_reentry_4h (4h, mean-reversion/RSI)

- **Surse:** je-suis-tm/quant-trading (11465★, Apache-2.0); freqtrade/freqtrade-strategies (5721★, GPL-3.0)
- **Mecanism economic:** Mean reversion cu confirmare: după extrem (RSI<30/>70) intrarea se face abia la revenirea RSI în interior (nu cuțit în cădere).
- **Reguli înghețate:** Long: RSI14[i-1]<30 ȘI RSI14[i]>=30; short: RSI14[i-1]>70 ȘI RSI14[i]<=70.
- **Ieșire/stop:** RSI14 ajunge la 50; stop 2×ATR(14).
- **Parametri structurali:** `{'rsi': 14, 'lo': 30.0, 'hi': 70.0, 'mid': 50.0}`; stop_k=2.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou.

### M15 — bb_reentry_4h (4h, mean-reversion/Bollinger)

- **Surse:** freqtrade/freqtrade-strategies (5721★, GPL-3.0); je-suis-tm/quant-trading (11465★, Apache-2.0)
- **Mecanism economic:** Mean reversion: închiderile în afara benzii (2σ) sunt excese de lichiditate; revenirea în bandă țintește media.
- **Reguli înghețate:** Long: close[i-1]<banda inferioară[i-1] ȘI close[i]>=banda inferioară[i] (Bollinger 20, 2σ pe close); short: oglindit pe banda superioară.
- **Ieșire/stop:** Close atinge media (SMA20); stop 2×ATR(14).
- **Parametri structurali:** `{'n': 20, 'k': 2.0}`; stop_k=2.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** PB3 = granițe de range cu sweep; Bollinger e o definiție diferită, fără regim de range.

### M16 — vwap_reclaim_1h (1h, mean-reversion/VWAP)

- **Surse:** sofus-nl/swing-trading-strategies (28★, MIT)
- **Mecanism economic:** VWAP-ul zilei ca referință de execuție a algoritmilor (VWAP/TWAP): recuperarea lui cu volum anormal indică schimbarea fluxului intrazilnic. (Mecanism slab pentru crypto 24/7 — ipoteză mai degrabă de verificat decât de crezut.)
- **Reguli înghețate:** VWAP ancorat la 00:00 UTC. Long: close[i-1]<VWAP ȘI close[i]>VWAP ȘI volum>1,5×media volumului din ultimele 20 de bare anterioare, între 03:00 și 20:00; short oglindit (max 1/zi).
- **Ieșire/stop:** Close revine de partea opusă a VWAP SAU close-ul barei 23:00; stop 2×ATR(14,1h).
- **Parametri structurali:** `{'vol_n': 20, 'vol_mult': 1.5, 'first_hour': 3, 'last_hour': 20}`; stop_k=2.0; max_hold=None; ora-limită=23; max/zi=1
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou.

### M17 — ema2050_ha_5m (5m, trend/MA-cross)

- **Surse:** freqtrade/freqtrade-strategies (5721★, GPL-3.0)
- **Mecanism economic:** Idem M06, la timeframe-ul original al sursei (freqtrade Strategy001 rulează pe 5m): sonda de cost arată cost_R median 0,18 la 5m (sub pragul structural 0,35), deci regula poate fi testată fidel la taker, cu poarta de cost 0,25R activă.
- **Reguli înghețate:** Idem M06 (EMA20 crossed_above EMA50 ȘI HA_close>EMA20 ȘI HA verde; short oglindit).
- **Ieșire/stop:** Idem M06 (încrucișarea opusă EMA20/50; stop 2×ATR(14)).
- **Parametri structurali:** `{'fast': 20, 'slow': 50}`; stop_k=2.0; max_hold=None; ora-limită=None; max/zi=None
- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.
- **Deduplicare:** Nou (alt timeframe decât M06; M06 și M17 răspund la întrebarea dacă timeframe-ul sursei contează).

## Respinse / blocate la minare (nu intră în contor, motiv scris)

| repo | ★ | motiv | stare |
|---|---|---|---|
| iterativv/NostalgiaForInfinity | 3574 | Strategie freqtrade cu sute de condiții/tag-uri și parametri tunați prin hyperopt; nicio regulă simplă extractibilă, fără mecanism declarabil. (Triaj pe descriere/structură; cod neparcurs integral.) | respins la minare |
| Drakkar-Software/OctoBot | 7049 | Platformă de boturi (grid/DCA/AI). Grid/DCA fără stop pe poziție = necontrolat, respins din oficiu (brief minare §1). | respins din oficiu (grid/DCA) |
| chrisleekr/binance-trading-bot | 5640 | Bot grid-trade cu cumpărări în grilă; fără stop per poziție => respins din oficiu. | respins din oficiu (grid/DCA) |
| Open-Trader/opentrader | 2978 | Boturi grid/DCA; fără stop per poziție => respins din oficiu. | respins din oficiu (grid/DCA) |
| 51bitquant/binance_grid_trader | 995 | Grid trader (README citit): fără stop per poziție => respins din oficiu. | respins din oficiu (grid/DCA) |
| DogsTailFarmer/martin-binance | 232 | Martingale/grid: risc nelimitat per poziție => respins din oficiu. | respins din oficiu (grid/DCA) |
| aoki-h-jp/funding-rate-arbitrage | 315 | Arbitraj de funding între burse (delta-neutru, două picioare, istoric de funding multi-bursă). Istoricul nostru de funding: MEXC doar din 2025-06 (≈6 luni), Binance futures dă 451 => nu se poate testa fidel; nu se aproximează. | blocat pe date |
| jironghuang/fundingrate | 40 | Utilitar de interogare/stocare a funding-ului, nu strategie. Ideea directională pe funding = PB5 (deja testat). | duplicat (PB5) |
| notaconduit/Statistical-Arbitrage-in-Cryptocurrencies | 27 | Pairs BTC/ETH (două picioare); convenția 'o poziție per simbol' și harness-ul curent nu acoperă. Candidat pentru lotul 2 cu harness de perechi. | amânat (harness) |
| nateemma/strategies | 445 | Strategii cu rețele neuronale/GAN pe date sintetice; autorul însuși concluzionează că nu sunt profitabile pe spot SUA. Neexprimabil ca regulă simplă; parametri = modele antrenate. | respins la minare |
| ysdede/jesse_strategies | 72 | OTT Bands/KAMA pe 1m/5m cu parametri optimizați cu Optuna per monedă: exact tipul de parametri tunați care nu se preiau; mecanism absent. | respins la minare |
| jefrnc/strategy-orb15-momentum | 18 | ORB pe acțiuni US (long-only, ancorat la programul bursei și date Polygon). Analogul crypto (sesiuni) e acoperit de M11/M12. | respins la minare |
| jnidzwetzki/crypto-bot | 104 | Bot arhivat (Donchian/EMA/ATR pe Bitfinex): regula Donchian e deja acoperită de PB6 (4h) și M01/M02 (1d). | duplicat (PB6/M01) |
| kuncle/supertrend-trading | 75 | Nucleul Supertrend(10,3) -> M03/M04. Scorul pe open interest nu se poate testa: istoric OI indisponibil (se declară blocat, nu se aproximează). | parțial: nucleu inclus, partea OI blocată pe date |
| freqtrade/freqtrade-strategies: Strategy002/003/004/005 (5m) | 5721 | Confluențe multi-indicator cu praguri rezultate din hyperopt (RSI<28, MFI<16, fisher<-0.94, volum×4 etc.) și tabel ROI: parametrii tunați nu se preiau și nu au mecanism propriu; structura 'supravândut + sub banda Bollinger' e reprezentată de M14/M15 (4h). Timeframe-ul 5m în sine NU e exclus de cost (sonda: cost_R median 0,18) — vezi M17. | respins la minare (structură în M14/M15) |
| freqtrade/freqtrade-strategies: BinHV45 (1m) | 5721 | Bollinger inferior + 4 filtre tunate pe 1m. Pe 1m cost_R taker median = 0,67 (sonda cost_R, 98% din bare peste poarta 0,25) => structural dezavantajat; varianta maker nu se rulează în lotul 1 (fără simulare de fill). | respins la minare (cost structural 1m) |
| freqtrade/freqtrade-strategies: Bandtastic/UniversalMACD/TrendRider/multi-MA | 5721 | Spații de parametri hyperopt-ate (praguri RSI/MFI/EMA alese de optimizator): parametrii sunt rezultatul căutării, nu regula; mecanismul de bază = MA-cross/Bollinger (M06/M07/M15). | respins la minare (structură acoperită) |
| je-suis-tm/quant-trading: Bollinger W-bottom | 11465 | Pattern cu 5 noduri și 4 condiții cu ferestre alese arbitrar; nu are definiție canonică fără parametri liberi. Bollinger simplu -> M15. | respins la minare |
| je-suis-tm/quant-trading: MACD / Awesome Oscillator | 11465 | Cross de medii mobile (MACD = EMA12−EMA26; AO = SMA5−SMA34 pe hl2): reparametrizări ale aceluiași mecanism ca M06/M07/M08. Nu se testează variante ale aceleiași familii (ar umfla N fără informație nouă). | duplicat intern (familia MA-cross) |
| je-suis-tm/quant-trading: Shooting Star / candlestick | 11465 | Pattern de lumânare fără mecanism economic declarabil. | respins la minare |
| je-suis-tm/quant-trading: RSI divergence | 11465 | Autorul însuși o abandonează ('bs'); divergențele nu au definiție cauzală fără parametri aleși. | respins la minare |
| je-suis-tm/quant-trading: Pair trading / Oil Money / Options Straddle / VIX / Monte Carlo | 11465 | Alt instrument sau structură (opțiuni, perechi macro, date non-crypto). | nu se aplică |
| sofus-nl/swing-trading-strategies: 04 RSI pullback / 23 Trend pullback | 28 | Pullback la medie în trend = mecanismul PB2/PB2b (deja testat). 23 depinde și de RS rank pe univers de acțiuni. | duplicat (PB2/PB2b) |
| sofus-nl/swing-trading-strategies: 18 ROC breakout / 07 / 11 / 12 / 15 / 20 | 28 | Breakout/momentum de acțiuni cu RS rank cross-sectional, gap-uri la earnings etc.: neexprimabile pe 12 cripto; breakout-ul simplu e M01/M02/PB6. | respins la minare |
| Co-Messi/HyperData-Terminal, SpiralDevelopment/crypto-hft-data (lichidări/flow) | 78 | Strategii pe lichidări/flow cer istoric de lichidări/order flow indisponibil verificabil (PB7 rămâne blocat pe date). Nu se aproximează cu proxy inventat. | blocat pe date |
| Căutare 'squeeze' / TTM (topic squeeze-momentum, stars>10) | 0 | Niciun repo peste prag găsit. Oricum, comprimare->expansiune de volatilitate = mecanismul PB4 (respins). | duplicat (PB4) |

## Note

- Contorul N include doar ipotezele efectiv declarate (M01–M16); cele respinse/blocate/duplicate nu intră în contor (motiv scris mai sus).
- Timeframe 1m: cost_R taker median 0,67 (docs/search/cost-probe.json) => structural dezavantajat, netestat; varianta maker cere simulare de fill de limit, neimplementată — se declară, nu se aproximează. 5m: cost_R median 0,18 (sub pragul 0,35) => Strategy001 testată fidel la 5m (M17); Strategy002–005 respinse pentru praguri tunate, nu pentru cost.
- Regulile s-au extras din cod/README citit local (clonă publică read-only); nu s-a copiat cod. Parametrii tunați (ex. k=0,6 la Williams în SC4RECOIN, N=5 la Dual Thrust în je-suis-tm) s-au înlocuit cu valori canonice declarate.
- Stelele/fork-urile/licențele sunt cele raportate de GitHub Search API la 2026-12-14. Repo-uri cu citirea codului: freqtrade-strategies, quant-trading, supertrend-crypto-bot, crypto-trend-following, simple-crypto-breakout-strategy, supertrend-trading, swing-trading-strategies, turtle-trading-python, plus README-urile celorlalte clonate. Triaj doar pe descriere: NostalgiaForInfinity, OctoBot, binance-trading-bot, opentrader, martin-binance.
- Corecție de registru: versiunea 1 (commit anterior) afirma că 5m e structural dezavantajat; sonda de cost, rulată după acel commit și înainte de orice rulare pe semnale, a infirmat afirmația (5m = 0,18). M17 (Strategy001 la 5m) s-a adăugat în registru ÎNAINTE de orice rulare a vreunei strategii pe date reale; contorul devine 21 → 38.


---

## Lotul 2 — MSS + retragere (14 decembrie 2026)

Contor: 62 → 64. Sursă: video 100XClub (MSS1) + rafinarea lui Mihai (MSS2). Reguli înghețate mai jos; detaliile complete în `registry.json`.

### MSS1 — MSS după retragere 50% (video): picior 4h, MSS 15m

- **Mecanism:** Reversare după retragere în discount: după un picior impulsiv, retragerea spre echilibru (50%) sau în zona Fibonacci 0,68–0,70 epuizează vânzătorii târzii; schimbarea de structură pe timeframe mic (spargerea ultimului swing opus) marchează preluarea controlului de către cumpărători. Plătesc cei care vând retragerea până la capăt și cei care intră contra mișcării după confirmare.
- **Reguli:** Atingere zonă: low 15m ≤ maxim_picior − 0,50×înălțime. Context 4h: picior = pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmarea maximului; piciorul e cunoscut abia la închiderea barei 4h de confirmare. Retragerea se urmărește pe 15m de la bara 4h a maximului. MSS (15m): primul close peste ultimul pivot high 15m confirmat (k=2) format după minimul retragerii. Entry: open-ul barei 15m următoare (taker). Stop structural: minimul retragerii − 0,1×ATR14(15m). TP: maximul piciorului 4h. Time-stop 288 bare 15m (3 zile). Invalidare: close 15m sub originea piciorului (pivot low). Expirare: 288 bare 15m de la închiderea barei 4h de confirmare fără MSS. Un setup per picior; un picior nou înlocuiește setup-ul neexecutat. Oglindă pentru short. Semnalele de setup mort (invalid/expirat/înlocuit) se loghează cu motiv, fără trade.
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.

### MSS2 — MSS din zona Fibonacci 0,68–0,70 (Mihai): picior 4h, MSS 15m

- **Mecanism:** Reversare după retragere în discount: după un picior impulsiv, retragerea spre echilibru (50%) sau în zona Fibonacci 0,68–0,70 epuizează vânzătorii târzii; schimbarea de structură pe timeframe mic (spargerea ultimului swing opus) marchează preluarea controlului de către cumpărători. Plătesc cei care vând retragerea până la capăt și cei care intră contra mișcării după confirmare.
- **Reguli:** Atingere zonă: low 15m ≤ maxim_picior − 0,68×înălțime (intrarea în zona 0,68–0,70). Context 4h: picior = pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmarea maximului; piciorul e cunoscut abia la închiderea barei 4h de confirmare. Retragerea se urmărește pe 15m de la bara 4h a maximului. MSS (15m): primul close peste ultimul pivot high 15m confirmat (k=2) format după minimul retragerii. Entry: open-ul barei 15m următoare (taker). Stop structural: minimul retragerii − 0,1×ATR14(15m). TP: maximul piciorului 4h. Time-stop 288 bare 15m (3 zile). Invalidare: close 15m sub originea piciorului (pivot low). Expirare: 288 bare 15m de la închiderea barei 4h de confirmare fără MSS. Un setup per picior; un picior nou înlocuiește setup-ul neexecutat. Oglindă pentru short. Semnalele de setup mort (invalid/expirat/înlocuit) se loghează cu motiv, fără trade.
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.



---

## Lotul 3 — MSS + retragere (14 decembrie 2026)

Contor: 64 → 65. Reguli înghețate mai jos; detaliile complete în `registry.json`.

### MSS3 — MSS pe 1h din zona Fibonacci 0,68–0,70: picior 4h, MSS 1h

- **Mecanism:** Același mecanism ca MSS2 (retragere adâncă în picior 4h + schimbare de structură), dar MSS-ul pe 1h filtrează zgomotul de 15m: o schimbare de structură pe 1h cere deplasare reală, nu un wick. Contrapartea: cei care vând retragerea în continuare și sunt forțați să acopere la reluarea piciorului.
- **Reguli:** Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare; piciorul e cunoscut abia la închiderea barei 4h de confirmare. Retragere urmărită pe 1h de la bara 4h a extremului: zona atinsă când low1h ≤ extrem − 0,68×înălțime. MSS (1h): primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii. Entry: open-ul barei 1h următoare (taker). Stop: minimul retragerii − 0,1×ATR14(1h). Țintă: extremul piciorului 4h. Time-stop: 72 bare 1h (3 zile). Invalidare: close 1h sub originea piciorului. Expirare: 72 bare 1h de la confirmarea piciorului fără MSS. Un setup per picior; picior nou înlocuiește setup-ul neumplut. Oglindă pentru short. Setup-urile moarte sunt jurnalizate cu motiv, fără trade. Singura diferență față de MSS2: timeframe-ul de trigger/entry (1h vs 15m).
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.



---

## Lotul 4 — MSS + retragere (14 decembrie 2026)

Contor: 65 → 66. Reguli înghețate mai jos; detaliile complete în `registry.json`.

### MSS4 — MSS pe 4h din zona Fibonacci 0,68–0,70: picior 4h, MSS 4h

- **Mecanism:** Același mecanism ca MSS2/MSS3, dar MSS-ul pe 4h: structura se schimbă pe același timeframe cu piciorul, deci semnalul cere deplasare instituțională, nu zgomot. Contrapartea: vânzătorii retragerii forțați să acopere la reluarea piciorului. Treapta 15m→1h a mișcat brutul de la −0,02R la 0,00R; 4h testează dacă scara continuă peste zero.
- **Reguli:** Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare; piciorul e cunoscut abia la închiderea barei 4h de confirmare. Retragere urmărită pe 4h de la bara extremului: zona atinsă când low4h ≤ extrem − 0,68×înălțime. MSS (4h): primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii. Entry: open-ul barei 4h următoare (taker). Stop: minimul retragerii − 0,1×ATR14(4h). Țintă: extremul piciorului. Time-stop: 18 bare 4h (3 zile). Invalidare: close 4h sub originea piciorului. Expirare: 18 bare 4h de la confirmarea piciorului fără MSS. Un setup per picior; picior nou înlocuiește setup-ul neumplut. Oglindă pentru short. Setup-urile moarte sunt jurnalizate cu motiv, fără trade. Singura diferență față de MSS3: timeframe-ul de trigger/entry (4h vs 1h).
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.



---

## Lotul 5 — MSS + retragere (14 decembrie 2026)

Contor: 66 → 69. Reguli înghețate mai jos; detaliile complete în `registry.json`.

### MSS-L15 — MSS 15m + intrare limit la 0,786 (armare 0,786)

- **Mecanism:** Retragerea adâncă la 0,786 dintr-un picior 4h e zona unde cumpărătorii agresivi ai piciorului își apără pozițiile; MSS-ul confirmă că structura s-a întors, iar intrarea limit la 0,786 cumpără retestul zonei la prețul ei, nu la prețul confirmat (mai scump). Contrapartea: cei care au vândut retragerea și acoperă la reluarea piciorului. Geometrie: țintă la ~3,7R față de stopul dincolo de origine.
- **Reguli:** Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare; piciorul e cunoscut abia la închiderea barei 4h de confirmare. Armare: retragerea pe timeframe-ul de trigger atinge 0,786 din picior. MSS: primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii — declanșează setup-ul, NU intrarea. Intrare: ordin limit la nivelul 0,786, umplut doar când prețul se întoarce la nivel (trecere strictă; marketable dacă open-ul e dincolo). Timpul nu contează: limitul rămâne valabil până la umplere, invalidare (close dincolo de originea piciorului) sau înlocuire de un setup nou. Stop: originea piciorului − 0,1×ATR14(trigger) (dincolo de origine). Țintă: extremul piciorului. Fără time-stop: ieșire doar la TP sau stop. Costuri maker (intrare limit + TP limit la fee maker; stop taker + slippage). Oglindă pentru short. Setup-urile moarte și limitele neumplute sunt jurnalizate cu motiv, fără trade.
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.

### MSS-L1H — MSS 1h + intrare limit la 0,786 (armare 0,786)

- **Mecanism:** Retragerea adâncă la 0,786 dintr-un picior 4h e zona unde cumpărătorii agresivi ai piciorului își apără pozițiile; MSS-ul confirmă că structura s-a întors, iar intrarea limit la 0,786 cumpără retestul zonei la prețul ei, nu la prețul confirmat (mai scump). Contrapartea: cei care au vândut retragerea și acoperă la reluarea piciorului. Geometrie: țintă la ~3,7R față de stopul dincolo de origine.
- **Reguli:** Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare; piciorul e cunoscut abia la închiderea barei 4h de confirmare. Armare: retragerea pe timeframe-ul de trigger atinge 0,786 din picior. MSS: primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii — declanșează setup-ul, NU intrarea. Intrare: ordin limit la nivelul 0,786, umplut doar când prețul se întoarce la nivel (trecere strictă; marketable dacă open-ul e dincolo). Timpul nu contează: limitul rămâne valabil până la umplere, invalidare (close dincolo de originea piciorului) sau înlocuire de un setup nou. Stop: originea piciorului − 0,1×ATR14(trigger) (dincolo de origine). Țintă: extremul piciorului. Fără time-stop: ieșire doar la TP sau stop. Costuri maker (intrare limit + TP limit la fee maker; stop taker + slippage). Oglindă pentru short. Setup-urile moarte și limitele neumplute sunt jurnalizate cu motiv, fără trade.
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.

### MSS-L4H — MSS 4h + intrare limit la 0,786 (armare 0,786)

- **Mecanism:** Retragerea adâncă la 0,786 dintr-un picior 4h e zona unde cumpărătorii agresivi ai piciorului își apără pozițiile; MSS-ul confirmă că structura s-a întors, iar intrarea limit la 0,786 cumpără retestul zonei la prețul ei, nu la prețul confirmat (mai scump). Contrapartea: cei care au vândut retragerea și acoperă la reluarea piciorului. Geometrie: țintă la ~3,7R față de stopul dincolo de origine.
- **Reguli:** Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare; piciorul e cunoscut abia la închiderea barei 4h de confirmare. Armare: retragerea pe timeframe-ul de trigger atinge 0,786 din picior. MSS: primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii — declanșează setup-ul, NU intrarea. Intrare: ordin limit la nivelul 0,786, umplut doar când prețul se întoarce la nivel (trecere strictă; marketable dacă open-ul e dincolo). Timpul nu contează: limitul rămâne valabil până la umplere, invalidare (close dincolo de originea piciorului) sau înlocuire de un setup nou. Stop: originea piciorului − 0,1×ATR14(trigger) (dincolo de origine). Țintă: extremul piciorului. Fără time-stop: ieșire doar la TP sau stop. Costuri maker (intrare limit + TP limit la fee maker; stop taker + slippage). Oglindă pentru short. Setup-urile moarte și limitele neumplute sunt jurnalizate cu motiv, fără trade.
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.



---

## Lotul 6 — MSS + retragere (14 decembrie 2026)

Contor: 69 → 72. Reguli înghețate mai jos; detaliile complete în `registry.json`.

### DCA-15 — DCA Fibonacci 15m: MSS + scară 0,5/0,618/0,786 (1/2/3)

- **Mecanism:** Aceeași zonă ca lotul 5, dar intrarea e distribuită pe scară: prețul mediu de intrare se îmbunătățește pe măsură ce retragerea se adâncește spre 0,786, unde unitățile sunt cele mai multe. Contrapartea: vânzătorii retragerii forțați să acopere la reluarea piciorului. Scara cumpără mai mult exact unde geometria e mai bună (aproape de stop, departe de țintă).
- **Reguli:** Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare. Armare: retragerea pe timeframe-ul de trigger atinge 0,786. MSS: primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii — declanșează scara, NU intră. Scară: limit la 0,5 (1 unitate), 0,618 (2 unități), 0,786 (3 unități); fiecare nivel se umple o dată când prețul se întoarce prin el (trecere strictă; marketable dacă open-ul e dincolo). Timpul nu contează: scara rămâne valabilă până la TP, stop, invalidare (close dincolo de originea piciorului → ieșire la open-ul următor pentru unitățile umplute, restul anulate) sau înlocuire de un setup nou. Stop comun: originea piciorului − 0,1×ATR14(trigger). Țintă comună: extremul piciorului. Fără time-stop. R = medie ponderată pe risc (Σ w·risc·R / Σ w·risc); costuri maker per umplere (TP maker; stop taker + slippage). Ordine conservatoare pe bară: TP iese fără umpleri noi; umplerile barei se iau înaintea stopului. Oglindă pentru short. Scările fără nicio umplere sunt jurnalizate, fără trade.
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.

### DCA-1H — DCA Fibonacci 1h: MSS + scară 0,5/0,618/0,786 (1/2/3)

- **Mecanism:** Aceeași zonă ca lotul 5, dar intrarea e distribuită pe scară: prețul mediu de intrare se îmbunătățește pe măsură ce retragerea se adâncește spre 0,786, unde unitățile sunt cele mai multe. Contrapartea: vânzătorii retragerii forțați să acopere la reluarea piciorului. Scara cumpără mai mult exact unde geometria e mai bună (aproape de stop, departe de țintă).
- **Reguli:** Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare. Armare: retragerea pe timeframe-ul de trigger atinge 0,786. MSS: primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii — declanșează scara, NU intră. Scară: limit la 0,5 (1 unitate), 0,618 (2 unități), 0,786 (3 unități); fiecare nivel se umple o dată când prețul se întoarce prin el (trecere strictă; marketable dacă open-ul e dincolo). Timpul nu contează: scara rămâne valabilă până la TP, stop, invalidare (close dincolo de originea piciorului → ieșire la open-ul următor pentru unitățile umplute, restul anulate) sau înlocuire de un setup nou. Stop comun: originea piciorului − 0,1×ATR14(trigger). Țintă comună: extremul piciorului. Fără time-stop. R = medie ponderată pe risc (Σ w·risc·R / Σ w·risc); costuri maker per umplere (TP maker; stop taker + slippage). Ordine conservatoare pe bară: TP iese fără umpleri noi; umplerile barei se iau înaintea stopului. Oglindă pentru short. Scările fără nicio umplere sunt jurnalizate, fără trade.
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.

### DCA-4H — DCA Fibonacci 4h: MSS + scară 0,5/0,618/0,786 (1/2/3)

- **Mecanism:** Aceeași zonă ca lotul 5, dar intrarea e distribuită pe scară: prețul mediu de intrare se îmbunătățește pe măsură ce retragerea se adâncește spre 0,786, unde unitățile sunt cele mai multe. Contrapartea: vânzătorii retragerii forțați să acopere la reluarea piciorului. Scara cumpără mai mult exact unde geometria e mai bună (aproape de stop, departe de țintă).
- **Reguli:** Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare. Armare: retragerea pe timeframe-ul de trigger atinge 0,786. MSS: primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii — declanșează scara, NU intră. Scară: limit la 0,5 (1 unitate), 0,618 (2 unități), 0,786 (3 unități); fiecare nivel se umple o dată când prețul se întoarce prin el (trecere strictă; marketable dacă open-ul e dincolo). Timpul nu contează: scara rămâne valabilă până la TP, stop, invalidare (close dincolo de originea piciorului → ieșire la open-ul următor pentru unitățile umplute, restul anulate) sau înlocuire de un setup nou. Stop comun: originea piciorului − 0,1×ATR14(trigger). Țintă comună: extremul piciorului. Fără time-stop. R = medie ponderată pe risc (Σ w·risc·R / Σ w·risc); costuri maker per umplere (TP maker; stop taker + slippage). Ordine conservatoare pe bară: TP iese fără umpleri noi; umplerile barei se iau înaintea stopului. Oglindă pentru short. Scările fără nicio umplere sunt jurnalizate, fără trade.
- **Costuri:** taker (0,05% + 0,02% slippage per leg), stop structural, poartă cost_R > 0,25.



---

## Lotul 7 — Confluență PB6 × DCA-1H (16 decembrie 2026)

Contor: 72 → 75. Reguli înghețate mai jos; detaliile complete în `registry.json`.

- **Comparație decisivă:** Raportul compară fiecare variantă consumată cu DCA-1H singur pe ACELEAȘI fold-uri OOS: expectancy/trade, ΣR total, R/lună, maxDD, n, rata armărilor suprimate de poartă. Îmbunătățire reală = expectancy peste DCA-1H fără prăbușirea ΣR/lună; media mai mare cu ΣR/lună mult mai mic = filtru care taie ocazii, raportat ca atare. Câștigătorul intră doar într-un lane exploratoriu nou, separat (jurnal propriu, sizing 0), la decizia lui Mihai; nu se amestecă în verdictul DCA1H. Nicio cifră nu justifică bani reali.

### CF1 — Confluență de stare: DCA-1H doar cu poziție PB6 deschisă în aceeași direcție

- **Mecanism:** Scara DCA-1H câștigă când retragerea Fibonacci după MSS reia direcția piciorului și pierde când „schimbarea de structură” e zgomot într-un regim fără direcție persistentă. Starea PB6 (breakout Donchian 20/10 pe 4h + filtru EMA200) marchează regimuri direcționale persistente: acolo retragerile sunt cumpărate/vândute de participanți care se repoziționează lent (herding, ajustare graduală), iar contra-trendul plătește. În afara regimurilor, aceleași retrageri sunt zgomot de range, unde nimeni nu plătește sistematic — acolo poarta trebuie să taie. Contra-ipoteză declarată: PB6 e respins formal; poarta poate doar selecta regimurile în care DCA merge oricum, fără edge adăugat — de aceea comparația cu DCA-1H singur pe aceleași fold-uri e decisivă.
- **Reguli:** CF1 — poartă de stare: armarea contează doar dacă PB6 are o poziție deschisă în aceeași direcție, pe același simbol, la T. Poziția PB6: interval [entry_ts, exit_ts); entry_ts = open-ul 4h de după semnal (inclusiv entry exact la T); exit_ts = ieșirea ei — stop intrabar: închiderea barei 4h în care stopul e atins (momentul în care bara închisă îl face cunoscut), canal invers: open-ul barei următoare; poziție încă deschisă la capătul datelor: deschisă la orice T din date. DCA-1H identic cu lotul 6 (`mss_retrace`, ladder786): context 4h pivot k=3, trigger 1h pivot k=2, picior minim 1,0×ATR, armare la MSS, scară limit maker 0,5/0,618/0,786 (1/2/3), stop dincolo de origine ∓0,1×ATR, țintă extremul piciorului, SUPERSEDED/INVALID ca în lotul 6, fără expirare/time-stop; costuri maker, poartă cost 0,25, stop minim 0,15%, o poziție per simbol. PB6 = regulile înghețate (`backtests.pb6.signals.detect` + `backtests.pb6.sim.process`, varianta main: canale 20/10, EMA200, stop 2×ATR, ieșire canal invers la open-ul următor, stop intrabar prioritar); PB6 nu tranzacționează, doar dă starea. T = close-ul barei 1h de MSS; starea PB6 la T folosește doar bare 4h închise la sau înainte de T (bara care se închide exact la T contează). Poarta se aplică la evenimentul de armare, înaintea logicii de poziție: armarea respinsă e jurnalizată `confluence_gate`, nu înființează scară, nu blochează poziția și nu înlocuiește (SUPERSEDED) o scară vie. Setup-urile moarte (fără MSS) nu sunt armări, nu trec prin poartă, comportament ca în lotul 6. Restul porților neschimbate.
- **Costuri:** maker (fee 0,02%/leg presupus, slippage 0,02% doar pe leg-urile market), stop structural, poartă cost_R > 0,25.

### CF2 — Confluență de eveniment 24h: DCA-1H doar după breakout PB6 (ema_ok) în aceeași direcție

- **Mecanism:** Scara DCA-1H câștigă când retragerea Fibonacci după MSS reia direcția piciorului și pierde când „schimbarea de structură” e zgomot într-un regim fără direcție persistentă. Starea PB6 (breakout Donchian 20/10 pe 4h + filtru EMA200) marchează regimuri direcționale persistente: acolo retragerile sunt cumpărate/vândute de participanți care se repoziționează lent (herding, ajustare graduală), iar contra-trendul plătește. În afara regimurilor, aceleași retrageri sunt zgomot de range, unde nimeni nu plătește sistematic — acolo poarta trebuie să taie. Contra-ipoteză declarată: PB6 e respins formal; poarta poate doar selecta regimurile în care DCA merge oricum, fără edge adăugat — de aceea comparația cu DCA-1H singur pe aceleași fold-uri e decisivă.
- **Reguli:** CF2 — poartă de eveniment, 24h: armarea contează doar dacă un eveniment brut de breakout PB6 care trece filtrul EMA200 (`ema_ok` din `detect`, indiferent dacă PB6 avea deja poziție) în aceeași direcție și pe același simbol s-a închis în (T − 24h, T] (ultimele 6 bare 4h închise, inclusiv cea care se închide exact la T). DCA-1H identic cu lotul 6 (`mss_retrace`, ladder786): context 4h pivot k=3, trigger 1h pivot k=2, picior minim 1,0×ATR, armare la MSS, scară limit maker 0,5/0,618/0,786 (1/2/3), stop dincolo de origine ∓0,1×ATR, țintă extremul piciorului, SUPERSEDED/INVALID ca în lotul 6, fără expirare/time-stop; costuri maker, poartă cost 0,25, stop minim 0,15%, o poziție per simbol. PB6 = regulile înghețate (`backtests.pb6.signals.detect` + `backtests.pb6.sim.process`, varianta main: canale 20/10, EMA200, stop 2×ATR, ieșire canal invers la open-ul următor, stop intrabar prioritar); PB6 nu tranzacționează, doar dă starea. T = close-ul barei 1h de MSS; starea PB6 la T folosește doar bare 4h închise la sau înainte de T (bara care se închide exact la T contează). Poarta se aplică la evenimentul de armare, înaintea logicii de poziție: armarea respinsă e jurnalizată `confluence_gate`, nu înființează scară, nu blochează poziția și nu înlocuiește (SUPERSEDED) o scară vie. Setup-urile moarte (fără MSS) nu sunt armări, nu trec prin poartă, comportament ca în lotul 6. Restul porților neschimbate.
- **Costuri:** maker (fee 0,02%/leg presupus, slippage 0,02% doar pe leg-urile market), stop structural, poartă cost_R > 0,25.

### CF3 — Confluență de eveniment 7 zile: DCA-1H doar după breakout PB6 (ema_ok) în aceeași direcție

- **Mecanism:** Scara DCA-1H câștigă când retragerea Fibonacci după MSS reia direcția piciorului și pierde când „schimbarea de structură” e zgomot într-un regim fără direcție persistentă. Starea PB6 (breakout Donchian 20/10 pe 4h + filtru EMA200) marchează regimuri direcționale persistente: acolo retragerile sunt cumpărate/vândute de participanți care se repoziționează lent (herding, ajustare graduală), iar contra-trendul plătește. În afara regimurilor, aceleași retrageri sunt zgomot de range, unde nimeni nu plătește sistematic — acolo poarta trebuie să taie. Contra-ipoteză declarată: PB6 e respins formal; poarta poate doar selecta regimurile în care DCA merge oricum, fără edge adăugat — de aceea comparația cu DCA-1H singur pe aceleași fold-uri e decisivă.
- **Reguli:** CF3 — poartă de eveniment, 7 zile: ca CF2, cu fereastra (T − 7 zile, T] (ultimele 42 de bare 4h închise). DCA-1H identic cu lotul 6 (`mss_retrace`, ladder786): context 4h pivot k=3, trigger 1h pivot k=2, picior minim 1,0×ATR, armare la MSS, scară limit maker 0,5/0,618/0,786 (1/2/3), stop dincolo de origine ∓0,1×ATR, țintă extremul piciorului, SUPERSEDED/INVALID ca în lotul 6, fără expirare/time-stop; costuri maker, poartă cost 0,25, stop minim 0,15%, o poziție per simbol. PB6 = regulile înghețate (`backtests.pb6.signals.detect` + `backtests.pb6.sim.process`, varianta main: canale 20/10, EMA200, stop 2×ATR, ieșire canal invers la open-ul următor, stop intrabar prioritar); PB6 nu tranzacționează, doar dă starea. T = close-ul barei 1h de MSS; starea PB6 la T folosește doar bare 4h închise la sau înainte de T (bara care se închide exact la T contează). Poarta se aplică la evenimentul de armare, înaintea logicii de poziție: armarea respinsă e jurnalizată `confluence_gate`, nu înființează scară, nu blochează poziția și nu înlocuiește (SUPERSEDED) o scară vie. Setup-urile moarte (fără MSS) nu sunt armări, nu trec prin poartă, comportament ca în lotul 6. Restul porților neschimbate.
- **Costuri:** maker (fee 0,02%/leg presupus, slippage 0,02% doar pe leg-urile market), stop structural, poartă cost_R > 0,25.



---

## Lotul 8 — Variante de scară DCA: niveluri și ponderi (16 decembrie 2026)

Contor: 75 → 78. Reguli înghețate mai jos; detaliile complete în `registry.json`.

- **Comparație decisivă:** Raportul compară fiecare variantă consumată cu DCA-1H singur pe ACELEAȘI fold-uri OOS: expectancy, ΣR total, R/lună, maxDD, n. O variantă e „mai bună decât DCA-1H” doar dacă expectancy depășește referința ȘI ΣR/lună nu scade sub referință (regula lotului 7); ambele condiții se raportează explicit, pe fold-uri. Câștigătorul formal intră doar într-un lane exploratoriu nou pe hârtie, la decizia separată a lui Mihai; nicio propunere de sizing; nu se amestecă în verdictul DCA1H.

### DW1 — Scară DCA 1h mai puțin adâncă: 0,382/0,5/0,618 (1/2/3), armare 0,618

- **Mecanism:** Același mecanism ca DCA-1H (retragerea Fibonacci după MSS reia direcția piciorului; plătesc vânzătorii retragerii forțați să acopere la reluare). Întrebarea e geometria: unde se distribuie unitățile pe retragere. Scară mai puțin adâncă = mai multe umpleri (armare mai ușoară, umplere mai probabilă), dar preț mediu mai departe de stop; scară mai adâncă / ponderi grele la adâncime = preț mediu mai bun și R mai mare la TP, cu mai puține umpleri. Contrapartea: aceiași vânzători ai retragerii.
- **Reguli:** DW1 — armare: retragerea 1h atinge 0,618 din picior; scară limit 0,382 (1 unitate), 0,5 (2), 0,618 (3). Restul regulilor DCA-1H identice (lotul 6): picior 4h pivot k=3, înălțime ≥ 1,0×ATR14(4h); MSS 1h pivot k=2 după minimul retragerii declanșează scara (nu intră); fiecare nivel se umple o dată la întoarcerea prețului prin el (trecere strictă; marketable dacă open-ul e dincolo); stop comun = originea piciorului ∓0,1×ATR14(1h); țintă comună = extremul piciorului; fără expirare/time-stop; INVALID (close dincolo de origine → ieșire la open-ul următor) și SUPERSEDED (setup nou → close-ul barei) ca în lotul 6; R = medie ponderată pe risc; costuri maker per umplere (TP maker; stop taker + slippage); poartă cost 0,25, stop minim 0,15%, o poziție per simbol. Builder = `mss_retrace` existent, cu `ladder_levels` = scara variantei și `retrace` = cel mai adânc nivel al scării.
- **Costuri:** maker (fee 0,02%/leg presupus, slippage 0,02% doar pe leg-urile market), stop structural, poartă cost_R > 0,25.

### DW2 — Scară DCA 1h cu patru niveluri: 0,5/0,618/0,786/0,886 (1/2/3/4), armare 0,886

- **Mecanism:** Același mecanism ca DCA-1H (retragerea Fibonacci după MSS reia direcția piciorului; plătesc vânzătorii retragerii forțați să acopere la reluare). Întrebarea e geometria: unde se distribuie unitățile pe retragere. Scară mai puțin adâncă = mai multe umpleri (armare mai ușoară, umplere mai probabilă), dar preț mediu mai departe de stop; scară mai adâncă / ponderi grele la adâncime = preț mediu mai bun și R mai mare la TP, cu mai puține umpleri. Contrapartea: aceiași vânzători ai retragerii.
- **Reguli:** DW2 — armare: retragerea 1h atinge 0,886 din picior; scară limit 0,5 (1), 0,618 (2), 0,786 (3), 0,886 (4). Restul regulilor DCA-1H identice (lotul 6): picior 4h pivot k=3, înălțime ≥ 1,0×ATR14(4h); MSS 1h pivot k=2 după minimul retragerii declanșează scara (nu intră); fiecare nivel se umple o dată la întoarcerea prețului prin el (trecere strictă; marketable dacă open-ul e dincolo); stop comun = originea piciorului ∓0,1×ATR14(1h); țintă comună = extremul piciorului; fără expirare/time-stop; INVALID (close dincolo de origine → ieșire la open-ul următor) și SUPERSEDED (setup nou → close-ul barei) ca în lotul 6; R = medie ponderată pe risc; costuri maker per umplere (TP maker; stop taker + slippage); poartă cost 0,25, stop minim 0,15%, o poziție per simbol. Builder = `mss_retrace` existent, cu `ladder_levels` = scara variantei și `retrace` = cel mai adânc nivel al scării.
- **Costuri:** maker (fee 0,02%/leg presupus, slippage 0,02% doar pe leg-urile market), stop structural, poartă cost_R > 0,25.

### DW3 — Scară DCA 1h cu ponderi grele la adâncime: 0,5/0,618/0,786 (1/2/5), armare 0,786

- **Mecanism:** Același mecanism ca DCA-1H (retragerea Fibonacci după MSS reia direcția piciorului; plătesc vânzătorii retragerii forțați să acopere la reluare). Întrebarea e geometria: unde se distribuie unitățile pe retragere. Scară mai puțin adâncă = mai multe umpleri (armare mai ușoară, umplere mai probabilă), dar preț mediu mai departe de stop; scară mai adâncă / ponderi grele la adâncime = preț mediu mai bun și R mai mare la TP, cu mai puține umpleri. Contrapartea: aceiași vânzători ai retragerii.
- **Reguli:** DW3 — armare: retragerea 1h atinge 0,786 din picior (ca DCA-1H); scară limit 0,5 (1), 0,618 (2), 0,786 (5). Restul regulilor DCA-1H identice (lotul 6): picior 4h pivot k=3, înălțime ≥ 1,0×ATR14(4h); MSS 1h pivot k=2 după minimul retragerii declanșează scara (nu intră); fiecare nivel se umple o dată la întoarcerea prețului prin el (trecere strictă; marketable dacă open-ul e dincolo); stop comun = originea piciorului ∓0,1×ATR14(1h); țintă comună = extremul piciorului; fără expirare/time-stop; INVALID (close dincolo de origine → ieșire la open-ul următor) și SUPERSEDED (setup nou → close-ul barei) ca în lotul 6; R = medie ponderată pe risc; costuri maker per umplere (TP maker; stop taker + slippage); poartă cost 0,25, stop minim 0,15%, o poziție per simbol. Builder = `mss_retrace` existent, cu `ladder_levels` = scara variantei și `retrace` = cel mai adânc nivel al scării.
- **Costuri:** maker (fee 0,02%/leg presupus, slippage 0,02% doar pe leg-urile market), stop structural, poartă cost_R > 0,25.

