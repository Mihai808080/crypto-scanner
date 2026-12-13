"""Entrypoint backtest PB1X: date -> (etapa mde) -> (etapa oos) -> raport.

  python3 -m backtests.pb1x.run --stage mde   # descarcă date; calculează pașii ROUND_STEP (primele 30 de zile);
                                              # simulează DOAR blocul de antrenare pe seria TĂIATĂ la granița
                                              # antrenare/OOS; scrie PB1X-mde.json — de comis ÎNAINTE de cifrele OOS
  python3 -m backtests.pb1x.run --stage oos   # refuză fără PB1X-mde.json; verifică amprenta datelor, pașii și
                                              # reproduce n de antrenare; OOS + raport + jurnal semnale
  python3 -m backtests.pb1x.run --synthetic   # rulare uscată fără rețea/credențiale

Detectorul SFP din `sfp.py` e folosit neschimbat. Etapa `mde` nu vede nicio bară după granița antrenare/OOS.
"""

import argparse
import csv
import json
import multiprocessing as mp
import os
import sys

from backtests.pb2 import stats
from backtests.pb3.run import SYMBOLS, default_end_ms, iso  # noqa: F401

from . import data, report, signals, sim

MONTHS = 36
VARIANTS = {
    "main": {"grade_a_only": False, "desc": "varianta principală (toate gradele, long+short)"},
    "a_gradeA": {"grade_a_only": True, "desc": "(a) doar grad A (funding extrem pe partea aglomerată)"},
    "b_doge_sol": {"grade_a_only": False, "symbols": ("DOGEUSDT", "SOLUSDT"),
                   "desc": "(b) doar DOGE+SOL (replicarea validării originale pe 36 de luni)"},
}
TOTAL_VARIANTS_PROJECT = 21   # 18 (PB2–PB6, PB2b) + 3 PB1X
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS = os.path.join(ROOT, "docs", "briefs", "results")
CACHE = os.path.join(ROOT, "backtests", "pb1x", ".cache")
_G = {}   # date partajate cu procesele fork


def load_synthetic():
    out = {}
    for n, sym in enumerate(SYMBOLS[:4]):
        b5 = data.synthetic_bars(40 * 96, seed=n + 31, price=100.0 * (n + 1))
        out[sym] = {"b5": _to_m5(b5), "funding": [], "src5": "sintetic", "cvd_proxy_bars": 0}
    first = out[SYMBOLS[0]]["b5"][0]["t"]
    end = out[SYMBOLS[0]]["b5"][-1]["t"] + data.M5_MS
    return out, first + data.WARMUP_MS, end


def _to_m5(b15):
    """Serie sintetică M5 din M15 (3 bare M5 per M15, fără a inventa piață: doar pentru rularea uscată)."""
    out = []
    for b in b15:
        step = (b["c"] - b["o"]) / 3
        p = b["o"]
        for k in range(3):
            c = p + step
            out.append({"t": b["t"] + k * data.M5_MS, "o": p, "h": max(p, c) + abs(step) * 0.5 + b["o"] * 0.0004,
                        "l": min(p, c) - abs(step) * 0.5 - b["o"] * 0.0004, "c": c, "v": b["v"] / 3, "tb": b["tb"] / 3})
            p = c
    return out


def _events_for(args):
    sym, step, eval_start, eval_end, trunc = args
    d = _G["dataset"][sym]
    bars = d["b5"] if trunc is None else [b for b in d["b5"] if b["t"] + data.M5_MS <= trunc]
    fund = signals.funding_series(d["funding"])
    return sym, signals.detect(bars, step, fund, eval_start, eval_end)


def compute_events(dataset, steps, eval_start, eval_end, trunc=None, workers=None):
    """{sym: [eveniment]}; paralel pe simboluri (fork). `trunc` taie seria (etapa mde)."""
    _G["dataset"] = dataset
    jobs = [(s, steps[s][0], eval_start, eval_end, trunc) for s in dataset]
    if workers == 1 or len(jobs) == 1:
        return dict(map(_events_for, jobs))
    with mp.get_context("fork").Pool(workers or min(len(jobs), os.cpu_count() or 2)) as pool:
        return dict(pool.map(_events_for, jobs))


