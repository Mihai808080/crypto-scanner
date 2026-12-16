"""Gridul de ipoteze al lotului 1 (SURSA registrului docs/search/registry.json).

Fiecare ipoteză are: mecanism economic (cine plătește), reguli înghețate, timeframe, model de costuri și fereastră de
date. Parametrii de aici sunt ÎNGHEȚAȚI din momentul în care registrul e comis (înainte de orice cifră OOS); orice
modificare ulterioară = ipoteză nouă în lotul următor, cu contorul actualizat.

Constante comune (declarate în registru): 12 simboluri fixe, ATR = Wilder(14), costuri taker FEE=0,05%/leg +
SLIP=0,02%/leg, maker MAKER_FEE=0,02%/leg (+ slippage doar pe leg-urile market), poartă cost_R > 0,25 (suprimat),
stop minim 0,15%, o poziție per simbol, intrare = open-ul barei următoare (sau limit cu simulare de fill).
"""

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT", "XRPUSDT", "ADAUSDT",
           "LINKUSDT", "AVAXUSDT", "DOTUSDT", "NEARUSDT", "ARBUSDT", "LTCUSDT"]

MIN_MS, HOUR_MS, DAY_MS = 60_000, 3_600_000, 86_400_000
STEP_MS = {"1m": MIN_MS, "5m": 5 * MIN_MS, "15m": 15 * MIN_MS, "1h": HOUR_MS, "4h": 4 * HOUR_MS, "1d": DAY_MS}
BINANCE_IV = {"1m": "1m", "5m": "5m", "15m": "15m", "1h": "1h", "4h": "4h", "1d": "1d"}

# Dataset per timeframe: luni de fereastră evaluată (maxim) și bare de încălzire descărcate înainte de start.
DATASETS = {
    "1d": {"months": 36, "warmup_bars": 400},
    "4h": {"months": 36, "warmup_bars": 800},
    "1h": {"months": 36, "warmup_bars": 800},
    "15m": {"months": 36, "warmup_bars": 800},
    "5m": {"months": 12, "warmup_bars": 800},
    "1m": {"months": 2, "warmup_bars": 800},
}

# Volatilitate tipică ATR/preț (PRESUPUNERE a priori pentru large-caps crypto, NU măsurată aici) — folosită doar
# pentru estimarea a priori a cost_R din registru; cifrele măsurate din antrenare apar în SEARCH-mde.json.
ATR_PCT_PRIOR = {"1d": 0.035, "4h": 0.012, "1h": 0.006, "15m": 0.003, "5m": 0.0017, "1m": 0.0007}


def _h(hid, name, family, tf, signal, params, stop_mult, mechanism, rules, *, max_bars=None, cost_model="taker",
       reenter=False, months=None, needs_funding=False, exit_text="", ctx_tf=None, prior_sl_pct=None):
    d = {
        "id": hid, "name": name, "family": family, "tf": tf, "step": STEP_MS[tf], "signal": signal,
        "params": params, "stop_mult": stop_mult, "max_bars": max_bars, "cost_model": cost_model,
        "reenter_at_exit_open": reenter, "months": months or DATASETS[tf]["months"],
        "needs_funding": needs_funding, "mechanism": mechanism, "rules": rules, "exit_text": exit_text,
    }
    if ctx_tf is not None:
        d["ctx_tf"] = ctx_tf
    if prior_sl_pct is not None:
        d["prior_sl_pct"] = prior_sl_pct
    return d


TREND_MECH = ("Trend-following: câștigul vine din persistența mișcărilor mari (herding, ajustare lentă a pozițiilor, "
              "lichidări în lanț). Plătesc cei care intră contra trendului (mean-reverters, vânzători de breakout) și cei care "
              "intră târziu; costul acceptat e o rată mare de stop-uri mici, compensată de câștiguri rare mari.")
MR_MECH = ("Revenire la medie: după deviații extreme, prețul revine parțial pentru că impulsul e susținut de lichiditate "
           "forțată/panică, nu de informație nouă. Plătesc cei care urmăresc prețul (panic sellers/buyers, FOMO) și "
           "cei care tranzacționează market în extrem.")

