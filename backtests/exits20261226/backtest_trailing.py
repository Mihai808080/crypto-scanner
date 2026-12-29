#!/usr/bin/env python3
"""Trailing stop DCA-1H: A (jumătate la țintă + trailing 1xATR pe rest) /
B (fără țintă, trailing 1xATR de la prima umplere), lot 6, local.
Aceleași setup-uri OOS ca baza; se re-simulează doar ieșirea.
Reguli exacte: variante-preregistrate-2026-12-26.md."""
import copy, json, os, sys
from datetime import datetime, timezone
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO); os.chdir(REPO)
import journal2  # noqa
from backtests.search import data, engine, hypotheses as H
from backtests.pb2 import stats
from backtests.pb3 import sim as s3
from backtests import money

END_MS = 1797206400000
CACHE = os.path.join(REPO, "backtests/search/.cache")
FEE, SLIP, MAKER_FEE = engine.FEE, engine.SLIP, engine.MAKER_FEE

def agg(ts):
    if not ts: return {"n": 0}
    rs = [t["r_net"] for t in ts]
    ci = stats.cluster_ci(rs, [stats.day_key(t["entry_ts"]) for t in ts])
    cum = peak = dd = 0.0
    for t in sorted(ts, key=lambda x: x["exit_ts"]):
        cum += t["r_net"]; peak = max(peak, cum); dd = max(dd, peak - cum)
    reasons = {}
    for t in ts: reasons[t["exit_reason"]] = reasons.get(t["exit_reason"], 0) + 1
    return {"n": len(ts), "exp": sum(rs)/len(rs), "ci": [ci.get("lo"), ci.get("hi")],
            "pf": stats.profit_factor(rs), "win": sum(1 for r in rs if r > 0)/len(ts),
            "sumR": sum(rs), "maxDD": dd, "reasons": reasons}

def combine(d, bars, fills, stop, exits, funding, ladder):
    """exits: [(frac, px, exit_ts, kind)] kind maker|taker. R in BANI pe riscul total alocat al scarii (29 dec. 2026, backtests/money.py), ca motorul de baza."""
    num = den = 0.0
    for (m, entry_px, kind, w) in fills:
        risk_i = abs(entry_px - stop)
        sl_pct = risk_i / entry_px
        fee_in, slip_in = (MAKER_FEE, 0.0) if kind == "maker" else (FEE, SLIP)
        net_i = 0.0
        for frac, px, exit_ts, ekind in exits:
            fee_out, slip_out = (MAKER_FEE, 0.0) if ekind == "maker" else (FEE, SLIP)
            gross = d * (px - entry_px) / risk_i
            f_r, _ = s3.funding_r(d, bars[m]["t"], exit_ts, funding, sl_pct)
            net_i += frac * (gross - (fee_in + fee_out)/sl_pct - (slip_in + slip_out)/sl_pct + f_r)
        num += w * risk_i * net_i
        den += w * risk_i
    return num / money.allocated_risk([(lv[0], lv[1]) for lv in ladder], stop)

