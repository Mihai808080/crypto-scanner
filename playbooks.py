"""Playbook-uri v2: detectoare independente, semnal structurat.

Fiecare playbook întoarce un dict Signal:
{playbook, symbol, dir, bar_ts, entry_ref, entry_signal, invalidare, tp1,
 tp2, valid_until_ms, context{regime, funding_rate, funding_grade,
 level_kind, cost_r, in_window, ...}}.

Contextul se loghează, nu se amestecă într-un scor (principiul 3 din
redesign). Porțile de risc decid separat dacă semnalul e acționabil;
semnalele suprimate se jurnalizează cu motivul.
"""

import logging
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import features
import sfp
from backtests.pb6 import signals as pb6_signals

log = logging.getLogger("playbooks")

# Ferestre locale (ore locale reale, cu DST): primele 90 min Londra + NY.
LOCAL_WINDOWS = [
    (ZoneInfo("Europe/London"), 8 * 60, 9 * 60 + 30),
    (ZoneInfo("America/New_York"), 9 * 60 + 30, 11 * 60),
]

LIMIT_VALID_MS = 30 * 60 * 1000  # limit-ul SFP e valabil ~30 min (ca în v1)


def _in_local_window(ts_ms):
    dt_utc = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)
    for tz, start, end in LOCAL_WINDOWS:
        local = dt_utc.astimezone(tz)
        mins = local.hour * 60 + local.minute
        if start <= mins < end:
            return True
    return False


def pb1_sfp(symbol, bars5m, funding, windows_mode="utc", now_ms=None):
    """PB1 — SFP Sweep & Reclaim M5 (detectorul validat, parametri înghețați).

    `bars5m` urmează convenția sfp: ultima bară e cea în formare, deci
    ultima bară închisă e la len-2 (data2.get_bars_with_forming livrează
    exact forma asta). Detectarea, stopul, TP-urile și gradul de funding
    refolosesc sfp.py fără nicio modificare de parametri.

    windows_mode="utc" (implicit): ferestrele fixe UTC din backtest
    (sfp.in_window). windows_mode="local": ferestre pe ore locale
    Europe/London 08:00–09:30 și America/New_York 09:30–11:00, aplicate pe
    timestamp-ul barei. ATENȚIE: modul local cere re-backtest înainte de
    folosire live — backtestul validat a folosit ferestre UTC fixe, iar
    iarna cele două diferă cu o oră (vezi analiza I12).

    Stop sub sfp.MIN_STOP_PCT: semnalul se întoarce marcat
    context["skipped"]="fees" (nu None), ca jurnalul să-l înregistreze —
    altfel poarta de fees n-ar putea fi evaluată contrafactual.
    """
    if symbol not in sfp.ROUND_STEP:
        return None  # PB1 e validat doar pe simbolurile cu ROUND_STEP definit
    if len(bars5m) < 30:
        return None
    i = len(bars5m) - 2  # ultima bară închisă (ultima e în formare)
    bar = bars5m[i]
    if windows_mode == "local":
        in_win = _in_local_window(bar["t"])
    else:
        in_win = sfp.in_window(bar["t"])
    if not in_win:
        return None

    sig = sfp.detect_sfp(bars5m, i, sfp.ROUND_STEP[symbol])
    if not sig:
        return None

    d = sig["dir"]
    limit = sig["level"]["p"]
    stop = sig["wick"] * (1 - sfp.BUFFER) if d == 1 else sig["wick"] * (1 + sfp.BUFFER)
    risk = abs(limit - stop)
    tp1 = limit + risk if d == 1 else limit - risk
    # Aceeași matematică TP2 ca sfp.build_sfp_message: pool opus, dar dacă
    # pool-ul e mai aproape de 1,5R (sau lipsește) → fallback 2R.
    tp2 = sfp.opposite_pool(bars5m, i, d, limit, sfp.ROUND_STEP[symbol])
    min_tp2 = limit + 1.5 * risk if d == 1 else limit - 1.5 * risk
    if tp2 is None or (tp2 < min_tp2 if d == 1 else tp2 > min_tp2):
        tp2 = limit + 2 * risk if d == 1 else limit - 2 * risk
    grade, frate = sfp.funding_grade(funding, d)

    context = {
        "regime": None,          # completat de apelant (regime.classify_regime)
        "funding_rate": frate,
        "funding_grade": grade,
        "level_kind": sig["level"]["kind"],
        "cost_r": None,          # completat de apelant (features.cost_r)
        "in_window": True,
        "windows_mode": windows_mode,
    }
    if risk / limit < sfp.MIN_STOP_PCT:
        context["skipped"] = "fees"

    return {
        "playbook": "PB1",
        "symbol": symbol,
        "dir": d,
        "bar_ts": bar["t"],
        "entry_ref": limit,
        "entry_signal": bar["c"],
        "invalidare": stop,
        "tp1": tp1,
        "tp2": tp2,
        "valid_until_ms": bar["t"] + LIMIT_VALID_MS,
        "context": context,
    }


