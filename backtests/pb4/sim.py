"""Simulare PB4: porți (volum, CVD, stop minim, cost, trade deschis), rezolvare trade, jurnal orb.

Reutilizează `backtests.pb3.sim.resolve_trade` (fără modificări de comportament;
PB3 are time-stop-ul ca parametru) și `funding_r`. Convenții (aceleași ca PB2/PB3):

- Entry = open-ul barei M15 următoare breakout-ului; stop = mijlocul cutiei
  înghețate; R = |entry − stop|; TP1 = entry ± 1,5R (50%), TP2 = entry ± 3R;
  după TP1, SL la entry de la bara URMĂTOARE; SL câștigă la atingere dublă;
  time-stop la închiderea celei de-a 32-a bare M15 (inclusiv bara de intrare).
- Fee 0,05%/leg × 2 leg-uri; slippage 0,02%/leg; funding −dir·Σrate/slPct
  (real MEXC unde istoricul acoperă intrarea, altfel estimare declarată).
- Gap la intrare: dacă open-ul barei de intrare e deja dincolo de stop,
  R ar fi <= 0 ⇒ suprimat `invalid_risk` (brief-ul nu definește cazul).
- Motivele de suprimare se acumulează (un rând poate avea mai multe).
"""

import features
from backtests.pb3 import sim as s3

from . import signals

FEE, SLIP = s3.FEE, s3.SLIP
COST_GATE_R = s3.COST_GATE_R
MIN_STOP_PCT = s3.MIN_STOP_PCT
TP1_R, TP2_R = 1.5, 3.0
TIME_STOP_BARS = 32
M15_MS = s3.M15_MS

REASONS = ("volume", "cvd_missing", "cvd_contra", "stop_too_tight", "cost", "open_trade",
           "invalid_risk", "no_entry_bar", "unresolved_end")


def build_events(bars, bars4h, thr):
    """(evenimente, episoade) pentru un prag de compresie `thr`."""
    ctx = signals.compression_context(bars4h, thr)
    k15 = signals.h4_index(bars, bars4h)
    return signals.detect(bars, k15, ctx, features.atr(bars, signals.ATR_PERIOD))


def process_events(symbol, bars, events, funding, variant, eval_start_ms, eval_end_ms=None):
    """Porți + simulare peste evenimente: (jurnal complet, trade-uri). Evenimentele din afara
    ferestrei [eval_start, eval_end) nu se evaluează (încălzire / după blocul de antrenare)."""
    log, trades, open_until = [], [], -1
    for ev in events:
        if ev["t"] < eval_start_ms or (eval_end_ms is not None and ev["t"] >= eval_end_ms):
            continue
        d, i = ev["dir"], ev["i"]
        reasons = []
        row = {"sym": symbol, "t": ev["t"], "dir": d, "side": ev["side"], "hi": ev["hi"], "lo": ev["lo"],
               "mid": ev["mid"], "atr4": ev["atr4"], "adx4": ev["adx4"], "pct4": ev["pct4"],
               "vol_ratio": ev["vol_ratio"], "cvd_delta": ev["cvd_delta"], "entry": None, "stop": None,
               "sl_pct": None, "cost_r": None, "reasons": reasons, "traded": False}
        log.append(row)
        if ev["vol_ratio"] is None or ev["vol_ratio"] < signals.VOL_MULT:
            reasons.append("volume")
        if variant["cvd"]:
            if ev["cvd_delta"] is None:
                reasons.append("cvd_missing")
            elif ev["cvd_delta"] * d <= 0:
                reasons.append("cvd_contra")
        e, stop = i + 1, ev["mid"]
        row["stop"] = stop
        if e >= len(bars):
            reasons.append("no_entry_bar")
        else:
            entry = bars[e]["o"]
            row["entry"] = entry
            risk = (entry - stop) * d
            if risk <= 0:
                reasons.append("invalid_risk")
            else:
                row["sl_pct"] = risk / entry
                row["cost_r"] = features.cost_r(2 * SLIP, FEE, row["sl_pct"])
                if row["sl_pct"] < MIN_STOP_PCT:
                    reasons.append("stop_too_tight")
                if row["cost_r"] > COST_GATE_R:
                    reasons.append("cost")
        if i < open_until:
            reasons.append("open_trade")
        if reasons:
            continue
        tp1, tp2 = entry + d * TP1_R * risk, entry + d * TP2_R * risk
        res = s3.resolve_trade(d, bars, e, stop, tp1, tp2, funding, time_stop=TIME_STOP_BARS)
        if res is None:
            reasons.append("unresolved_end")
            continue
        open_until = res["exit_idx"]
        row["traded"] = True
        trades.append(dict(res, sym=symbol, dir=d, side=ev["side"], sig_ts=ev["t"], tp1=tp1, tp2=tp2,
                           cvd_delta=ev["cvd_delta"]))
    return log, trades
