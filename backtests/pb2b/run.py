"""Entrypoint backtest PB2b: PB2 înghețat, univers 12 simboluri × 36 de luni.

  python3 -m backtests.pb2b.run --stage mde   # descarcă date; simulează DOAR blocul de antrenare
                                              # (datele OOS sunt tăiate mecanic); scrie PB2b-mde.json
  python3 -m backtests.pb2b.run --stage oos   # refuză fără PB2b-mde.json; OOS + raport + jurnal semnale
  python3 -m backtests.pb2b.run --synthetic   # rulare uscată fără rețea/credențiale

Față de PB2 se schimbă doar: universul (12 simboluri), perioada (36 de luni) și
etapa MDE (forma PB3–PB6, cu proiecție de eșantion). Detectorul, porțile, ieșirile
și costurile sunt cele din `backtests/pb2/` (reutilizate). Funding-ul urmează
convenția PB3–PB6 (real unde istoricul acoperă intrarea, altfel estimat și marcat).
"""

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timezone

from backtests.pb2 import signals as sig2
from backtests.pb2 import sim, stats
from backtests.pb3.sim import funding_r as funding_conv

from . import data, report

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT", "XRPUSDT", "ADAUSDT",
           "LINKUSDT", "AVAXUSDT", "DOTUSDT", "NEARUSDT", "ARBUSDT", "LTCUSDT"]
MONTHS = 36
WARMUP_MS = 75 * 86_400_000
VARIANTS = {
    "main": {"choch": True, "cvd_window": 12, "desc": "BOS+CHoCH, CVD 12 bare (varianta principală)"},
    "a_bos_only": {"choch": False, "cvd_window": 12, "desc": "(a) doar BOS, CVD 12 bare"},
    "b_cvd6": {"choch": True, "cvd_window": 6, "desc": "(b) BOS+CHoCH, CVD 6 bare"},
}
TOTAL_VARIANTS_PROJECT = 18  # contor cumulativ declarat în brief: PB2–PB6 + PB2b, câte 3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS = os.path.join(ROOT, "docs", "briefs", "results")
CACHE = os.path.join(ROOT, "backtests", "pb2b", ".cache")


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def default_end_ms():
    """Începutul zilei UTC curente (stabil între etapa mde și oos în aceeași zi)."""
    return int(time.time() * 1000) // 86_400_000 * 86_400_000


def load_synthetic():
    out = {}
    for n, sym in enumerate(SYMBOLS[:4]):
        b15 = data.synthetic_bars(80 * 96, seed=n + 21, price=100.0 * (n + 1))
        out[sym] = {"b15": b15, "b4": data.aggregate_4h(b15), "funding": [], "src15": "sintetic", "src4": "sintetic"}
    first = out[SYMBOLS[0]]["b15"][0]["t"]
    end = out[SYMBOLS[0]]["b15"][-1]["t"] + data.M15_MS
    return out, first + 20 * 86_400_000, end


def truncate(dataset, cut_ms):
    """Taie mecanic datele la `cut_ms`: doar bare M15/4h ÎNCHISE complet înainte de graniță.

    Etapa mde nu are astfel acces la nicio bară OOS (garanție structurală, nu doar
    disciplină). Tradeurile care ar traversa granița rămân nerezolvate aici; în etapa
    oos ele sunt purjate de `assign_folds` — același set de trade-uri de antrenare.
    """
    return {s: dict(d, b15=[b for b in d["b15"] if b["t"] + data.M15_MS <= cut_ms],
                    b4=[b for b in d["b4"] if b["t"] + data.H4_MS <= cut_ms])
            for s, d in dataset.items()}


def simulate(dataset, start_ms, cache, tagfn):
    res = {v: {"log": [], "trades": []} for v in VARIANTS}
    for sym, d in dataset.items():
        key = f"{tagfn(sym)}_reg4_{data.bars_hash(d['b4'])}.json"
        reg4 = (data.cached(os.path.join(cache, key), lambda: sig2.regime_per_4h(d["b4"]))
                if cache else sig2.regime_per_4h(d["b4"]))
        for v, cfg in VARIANTS.items():
            lg, tr = sim.run_symbol(sym, d["b15"], d["b4"], d["funding"], cfg, start_ms, reg4,
                                    funding_fn=funding_conv)
            for row in lg:
                row["variant"] = v
            res[v]["log"].extend(lg)
            res[v]["trades"].extend(tr)
    return res