# ─────────────────────────────────────────────
# PB6 — breakout Donchian 4h + filtru EMA200 (lane exploratoriu, sizing 0)
# ─────────────────────────────────────────────
# Regulile sunt ÎNGHEȚATE identic cu backtestul (backtests/pb6): detectorul e
# backtests.pb6.signals.detect, refolosit ca logică, fără nicio modificare.
# Constantele de mai jos oglindesc backtests/pb6/sim.py (un test de paritate
# verifică egalitatea lor, ca o derivă să pice în CI, nu în producție).
PB6_SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT", "XRPUSDT", "ADAUSDT",
               "LINKUSDT", "AVAXUSDT", "DOTUSDT", "NEARUSDT", "ARBUSDT", "LTCUSDT")
PB6_N_ENTRY = 20            # canal de intrare (bare 4h închise anterioare)
PB6_N_EXIT = 10             # canal de ieșire (invers)
PB6_STOP_ATR_MULT = 2.0     # stop = entry ∓ 2×ATR(14, 4h)
PB6_MIN_STOP_PCT = 0.0015   # stop minim 0,15%
PB6_COST_GATE_R = 0.25      # poartă de cost (cost_R > 0,25 → suprimat)

# PB6X — univers extins (decizia lui Mihai, 2026-12-14): top 50 lichide =
# cele 12 PB6 (lane core, verdict de promovare) + 38 extinse (lane separat,
# posterior propriu, absolvire per monedă). Metodologie de selecție (înghețată
# la 2026-12-14): clasament după volumul cotat median pe 30 de zile (Binance
# spot, lumânări 1d), istoric ≥90 zile, stablecoins și duplicate wrapped
# excluse. Lista se reîmprospătează doar la decizia lui Mihai — schimbarea
# universului nu e o decizie tăcută a codului.
# Refresh 2026-12-16 (decizia lui Mihai): 10 simboluri delistate/redenumite
# (FTM, EOS, OMNI, DAR, LOKA, REN, BLZ, BAKE, ELF, OM — ultimele bare
# 2024-12 → 2026-03, producția scana 28/38) înlocuite după aceeași
# metodologie, cu excluderi explicite suplimentare: acțiuni tokenizate
# Binance (ex. NVDA-B), aur tokenizat (XAUT), perechi fiat (EUR).
# Înlocuiri: BNB, TRX, FET, MMT, QNT, INIT, NIGHT, APT, PENGU, JST.
# Monedele noi pornesc la deploy fără backfill (seen = ultima bară);
# rândurile istorice ale simbolurilor scoase rămân în jurnal.
PB6X_SYMBOLS = ['ZECUSDT', 'PEPEUSDT', 'UNIUSDT', 'ENAUSDT', 'SUIUSDT', 'TAOUSDT', 'AAVEUSDT', 'PUMPUSDT', 'WLDUSDT', 'INJUSDT', 'ZROUSDT', 'TRUMPUSDT', 'BCHUSDT', 'XLMUSDT', 'GRAMUSDT', 'WLFIUSDT', 'HBARUSDT', 'ASTERUSDT', 'XPLUSDT', 'ONDOUSDT', 'STRKUSDT', 'FILUSDT', 'ICPUSDT', 'MARSCOINUSDT', 'TIAUSDT', 'SKYUSDT', 'RENDERUSDT', 'DASHUSDT', 'BNBUSDT', 'TRXUSDT', 'FETUSDT', 'MMTUSDT', 'QNTUSDT', 'INITUSDT', 'NIGHTUSDT', 'APTUSDT', 'PENGUUSDT', 'JSTUSDT']
PB6_FEE = 0.0005            # per leg, ca în backtest
PB6_SLIP = 0.0002           # per leg, ca în backtest (poarta de cost)
PB6_MIN_BARS = pb6_signals.MIN_BARS
PB6_HISTORY_BARS = 600      # ≈100 zile: semința EMA200 practic uitată (ca încălzirea backtestului)
PB6_SIZING_PCT = 0.0        # lane exploratoriu: sizing 0 hard-codat, nu derivat din posterior
PB6_BAND = "exploratory"


