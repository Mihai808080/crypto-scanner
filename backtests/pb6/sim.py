"""Simulare PB6: poziție unică per simbol, porți, rezolvare (stop 2×ATR / canal invers), jurnal orb.

Convenții (brief §3–§4; alegeri scrise înainte de rezultate):

- Entry = open-ul barei i+1. Stop = entry ∓ 2×ATR(14,4h) la bara de semnal i; R = 2×ATR.
- Pe fiecare bară m ≥ e (inclusiv bara de intrare — închiderea ei e ulterioară entry-ului):
  1) stop intrabar (low ≤ stop long / high ≥ stop short) → ieșire la stop, bara m; câștigă
     față de condiția de canal din aceeași bară (worst-case);
  2) altfel, close_m dincolo de canalul invers de 10 bare (i.e. de M bare) → ieșire la
     open-ul barei m+1 (fără fill dacă nu există bara m+1 → `period_end` la ultimul close).
- Pozițiile rămase deschise la sfârșitul datelor se închid la ultimul close, marcate `period_end`.
- Poziție unică per simbol: un semnal cât timp poziția e deschisă (inclusiv bara în care
  se declanșează ieșirea pe canal, a cărei execuție e la open-ul barei următoare) se loghează
  `position_open`. Un semnal la bara în care stopul a închis deja poziția e valid.
- Costuri: fee 0,05%/leg, slippage 0,02%/leg × 2 leg-uri (R net = brut − fee_r − slip_r + funding_r).
  Poarta de cost folosește `features.cost_r(2*SLIP, FEE, sl_pct)` (convenția PB3–PB5, aceeași formulă).
- Funding: `backtests.pb3.sim.funding_r` — real (MEXC) dacă istoricul acoperă intrarea, altfel
  estimare marcată (`funding_est`). exit_ts pentru ieșire pe stop = închiderea barei (limită
  superioară, ca la PB3 `bar.t + pas`); pentru ieșire pe canal = open-ul barei m+1.
- Motivele de suprimare se acumulează (un rând poate avea mai multe).
"""

import features
from backtests.pb3 import sim as s3

from . import signals

FEE, SLIP = s3.FEE, s3.SLIP
COST_GATE_R = s3.COST_GATE_R
MIN_STOP_PCT = s3.MIN_STOP_PCT
STOP_ATR_MULT = 2.0
H4_MS = signals.H4_MS

REASONS = ("ema_filter", "position_open", "stop_too_tight", "cost", "no_entry_bar")


def resolve(d, bars, e, atr, n_exit, funding):
    """Rezolvă o poziție intrată la open-ul barei e (ATR de la semnal). Mereu rezolvată (period_end la final)."""
    entry = bars[e]["o"]
    risk_px = STOP_ATR_MULT * atr
    stop = entry - d * risk_px
    sl_pct = risk_px / entry
    reason = px = exit_idx = None
    exit_ts = None
    period_end = False
    for m in range(e, len(bars)):
        b = bars[m]
        if (b["l"] <= stop) if d == 1 else (b["h"] >= stop):
            reason, px, exit_idx, exit_ts = "STOP", stop, m, b["t"] + H4_MS
            break
        if signals.exit_signal(bars, m, d, n_exit):
            if m + 1 < len(bars):
                reason, px, exit_idx, exit_ts = "CHANNEL", bars[m + 1]["o"], m + 1, bars[m + 1]["t"]
                break
            reason, px, exit_idx, exit_ts, period_end = "PERIOD_END", b["c"], m, b["t"] + H4_MS, True
            break
    if reason is None:
        m = len(bars) - 1
        reason, px, exit_idx, exit_ts, period_end = "PERIOD_END", bars[m]["c"], m, bars[m]["t"] + H4_MS, True
    r_gross = d * (px - entry) / risk_px
    fee_r, slip_r = 2 * FEE / sl_pct, 2 * SLIP / sl_pct
    entry_ts = bars[e]["t"]
    f_r, f_est = s3.funding_r(d, entry_ts, exit_ts, funding, sl_pct)
    last = min(exit_idx, len(bars) - 1)
    mfe, mae = _excursions(d, entry, risk_px, bars[e:last + 1])
    return {"entry": entry, "stop": stop, "entry_ts": entry_ts, "exit_idx": exit_idx, "exit_ts": exit_ts,
            "exit_reason": reason, "exit_px": px, "period_end": period_end, "sl_pct": sl_pct,
            "r_gross": r_gross, "fee_r": fee_r, "slip_r": slip_r, "funding_r": f_r, "funding_est": f_est,
            "r_net": r_gross - fee_r - slip_r + f_r,
            "hold_ms": exit_ts - entry_ts, "mfe_r": mfe, "mae_r": mae}


def _excursions(d, entry, risk_px, bars):
    hi = max(b["h"] for b in bars)
    lo = min(b["l"] for b in bars)
    if d == 1:
        return (hi - entry) / risk_px, (lo - entry) / risk_px
    return (entry - lo) / risk_px, (entry - hi) / risk_px


def process(symbol, bars, funding, variant, eval_start_ms, eval_end_ms=None):
    """Porți + simulare: (jurnal complet de semnale, trade-uri).

    Semnalele cu t < eval_start sunt încălzire; cele cu t >= eval_end nu se evaluează.
    Starea de poziție pornește goală la începutul ferestrei evaluate.
    """
    ema, atr = signals.indicators(bars)
    events = signals.detect(bars, variant["n_entry"], ema, atr)
    log, trades, open_until = [], [], -1  # open_until = indicele barei la care poziția se închide
    for ev in events:
        if ev["t"] < eval_start_ms or (eval_end_ms is not None and ev["t"] >= eval_end_ms):
            continue
        d, i = ev["dir"], ev["i"]
        reasons = []
        row = {"sym": symbol, "t": ev["t"], "dir": d, "side": ev["side"], "close": ev["close"],
               "ch_hi": ev["ch_hi"], "ch_lo": ev["ch_lo"], "ema": ev["ema"], "atr": ev["atr"],
               "ema_ok": ev["ema_ok"], "entry": None, "stop": None, "sl_pct": None, "cost_r": None,
               "reasons": reasons, "traded": False, "exit_reason": None, "r_net": None}
        log.append(row)
        if variant["ema_filter"] and not ev["ema_ok"]:
            reasons.append("ema_filter")
        e = i + 1
        if e >= len(bars):
            reasons.append("no_entry_bar")
        else:
            entry = bars[e]["o"]
            risk_px = STOP_ATR_MULT * ev["atr"]
            row["entry"], row["stop"] = entry, entry - d * risk_px
            row["sl_pct"] = risk_px / entry
            row["cost_r"] = features.cost_r(2 * SLIP, FEE, row["sl_pct"])
            if row["sl_pct"] < MIN_STOP_PCT:
                reasons.append("stop_too_tight")
            if row["cost_r"] > COST_GATE_R:
                reasons.append("cost")
        if i < open_until:
            reasons.append("position_open")
        if reasons:
            continue
        res = resolve(d, bars, e, ev["atr"], variant["n_exit"], funding)
        # semnalele de pe barele < exit_idx sunt `position_open`: la ieșire pe canal, bara semnalului
        # de ieșire (m) e cu 1 înainte de exit_idx=m+1; la stop, semnalul de pe bara stopului e valid
        open_until = res["exit_idx"]
        row["traded"], row["exit_reason"], row["r_net"] = True, res["exit_reason"], res["r_net"]
        trades.append(dict(res, sym=symbol, dir=d, side=ev["side"], sig_ts=ev["t"], sig_idx=i))
    return log, trades