def mde_stage(res, bounds, fingerprint, start_ms, end_ms):
    day = stats.DAY_MS
    train_days = (bounds[1] - bounds[0]) / day
    oos_days = (bounds[-1] - bounds[1]) / day
    out = {"start_ms": start_ms, "end_ms": end_ms, "bounds": bounds, "fingerprint": fingerprint,
           "train_days": train_days, "oos_days": oos_days, "variants": {},
           "params": {"target_r": stats.TARGET_R, "alpha": stats.ALPHA, "power": stats.POWER,
                      "sd_fallback": stats.SD_FALLBACK, "min_train_n": stats.MIN_TRAIN_N, "min_n_gate": 100}}
    for v, r in res.items():
        folds, _ = stats.assign_folds(r["trades"], bounds)
        rs = [t["r_net"] for t in folds[0]]
        _, sd = stats.mean_sd(rs)
        src = "bloc antrenare"
        if len(rs) < stats.MIN_TRAIN_N or sd is None:
            sd, src = stats.SD_FALLBACK, "fallback documentat σ=1,2R (antrenare <30 trade-uri)"
        n_req = stats.mde_n(sd)
        rate = len(rs) / train_days
        proj = rate * oos_days
        need = max(100, n_req)
        out["variants"][v] = {
            "n_train": len(rs), "sd": sd, "sd_source": src, "n_req": n_req, "n_needed_for_verdict": need,
            "train_rate_per_day": rate, "projected_oos_n": proj, "projection_ratio": proj / need,
            "projection_passes": proj >= need,
            "mde_r_at_projected_n": stats.mde_effect(sd, round(proj)) if proj >= 1 else None,
            "mde_r_formula": "(z_.975+z_.80)*sd/sqrt(n)"}
    return out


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
        out_dir = a.out or os.path.join(ROOT, "backtests", "pb2b", "out_dry")
        parity, cache, stage = {}, None, "all"
    else:
        out_dir = a.out or RESULTS
        mde_file = os.path.join(out_dir, "PB2b-mde.json")
        if a.stage == "oos" and not os.path.exists(mde_file):
            sys.exit("REFUZ: lipsește PB2b-mde.json — rulează întâi --stage mde (brief §5).")
        end_ms = a.end_ms
        if end_ms is None and a.stage == "oos" and os.path.exists(mde_file):
            end_ms = json.load(open(mde_file))["end_ms"]  # reproducere exactă a perioadei înghețate
        end_ms = end_ms or default_end_ms()
        start_ms = data.months_back(end_ms, MONTHS)
        dataset, parity = data.load_real(SYMBOLS, start_ms, WARMUP_MS, end_ms, a.cache)
        cache, stage = a.cache, a.stage
    os.makedirs(out_dir, exist_ok=True)
    fingerprint = {s: {"15m": data.bars_hash(d["b15"]), "4h": data.bars_hash(d["b4"]), "n15": len(d["b15"]),
                       "funding_n": len(d["funding"]), "src15": d["src15"], "src4": d["src4"]}
                   for s, d in dataset.items()}
    bounds = stats.fold_bounds(start_ms, end_ms)
    mde_path = os.path.join(out_dir, "PB2b-mde.json")
    tagfn = lambda s: f"{s}_{start_ms}_{end_ms}"  # noqa: E731

    if stage in ("mde", "all"):
        res = simulate(truncate(dataset, bounds[1]), start_ms, cache, tagfn)  # DOAR antrenare
        mde = mde_stage(res, bounds, fingerprint, start_ms, end_ms)
        with open(mde_path, "w") as f:
            json.dump(mde, f, indent=1)
        print(f"MDE scris: {mde_path} (perioadă {iso(start_ms)} → {iso(end_ms)} UTC)")
        for v, m in mde["variants"].items():
            print(f"  {v}: n_train={m['n_train']} σ={m['sd']:.3f}R ({m['sd_source']}) n_req(+0,15R)={m['n_req']} "
                  f"rată={m['train_rate_per_day']:.3f}/zi proiecție OOS={m['projected_oos_n']:.0f} "
                  f"vs necesar {m['n_needed_for_verdict']} -> {'trece' if m['projection_passes'] else 'SUB'}")
    if stage in ("oos", "all"):
        if not os.path.exists(mde_path):
            sys.exit("REFUZ: lipsește PB2b-mde.json — rulează întâi --stage mde (brief §5).")
        with open(mde_path) as f:
            mde = json.load(f)
        if mde["fingerprint"] != fingerprint or mde["bounds"] != bounds:
            sys.exit("REFUZ: datele/perioada diferă de cele din MDE — rulează din nou --stage mde.")
        res = simulate(dataset, start_ms, cache, tagfn)
        for v, r in res.items():  # sanitate: antrenarea reproduce MDE-ul înghețat
            n_tr = len(stats.assign_folds(r["trades"], bounds)[0][0])
            if n_tr != mde["variants"][v]["n_train"]:
                sys.exit(f"REFUZ: {v}: n antrenare {n_tr} != {mde['variants'][v]['n_train']} din MDE.")
        md, logrows = report.build(res, mde, bounds, dataset, parity, data.ACCESS_LOG, VARIANTS,
                                   synthetic=a.synthetic, iso=iso, total_variants=TOTAL_VARIANTS_PROJECT)
        rpath = os.path.join(out_dir, "PB2b-backtest-results.md")
        with open(rpath, "w") as f:
            f.write(md)
        lpath = os.path.join(out_dir, "PB2b-signal-log.csv")
        with open(lpath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["variant", "sym", "t_utc", "dir", "kind", "regime", "cvd_delta", "depth", "entry",
                        "inval", "sl_pct", "cost_r", "traded", "reasons"])
            w.writerows(logrows)
        print(f"Raport: {rpath}\nJurnal semnale: {lpath}")


if __name__ == "__main__":
    main()