def pb6_donchian(symbol, bars4h, now_ms=None):
    """PB6 — evaluează ULTIMA bară 4h închisă din `bars4h` (doar bare închise).

    Cauzal: valoarea depinde doar de barele <= ultima; semnalul pe seria
    trunchiată la bara i e identic cu cel de pe seria completă (testat).
    Întoarce None fără breakout (sau fără istoric suficient); altfel un Signal
    în care motivele de suprimare ale detectorului stau în
    context["suppress"] (ema_filter, stop_too_tight, cost_gate) — rândul se

    jurnalizează oricum (jurnal orb). `position_open` îl adaugă apelantul,
    care știe starea jurnalului. entry_ref = close-ul barei de semnal (doar
    referință; prețul executabil = open-ul barei următoare, completat de
    resolver), `invalidare` e stopul provizoriu din referință.
    """
    n = len(bars4h)
    if n < PB6_MIN_BARS + 1:
        return None
    ema200, atr14 = pb6_signals.indicators(bars4h)
    ev = None
    for e in pb6_signals.detect(bars4h, PB6_N_ENTRY, ema200, atr14):
        if e["i"] == n - 1:
            ev = e
    if ev is None:
        return None
    d, close, atr = ev["dir"], ev["close"], ev["atr"]
    risk_px = PB6_STOP_ATR_MULT * atr
    stop = close - d * risk_px
    sl_pct = risk_px / close
    cost_r = features.cost_r(2 * PB6_SLIP, PB6_FEE, sl_pct)
    suppress = []
    if not ev["ema_ok"]:
        suppress.append("ema_filter")
    if sl_pct < PB6_MIN_STOP_PCT:
        suppress.append("stop_too_tight")
    if cost_r is not None and cost_r > PB6_COST_GATE_R:
        suppress.append("cost_gate")
    bar = bars4h[-1]
    return {
        "playbook": "PB6",
        "symbol": symbol,
        "dir": d,
        "bar_ts": bar["t"],
        "entry_ref": close,
        "entry_signal": close,
        "invalidare": stop,
        "tp1": None,   # fără TP: ieșirea e pe canalul invers de 10 bare
        "tp2": None,
        "valid_until_ms": bar["t"] + pb6_signals.H4_MS + pb6_signals.H4_MS,
        "context": {
            "regime": None,        # completat de apelant
            "cost_r": cost_r,
            "ema200": ev["ema"],
            "atr": atr,
            "ema_ok": ev["ema_ok"],
            "ch_hi": ev["ch_hi"],
            "ch_lo": ev["ch_lo"],
            "sl_pct_ref": sl_pct,
            "suppress": suppress,
        },
    }


# -------------------------------------------------------------------------------------------------- DCA1H
# Scara DCA Fibonacci pe 1h — câștigătorul SEARCH lotului 6 (+0,120R OOS). Detectorul e ACELAȘI builder ca în
# backtest (backtests.search.signals.mss_retrace, parametrii DCA-1H din registru) — paritate prin construcție.
from backtests.search import signals as _search_signals

DCA_SYMBOLS = list(PB6_SYMBOLS)
DCA_PARAMS = {"retrace": 0.786, "pivot_k_ctx": 3, "pivot_k_trig": 2, "min_leg_atr": 1.0,
              "stop_buf_atr": 0.1, "expiry_bars": 1000000, "min_idx": 300,
              "entry_mode": "ladder786", "limit_bars": 1000000}
DCA_H1_MS = 3600 * 1000
DCA_MIN_STOP_PCT = 0.0015
DCA_COST_GATE_R = 0.25
DCA_MAKER_FEE = 0.0002
DCA_FEE = 0.0005
DCA_SLIP = 0.0002


def dca_events(bars1h, bars4h):
    """Evenimentele builderului DCA pe seriile date (cauzal; doar bare închise)."""
    events, _ = _search_signals.mss_retrace(
        bars1h, DCA_PARAMS, {"step": DCA_H1_MS, "funding": [], "ctx_bars": bars4h})
    return events