HYPOTHESES = [
    _h("T1", "Donchian 20/10 pe 1d + EMA100", "trend", "1d", "donchian",
       {"n_entry": 20, "n_exit": 10, "ema_span": 100, "min_idx": 120}, 2.0, TREND_MECH,
       "Semnal: close_i > max(high[i-20..i-1]) (long) / < min(low[...]) (short). Filtru: long doar dacă close > EMA100(1d), "
       "short doar sub. Entry open i+1. Stop 2×ATR14. Ieșire: close dincolo de canalul opus de 10 bare → open următor. "
       "Fără TP/time-stop.", exit_text="canal opus 10 bare"),
    _h("T2", "Donchian 55/20 pe 1d + EMA200 (Turtle S2)", "trend", "1d", "donchian",
       {"n_entry": 55, "n_exit": 20, "ema_span": 200, "min_idx": 250}, 2.0, TREND_MECH,
       "Ca T1 cu canale 55/20 și filtru EMA200(1d). Stop 2×ATR14.", exit_text="canal opus 20 bare"),
    _h("T3", "Donchian 96/48 pe 1h + EMA288", "trend", "1h", "donchian",
       {"n_entry": 96, "n_exit": 48, "ema_span": 288, "min_idx": 340}, 2.0, TREND_MECH,
       "Ca T1 pe 1h: canal intrare 96 bare (4 zile), ieșire 48 bare (2 zile), filtru EMA288 (12 zile). Stop 2×ATR14.",
       exit_text="canal opus 48 bare"),
    _h("T4", "Cross EMA20/EMA50 pe 4h + filtru de volatilitate", "trend", "4h", "ma_cross",
       {"fast": 20, "slow": 50, "vol_win": 200, "min_idx": 260}, 3.0, TREND_MECH,
       "Semnal: EMA20 trece peste/sub EMA50 (close-uri 4h). Filtru: rangul percentilic al ATR14/close în ultimele 200 bare "
       ">= 50. Entry open i+1. Stop 3×ATR14. Ieșire: încrucișarea opusă (indiferent de filtru) → open următor; poate "
       "inversa poziția la același open (stop-and-reverse).", reenter=True, exit_text="încrucișare opusă"),
    _h("T5", "Momentum time-series 30 zile pe 1d", "trend", "1d", "tsmom",
       {"lookback": 30, "min_idx": 60}, 3.0, TREND_MECH + " (TSMOM: autocorelație pozitivă a randamentelor pe orizont lung.)",
       "Starea = semnul lui close_i/close_{i-30}-1. Semnal la schimbarea stării (flip). Entry open i+1. Stop 3×ATR14. "
       "Ieșire: starea opusă → open următor (stop-and-reverse). Re-intrare după stop doar la următorul flip.",
       reenter=True, exit_text="flip de stare"),
    _h("T6", "Momentum time-series 90 bare (15 zile) pe 4h", "trend", "4h", "tsmom",
       {"lookback": 90, "min_idx": 120}, 3.0, TREND_MECH,
       "Ca T5 pe 4h cu lookback 90 bare. Stop 3×ATR14, ieșire la flip.", reenter=True, exit_text="flip de stare"),
    _h("T7", "Cross EMA20/EMA60 pe 1d", "trend", "1d", "ma_cross",
       {"fast": 20, "slow": 60, "vol_win": None, "min_idx": 100}, 3.0, TREND_MECH,
       "Ca T4 pe 1d, EMA20/EMA60, fără filtru de volatilitate. Stop 3×ATR14, ieșire la încrucișarea opusă.",
       reenter=True, exit_text="încrucișare opusă"),
    _h("T8", "Cross EMA50/EMA200 pe 1h + filtru de volatilitate", "trend", "1h", "ma_cross",
       {"fast": 50, "slow": 200, "vol_win": 300, "min_idx": 520}, 3.0, TREND_MECH,
       "Ca T4 pe 1h: EMA50/EMA200, filtru: rang ATR14/close în ultimele 300 bare >= 50. Stop 3×ATR14, ieșire la "
       "încrucișarea opusă.", reenter=True, exit_text="încrucișare opusă"),

    _h("B1", "Squeeze → expansiune pe 1h", "breakout", "1h", "squeeze",
       {"rank_win": 300, "rank_thr": 20, "ch": 20, "min_idx": 340}, 1.5,
       "Compresia de volatilitate precede expansiunea (volatility clustering): ordinele se acumulează în range îngust și "
       "breakout-ul declanșează stop-uri și intrări de momentum. Plătesc vânzătorii de range și stop-urile din interior.",
       "Squeeze la bara i-1: lățimea BB(20,2)=4σ/SMA20 în percentila <= 20 (fereastră 300). Semnal: close_i dincolo de "
       "canalul de 20 bare (i-20..i-1). Entry open i+1. Stop 1,5×ATR14. Ieșire: close înapoi dincolo de SMA20 sau 48 bare.",
       max_bars=48, exit_text="close dincolo de SMA20 / 48 bare"),
    _h("B2", "Squeeze → expansiune pe 4h", "breakout", "4h", "squeeze",
       {"rank_win": 300, "rank_thr": 20, "ch": 20, "min_idx": 340}, 1.5,
       "Ca B1 (volatility clustering), pe 4h.", "Ca B1 pe 4h; time-stop 30 bare.", max_bars=30,
       exit_text="close dincolo de SMA20 / 30 bare"),
    _h("B3", "Squeeze → expansiune pe 15m", "breakout", "15m", "squeeze",
       {"rank_win": 300, "rank_thr": 20, "ch": 20, "min_idx": 340}, 1.5,
       "Ca B1 (volatility clustering), pe 15m — sensibil la costuri (stop în % mic).", "Ca B1 pe 15m; time-stop 96 bare.",
       max_bars=96, exit_text="close dincolo de SMA20 / 96 bare"),

    _h("M1", "RSI(14) extrem + confirmare pe 1d", "mean_reversion", "1d", "rsi_reversal",
       {"rsi_n": 14, "lo": 25, "hi": 75, "min_idx": 60}, 2.0, MR_MECH,
       "Long: RSI14_{i-1} < 25 și close_i > high_{i-1} (bară de întoarcere); short: RSI14_{i-1} > 75 și close_i < low_{i-1}. "
       "Entry open i+1. Stop 2×ATR14. Ieșire: RSI14 revine la 50 → open următor, sau 10 bare.", max_bars=10,
       exit_text="RSI 50 / 10 bare"),
    _h("M2", "RSI(14) extrem + confirmare pe 4h", "mean_reversion", "4h", "rsi_reversal",
       {"rsi_n": 14, "lo": 25, "hi": 75, "min_idx": 100}, 2.0, MR_MECH, "Ca M1 pe 4h; time-stop 18 bare.", max_bars=18,
       exit_text="RSI 50 / 18 bare"),
    _h("M3", "RSI(14) extrem + confirmare pe 1h", "mean_reversion", "1h", "rsi_reversal",
       {"rsi_n": 14, "lo": 25, "hi": 75, "min_idx": 100}, 2.0, MR_MECH, "Ca M1 pe 1h; time-stop 24 bare.", max_bars=24,
       exit_text="RSI 50 / 24 bare"),
    _h("M4", "Revenire BB(20,2.5) în regim de range (ADX<20) pe 1h", "mean_reversion", "1h", "bb_reversion",
       {"n": 20, "k": 2.5, "adx_max": 20, "min_idx": 100}, 1.5, MR_MECH + " Filtrul ADX evită trendurile, unde extremul continuă.",
       "Long: close_i < SMA20 − 2,5σ; short: close_i > SMA20 + 2,5σ; filtru: ADX14_i < 20. Țintă: SMA20_i la semnal "
       "(taker: atinsă = high>=tp). Entry open i+1. Stop 1,5×ATR14. Time-stop 24 bare.", max_bars=24,
       exit_text="TP SMA20 / 24 bare"),
    _h("M5", "Revenire la VWAP zilnic pe 15m (taker)", "mean_reversion", "15m", "vwap_reversion",
       {"dev_thr": 2.5, "min_into_day": 16, "maker": False, "min_idx": 100}, 2.0,
       MR_MECH + " VWAP-ul zilnic e ancora de valoare a flow-ului intraday.",
       "dev=(close−VWAP_zi)/ATR14; semnal la INTRAREA în zona dev<=−2,5 (long) / >=+2,5 (short), după >=16 bare din zi "
       "(ziua UTC). Țintă = VWAP la semnal. Entry open i+1 (taker). Stop 2×ATR14. Time-stop 32 bare.", max_bars=32,
       exit_text="TP VWAP / 32 bare"),
    _h("M6", "Revenire la VWAP zilnic pe 5m — MAKER", "mean_reversion", "5m", "vwap_reversion",
       {"dev_thr": 2.5, "min_into_day": 48, "maker": True, "min_idx": 100}, 3.0,
       MR_MECH + " Varianta maker încasează spread-ul în loc să-l plătească.",
       "Semnal ca M5 pe 5m (>=48 bare din zi). Entry: ordin limit la close-ul barei de semnal, valabil doar bara i+1, "
       "fill doar dacă prețul îl trece strict (marketabil la open → fill taker). TP limit la VWAP (maker, trecut strict). "
       "Stop 3×ATR14 (taker+slippage). Time-stop 36 bare. Fee maker 0,02%.", max_bars=36, cost_model="maker",
       exit_text="TP VWAP maker / 36 bare"),
    _h("X1", "Revenire la VWAP zilnic pe 1m — MAKER", "mean_reversion", "1m", "vwap_reversion",
       {"dev_thr": 2.5, "min_into_day": 240, "maker": True, "min_idx": 100}, 4.0,
       MR_MECH + " Pe 1m costul domină: ipoteza e inclusă pentru a MĂSURA dezavantajul structural, nu pentru că am avea convingere.",
       "Ca M6 pe 1m (>=240 bare din zi), stop 4×ATR14, time-stop 60 bare, model maker.", max_bars=60, cost_model="maker",
       exit_text="TP VWAP maker / 60 bare"),

    _h("F1", "Funding extrem la settle nou, contrarian (4h)", "funding", "4h", "funding_extreme",
       {"pct": 95, "min_idx": 60}, 2.0,
       "Funding extrem = mulțime aglomerată pe o parte; cei aglomerați plătesc funding și sunt vulnerabili la lichidări "
       "în lanț. Contrarianul încasează funding cât ține poziția. Plătesc cei aglomerați.",
       "La un settle NOU (8h): rata curentă strict peste >=95% din ultimele 90 settle-uri anterioare și rata>0 → short; "
       "strict sub >=95% și rata<0 → long. Entry open-ul barei 4h următoare. Stop 2×ATR14. Time-stop 6 bare (24h). "
       "Fereastră: 17 luni (istoricul de funding MEXC începe la 2025-06-21).", max_bars=6, months=17,
       needs_funding=True, exit_text="24h"),
    _h("F2", "Funding extrem + pierdere de impuls (EMA20, 4h)", "funding", "4h", "funding_momloss",
       {"pct": 90, "ema_span": 20, "min_idx": 60}, 2.0,
       "Mulțimea aglomerată pierde sprijinul prețului: încrucișarea EMA20 contra mulțimii e declanșatorul prin care "
       "lichidările în lanț devin probabile. Plătesc cei aglomerați.",
       "Short: close trece sub EMA20 (4h) cât timp ultimul settle e strict peste >=90% din ultimele 90 și rata>0; long: "
       "simetric. Semnalele fără funding extrem se loghează (`filter:funding_not_extreme`). Entry open i+1. Stop 2×ATR14. "
       "Time-stop 12 bare. Fereastră 17 luni.", max_bars=12, months=17, needs_funding=True, exit_text="48h"),

    _h("S1", "Breakout de range Asia la deschiderea Londrei (15m)", "session", "15m", "london_breakout",
       {"min_idx": 100}, 2.0,
       "Range-ul Asiei concentrează ordine; deschiderea Londrei aduce lichiditate și direcție. Plătesc cei plasați "
       "în range și stop-urile din partea greșită.",
       "Range = [min low, max high] pe barele 00:00–07:00 UTC. Prima bară cu open în [07:00, 11:00) UTC cu close în afara "
       "range-ului → semnal (max. 1/zi/simbol). Entry open i+1. Stop 2×ATR14. Ieșire: 16:00 UTC.",
       max_bars=48, exit_text="16:00 UTC"),
    _h("S2", "Momentum primele 30 min la deschiderea NY (15m)", "session", "15m", "ny_momentum",
       {"mult": 1.0, "min_idx": 100}, 2.0,
       "Fluxul instituțional și datele macro de la deschiderea SUA impun direcția primei jumătăți de oră; continuarea "
       "e plătită de cei care fac fade. Ora fixă 13:30 UTC (nu urmărește DST-ul SUA — limitare).",
       "Mișcare = close(13:45)−open(13:30); dacă |mișcare| >= 1,0×ATR14 → direcția ei. Entry open 14:00. Stop 2×ATR14. "
       "Ieșire: 17:00 UTC.", max_bars=24, exit_text="17:00 UTC"),

    _h("V1", "Expansiune ATR + breakout pe 1h", "volatility", "1h", "atr_expansion",
       {"ratio_win": 100, "ratio_thr": 1.5, "body_mult": 1.0, "ch": 5, "min_idx": 130}, 1.5,
       "Șocurile de volatilitate se continuă (clustering + reacție lentă la informație); bara impulsivă marchează "
       "intrarea fluxului direcțional. Plătesc cei care fac fade impulsului.",
       "ATR14_i / medie(ATR14[i-100..i-1]) >= 1,5, corp |c−o| >= 1,0×ATR14_{i-1} și close dincolo de canalul de 5 bare → "
       "continuare. Entry open i+1. Stop 1,5×ATR14. Time-stop 12 bare.", max_bars=12, exit_text="12 bare"),
    _h("V2", "Expansiune ATR + breakout pe 4h", "volatility", "4h", "atr_expansion",
       {"ratio_win": 100, "ratio_thr": 1.5, "body_mult": 1.0, "ch": 5, "min_idx": 130}, 1.5,
       "Ca V1, pe 4h.", "Ca V1 pe 4h; time-stop 12 bare.", max_bars=12, exit_text="12 bare"),
]

