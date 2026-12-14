"""Simulare generică SEARCH: o poziție per simbol, entry la open-ul barei următoare, stop intrabar (SL-first),
costuri complete, jurnal orb al TUTUROR semnalelor (inclusiv suprimate, cu motivul).

Convenții (identice cu PB6, ca rezultatele să fie comparabile; verificate prin test de paritate pe PB6):

- Semnal la închiderea barei i -> entry = open-ul barei i+1. R = |entry − stop|, stop = entry ∓ k×ATR14[i]
  (sau prețul propus de strategie, ex. linia Supertrend).
- Pe fiecare bară m >= e (inclusiv bara de intrare): 1) stop intrabar atins -> ieșire la stop (worst-case: câștigă
  față de orice condiție de ieșire din aceeași bară); 2) altfel, la închiderea barei: time-stop / ore-limită /
  condiția de ieșire a strategiei -> ieșire la open-ul barei m+1. Poziții rămase la capăt: ultimul close (`period_end`).
- Gating: `position_open` (semnal cât timp poziția rămâne deschisă; dacă strategia declară `flip_ok` și ieșirea e
  deja programată pe bara aceasta, intrarea opusă la același open e permisă), `stop_too_tight` (<0,15%),
  `cost` (cost_R > 0,25), `day_limit`, `stop_invalid`, `no_entry_bar`.
- Costuri: fee 0,05%/leg + slippage 0,02%/leg (2 leg-uri) + funding (real MEXC unde există, altfel estimare marcată).
"""

import features
from backtests.pb3 import sim as s3

from . import strategies as S

FEE, SLIP = s3.FEE, s3.SLIP
COST_GATE_R = s3.COST_GATE_R
MIN_STOP_PCT = s3.MIN_STOP_PCT
REASONS = ("position_open", "stop_too_tight", "cost", "day_limit", "stop_invalid", "no_entry_bar")


