#!/usr/bin/env python3
"""Flip la TP pe DCA-1H, lot 6, local. Aceleași setup-uri OOS ca baza;
trade original identic cu baza, flip doar pe TP-uri.
Reguli exacte: varianta-preregistrata-2026-12-26.md."""
import copy, json, os, statistics, sys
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

def sim_flip(d, bars, e, cap, ev, hyp, funding):
    """Re-simulează scara originală până la TP; dacă TP, simulează flip-ul.
    Returnează None dacă baza nu iese TP (sau nicio umplere)."""
    step = hyp["step"]
    stop, tp = ev["stop_px"], ev["tp_px"]
    origin = ev["info"]["leg_origin"]
    levels = list(ev["ladder"])
    fills = []
    last = min(cap, len(bars) - 1)
    m_tp = None
    for m in range(e, last + 1):
        b = bars[m]
        if fills and ((b["h"] > tp) if d == 1 else (b["l"] < tp)):
            m_tp = m
            break
        for lv in list(levels):
            f = engine.entry_fill(d, b, lv[0])
            if f is not None:
                fills.append((m, f[0], f[1], lv[1]))
                levels.remove(lv)
        if fills and ((b["l"] <= stop) if d == 1 else (b["h"] >= stop)):
            return None
        if (b["c"] < origin) if d == 1 else (b["c"] > origin):
            return None
    if m_tp is None or not fills:
        return None
    # --- flip: direcție inversă, intrare la tp.
    # CORECȚIE 2026-12-27: stopul se verifică și în bara țintei (SL-first,
    # conservator) — varianta inițială îl verifica abia din bara următoare,
    # ceea ce umfla rezultatul (+0,154R greșit; corectat +0,090R).
    fd = -d
    flip_stop = tp + d * 0.1 * ev["atr"]
    flip_target = origin
    entry_ts = bars[m_tp]["t"] + step
    exit_px = exit_ts = reason = None
    b_tp = bars[m_tp]
    if (b_tp["l"] <= flip_stop) if fd == 1 else (b_tp["h"] >= flip_stop):
        exit_px, exit_ts, reason = flip_stop, b_tp["t"] + step, "FLIP_STOP"
    for m in range(m_tp + 1, len(bars)) if reason is None else []:
        b = bars[m]
        if (b["l"] <= flip_stop) if fd == 1 else (b["h"] >= flip_stop):
            exit_px, exit_ts, reason = flip_stop, b["t"] + step, "FLIP_STOP"
            break
        if (b["h"] > flip_target) if fd == 1 else (b["l"] < flip_target):
            exit_px, exit_ts, reason = flip_target, b["t"] + step, "FLIP_TP"
            break
    if reason is None:
        b = bars[-1]
        exit_px, exit_ts, reason = b["c"], b["t"] + step, "FLIP_PERIOD_END"
    # mărime: cantitate = suma ponderilor umplute; risc total original Σ w·risc_i
    qty = sum(w for (_, _, _, w) in fills)
    # unitatea setup-ului original = BANI pe riscul total alocat al scarii (29 dec. 2026, backtests/money.py)
    den = money.allocated_risk([(lv[0], lv[1]) for lv in ev["ladder"]], stop)
    gross_cur = qty * fd * (exit_px - tp)
    fee_out, slip_out = (MAKER_FEE, 0.0) if reason == "FLIP_TP" else (FEE, SLIP)
    cost_cur = qty * ((FEE + SLIP) * tp + (fee_out + slip_out) * exit_px)
    # funding: funding_r cu sl_pct=1 dă -fd*Σrate; currency = acel factor × notional intrare
    f_factor, _ = s3.funding_r(fd, entry_ts, exit_ts, funding, 1.0)
    fund_cur = f_factor * qty * tp
    net_cur = gross_cur - cost_cur + fund_cur
    return {"flip_r_orig": net_cur / den,
            "flip_r_own": net_cur / (qty * 0.1 * ev["atr"]),
            "flip_reason": reason, "flip_exit_ts": exit_ts,
            "flip_hold_h": (exit_ts - entry_ts) / 3600000}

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

    recorded = {}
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

    flip_trades, flips, missing = [], [], 0
    for t in oos_base:
        nt = dict(t)
        if t["exit_reason"] == "TP":
            key = (t["sym"], t["sig_ts"])
            if key not in recorded:
                missing += 1
            else:
                d, e, cap, ev = recorded[key]
                res = sim_flip(d, bars_by[t["sym"]], e, cap, ev, base_hyp,
                               fund.get(t["sym"], []))
                if res is None:
                    missing += 1
                else:
                    nt["r_net"] = t["r_net"] + res["flip_r_orig"]
                    nt["exit_ts"] = res["flip_exit_ts"]
                    nt["exit_reason"] = "TP+" + res["flip_reason"].replace("FLIP_", "FLIP")
                    flips.append(dict(res, sym=t["sym"], dir=d, sig_ts=t["sig_ts"],
                                      entry_ts=t["entry_ts"], base_r=t["r_net"]))
        flip_trades.append(nt)
    out = pack("FLIP-total", flip_trades)
    out["missing_tp"] = missing

    fr = [f["flip_r_orig"] for f in flips]
    fro = [f["flip_r_own"] for f in flips]
    reasons = {}
    for f in flips: reasons[f["flip_reason"]] = reasons.get(f["flip_reason"], 0) + 1
    ci = stats.cluster_ci(fr, [stats.day_key(f["entry_ts"]) for f in flips]) if flips else {}
    out["flip_contribution"] = {
        "n_flips": len(flips), "win": sum(1 for r in fr if r > 0),
        "lose": sum(1 for r in fr if r <= 0), "sumR_orig_units": sum(fr),
        "exp_per_flip": sum(fr)/len(fr) if fr else None,
        "exp_ci": [ci.get("lo"), ci.get("hi")],
        "exp_per_setup_all": sum(fr)/len(oos_base),
        "pf_orig_units": stats.profit_factor(fr),
        "best": max(fr) if fr else None, "worst": min(fr) if fr else None,
        "reasons": reasons,
        "own_r_exp": sum(fro)/len(fro) if fro else None,
        "own_r_median": statistics.median(fro) if fro else None,
        "hold_h_median": statistics.median([f["flip_hold_h"] for f in flips]) if flips else None,
        "by_dir": {str(dd): {"n": len([f for f in flips if f["dir"] == dd]),
                             "sumR": sum(f["flip_r_orig"] for f in flips if f["dir"] == dd)}
                   for dd in (1, -1)},
        "by_reason_sumR": {r: sum(f["flip_r_orig"] for f in flips if f["flip_reason"] == r)
                           for r in reasons}}
    print("FLIP contribution", json.dumps(out["flip_contribution"]))

    # diferență pereche total vs bază (= contribuția flip pe toate setup-urile)
    diffs = [nt["r_net"] - t["r_net"] for nt, t in zip(flip_trades, oos_base)]
    dci = stats.cluster_ci(diffs, [stats.day_key(t["entry_ts"]) for t in oos_base])
    out["matched"] = {"diff_exp": sum(diffs)/len(diffs), "diff_ci": [dci.get("lo"), dci.get("hi")],
                      "better_n": sum(1 for x in diffs if x > 1e-9),
                      "worse_n": sum(1 for x in diffs if x < -1e-9),
                      "equal_n": sum(1 for x in diffs if abs(x) <= 1e-9)}
    print("FLIP matched", json.dumps(out["matched"]))
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_backtest.json")
    json.dump(results, open(out_path, "w"), indent=1, default=str)
    print("saved", out_path)

if __name__ == "__main__":
    main()
