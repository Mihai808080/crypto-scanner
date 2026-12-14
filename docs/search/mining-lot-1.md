# Minare de strategii publice GitHub — lot 1 (raport de minare)

Data: 14 decembrie 2026. Brief: `docs/briefs/SEARCH-public-mining.md` (în cadrul `SEARCH-program.md`).
Acest document descrie DOAR minarea (ce e popular, ce s-a citit, ce s-a extras, ce s-a respins). Testarea e în
`docs/search/results/lot-1.md`. Registrul de ipoteze (`docs/search/registry.md|json`) e comis înainte de orice rulare pe datele noastre.

## 1. Ce e popular pe GitHub (cifre din GitHub Search API, 2026-12-14)

Popularitatea e semnal de DESCOPERIRE, nu de adevăr. Pe familii (căutări sortate după stele, vezi §2):

| familie | cele mai stelate | observație |
|---|---|---|
| platforme/framework-uri de trading | QuantDinger 14.372★, StockSharp 11.251★, jesse 8.908★, OctoBot 7.049★, Superalgos 5.853★ | nu sunt strategii; stelele vin din platformă, nu din vreo regulă |
| colecții de strategii | je-suis-tm/quant-trading 11.465★, freqtrade-strategies 5.721★, NostalgiaForInfinity 3.574★ | singurele surse cu reguli multiple extractibile |
| grid / DCA / martingale | OctoBot 7.049★, binance-trading-bot 5.640★, opentrader 2.978★, binance_grid_trader 995★ | cea mai mare masă de stele între „strategii"; fără stop per poziție → respinse din oficiu |
| trend (Donchian/Turtle, Supertrend) | supertrend-crypto-bot 413★, crypto-bot (Donchian, arhivat) 104★, turtle-trading-python 50★ | reguli simple, stele puține |
| momentum / MA-cross | crypto-trend-following 35★, swing-trading-strategies 28★ | idem |
| mean reversion (RSI/Bollinger/VWAP) | în afara colecțiilor, <100★ | conținutul stă în quant-trading și freqtrade |
| funding / crowding | godzilla-foundation 401★ (platformă C++), funding-rate-arbitrage 315★ | arbitraj delta-neutru, nu direcțional |
| lichidări / flow | max. 78★ | date indisponibile verificabil |
| breakout de sesiune / zi | simple-crypto-breakout-strategy 28★, orb15 18★ | puține |

Concluzie factuală: stelele se adună în platforme și boturi grid; regulile simple (cele testabile) stau în
repo-uri cu 28–413★ sau în două colecții mari. Nu există corelație observabilă între stele și calitatea regulii.

## 2. Căutări executate (GitHub Search API, `sort=stars`)

Interogări pe familii: donchian; turtle-trading; supertrend; trend-following crypto; momentum-strategy crypto; mean-reversion crypto;
rsi-strategy; bollinger-bands trading; vwap trading strategy; squeeze-momentum; funding-rate crypto; grid-trading; opening-range-breakout;
liquidation crypto trading; trading-strategies crypto; backtesting crypto strategies; jesse-ai strategies; freqtrade strategies.
Interogările multi-cuvânt cu prag de stele au întors adesea zero rezultate (API-ul cere toți termenii în nume/descriere/topic), așa că
s-au refăcut cu topicuri scurte. Squeeze: niciun repo peste prag.

## 3. Repo-uri examinate (≈25 triate; 17 clonate read-only — cod citit la 8, README la restul; nu s-a copiat cod)