def _hour(b):
    return (b["t"] // S.H) % 24


def process(symbol, bars, ctx, spec, funding, eval_start_ms, eval_end_ms=None):
    """(jurnal complet de semnale, trade-uri). Semnalele cu t<eval_start sunt încălzire."""
    n = len(bars)
    step = S.TF_MS[spec["tf"]]
    sig, exl, exs, atr = ctx["sig"], ctx["exl"], ctx["exs"], ctx["atr"]
    stop_arr = ctx.get("stop_px")
    k = spec["stop_k"]
    max_hold, exit_hour = spec.get("max_hold"), spec.get("exit_hour")
    per_day = spec.get("max_per_day")
    flip_ok = spec["flip_ok"]
    log, trades = [], []
    pos = None            # poziția deschisă
    pend_exit = None      # (index_bară_de_execuție, motiv) programat la închiderea barei anterioare
    pend_entry = None     # (index_bară_de_intrare, dict_semnal)
    day_entries = {}

    def close_pos(px, idx, ts, reason, period_end=False):
        nonlocal pos
        d, entry, risk_px = pos["dir"], pos["entry"], pos["risk_px"]
        sl_pct = risk_px / entry
        r_gross = d * (px - entry) / risk_px
        fee_r, slip_r = 2 * FEE / sl_pct, 2 * SLIP / sl_pct
        f_r, f_est = s3.funding_r(d, pos["entry_ts"], ts, funding, sl_pct)
        hi = max(b["h"] for b in bars[pos["e"]:min(idx, n - 1) + 1])
        lo = min(b["l"] for b in bars[pos["e"]:min(idx, n - 1) + 1])
        mfe, mae = ((hi - entry) / risk_px, (lo - entry) / risk_px) if d == 1 else ((entry - lo) / risk_px, (entry - hi) / risk_px)
        t = {"sym": symbol, "dir": d, "side": "long" if d == 1 else "short", "sig_ts": pos["sig_ts"], "sig_idx": pos["sig_idx"],
             "entry": entry, "stop": pos["stop"], "entry_ts": pos["entry_ts"], "exit_idx": idx, "exit_ts": ts,
             "exit_reason": reason, "exit_px": px, "period_end": period_end, "sl_pct": sl_pct,
             "r_gross": r_gross, "fee_r": fee_r, "slip_r": slip_r, "funding_r": f_r, "funding_est": f_est,
             "r_net": r_gross - fee_r - slip_r + f_r, "hold_ms": ts - pos["entry_ts"], "mfe_r": mfe, "mae_r": mae,
             "row": pos["row"]}
        pos["row"]["exit_reason"], pos["row"]["r_net"] = reason, t["r_net"]
        trades.append(t)
        pos = None

    for i in range(n):
        b = bars[i]
        # 1) execuții la open-ul barei i (ieșire programată, apoi intrare programată)
        if pend_exit and pend_exit[0] == i and pos is not None:
            close_pos(b["o"], i, b["t"], pend_exit[1])
        if pend_exit and pend_exit[0] <= i:
            pend_exit = None
        if pend_entry and pend_entry[0] == i:
            _, s = pend_entry
            pend_entry = None
            e = i
            pos = {"dir": s["dir"], "entry": b["o"], "stop": s["stop"], "risk_px": abs(b["o"] - s["stop"]), "e": e,
                   "entry_ts": b["t"], "sig_ts": s["sig_ts"], "sig_idx": s["sig_idx"], "row": s["row"]}
        # 2) managementul poziției pe bara i
        stopped = False
        if pos is not None:
            d = pos["dir"]
            if (b["l"] <= pos["stop"]) if d == 1 else (b["h"] >= pos["stop"]):
                close_pos(pos["stop"], i, b["t"] + step, "STOP")
                stopped = True
                pend_exit = None
            else:
                why = None
                if max_hold and (i - pos["e"] + 1) >= max_hold:
                    why = "TIME"
                elif exit_hour is not None and _hour(b) == exit_hour:
                    why = "DAY_END"
                elif (exl[i] if d == 1 else exs[i]):
                    why = "RULE"
                if why:
                    if i + 1 < n:
                        pend_exit = (i + 1, why)
                    else:
                        close_pos(b["c"], i, b["t"] + step, "PERIOD_END", True)
        # 3) semnalul de la închiderea barei i
        d = sig[i]
        if d == 0 or b["t"] < eval_start_ms or (eval_end_ms is not None and b["t"] >= eval_end_ms):
            continue
        reasons = []
        row = {"sym": symbol, "t": b["t"], "dir": d, "side": "long" if d == 1 else "short", "close": b["c"],
               "atr": atr[i], "entry": None, "stop": None, "sl_pct": None, "cost_r": None,
               "reasons": reasons, "traded": False, "exit_reason": None, "r_net": None}
        log.append(row)
        if pos is not None and not (flip_ok and pend_exit and pend_exit[0] == i + 1):
            reasons.append("position_open")
        e = i + 1
        stop_px = None
        if e >= n:
            reasons.append("no_entry_bar")
        else:
            entry = bars[e]["o"]
            if stop_arr and stop_arr[i] is not None:
                stop_px = stop_arr[i]
            elif k:
                stop_px = entry - d * k * atr[i]
            if stop_px is None or (d == 1 and stop_px >= entry) or (d == -1 and stop_px <= entry):
                reasons.append("stop_invalid")
            else:
                row["entry"], row["stop"] = entry, stop_px
                row["sl_pct"] = abs(entry - stop_px) / entry
                row["cost_r"] = features.cost_r(2 * SLIP, FEE, row["sl_pct"])
                if row["sl_pct"] < MIN_STOP_PCT:
                    reasons.append("stop_too_tight")
                if row["cost_r"] > COST_GATE_R:
                    reasons.append("cost")
        if per_day:
            dk = b["t"] // S.DAY_MS
            if day_entries.get(dk, 0) >= per_day and not reasons:
                reasons.append("day_limit")
        if reasons:
            continue
        if per_day:
            day_entries[b["t"] // S.DAY_MS] = day_entries.get(b["t"] // S.DAY_MS, 0) + 1
        row["traded"] = True
        pend_entry = (e, {"dir": d, "stop": stop_px, "sig_ts": b["t"], "sig_idx": i, "row": row})
    if pos is not None:  # poziție rămasă la capătul datelor
        m = n - 1
        close_pos(bars[m]["c"], m, bars[m]["t"] + step, "PERIOD_END", True)
    return log, trades