BY_ID = {h["id"]: h for h in HYPOTHESES}
assert len(BY_ID) == len(HYPOTHESES) == 24
COUNTER_START = 21
N_LOT = len(HYPOTHESES)
COUNTER_END = COUNTER_START + N_LOT

# ----------------------------------------------------------------------------------------------------- lotul 2
# Sursa: video YouTube 100XClub (Fefe), "BITCOIN RALLY OR CRASH — THESE LEVELS DECIDE" (trimis de Mihai,
# 2026-12-14) + rafinarea lui Mihai (zona Fibonacci 0,68–0,70 ca zonă de alertă, MSS pe 15m ca declanșator,
# context/picior pe 4h). Contorul programului la startul lotului 2: 62 (21 + 24 lotul 1 + 17 minare).
MSS_MECH = ("Reversare după retragere în discount: după un picior impulsiv, retragerea spre echilibru (50%) sau în "
            "zona Fibonacci 0,68–0,70 epuizează vânzătorii târzii; schimbarea de structură pe timeframe mic "
            "(spargerea ultimului swing opus) marchează preluarea controlului de către cumpărători. Plătesc cei "
            "care vând retragerea până la capăt și cei care intră contra mișcării după confirmare.")
MSS_RULES_COMMON = (
    "Context 4h: picior = pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la "
    "confirmarea maximului; piciorul e cunoscut abia la închiderea barei 4h de confirmare. Retragerea se "
    "urmărește pe 15m de la bara 4h a maximului. MSS (15m): primul close peste ultimul pivot high 15m confirmat "
    "(k=2) format după minimul retragerii. Entry: open-ul barei 15m următoare (taker). Stop structural: minimul "
    "retragerii − 0,1×ATR14(15m). TP: maximul piciorului 4h. Time-stop 288 bare 15m (3 zile). Invalidare: close "
    "15m sub originea piciorului (pivot low). Expirare: 288 bare 15m de la închiderea barei 4h de confirmare fără "
    "MSS. Un setup per picior; un picior nou înlocuiește setup-ul neexecutat. Oglindă pentru short. Semnalele "
    "de setup mort (invalid/expirat/înlocuit) se loghează cu motiv, fără trade.")