| repo | ★ | fork-uri | ultima actualizare | limbaj | licență | rezultat |
|---|---|---|---|---|---|---|
| je-suis-tm/quant-trading | 11.465 | 1.995 | 2026-06-20 | Python | Apache-2.0 | M09 (SAR), M11 (Dual Thrust), M12 (London breakout), M14, M15; rest respins/duplicat |
| freqtrade/freqtrade-strategies | 5.721 | 1.469 | 2026-12-05 | Python | GPL-3.0 | M03/M04 (Supertrend), M05 (HLHB), M06/M17 (Strategy001), M14/M15; Strategy002–005/BinHV45 respinse (5m/1m, praguri tunate) |
| hackingthemarkets/supertrend-crypto-bot | 413 | 170 | 2023-01-17 | Python | fără | M03/M04 (Supertrend 7×3 pe 1m în repo → canonic 10×3 pe 4h/1h) |
| nateemma/strategies | 445 | 112 | 2026-10-27 | Python | GPL-3.0 | respins (rețele neuronale; autorul: neprofitabil) |
| aoki-h-jp/funding-rate-arbitrage | 315 | 69 | 2023-11-05 | Python | MIT | blocat pe date |
| kuncle/supertrend-trading | 75 | 4 | 2025-12-22 | Python | MIT | M03/M04 (nucleu); partea OI blocată |
| ysdede/jesse_strategies | 72 | 18 | 2022-06-06 | Python | CC0-1.0 | respins (Optuna) |
| pplonski/turtle-trading-python | 50 | 20 | 2020-02-04 | Python | MIT | M01/M02 |
| jironghuang/fundingrate | 40 | 10 | 2024-06-09 | Python | MIT | nu e strategie |
| OctopusTakopi/crypto-trend-following | 35 | 13 | 2026-08-01 | Python | MIT | M08 |
| sofus-nl/swing-trading-strategies | 28 | 11 | 2026-05-24 | — | MIT | M01/M02, M07, M10, M13, M16; restul respins/duplicat |
| SC4RECOIN/simple-crypto-breakout-strategy | 28 | 6 | 2023-09-13 | Go | fără | M11 (Williams) |
| notaconduit/Statistical-Arbitrage-in-Cryptocurrencies | 27 | 9 | 2024-08-25 | Python | MIT | amânat (perechi) |
| jefrnc/strategy-orb15-momentum | 18 | 1 | 2026-08-11 | Python | NOASSERTION | respins (acțiuni US) |
| jnidzwetzki/crypto-bot | 104 | 45 | 2024-03-02 | Java | Apache-2.0 | duplicat PB6/M01 (arhivat) |
| 51bitquant/binance_grid_trader | 995 | 296 | 2026-06-07 | Python | MIT | grid → oficiu |
| iterativv/NostalgiaForInfinity | 3.574 | 769 | 2026-12-14 | Python | GPL-3.0 | triaj pe descriere; respins (sute de parametri tunați) |
| Drakkar-Software/OctoBot | 7.049 | 1.342 | 2026-12-12 | Python | GPL-3.0 | triaj; grid/DCA → oficiu |
| chrisleekr/binance-trading-bot | 5.640 | 1.171 | 2026-12-14 | TypeScript | Apache-2.0 | triaj; grid → oficiu |
| Open-Trader/opentrader | 2.978 | 367 | 2025-06-29 | TypeScript | Apache-2.0 | triaj; grid/DCA → oficiu |
| DogsTailFarmer/martin-binance | 232 | 58 | 2026-12-07 | Python | MIT | triaj; martingale → oficiu |
| Co-Messi/HyperData-Terminal / SpiralDevelopment/crypto-hft-data | 40 / 78 | 5 / 23 | 2026-10-28 / 2020-07-23 | Python | Apache-2.0 / MIT | blocat pe date (lichidări/flow) |

Licențe: toate regulile sunt reimplementate de la zero; GPL-3.0 (freqtrade, NFI) nu impune nimic ideilor, iar codul nu a fost copiat.
Respingerile cu motiv complet sunt în `registry.md` §„Respinse / blocate".

## 4. Reguli extrase → ipoteze în registru (N_lot = 17)

Contor cumulativ de variante: **21 → 38**. Parametrii tunați din repo-uri NU s-au preluat (ex. k=0,6 la Williams, N=5 la Dual Thrust,
RSI<28/MFI<16 la freqtrade); s-au folosit valori canonice declarate în registru.

