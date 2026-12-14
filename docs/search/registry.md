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