HYPOTHESES_LOT2 = [
    _h("MSS1", "MSS după retragere 50% (video): picior 4h, MSS 15m", "structure", "15m", "mss_retrace",
       {"retrace": 0.50, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0, "stop_buf_atr": 0.1,
        "expiry_bars": 288, "min_idx": 300}, 0.0, MSS_MECH,
       "Atingere zonă: low 15m ≤ maxim_picior − 0,50×înălțime. " + MSS_RULES_COMMON,
       max_bars=288, ctx_tf="4h", prior_sl_pct=0.010, exit_text="TP maxim picior 4h / stop structural / 288 bare"),
    _h("MSS2", "MSS din zona Fibonacci 0,68–0,70 (Mihai): picior 4h, MSS 15m", "structure", "15m", "mss_retrace",
       {"retrace": 0.68, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0, "stop_buf_atr": 0.1,
        "expiry_bars": 288, "min_idx": 300}, 0.0, MSS_MECH,
       "Atingere zonă: low 15m ≤ maxim_picior − 0,68×înălțime (intrarea în zona 0,68–0,70). " + MSS_RULES_COMMON,
       max_bars=288, ctx_tf="4h", prior_sl_pct=0.010, exit_text="TP maxim picior 4h / stop structural / 288 bare"),
]
BY_ID_LOT2 = {h["id"]: h for h in HYPOTHESES_LOT2}
COUNTER_START_LOT2 = 62
N_LOT2 = len(HYPOTHESES_LOT2)
COUNTER_END_LOT2 = COUNTER_START_LOT2 + N_LOT2