def sim_variant(variant, d, bars, e, cap, ev, hyp, funding):
    """Re-simulează ieșirea unui setup DCA. None dacă nicio umplere (ca baza)."""
    step = hyp["step"]
    stop, tp = ev["stop_px"], ev["tp_px"]
    origin = ev["info"]["leg_origin"]
    trail_dist = 1.0 * ev["atr"]  # ATR14(1h) la semnal, fix
    levels = list(ev["ladder"])
    fills = []
    exits = []          # (frac, px, exit_ts, kind)
    reason = None
    exit_idx = None
    extreme = None      # extrem favorabil (B: de la prima umplere; A: după țintă)
    last = min(cap, len(bars) - 1)
    m = e
    while m <= last:
        b = bars[m]
        # --- faza A2: restul după țintă (fără cap superseded, până la finalul datelor)
        if variant == "A" and exits:
            if m >= len(bars):
                break
            b = bars[m]
            trail = extreme - d * trail_dist
            if (b["l"] <= trail) if d == 1 else (b["h"] >= trail):
                # CORECȚIE 2026-12-27: dacă bara deschide dincolo de stop,
                # ieșirea e la open, nu la nivelul stopului
                # (+0,141R greșit; corectat +0,130R).
                gap = (b["o"] < trail) if d == 1 else (b["o"] > trail)
                exits.append((0.5, b["o"] if gap else trail, b["t"] + step, "taker"))
                reason, exit_idx = "TP+TRAIL", m
                break
            if (b["c"] < origin) if d == 1 else (b["c"] > origin):
                if m + 1 < len(bars):
                    exits.append((0.5, bars[m+1]["o"], bars[m+1]["t"], "taker"))
                    reason, exit_idx = "TP+INVALID", m + 1
                else:
                    exits.append((0.5, b["c"], b["t"] + step, "taker"))
                    reason, exit_idx = "TP+PERIOD_END", m
                break
            extreme = max(extreme, b["h"]) if d == 1 else min(extreme, b["l"])
            if m == len(bars) - 1:
                exits.append((0.5, b["c"], b["t"] + step, "taker"))
                reason, exit_idx = "TP+PERIOD_END", m
                break
            m += 1
            continue
        # --- faza comună (A pre-țintă = baza; B fără țintă)
        if variant == "A" and fills and ((b["h"] > tp) if d == 1 else (b["l"] < tp)):
            exits.append((0.5, tp, b["t"] + step, "maker"))
            extreme = tp
            m += 1
            last = len(bars) - 1  # restul nu mai are cap superseded (pre-înregistrat)
            continue
        # stop efectiv din barele anterioare (B: max/min(stop inițial, trailing))
        eff_stop = stop
        if variant == "B" and extreme is not None:
            trail = extreme - d * trail_dist
            eff_stop = max(stop, trail) if d == 1 else min(stop, trail)
        # B conservator: dacă trailing-ul e dincolo de nivelul neumplut cel mai apropiat,
        # prețul îl atinge înaintea umplerii noi -> ieșire fără umpleri pe bara asta.
        # (Umpleri-întâi ar da profit instant pe unități umplute sub trailing.)
        if variant == "B" and fills and levels and eff_stop != stop:
            nearest = max(lv[0] for lv in levels) if d == 1 else min(lv[0] for lv in levels)
            trail_first = eff_stop > nearest if d == 1 else eff_stop < nearest
            if trail_first and ((b["l"] <= eff_stop) if d == 1 else (b["h"] >= eff_stop)):
                exits.append((1.0, eff_stop, b["t"] + step, "taker"))
                reason, exit_idx = "TRAIL", m
                break
        for lv in list(levels):
            f = engine.entry_fill(d, b, lv[0])
            if f is not None:
                fills.append((m, f[0], f[1], lv[1]))
                levels.remove(lv)
        if fills and ((b["l"] <= eff_stop) if d == 1 else (b["h"] >= eff_stop)):
            exits.append((1.0, eff_stop, b["t"] + step, "taker"))
            reason = "TRAIL" if (variant == "B" and eff_stop != stop) else "STOP"
            exit_idx = m
            break
        if (b["c"] < origin) if d == 1 else (b["c"] > origin):
            if fills:
                if m + 1 < len(bars):
                    exits.append((1.0, bars[m+1]["o"], bars[m+1]["t"], "taker"))
                    reason, exit_idx = "INVALID", m + 1
                else:
                    exits.append((1.0, b["c"], b["t"] + step, "taker"))
                    reason, exit_idx = "PERIOD_END", m
            break
        if variant == "B" and fills:
            extreme = (max(extreme, b["h"]) if extreme is not None else b["h"]) if d == 1 else \
                      (min(extreme, b["l"]) if extreme is not None else b["l"])
        m += 1
    if not fills:
        return None
    if reason is None:
        m = last
        if variant == "A" and exits:  # nu ar trebui să ajungă aici (A2 închide la final)
            exits.append((0.5, bars[m]["c"], bars[m]["t"] + step, "taker"))
            reason, exit_idx = "TP+PERIOD_END", m
        elif cap < len(bars) - 1:
            exits.append((1.0, bars[m]["c"], bars[m]["t"] + step, "taker"))
            reason, exit_idx = "SUPERSEDED", m
        else:
            exits.append((1.0, bars[m]["c"], bars[m]["t"] + step, "taker"))
            reason, exit_idx = "PERIOD_END", m
    r_net = combine(d, bars, fills, stop, exits, funding, ev["ladder"])
    return {"r_net": r_net, "exit_reason": reason, "exit_idx": exit_idx,
            "entry_ts": bars[fills[0][0]]["t"], "exit_ts": exits[-1][2],
            "n_fills": len(fills)}

