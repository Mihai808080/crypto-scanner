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