# -------------------------------------------------------------------------------------------------- lotul 3
# MSS3 (decizia lui Mihai, 14 decembrie 2026): același setup ca MSS2 (zona 0,68–0,70, picior 4h),
# dar schimbarea de structură și intrarea pe 1h în loc de 15m — izolează efectul timeframe-ului de trigger.
COUNTER_START_LOT3 = 64
N_LOT3 = 1
COUNTER_END_LOT3 = COUNTER_START_LOT3 + N_LOT3

HYPOTHESES_LOT3 = [
    _h("MSS3", "MSS pe 1h din zona Fibonacci 0,68–0,70: picior 4h, MSS 1h", "smc_mss", "1h", "mss_retrace",
       {"retrace": 0.68, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0,
        "stop_buf_atr": 0.1, "expiry_bars": 72, "min_idx": 300},
       stop_mult=0.0, max_bars=72, ctx_tf="4h", prior_sl_pct=0.012,
       mechanism=("Același mecanism ca MSS2 (retragere adâncă în picior 4h + schimbare de structură), dar MSS-ul pe 1h "
                  "filtrează zgomotul de 15m: o schimbare de structură pe 1h cere deplasare reală, nu un wick. "
                  "Contrapartea: cei care vând retragerea în continuare și sunt forțați să acopere la reluarea piciorului."),
       rules=("Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare; "
              "piciorul e cunoscut abia la închiderea barei 4h de confirmare. Retragere urmărită pe 1h de la bara 4h a "
              "extremului: zona atinsă când low1h ≤ extrem − 0,68×înălțime. MSS (1h): primul close peste ultimul pivot "
              "high confirmat (k=2) format după minimul retragerii. Entry: open-ul barei 1h următoare (taker). "
              "Stop: minimul retragerii − 0,1×ATR14(1h). Țintă: extremul piciorului 4h. Time-stop: 72 bare 1h (3 zile). "
              "Invalidare: close 1h sub originea piciorului. Expirare: 72 bare 1h de la confirmarea piciorului fără MSS. "
              "Un setup per picior; picior nou înlocuiește setup-ul neumplut. Oglindă pentru short. Setup-urile moarte "
              "sunt jurnalizate cu motiv, fără trade. Singura diferență față de MSS2: timeframe-ul de trigger/entry (1h vs 15m)."),
       exit_text="TP la extremul piciorului 4h / stop structural / time-stop 72 bare 1h"),
]
BY_ID_LOT3 = {h["id"]: h for h in HYPOTHESES_LOT3}


# -------------------------------------------------------------------------------------------------- lotul 4
# MSS4 (decizia lui Mihai, 14 decembrie 2026): același setup ca MSS2/MSS3 (zona 0,68–0,70, picior 4h),
# dar schimbarea de structură și intrarea pe 4h — ultima treaptă a scării 15m → 1h → 4h.
COUNTER_START_LOT4 = 65
N_LOT4 = 1
COUNTER_END_LOT4 = COUNTER_START_LOT4 + N_LOT4

HYPOTHESES_LOT4 = [
    _h("MSS4", "MSS pe 4h din zona Fibonacci 0,68–0,70: picior 4h, MSS 4h", "smc_mss", "4h", "mss_retrace",
       {"retrace": 0.68, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0,
        "stop_buf_atr": 0.1, "expiry_bars": 18, "min_idx": 300},
       stop_mult=0.0, max_bars=18, ctx_tf="4h", prior_sl_pct=0.020,
       mechanism=("Același mecanism ca MSS2/MSS3, dar MSS-ul pe 4h: structura se schimbă pe același timeframe cu "
                  "piciorul, deci semnalul cere deplasare instituțională, nu zgomot. Contrapartea: vânzătorii "
                  "retragerii forțați să acopere la reluarea piciorului. Treapta 15m→1h a mișcat brutul de la "
                  "−0,02R la 0,00R; 4h testează dacă scara continuă peste zero."),
       rules=("Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare; "
              "piciorul e cunoscut abia la închiderea barei 4h de confirmare. Retragere urmărită pe 4h de la bara "
              "extremului: zona atinsă când low4h ≤ extrem − 0,68×înălțime. MSS (4h): primul close peste ultimul pivot "
              "high confirmat (k=2) format după minimul retragerii. Entry: open-ul barei 4h următoare (taker). "
              "Stop: minimul retragerii − 0,1×ATR14(4h). Țintă: extremul piciorului. Time-stop: 18 bare 4h (3 zile). "
              "Invalidare: close 4h sub originea piciorului. Expirare: 18 bare 4h de la confirmarea piciorului fără MSS. "
              "Un setup per picior; picior nou înlocuiește setup-ul neumplut. Oglindă pentru short. Setup-urile moarte "
              "sunt jurnalizate cu motiv, fără trade. Singura diferență față de MSS3: timeframe-ul de trigger/entry (4h vs 1h)."),
       exit_text="TP la extremul piciorului 4h / stop structural / time-stop 18 bare 4h"),
]
BY_ID_LOT4 = {h["id"]: h for h in HYPOTHESES_LOT4}