# Universul extins DCA1HX = aceleași 38 de monede lichide ca PB6X (metodologia
# în comentariul PB6X_SYMBOLS). Lane separat: scara DCA a fost testată în
# backtest doar pe cele 12 monede de bază (DCA-1H, lotul 6); pe universul
# extins e netestată, deci dovada forward se strânge separat, cu absolvire
# per monedă. Refresh-ul universului cere decizia lui Mihai.
DCA1HX_SYMBOLS = list(PB6X_SYMBOLS)

# Lane DW3 (exploratoriu, pe hârtie): câștigătorul lotului 8 SEARCH — aceeași
# scară ca DCA-1H (aceleași niveluri 0,5/0,618/0,786, aceeași armare la 0,786,
# același builder, aceleași 12 monede), doar ponderile diferă: 1/2/5 în loc de
# 1/2/3. Ponderile intră în R (medie ponderată pe risc) și în poarta de cost
# (prețul mediu ponderat) — fidel regulii testate în backtest (motorul SEARCH
# estimează intrarea pentru porți tot pe media ponderată a scării declarate).
DW3_SYMBOLS = list(DCA_SYMBOLS)
DW3_WEIGHTS = (1, 2, 5)
DW3_LADDER_LEVELS = ((0.5, 1), (0.618, 2), (0.786, 5))
DW3_PARAMS = dict(DCA_PARAMS, ladder_levels=[list(x) for x in DW3_LADDER_LEVELS])

# Lane DCA1HT (exploratoriu, pe hârtie, era 2026-12-26, decizia lui Mihai):
# aceeași scară ca DCA-1H (aceleași niveluri/ponderi 1/2/3, aceleași 12 monede),
# doar ieșirea diferă — varianta A testată 2026-12-26 pe aceleași 1002 setup-uri
# OOS ca baza: la țintă (extremul piciorului) iese jumătate (maker), restul
# rămâne cu trailing stop 1×ATR14(1h la bara de semnal, distanță fixă) de la
# extremul favorabil post-țintă, activ din bara următoare, urcă doar în
# favoare; invalidarea rămâne activă; fără cap SUPERSEDED după țintă.
# Rezultat test corectat 2026-12-27: +0,130R, 4,53 R/lună vs baza +0,120R / 4,19 R/lună
# (inițial +0,141R/4,92, greșit — gap dincolo de stop ieșea la nivelul stopului).
DCA1HT_SYMBOLS = list(DCA_SYMBOLS)
DCA1HT_TP_FRAC = 0.5
DCA1HT_TRAIL_ATR_MULT = 1.0

# Lane DCA1HF (exploratoriu, pe hârtie, era 2026-12-26, decizia lui Mihai):
# aceeași scară ca DCA-1H (aceleași niveluri/ponderi 1/2/3, aceleași 12
# monede), doar ieșirea diferă — varianta „flip la Take Profit" testată
# 2026-12-26 pe aceleași 1002 setup-uri OOS ca baza: la țintă (extremul
# piciorului) poziția se închide integral (maker) și se deschide imediat
# invers, aceeași mărime (suma ponderilor umplute), intrare taker la prețul
# țintei, activă din bara următoare; stop flip dincolo de extrem
# +0,1×ATR14(1h la semnal), țintă flip originea piciorului, un singur flip
# per setup, fără invalidare/cap după flip. Rezultat test: +0,154R,
# 5,36 R/lună vs baza +0,120R / 4,19 — profil loterie: 31/333 flip-uri
# câștigă, 302 pierd puțin la stopul strâns.
DCA1HF_SYMBOLS = list(DCA_SYMBOLS)
DCA1HF_FLIP_STOP_ATR_MULT = 0.1

