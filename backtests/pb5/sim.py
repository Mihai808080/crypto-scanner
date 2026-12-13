"""Simulare PB5: porți, rezolvare trade (TP1 1R 50%, TP2 3R, time-stop 48), jurnal orb.

Reutilizează `backtests.pb3.sim.resolve_trade` (fără modificări de comportament; time-stop-ul
e parametru existent). Convenții (aceleași ca PB2–PB4):

- Entry = open-ul barei M15 următoare reclaim-ului; stop = extremul sweep-ului ± 0,1×ATR(14,M15)
  de la bara de reclaim; R = |entry − stop|; TP1 = entry ± 1R (50%), apoi SL la entry de la bara
  URMĂTOARE; TP2 = entry ± 3R; time-stop la închiderea celei de-a 48-a bare (inclusiv intrarea);
  SL câștigă la atingere dublă.
- Fee 0,05%/leg × 2; slippage 0,02%/leg; funding −dir·Σrate(settle ∈ (entry, exit])/slPct, DOAR cu
  settle-uri reale. Trade-urile al căror holding iese din acoperirea reală (exit după ultimul settle
  + 8h, sau entry înainte de primul settle) se exclud din rezultate și se numără
  (`funding_out_of_coverage`) — nu se estimează.
- Gap la intrare: dacă open-ul de intrare e deja dincolo de stop, R <= 0 ⇒ `invalid_risk`.
- Motivele de suprimare se acumulează (un rând poate avea mai multe).
"""

import features
from backtests.pb3 import sim as s3

from . import signals

FEE, SLIP = s3.FEE, s3.SLIP
COST_GATE_R = s3.COST_GATE_R
MIN_STOP_PCT = s3.MIN_STOP_PCT
STOP_BUF_ATR = 0.1
TP1_R, TP2_R = 1.0, 3.0
TIME_STOP_BARS = 48
M15_MS = s3.M15_MS

REASONS = ("breakout", "no_reclaim", "episode_ended", "stop_too_tight", "cost", "open_trade",
           "invalid_risk", "no_entry_bar", "unresolved_end", "funding_out_of_coverage")


def build_events(bars, bars4h, funding, cfg):
    ctx = signals.pivot_context(bars4h)
    k15 = signals.h4_index(bars, bars4h)
    return signals.detect(bars, k15, ctx, features.atr(bars, 14), funding, cfg["enter_hi"], cfg["enter_lo"])


def covered(entry_ts, exit_ts, funding):
    """Holding-ul e în acoperirea reală: entry >= primul settle și exit <= ultimul settle + 8h."""
    return bool(funding) and entry_ts >= funding[0]["settleTime"] \
        and exit_ts <= funding[-1]["settleTime"] + signals.SETTLE_MS


def process_events(symbol, bars, events, funding, eval_start_ms, eval_end_ms=None):
    """Porți + simulare peste evenimente: (jurnal complet, trade-uri). Evenimentele din afara
    ferestrei [eval_start, eval_end) nu se evaluează (încălzire / după blocul de antrenare)."""
    log, trades, open_until = [], [], -1
    for ev in events:
        if ev["t"] < eval_start_ms or (eval_end_ms is not None and ev["t"] >= eval_end_ms):
            continue
        d, i = ev["dir"], ev["i"]
        reasons = [] if ev["outcome"] == "reclaim" else [ev["outcome"]]
        row = {"sym": symbol, "t": ev["t"], "dir": d, "side": ev["side"], "outcome": ev["outcome"],
               "level": ev["level"], "pct": ev["pct"], "rate": ev["rate"], "ties": ev["ties"], "crowd": ev["crowd"],
               "ep_t_start": ev["ep_t_start"], "entry": None, "stop": None, "sl_pct": None,
               "cost_r": None, "reasons": reasons, "traded": False}
        log.append(row)
        if ev["outcome"] != "reclaim":
            continue
        e = i + 1
        stop = (ev["ext"] + STOP_BUF_ATR * ev["atr15"]) if d == -1 else (ev["ext"] - STOP_BUF_ATR * ev["atr15"])
        row["stop"] = stop
        entry = risk = None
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
        if not covered(res["entry_ts"], res["exit_ts"], funding):
            reasons.append("funding_out_of_coverage")
            continue
        open_until = res["exit_idx"]
        row["traded"] = True
        trades.append(dict(res, sym=symbol, dir=d, side=ev["side"], sig_ts=ev["t"], tp1=tp1, tp2=tp2,
                           pct=ev["pct"], rate=ev["rate"], ties=ev["ties"], crowd=ev["crowd"]))
    return log, trades