# -------------------------------------------------------------------------------------------------- lotul 5
# Intrare limit la 0,786 după MSS (designul lui Mihai, 14 decembrie 2026): armare la 0,786, MSS declanșează,
# intrarea DOAR când prețul se întoarce la 0,786; timpul nu contează (fără expirare, fără time-stop);
# stop dincolo de originea piciorului; țintă extremul piciorului. Toate timeframe-urile încercate: 15m, 1h, 4h.
COUNTER_START_LOT5 = 66
N_LOT5 = 3
COUNTER_END_LOT5 = COUNTER_START_LOT5 + N_LOT5

L786_MECH = ("Retragerea adâncă la 0,786 dintr-un picior 4h e zona unde cumpărătorii agresivi ai piciorului își apără "
             "pozițiile; MSS-ul confirmă că structura s-a întors, iar intrarea limit la 0,786 cumpără retestul zonei "
             "la prețul ei, nu la prețul confirmat (mai scump). Contrapartea: cei care au vândut retragerea și acoperă "
             "la reluarea piciorului. Geometrie: țintă la ~3,7R față de stopul dincolo de origine.")
L786_RULES = ("Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare; "
              "piciorul e cunoscut abia la închiderea barei 4h de confirmare. Armare: retragerea pe timeframe-ul de trigger "
              "atinge 0,786 din picior. MSS: primul close peste ultimul pivot high confirmat (k=2) format după minimul "
              "retragerii — declanșează setup-ul, NU intrarea. Intrare: ordin limit la nivelul 0,786, umplut doar când "
              "prețul se întoarce la nivel (trecere strictă; marketable dacă open-ul e dincolo). Timpul nu contează: "
              "limitul rămâne valabil până la umplere, invalidare (close dincolo de originea piciorului) sau înlocuire "
              "de un setup nou. Stop: originea piciorului − 0,1×ATR14(trigger) (dincolo de origine). Țintă: extremul "
              "piciorului. Fără time-stop: ieșire doar la TP sau stop. Costuri maker (intrare limit + TP limit la fee "
              "maker; stop taker + slippage). Oglindă pentru short. Setup-urile moarte și limitele neumplute sunt "
              "jurnalizate cu motiv, fără trade.")

def _l786(hid, tf, prior_sl):
    return _h(hid, f"MSS {tf} + intrare limit la 0,786 (armare 0,786)", "smc_mss", tf, "mss_retrace",
              {"retrace": 0.786, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0,
               "stop_buf_atr": 0.1, "expiry_bars": 1000000, "min_idx": 300,
               "entry_mode": "limit786", "limit_bars": 1000000},
              stop_mult=0.0, max_bars=0, cost_model="maker", ctx_tf="4h", prior_sl_pct=prior_sl,
              mechanism=L786_MECH, rules=L786_RULES,
              exit_text="TP la extremul piciorului 4h / stop dincolo de origine / fără time-stop")

HYPOTHESES_LOT5 = [_l786("MSS-L15", "15m", 0.006), _l786("MSS-L1H", "1h", 0.008), _l786("MSS-L4H", "4h", 0.012)]
BY_ID_LOT5 = {h["id"]: h for h in HYPOTHESES_LOT5}


# -------------------------------------------------------------------------------------------------- lotul 6
# Scară DCA pe Fibonacci (designul lui Mihai, 14 decembrie 2026, confirmat pe imagine): armare 0,786, MSS
# declanșează, intrări la întoarcere prin 0,5 (1 unitate), 0,618 (2), 0,786 (3); stop dincolo de origine;
# țintă extremul piciorului; fără expirare/time-stop. Timeframe-uri: 15m, 1h, 4h.
COUNTER_START_LOT6 = 69
N_LOT6 = 3
COUNTER_END_LOT6 = COUNTER_START_LOT6 + N_LOT6

DCA_MECH = ("Aceeași zonă ca lotul 5, dar intrarea e distribuită pe scară: prețul mediu de intrare se îmbunătățește "
            "pe măsură ce retragerea se adâncește spre 0,786, unde unitățile sunt cele mai multe. Contrapartea: "
            "vânzătorii retragerii forțați să acopere la reluarea piciorului. Scara cumpără mai mult exact unde "
            "geometria e mai bună (aproape de stop, departe de țintă).")
DCA_RULES = ("Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥ 1,0×ATR14(4h) la confirmare. "
             "Armare: retragerea pe timeframe-ul de trigger atinge 0,786. MSS: primul close peste ultimul pivot high "
             "confirmat (k=2) format după minimul retragerii — declanșează scara, NU intră. Scară: limit la 0,5 "
             "(1 unitate), 0,618 (2 unități), 0,786 (3 unități); fiecare nivel se umple o dată când prețul se întoarce "
             "prin el (trecere strictă; marketable dacă open-ul e dincolo). Timpul nu contează: scara rămâne valabilă "
             "până la TP, stop, invalidare (close dincolo de originea piciorului → ieșire la open-ul următor pentru "
             "unitățile umplute, restul anulate) sau înlocuire de un setup nou. Stop comun: originea piciorului "
             "− 0,1×ATR14(trigger). Țintă comună: extremul piciorului. Fără time-stop. R = medie ponderată pe risc "
             "(Σ w·risc·R / Σ w·risc); costuri maker per umplere (TP maker; stop taker + slippage). Ordine "
             "conservatoare pe bară: TP iese fără umpleri noi; umplerile barei se iau înaintea stopului. Oglindă "
             "pentru short. Scările fără nicio umplere sunt jurnalizate, fără trade.")