# Lane DCA1HM „DCA lună" (exploratoriu, pe hârtie, era 2026-12-28, decizia
# lui Mihai): aceeași scară ca DCA-1H (aceleași niveluri/ponderi 1/2/3,
# aceleași 12 monede), dar setup-ul e acceptat doar dacă declanșatorul MSS
# cade în ±3 zile de lună plină (long) / lună nouă (short) — varianta V2
# din testul de calendar 2026-12-28 (pre-înregistrat, contor 84): n=201,
# +0,445R, 3,10 R/lună, p=0,000087, trece Holm cumulat m=84, dar R/lună
# sub bază (4,19) — nu e câștigător după criteriul declarat, doar lane
# exploratoriu forward. Formula fazei lunii e IDENTICĂ cu scriptul de
# test (backtests/calendar20261228/backtest_calendar.py): vârstă lunară
# de la luna nouă de referință 2000-01-06 18:14 UTC, perioadă sinodică
# 29,530588853 zile. Setup-urile în afara ferestrei se jurnalizează
# SUPPRESSED cu motivul „moon_window" (nu intră în posterior/alerte).
# RETRAS 2026-12-28 (decizia lui Mihai): nu s-a replicat pe istoricul
# nevăzut 2020–2023 (docs/briefs/results/lunar-2026-12-28.md); implicit
# oprit în v2_scan (V2_DCA1HM=0), codul rămâne pentru istoric/rollback.
DCA1HM_SYMBOLS = list(DCA_SYMBOLS)
MOON_SYNODIC_DAYS = 29.530588853
MOON_REF_NEW_TS = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc).timestamp()
MOON_WINDOW_DAYS = 3


def moon_age_days(ts_ms):
    """Vârsta lunii în zile la ts_ms (0 = lună nouă, ~14,77 = lună plină)."""
    return ((ts_ms / 1000 - MOON_REF_NEW_TS) / 86400) % MOON_SYNODIC_DAYS


def _moon_dist_days(age, target):
    d = abs(age - target) % MOON_SYNODIC_DAYS
    return min(d, MOON_SYNODIC_DAYS - d)


def dca1hm_moon_ok(direction, sig_ts_ms):
    """Filtrul V2 exact: long doar ±3z de lună plină, short doar ±3z de nouă."""
    age = moon_age_days(sig_ts_ms)
    target = MOON_SYNODIC_DAYS / 2 if direction == 1 else 0
    return _moon_dist_days(age, target) <= MOON_WINDOW_DAYS


def dca_signal_from_event(symbol, ev, playbook="DCA1H", weights=None):
    """Semnal DCA dintr-un eveniment ladder al builderului (None dacă nu e ladder activ).

    `weights` (opțional, ex. DW3_WEIGHTS): înlocuiește ponderile scării pe
    aceleași niveluri de preț; None = ponderile evenimentului (DCA-1H, 1/2/3),
    comportament neschimbat.

    Motivele de suprimare ale detectorului stau în context["suppress"]
    (stop_too_tight, cost_gate pe geometria medie ponderată — identic cu
    motorul de backtest); `position_open` îl adaugă apelantul.
    """
    if ev.get("fails") or not ev.get("ladder"):
        return None
    d = ev["dir"]
    ladder = [(float(px), int(w)) for px, w in ev["ladder"]]
    if weights is not None:
        if len(weights) != len(ladder):
            raise ValueError(f"ponderi {weights} incompatibile cu scara de {len(ladder)} niveluri")
        ladder = [(px, int(w)) for (px, _w), w in zip(ladder, weights)]
    avg = sum(w * px for px, w in ladder) / sum(w for _, w in ladder)
    stop = float(ev["stop_px"])
    sl_pct = abs(avg - stop) / avg
    cost_r = (DCA_MAKER_FEE + DCA_FEE + DCA_SLIP) / sl_pct if sl_pct > 0 else None
    suppress = []
    if sl_pct < DCA_MIN_STOP_PCT:
        suppress.append("stop_too_tight")
    if cost_r is not None and cost_r > DCA_COST_GATE_R:
        suppress.append("cost_gate")
    info = ev.get("info") or {}
    return {
        "playbook": playbook,
        "symbol": symbol,
        "dir": d,
        "bar_ts": ev["t"],
        "entry_ref": avg,
        "entry_signal": ev["close"],
        "invalidare": stop,
        "tp1": float(ev["tp_px"]),
        "tp2": None,
        "valid_until_ms": ev["t"] + DCA_H1_MS,
        "context": {
            "regime": None,
            "cost_r": cost_r,
            "sl_pct_ref": sl_pct,
            "ladder": [[px, w] for px, w in ladder],
            "leg_origin": info.get("leg_origin"),
            "leg_extreme": info.get("leg_extreme"),
            "mss_swing": info.get("mss_swing"),
            "retr_extreme": info.get("retr_extreme"),
            "atr": ev.get("atr"),
            "suppress": suppress,
        },
    }