| id | ipoteză | tf | familie | surse |
|---|---|---|---|---|
| M01 | turtle_1d_20_10 | 1d | trend/Donchian | turtle-trading-python, swing-trading-strategies |
| M02 | turtle_1d_55_20 | 1d | trend/Donchian | swing-trading-strategies, turtle-trading-python |
| M03 | supertrend_4h_10_3 | 4h | trend/Supertrend | supertrend-crypto-bot, supertrend-trading, freqtrade-strategies |
| M04 | supertrend_1h_10_3 | 1h | trend/Supertrend | freqtrade-strategies, supertrend-crypto-bot |
| M05 | hlhb_4h | 4h | trend/momentum-confluență | freqtrade-strategies |
| M06 | ema2050_ha_1h | 1h | trend/MA-cross | freqtrade-strategies |
| M07 | ema921_adx_4h | 4h | trend/MA-cross | swing-trading-strategies |
| M08 | ewma_16_48_1d | 1d | momentum/time-series | crypto-trend-following |
| M09 | psar_4h | 4h | trend/SAR | quant-trading |
| M10 | adx_di_trend_4h | 4h | trend/ADX | swing-trading-strategies |
| M11 | prevday_breakout_1h | 1h | sesiuni/breakout-zi | simple-crypto-breakout-strategy, quant-trading |
| M12 | asia_range_london_breakout_1h | 1h | sesiuni/Londra | quant-trading |
| M13 | connors_rsi2_1d | 1d | mean-reversion/RSI | swing-trading-strategies, quant-trading |
| M14 | rsi14_reentry_4h | 4h | mean-reversion/RSI | quant-trading, freqtrade-strategies |
| M15 | bb_reentry_4h | 4h | mean-reversion/Bollinger | freqtrade-strategies, quant-trading |
| M16 | vwap_reclaim_1h | 1h | mean-reversion/VWAP | swing-trading-strategies |
| M17 | ema2050_ha_5m | 5m | trend/MA-cross | freqtrade-strategies |

Deduplicare față de PB1–PB6, PB2b, PB1X: PB1/PB1X = SFP (sweep+reclaim); PB2/PB2b = pullback SMC în trend; PB3 = range cu sweep; PB4 = compresie→expansiune;
PB5 = funding extrem; PB6 = Donchian 20/10 pe 4h (+EMA200, +55/20). Consecințe: pullback-in-trend (sofus 04/23) = PB2 → duplicat; squeeze/TTM = PB4 → duplicat;
funding direcțional = PB5 → duplicat; Donchian pe 4h = PB6 (M01/M02 sunt pe 1d, cerut explicit de SEARCH-program); MACD/AO = MA-cross → un singur reprezentant per mecanism (M06/M07/M08).

## 5. Ce NU s-a rulat și de ce (fapte)

- **1m (freqtrade BinHV45, supertrend-crypto-bot în forma sa originală):** cost_R taker median = 0,67 la 1m (98% din bare peste poarta de 0,25R) —
  structural dezavantajat (prag 0,35), netestat. Sonda: `docs/search/cost-probe.json` (cost_R median la stop 2×ATR14: 1m 0,67; 5m 0,18; 15m 0,11; 1h 0,05; 4h 0,03; 1d 0,01).
  Varianta maker cere simulare de fill de limit, neimplementată: se declară, nu se aproximează.
- **5m:** NU e exclus de cost (0,18). Strategy001 se testează fidel la 5m (M17). Strategy002–005 sunt respinse pentru parametri tunați (hyperopt), nu pentru cost.
- **Corecție de registru (transparență):** prima versiune a registrului (commit anterior) afirma greșit că 5m e structural dezavantajat; sonda a infirmat afirmația și M17 s-a adăugat
  înainte de orice rulare a vreunei strategii pe date reale (contor 21 → 38).
- **Grid/DCA/martingale:** respinse din oficiu (fără stop per poziție).
- **Funding arbitrage, lichidări, open interest:** blocate pe date (funding MEXC doar din 2025-06; fapi 451; fără istoric de lichidări/OI).
- **Pairs/stat-arb:** necesită harness cu două picioare (lot 2).

## 6. Procedură (ordinea în timp, verificabilă în istoricul git)

1. Minare + registru (v1: 16 ipoteze; v2: +M17 după sonda de cost) + cod + teste (anti-look-ahead pe fiecare timeframe, paritate cu PB6, reguli pe serii construite) — comit înainte de orice dată reală.
2. Descărcare date, `--stage mde` → `SEARCH-mde.json` (σ, n necesar, cost_R, proiecție; doar bloc de antrenare) — comit înainte de cifrele OOS.
3. `--stage oos` → `docs/search/results/lot-1.md` + jurnal de semnale (rezultatele OOS ale ipotezelor nedeschise sunt reținute).