def _dca(hid, tf, prior_sl):
    return _h(hid, f"DCA Fibonacci {tf}: MSS + scară 0,5/0,618/0,786 (1/2/3)", "smc_mss", tf, "mss_retrace",
              {"retrace": 0.786, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0,
               "stop_buf_atr": 0.1, "expiry_bars": 1000000, "min_idx": 300,
               "entry_mode": "ladder786", "limit_bars": 1000000},
              stop_mult=0.0, max_bars=0, cost_model="maker", ctx_tf="4h", prior_sl_pct=prior_sl,
              mechanism=DCA_MECH, rules=DCA_RULES,
              exit_text="TP comun la extremul piciorului / stop comun dincolo de origine / fără time-stop")

HYPOTHESES_LOT6 = [_dca("DCA-15", "15m", 0.006), _dca("DCA-1H", "1h", 0.008), _dca("DCA-4H", "4h", 0.012)]
BY_ID_LOT6 = {h["id"]: h for h in HYPOTHESES_LOT6}


# -------------------------------------------------------------------------------------------------- lotul 7
# Confluență PB6 × DCA-1H (ideea lui Mihai, 16 decembrie 2026: „când amândouă dau semnal de short sau long, atunci
# să se ia trade-ul”). Brief: docs/briefs/lot7-confluenta-pb6-dca.md. DCA-1H identic cu lotul 6 + o poartă pe starea
# PB6 (reguli PB6 înghețate; PB6 NU tranzacționează aici, produce doar starea). Niciun parametru nou inventat:
# ferestrele 24h / 7 zile sunt cele din brief.
COUNTER_START_LOT7 = 72
N_LOT7 = 3
COUNTER_END_LOT7 = COUNTER_START_LOT7 + N_LOT7

CF_MECH = ("Scara DCA-1H câștigă când retragerea Fibonacci după MSS reia direcția piciorului și pierde când „schimbarea "
           "de structură” e zgomot într-un regim fără direcție persistentă. Starea PB6 (breakout Donchian 20/10 pe 4h + "
           "filtru EMA200) marchează regimuri direcționale persistente: acolo retragerile sunt cumpărate/vândute de "
           "participanți care se repoziționează lent (herding, ajustare graduală), iar contra-trendul plătește. În afara "
           "regimurilor, aceleași retrageri sunt zgomot de range, unde nimeni nu plătește sistematic — acolo poarta "
           "trebuie să taie. Contra-ipoteză declarată: PB6 e respins formal; poarta poate doar selecta regimurile în care "
           "DCA merge oricum, fără edge adăugat — de aceea comparația cu DCA-1H singur pe aceleași fold-uri e decisivă.")
CF_RULES_COMMON = (
    "DCA-1H identic cu lotul 6 (`mss_retrace`, ladder786): context 4h pivot k=3, trigger 1h pivot k=2, picior minim "
    "1,0×ATR, armare la MSS, scară limit maker 0,5/0,618/0,786 (1/2/3), stop dincolo de origine ∓0,1×ATR, țintă "
    "extremul piciorului, SUPERSEDED/INVALID ca în lotul 6, fără expirare/time-stop; costuri maker, poartă cost 0,25, "
    "stop minim 0,15%, o poziție per simbol. PB6 = regulile înghețate (`backtests.pb6.signals.detect` + "
    "`backtests.pb6.sim.process`, varianta main: canale 20/10, EMA200, stop 2×ATR, ieșire canal invers la open-ul "
    "următor, stop intrabar prioritar); PB6 nu tranzacționează, doar dă starea. T = close-ul barei 1h de MSS; starea PB6 "
    "la T folosește doar bare 4h închise la sau înainte de T (bara care se închide exact la T contează). Poarta se aplică "
    "la evenimentul de armare, înaintea logicii de poziție: armarea respinsă e jurnalizată `confluence_gate`, nu "
    "înființează scară, nu blochează poziția și nu înlocuiește (SUPERSEDED) o scară vie. Setup-urile moarte (fără MSS) nu "
    "sunt armări, nu trec prin poartă, comportament ca în lotul 6. Restul porților neschimbate.")


def _cf(hid, name, gate, window_h, rule):
    params = {"retrace": 0.786, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0,
              "stop_buf_atr": 0.1, "expiry_bars": 1000000, "min_idx": 300,
              "entry_mode": "ladder786", "limit_bars": 1000000, "cf_gate": gate}
    if window_h is not None:
        params["cf_window_h"] = window_h
    return _h(hid, name, "confluence", "1h", "mss_retrace_cf", params,
              stop_mult=0.0, max_bars=0, cost_model="maker", ctx_tf="4h", prior_sl_pct=0.008,
              mechanism=CF_MECH, rules=rule + " " + CF_RULES_COMMON,
              exit_text="ca DCA-1H: TP comun la extremul piciorului / stop comun dincolo de origine / fără time-stop")