def simulate(dataset, events, trunc=None):
    """{variantă: {log, trades}} din evenimente deja calculate (aceleași pentru toate variantele)."""
    res = {v: {"log": [], "trades": []} for v in VARIANTS}
    for sym, d in dataset.items():
        bars = d["b5"] if trunc is None else [b for b in d["b5"] if b["t"] + data.M5_MS <= trunc]
        for v, cfg in VARIANTS.items():
            if "symbols" in cfg and sym not in cfg["symbols"]:
                continue
            lg, tr = sim.process(sym, bars, d["funding"], events[sym], cfg)
            for row in lg:
                row["variant"] = v
            res[v]["log"].extend(lg)
            res[v]["trades"].extend(tr)
    return res


def mde_stage(res, dataset, bounds, eval_start, fingerprint, steps, start_ms, end_ms):
    day = stats.DAY_MS
    train_days = (bounds[1] - eval_start) / day
    oos_days = (bounds[-1] - bounds[1]) / day
    out = {"brief": "PB1X", "start_ms": start_ms, "end_ms": end_ms, "eval_start_ms": eval_start, "bounds": bounds,
           "fingerprint": fingerprint, "train_days": train_days, "oos_days": oos_days,
           "round_steps": {s: {"step": v[0], "source": v[1]} for s, v in steps.items()},
           "params": {"target_r": stats.TARGET_R, "alpha": stats.ALPHA, "power": stats.POWER,
                      "sd_fallback": stats.SD_FALLBACK, "min_train_n": stats.MIN_TRAIN_N, "min_n_gate": 100},
           "variants": {}}
    for v, r in res.items():
        folds, _ = stats.assign_folds(r["trades"], bounds)
        out["variants"][v] = {}
        for sym in dataset:
            if "symbols" in VARIANTS[v] and sym not in VARIANTS[v]["symbols"]:
                continue
            rs = [t["r_net"] for t in folds[0] if t["sym"] == sym]
            _, sd = stats.mean_sd(rs)
            src = "bloc antrenare"
            if len(rs) < stats.MIN_TRAIN_N or sd is None:
                sd, src = stats.SD_FALLBACK, "fallback documentat σ=1,2R (antrenare <30 trade-uri)"
            n_req = stats.mde_n(sd)
            rate = len(rs) / train_days
            proj = rate * oos_days
            need = max(100, n_req)
            out["variants"][v][sym] = {
                "n_train": len(rs), "sd": sd, "sd_source": src, "n_req": n_req, "n_needed_for_verdict": need,
                "train_rate_per_day": rate, "projected_oos_n": proj, "projection_ratio": proj / need,
                "projection_passes": proj >= need,
                "mde_r_at_projected_n": stats.mde_effect(sd, round(proj)) if proj >= 1 else None}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["mde", "oos", "all"], default="all")
    ap.add_argument("--synthetic", action="store_true", help="rulare uscată, fără rețea")
    ap.add_argument("--end-ms", type=int, help="sfârșit fixat (reproducere)")
    ap.add_argument("--cache", default=CACHE)
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=None)
    a = ap.parse_args(argv)

    if a.synthetic:
        dataset, start_ms, end_ms = load_synthetic()
        out_dir = a.out or os.path.join(ROOT, "backtests", "pb1x", "out_dry")
        parity, stage = {}, "all"
        eval_start = start_ms + 2 * data.DAY_MS    # sintetic: perioadă scurtă, 2 zile pentru pas
    else:
        out_dir = a.out or RESULTS
        mde_file = os.path.join(out_dir, "PB1X-mde.json")
        if a.stage == "oos" and not os.path.exists(mde_file):
            sys.exit("REFUZ: lipsește PB1X-mde.json — rulează întâi --stage mde (brief §5).")
        end_ms = a.end_ms
        if end_ms is None and a.stage == "oos" and os.path.exists(mde_file):
            end_ms = json.load(open(mde_file))["end_ms"]  # reproducere exactă a perioadei înghețate
        end_ms = end_ms or default_end_ms()
        start_ms = data.months_back(end_ms, MONTHS)
        dataset, parity = data.load_real(SYMBOLS, start_ms, end_ms, a.cache)
        stage = a.stage
        eval_start = start_ms + data.STEP_WARM_MS
    os.makedirs(out_dir, exist_ok=True)
    warm = (eval_start - start_ms)
    closes = {s: [b["c"] for b in d["b5"] if start_ms <= b["t"] < eval_start] for s, d in dataset.items()}
    steps = signals.derive_steps(list(dataset), closes)
    fingerprint = {s: {"5m": data.bars_hash(d["b5"]), "n5": len(d["b5"]), "funding_n": len(d["funding"]),
                       "src5": d["src5"], "cvd_proxy_bars": d["cvd_proxy_bars"]} for s, d in dataset.items()}
    bounds = stats.fold_bounds(start_ms, end_ms)
    mde_path = os.path.join(out_dir, "PB1X-mde.json")

    if stage in ("mde", "all"):
        ev = compute_events(dataset, steps, eval_start, bounds[1], trunc=bounds[1], workers=a.workers)
        res = simulate(dataset, ev, trunc=bounds[1])   # DOAR antrenare: serie tăiată, nicio bară OOS vizibilă
        mde = mde_stage(res, dataset, bounds, eval_start, fingerprint, steps, start_ms, end_ms)
        mde["frozen_params"] = {"BUFFER": 0.0005, "TOL": 0.0008, "PIVOT_K": 2, "EQ_LOOKBACK": 150, "CVD_WIN": 12,
                                "MIN_STOP_PCT": 0.0015, "FUNDING_PCTILE": 0.80, "WINDOWS": "07:00-08:30, 13:00-14:30 UTC",
                                "fee": sim.FEE, "slip": sim.SLIP, "months": MONTHS, "symbols": list(dataset),
                                "step_warmup_days": warm // data.DAY_MS, "signal_lookback_bars": signals.LOOKBACK,
                                "stage_mde_truncated_at_ms": bounds[1]}
        with open(mde_path, "w") as f:
            json.dump(mde, f, indent=1)
        print(f"MDE scris: {mde_path} (perioadă {iso(start_ms)} → {iso(end_ms)} UTC)")
        print("ROUND_STEP:", {s: v[0] for s, v in steps.items()})
        for v, per in mde["variants"].items():
            for sym, m in per.items():
                print(f"  {v}/{sym}: n_train={m['n_train']} σ={m['sd']:.3f}R ({m['sd_source'][:12]}) n_req={m['n_req']} "
                      f"proiecție OOS={m['projected_oos_n']:.1f} vs necesar {m['n_needed_for_verdict']} -> "
                      f"{'trece' if m['projection_passes'] else 'SUB'}")
    if stage in ("oos", "all"):
        if not os.path.exists(mde_path):
            sys.exit("REFUZ: lipsește PB1X-mde.json — rulează întâi --stage mde (brief §5).")
        with open(mde_path) as f:
            mde = json.load(f)
        if mde["fingerprint"] != fingerprint or mde["bounds"] != bounds:
            sys.exit("REFUZ: datele/perioada diferă de cele din MDE — rulează din nou --stage mde.")
        if {s: {"step": v[0], "source": v[1]} for s, v in steps.items()} != mde["round_steps"]:
            sys.exit("REFUZ: pașii ROUND_STEP diferă de cei înghețați în MDE.")
        ev = compute_events(dataset, steps, eval_start, None, workers=a.workers)
        res = simulate(dataset, ev)
        for v, r in res.items():  # sanitate: antrenarea reproduce MDE-ul înghețat, per simbol
            tr0 = stats.assign_folds(r["trades"], bounds)[0][0]
            for sym, m in mde["variants"][v].items():
                n_tr = sum(1 for t in tr0 if t["sym"] == sym)
                if n_tr != m["n_train"]:
                    sys.exit(f"REFUZ: {v}/{sym}: n antrenare {n_tr} != {m['n_train']} din MDE.")
        md, logrows = report.build(res, mde, bounds, dataset, parity, data.ACCESS_LOG, VARIANTS,
                                   synthetic=a.synthetic, iso=iso, total_variants=TOTAL_VARIANTS_PROJECT,
                                   eval_start=eval_start)
        rpath = os.path.join(out_dir, "PB1X-backtest-results.md")
        with open(rpath, "w") as f:
            f.write(md)
        lpath = os.path.join(out_dir, "PB1X-signal-log.csv")
        with open(lpath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["variant", "sym", "t_utc", "dir", "side", "kind", "level", "round_step", "stop", "tp2",
                        "sl_pct", "grade", "funding_rate", "funding_missing", "outcome", "traded", "reasons",
                        "exit_reason", "r_net"])
            w.writerows(logrows)
        print(f"Raport: {rpath}\nJurnal semnale: {lpath}")


if __name__ == "__main__":
    main()
