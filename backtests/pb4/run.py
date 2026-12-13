"""Entrypoint backtest PB4: date -> (etapa mde) -> (etapa oos) -> raport.

  python3 -m backtests.pb4.run --stage mde   # descarcă date; simulează DOAR blocul de antrenare;
                                             # scrie PB4-mde.json (σ, n necesar, proiecție OOS)
  python3 -m backtests.pb4.run --stage oos   # refuză fără PB4-mde.json; OOS + raport + jurnal semnale
  python3 -m backtests.pb4.run --synthetic   # rulare uscată fără rețea/credențiale

Etapa `mde` nu evaluează evenimente după granița antrenare/OOS. Etapa `oos`
verifică amprenta datelor, granițele și reproduce numărul de trade-uri de
antrenare din MDE. Infrastructura (date, statistici, formula MDE) e reutilizată
din PB2/PB3 fără modificări.
"""

import argparse
import csv
import json
import os
import sys

from backtests.pb2 import stats
from backtests.pb3 import data
from backtests.pb3.run import (MONTHS, SYMBOLS, WARMUP_MS, default_end_ms, iso,  # noqa: F401
                               load_synthetic, mde_stage)

from . import report, sim

VARIANTS = {
    "main": {"cvd": True, "thr": 20.0, "desc": "varianta principală (compresie ≤20%, volum + CVD)"},
    "a_nocvd": {"cvd": False, "thr": 20.0, "desc": "(a) fără confirmare CVD (doar volum)"},
    "b_p10": {"cvd": True, "thr": 10.0, "desc": "(b) compresie mai strictă: percentila ≤10%"},
}
TOTAL_VARIANTS_PROJECT = 9  # declarat în raport: PB2 3 + PB3 3 + PB4 3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS = os.path.join(ROOT, "docs", "briefs", "results")
CACHE = os.path.join(ROOT, "backtests", "pb4", ".cache")


def simulate(dataset, start_ms, eval_end_ms):
    """{variantă: {log, trades, episodes}}; evenimentele se calculează o dată per prag de compresie."""
    res = {v: {"log": [], "trades": [], "episodes": []} for v in VARIANTS}
    for sym, d in dataset.items():
        by_thr = {}
        for v, cfg in VARIANTS.items():
            if cfg["thr"] not in by_thr:
                by_thr[cfg["thr"]] = sim.build_events(d["b15"], d["b4"], cfg["thr"])
            events, episodes = by_thr[cfg["thr"]]
            lg, tr = sim.process_events(sym, d["b15"], events, d["funding"], cfg, start_ms, eval_end_ms)
            for row in lg:
                row["variant"] = v
            res[v]["log"].extend(lg)
            res[v]["trades"].extend(tr)
            res[v]["episodes"].extend(dict(e, sym=sym) for e in episodes
                                      if e["t_start"] >= start_ms
                                      and (eval_end_ms is None or e["t_start"] < eval_end_ms))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["mde", "oos", "all"], default="all")
    ap.add_argument("--synthetic", action="store_true", help="rulare uscată, fără rețea")
    ap.add_argument("--end-ms", type=int, help="sfârșit fixat (reproducere)")
    ap.add_argument("--cache", default=CACHE)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)

    if a.synthetic:
        dataset, start_ms, end_ms = load_synthetic()
        out_dir = a.out or os.path.join(ROOT, "backtests", "pb4", "out_dry")
        parity, stage = {}, "all"
    else:
        out_dir = a.out or RESULTS
        mde_file = os.path.join(out_dir, "PB4-mde.json")
        if a.stage == "oos" and not os.path.exists(mde_file):
            sys.exit("REFUZ: lipsește PB4-mde.json — rulează întâi --stage mde (brief §5).")
        end_ms = a.end_ms
        if end_ms is None and a.stage == "oos" and os.path.exists(mde_file):
            end_ms = json.load(open(mde_file))["end_ms"]  # reproducere exactă a perioadei înghețate
        end_ms = end_ms or default_end_ms()
        start_ms = data.months_back(end_ms, MONTHS)
        dataset, parity = data.load_real(SYMBOLS, start_ms, WARMUP_MS, end_ms, a.cache)
        stage = a.stage
    os.makedirs(out_dir, exist_ok=True)
    fingerprint = {s: {"15m": data.bars_hash(d["b15"]), "4h": data.bars_hash(d["b4"]), "n15": len(d["b15"]),
                       "funding_n": len(d["funding"]), "src15": d["src15"], "src4": d["src4"]}
                   for s, d in dataset.items()}
    bounds = stats.fold_bounds(start_ms, end_ms)
    mde_path = os.path.join(out_dir, "PB4-mde.json")

    if stage in ("mde", "all"):
        res = simulate(dataset, start_ms, bounds[1])  # DOAR antrenare
        mde = mde_stage(res, bounds, fingerprint, start_ms, end_ms)
        mde["brief"] = "PB4"
        with open(mde_path, "w") as f:
            json.dump(mde, f, indent=1)
        print(f"MDE scris: {mde_path} (perioadă {iso(start_ms)} → {iso(end_ms)} UTC)")
        for v, m in mde["variants"].items():
            print(f"  {v}: n_train={m['n_train']} σ={m['sd']:.3f}R ({m['sd_source']}) n_req(+0,15R)={m['n_req']} "
                  f"rată={m['train_rate_per_day']:.4f}/zi proiecție OOS={m['projected_oos_n']:.1f} "
                  f"vs necesar {m['n_needed_for_verdict']} -> {'trece' if m['projection_passes'] else 'SUB'}")
    if stage in ("oos", "all"):
        if not os.path.exists(mde_path):
            sys.exit("REFUZ: lipsește PB4-mde.json — rulează întâi --stage mde (brief §5).")
        with open(mde_path) as f:
            mde = json.load(f)
        if mde["fingerprint"] != fingerprint or mde["bounds"] != bounds:
            sys.exit("REFUZ: datele/perioada diferă de cele din MDE — rulează din nou --stage mde.")
        res = simulate(dataset, start_ms, None)
        for v, r in res.items():  # sanitate: antrenarea reproduce MDE-ul înghețat
            n_tr = len(stats.assign_folds(r["trades"], bounds)[0][0])
            if n_tr != mde["variants"][v]["n_train"]:
                sys.exit(f"REFUZ: {v}: n antrenare {n_tr} != {mde['variants'][v]['n_train']} din MDE.")
        md, logrows = report.build(res, mde, bounds, dataset, parity, data.ACCESS_LOG, VARIANTS,
                                   synthetic=a.synthetic, iso=iso, total_variants=TOTAL_VARIANTS_PROJECT)
        rpath = os.path.join(out_dir, "PB4-backtest-results.md")
        with open(rpath, "w") as f:
            f.write(md)
        lpath = os.path.join(out_dir, "PB4-signal-log.csv")
        with open(lpath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["variant", "kind", "sym", "t_utc", "dir", "side", "hi", "lo", "mid", "adx4", "pct4",
                        "vol_ratio", "cvd_delta", "entry", "stop", "sl_pct", "cost_r", "traded", "reasons"])
            w.writerows(logrows)
        print(f"Raport: {rpath}\nJurnal semnale: {lpath}")


if __name__ == "__main__":
    main()