def main():
    base_hyp = H.BY_ID_LOT6["DCA-1H"]
    ds1 = data.load_tf("1h", END_MS, CACHE); ds4 = data.load_tf("4h", END_MS, CACHE)
    fund = data.load_funding(END_MS, CACHE)
    bars_by = {s: data.to_bars(d["rows"]) for s, d in ds1.items()}
    ctx_by = {s: data.to_bars(d["rows"]) for s, d in ds4.items()}
    start = data.window_start("1h", END_MS, base_hyp["months"])
    bounds = stats.fold_bounds(start, END_MS)
    oos_months = (bounds[-1] - bounds[1]) / (30.4375 * 86400000)
    print("symbols", sorted(bars_by), "oos_months", round(oos_months, 2))

    # baza prin motorul original, cu înregistrarea setup-urilor tranzacționate
    recorded = {}   # (sym, sig_ts) -> (d, e, cap, ev)
    orig_resolve = engine.resolve_ladder
    cur = {}
    def recording_resolve(d, bars, e, cap, ev, hyp, funding):
        res = orig_resolve(d, bars, e, cap, ev, hyp, funding)
        if res is not None:
            recorded[(cur["sym"], ev["t"])] = (d, e, cap, copy.deepcopy(ev))
        return res
    engine.resolve_ladder = recording_resolve
    base_trades = []
    try:
        for sym, bars in bars_by.items():
            cur["sym"] = sym
            lg, tr = engine.process(sym, bars, fund.get(sym, []), base_hyp, start, None,
                                    ctx_bars=ctx_by[sym])
            base_trades.extend(tr)
    finally:
        engine.resolve_ladder = orig_resolve

    folds, excl = stats.assign_folds(base_trades, bounds)
    oos_base = [t for f in range(1, 5) for t in folds[f]]
    print("BASE", json.dumps(agg(oos_base)), "R/mo",
          round(sum(t["r_net"] for t in oos_base)/oos_months, 3), "excl", excl)

    results = {}
    def pack(name, trades):
        # fold-uri după entry_ts, aceleași bounds ca baza
        fl, _ = stats.assign_folds(trades, bounds)
        out = {"oos": agg(trades),
               "r_per_month": sum(t["r_net"] for t in trades)/oos_months,
               "trades_per_month": len(trades)/oos_months,
               "long": agg([t for t in trades if t["dir"] == 1]),
               "short": agg([t for t in trades if t["dir"] == -1]),
               "folds": {f: agg(fl[f]) for f in range(1, 5)},
               "years": {y: agg([t for t in trades
                                   if datetime.fromtimestamp(t["entry_ts"]/1000, timezone.utc).year == y])
                         for y in sorted({datetime.fromtimestamp(t["entry_ts"]/1000, timezone.utc).year
                                          for t in trades})}}
        results[name] = out
        print(name, json.dumps(out["oos"]), "R/mo", round(out["r_per_month"], 3))
        return out
    pack("B0-baza", oos_base)

    base_by_key = {(t["sym"], t["sig_ts"]): t for t in oos_base}
    for variant, name in [("A", "A-tp+trailing"), ("B", "B-trailing-intrare")]:
        trades, missing = [], 0
        for t in oos_base:
            key = (t["sym"], t["sig_ts"])
            if key not in recorded:
                missing += 1
                continue
            d, e, cap, ev = recorded[key]
            res = sim_variant(variant, d, bars_by[t["sym"]], e, cap, ev, base_hyp,
                              fund.get(t["sym"], []))
            if res is None:
                missing += 1
                continue
            trades.append(dict(res, sym=t["sym"], dir=d, sig_ts=t["sig_ts"]))
        out = pack(name, trades)
        out["missing_vs_base"] = missing
        # descompunere potrivită vs bază
        var_by_key = {(t["sym"], t["sig_ts"]): t for t in trades}
        common = set(base_by_key) & set(var_by_key)
        base_tp = [k for k in common if base_by_key[k]["exit_reason"] == "TP"]
        non_tp = [k for k in common if base_by_key[k]["exit_reason"] != "TP"]
        out["matched"] = {
            "common": len(common),
            "common_r_base": sum(base_by_key[k]["r_net"] for k in common),
            "common_r_var": sum(var_by_key[k]["r_net"] for k in common),
            "base_tp_n": len(base_tp),
            "base_tp_r_base": sum(base_by_key[k]["r_net"] for k in base_tp),
            "base_tp_r_var": sum(var_by_key[k]["r_net"] for k in base_tp),
            "base_non_tp_n": len(non_tp),
            "base_non_tp_r_base": sum(base_by_key[k]["r_net"] for k in non_tp),
            "base_non_tp_r_var": sum(var_by_key[k]["r_net"] for k in non_tp),
            "var_better_n": sum(1 for k in common if var_by_key[k]["r_net"] > base_by_key[k]["r_net"] + 1e-9),
            "var_worse_n": sum(1 for k in common if var_by_key[k]["r_net"] < base_by_key[k]["r_net"] - 1e-9),
            "var_equal_n": sum(1 for k in common if abs(var_by_key[k]["r_net"] - base_by_key[k]["r_net"]) <= 1e-9),
            "best_gain": max((var_by_key[k]["r_net"] - base_by_key[k]["r_net"] for k in common), default=None),
            "worst_loss": min((var_by_key[k]["r_net"] - base_by_key[k]["r_net"] for k in common), default=None)}
        diffs = [var_by_key[k]["r_net"] - base_by_key[k]["r_net"] for k in common]
        dci = stats.cluster_ci(diffs, [stats.day_key(base_by_key[k]["entry_ts"]) for k in common])
        out["matched"]["diff_exp"] = sum(diffs)/len(diffs)
        out["matched"]["diff_ci"] = [dci.get("lo"), dci.get("hi")]
        print(name, "matched", json.dumps(out["matched"]))
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_backtest.json")
    json.dump(results, open(out_path, "w"), indent=1, default=str)
    print("saved", out_path)

if __name__ == "__main__":
    main()
