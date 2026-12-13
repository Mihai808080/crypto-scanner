"""Entrypoint backtest PB3: date -> (etapa mde) -> (etapa oos) -> raport.

  python3 -m backtests.pb3.run --stage mde   # descarcă date; simulează DOAR blocul de antrenare;
                                             # scrie PB3-mde.json (σ, n necesar, proiecție OOS)
  python3 -m backtests.pb3.run --stage oos   # refuză fără PB3-mde.json; OOS + raport + jurnal semnale
  python3 -m backtests.pb3.run --synthetic   # rulare uscată fără rețea/credențiale

Etapa `mde` nu simulează nimic după granița antrenare/OOS (nu există cifre OOS
la momentul înghețării MDE-ului). Etapa `oos` verifică amprenta datelor, granițele
și reproduce numărul de trade-uri de antrenare din MDE.
"""

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timezone

from backtests.pb2 import signals as sig2
from backtests.pb2 import stats

from . import data, report, sim

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT", "XRPUSDT", "ADAUSDT",
           "LINKUSDT", "AVAXUSDT", "DOTUSDT", "NEARUSDT", "ARBUSDT", "LTCUSDT"]
MONTHS = 36
WARMUP_MS = 75 * 86_400_000
VARIANTS = {
    "main": {"cvd": False, "two_touch": False, "cvd_window": 6, "desc": "varianta principală (fără filtre)"},
    "a_cvd": {"cvd": True, "two_touch": False, "cvd_window": 6, "desc": "(a) confirmare CVD (6 bare M15 până la reclaim)"},
    "b_2touch": {"cvd": False, "two_touch": True, "cvd_window": 6, "desc": "(b) granițe cu ≥2 atingeri (equal highs/lows, 0,1×ATR4h)"},
}
TOTAL_VARIANTS_PROJECT = 6  # declarat în raport: PB2: 3 + PB3: 3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS = os.path.join(ROOT, "docs", "briefs", "results")
CACHE = os.path.join(ROOT, "backtests", "pb3", ".cache")


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def default_end_ms():
    """Începutul zilei UTC curente (stabil între etapa mde și oos în aceeași zi)."""
    return int(time.time() * 1000) // 86_400_000 * 86_400_000


def load_synthetic():
    out = {}
    for n, sym in enumerate(SYMBOLS[:4]):
        b15 = data.synthetic_bars(80 * 96, seed=n + 11, price=100.0 * (n + 1))
        out[sym] = {"b15": b15, "b4": data.aggregate_4h(b15), "funding": [], "src15": "sintetic", "src4": "sintetic"}
    first = out[SYMBOLS[0]]["b15"][0]["t"]
    end = out[SYMBOLS[0]]["b15"][-1]["t"] + data.M15_MS
    return out, first + 20 * 86_400_000, end


def simulate(dataset, start_ms, eval_end_ms, cache, tagfn):
    res = {v: {"log": [], "trades": []} for v in VARIANTS}
    for sym, d in dataset.items():
        key = f"{tagfn(sym)}_reg4_{data.bars_hash(d['b4'])}.json"
        reg4 = (data.cached(os.path.join(cache, key), lambda: sig2.regime_per_4h(d["b4"]))
                if cache else sig2.regime_per_4h(d["b4"]))
        for v, cfg in VARIANTS.items():
            events = sim.build_events(d["b15"], d["b4"], reg4, cfg)
            lg, tr = sim.process_events(sym, d["b15"], events, d["funding"], cfg, start_ms, eval_end_ms)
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
        out_dir = a.out or os.path.join(ROOT, "backtests", "pb3", "out_dry")
        parity, cache, stage = {}, None, "all"
    else:
        out_dir = a.out or RESULTS
        mde_file = os.path.join(out_dir, "PB3-mde.json")
        if a.stage == "oos" and not os.path.exists(mde_file):
            sys.exit("REFUZ: lipsește PB3-mde.json — rulează întâi --stage mde (brief §5).")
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
    mde_path = os.path.join(out_dir, "PB3-mde.json")
    tagfn = lambda s: f"{s}_{start_ms}_{end_ms}"  # noqa: E731

    if stage in ("mde", "all"):
        res = simulate(dataset, start_ms, bounds[1], cache, tagfn)  # DOAR antrenare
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
            sys.exit("REFUZ: lipsește PB3-mde.json — rulează întâi --stage mde (brief §5).")
        with open(mde_path) as f:
            mde = json.load(f)
        if mde["fingerprint"] != fingerprint or mde["bounds"] != bounds:
            sys.exit("REFUZ: datele/perioada diferă de cele din MDE — rulează din nou --stage mde.")
        res = simulate(dataset, start_ms, None, cache, tagfn)
        for v, r in res.items():  # sanitate: antrenarea reproduce MDE-ul înghețat
            n_tr = len(stats.assign_folds(r["trades"], bounds)[0][0])
            if n_tr != mde["variants"][v]["n_train"]:
                sys.exit(f"REFUZ: {v}: n antrenare {n_tr} != {mde['variants'][v]['n_train']} din MDE.")
        md, logrows = report.build(res, mde, bounds, dataset, parity, data.ACCESS_LOG, VARIANTS,
                                   synthetic=a.synthetic, iso=iso, total_variants=TOTAL_VARIANTS_PROJECT)
        rpath = os.path.join(out_dir, "PB3-backtest-results.md")
        with open(rpath, "w") as f:
            f.write(md)
        lpath = os.path.join(out_dir, "PB3-signal-log.csv")
        with open(lpath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["variant", "sym", "t_utc", "dir", "side", "outcome", "upper", "lower", "atr4",
                        "cvd_delta", "entry", "stop", "sl_pct", "cost_r", "traded", "reasons"])
            w.writerows(logrows)
        print(f"Raport: {rpath}\nJurnal semnale: {lpath}")


if __name__ == "__main__":
    main()