HYPOTHESES_LOT7 = [
    _cf("CF1", "Confluență de stare: DCA-1H doar cu poziție PB6 deschisă în aceeași direcție", "pb6_position", None,
        "CF1 — poartă de stare: armarea contează doar dacă PB6 are o poziție deschisă în aceeași direcție, pe același "
        "simbol, la T. Poziția PB6: interval [entry_ts, exit_ts); entry_ts = open-ul 4h de după semnal (inclusiv entry "
        "exact la T); exit_ts = ieșirea ei — stop intrabar: închiderea barei 4h în care stopul e atins (momentul în care "
        "bara închisă îl face cunoscut), canal invers: open-ul barei următoare; poziție încă deschisă la capătul datelor: "
        "deschisă la orice T din date."),
    _cf("CF2", "Confluență de eveniment 24h: DCA-1H doar după breakout PB6 (ema_ok) în aceeași direcție", "pb6_event", 24,
        "CF2 — poartă de eveniment, 24h: armarea contează doar dacă un eveniment brut de breakout PB6 care trece filtrul "
        "EMA200 (`ema_ok` din `detect`, indiferent dacă PB6 avea deja poziție) în aceeași direcție și pe același simbol "
        "s-a închis în (T − 24h, T] (ultimele 6 bare 4h închise, inclusiv cea care se închide exact la T)."),
    _cf("CF3", "Confluență de eveniment 7 zile: DCA-1H doar după breakout PB6 (ema_ok) în aceeași direcție", "pb6_event", 168,
        "CF3 — poartă de eveniment, 7 zile: ca CF2, cu fereastra (T − 7 zile, T] (ultimele 42 de bare 4h închise)."),
]
BY_ID_LOT7 = {h["id"]: h for h in HYPOTHESES_LOT7}


# -------------------------------------------------------------------------------------------------- lotul 8
# Variante de scară DCA (brief docs/briefs/lot8-scari-dca.md, 16 decembrie 2026): Mihai a dat libertate lui Muse să
# propună niveluri/ponderi (inclusiv 0,886); candidații au fost selectați DOAR pe putere și mecanism (preview de putere
# pe blocul de antrenare, docs/search/lot8-preview.json — fără cifre de performanță). Componentele DCA-1H rămân
# înghețate; se schimbă doar nivelurile și/sau ponderile scării (+ armarea la cel mai adânc nivel al scării).
COUNTER_START_LOT8 = 75
N_LOT8 = 3
COUNTER_END_LOT8 = COUNTER_START_LOT8 + N_LOT8

DW_MECH = ("Același mecanism ca DCA-1H (retragerea Fibonacci după MSS reia direcția piciorului; plătesc vânzătorii "
           "retragerii forțați să acopere la reluare). Întrebarea e geometria: unde se distribuie unitățile pe retragere. "
           "Scară mai puțin adâncă = mai multe umpleri (armare mai ușoară, umplere mai probabilă), dar preț mediu mai "
           "departe de stop; scară mai adâncă / ponderi grele la adâncime = preț mediu mai bun și R mai mare la TP, cu "
           "mai puține umpleri. Contrapartea: aceiași vânzători ai retragerii.")
DW_RULES_COMMON = (
    "Restul regulilor DCA-1H identice (lotul 6): picior 4h pivot k=3, înălțime ≥ 1,0×ATR14(4h); MSS 1h pivot k=2 după "
    "minimul retragerii declanșează scara (nu intră); fiecare nivel se umple o dată la întoarcerea prețului prin el "
    "(trecere strictă; marketable dacă open-ul e dincolo); stop comun = originea piciorului ∓0,1×ATR14(1h); țintă comună "
    "= extremul piciorului; fără expirare/time-stop; INVALID (close dincolo de origine → ieșire la open-ul următor) și "
    "SUPERSEDED (setup nou → close-ul barei) ca în lotul 6; R = medie ponderată pe risc; costuri maker per umplere "
    "(TP maker; stop taker + slippage); poartă cost 0,25, stop minim 0,15%, o poziție per simbol. Builder = "
    "`mss_retrace` existent, cu `ladder_levels` = scara variantei și `retrace` = cel mai adânc nivel al scării.")


def _dw(hid, name, levels, rule):
    params = {"retrace": max(r for r, _ in levels), "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0,
              "stop_buf_atr": 0.1, "expiry_bars": 1000000, "min_idx": 300,
              "entry_mode": "ladder786", "limit_bars": 1000000, "ladder_levels": [list(x) for x in levels]}
    return _h(hid, name, "smc_mss", "1h", "mss_retrace", params,
              stop_mult=0.0, max_bars=0, cost_model="maker", ctx_tf="4h", prior_sl_pct=0.008,
              mechanism=DW_MECH, rules=rule + " " + DW_RULES_COMMON,
              exit_text="TP comun la extremul piciorului / stop comun dincolo de origine / fără time-stop")


HYPOTHESES_LOT8 = [
    _dw("DW1", "Scară DCA 1h mai puțin adâncă: 0,382/0,5/0,618 (1/2/3), armare 0,618",
        ((0.382, 1), (0.5, 2), (0.618, 3)),
        "DW1 — armare: retragerea 1h atinge 0,618 din picior; scară limit 0,382 (1 unitate), 0,5 (2), 0,618 (3)."),
    _dw("DW2", "Scară DCA 1h cu patru niveluri: 0,5/0,618/0,786/0,886 (1/2/3/4), armare 0,886",
        ((0.5, 1), (0.618, 2), (0.786, 3), (0.886, 4)),
        "DW2 — armare: retragerea 1h atinge 0,886 din picior; scară limit 0,5 (1), 0,618 (2), 0,786 (3), 0,886 (4)."),
    _dw("DW3", "Scară DCA 1h cu ponderi grele la adâncime: 0,5/0,618/0,786 (1/2/5), armare 0,786",
        ((0.5, 1), (0.618, 2), (0.786, 5)),
        "DW3 — armare: retragerea 1h atinge 0,786 din picior (ca DCA-1H); scară limit 0,5 (1), 0,618 (2), 0,786 (5)."),
]
BY_ID_LOT8 = {h["id"]: h for h in HYPOTHESES_LOT8}
