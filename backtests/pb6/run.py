"""Entrypoint backtest PB6: date -> (etapa mde) -> (etapa oos) -> raport.

  python3 -m backtests.pb6.run --stage mde   # descarcă date; simulează DOAR blocul de antrenare
                                             # (seria e tăiată la granița antrenare/OOS);
                                             # scrie PB6-mde.json (σ, n necesar, proiecție OOS)
  python3 -m backtests.pb6.run --stage oos   # refuză fără PB6-mde.json; OOS + raport + jurnal semnale
  python3 -m backtests.pb6.run --synthetic   # rulare uscată fără rețea/credențiale

Etapa `mde` nu vede nicio bară după granița antrenare/OOS: seria fiecărui simbol e tăiată la
bare cu t + 4h <= bounds[1]; pozițiile încă deschise la tăiere (`period_end`) sunt exact cele
care în rularea completă traversează granița (deci sunt purge-uite) și se elimină. Etapa `oos`
verifică amprenta datelor, granițele și reproduce numărul de trade-uri de antrenare din MDE.
Infrastructura (date, statistici, formula MDE) e reutilizată din PB2/PB3 fără modificări.
"""

import argparse
import csv
import json
import os
import sys

from backtests.pb2 import stats
from backtests.pb3.run import SYMBOLS, default_end_ms, iso, mde_stage  # noqa: F401

from . import data, report, signals, sim

MONTHS = 36
VARIANTS = {
    "main": {"n_entry": 20, "n_exit": 10, "ema_filter": True, "desc": "varianta principală (canale 20/10, filtru EMA200)"},
    "a_noema": {"n_entry": 20, "n_exit": 10, "ema_filter": False, "desc": "(a) fără filtru EMA200 (canale 20/10)"},
    "b_55_20": {"n_entry": 55, "n_exit": 20, "ema_filter": True, "desc": "(b) canale 55/20 cu filtru EMA200"},
}
TOTAL_VARIANTS_PROJECT = 15  # contor cumulativ declarat în brief: PB2–PB6 câte 3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS = os.path.join(ROOT, "docs", "briefs", "results")
CACHE = os.path.join(ROOT, "backtests", "pb6", ".cache")


def load_synthetic():
    out = {}
    for n, sym in enumerate(SYMBOLS[:4]):
        b15 = data.synthetic_bars(400 * 96, seed=n + 21, price=100.0 * (n + 1))
        out[sym] = {"b4": data.aggregate_4h(b15), "funding": [], "src4": "sintetic"}
    first = out[SYMBOLS[0]]["b4"][0]["t"]
    end = out[SYMBOLS[0]]["b4"][-1]["t"] + data.H4_MS
    return out, first + data.WARMUP_MS, end


def simulate(dataset, start_ms, eval_end_ms, truncate_ms=None):
    """{variantă: {log, trades}}. Cu `truncate_ms`: seria e tăiată (fără bare după el) și pozițiile
    rămase deschise la tăiere (period_end artificial) se elimină — ele traversează granița."""
    res = {v: {"log": [], "trades": []} for v in VARIANTS}
    for sym, d in dataset.items():
        bars = d["b4"] if truncate_ms is None else [b for b in d["b4"] if b["t"] + data.H4_MS <= truncate_ms]
        for v, cfg in VARIANTS.items():
            lg, tr = sim.process(sym, bars, d["funding"], cfg, start_ms, eval_end_ms)
            if truncate_ms is not None:
                tr = [t for t in tr if not t["period_end"]]
            for row in lg:
                row["variant"] = v
            res[v]["log"].extend(lg)
            res[v]["trades"].extend(tr)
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
        out_dir = a.out or os.path.join(ROOT, "backtests", "pb6", "out_dry")
        parity, stage = {}, "all"
    else:
        out_dir = a.out or RESULTS
        mde_file = os.path.join(out_dir, "PB6-mde.json")
        if a.stage == "oos" and not os.path.exists(mde_file):
            sys.exit("REFUZ: lipsește PB6-mde.json — rulează întâi --stage mde (brief §5).")
        end_ms = a.end_ms
        if end_ms is None and a.stage == "oos" and os.path.exists(mde_file):
            end_ms = json.load(open(mde_file))["end_ms"]  # reproducere exactă a perioadei înghețate
        end_ms = end_ms or default_end_ms()
        start_ms = data.months_back(end_ms, MONTHS)
        dataset, parity = data.load_real(SYMBOLS, start_ms, end_ms, a.cache)
        stage = a.stage
    os.makedirs(out_dir, exist_ok=True)
    fingerprint = {s: {"4h": data.bars_hash(d["b4"]), "n4": len(d["b4"]), "funding_n": len(d["funding"]),
                       "src4": d["src4"]} for s, d in dataset.items()}
    bounds = stats.fold_bounds(start_ms, end_ms)
    mde_path = os.path.join(out_dir, "PB6-mde.json")

    if stage in ("mde", "all"):
        res = simulate(dataset, start_ms, bounds[1], truncate_ms=bounds[1])  # DOAR antrenare
        mde = mde_stage(res, bounds, fingerprint, start_ms, end_ms)
        mde["brief"] = "PB6"
        mde["frozen_params"] = {"variants": {v: {k: c[k] for k in ("n_entry", "n_exit", "ema_filter")}
                                             for v, c in VARIANTS.items()},
                                "stop_atr_mult": sim.STOP_ATR_MULT, "atr_period": signals.ATR_PERIOD,
                                "ema_span": signals.EMA_SPAN, "min_stop_pct": sim.MIN_STOP_PCT,
                                "cost_gate_r": sim.COST_GATE_R, "fee": sim.FEE, "slip": sim.SLIP,
                                "warmup_days": data.WARMUP_MS // data.DAY_MS, "months": MONTHS,
                                "symbols": list(dataset), "stage_mde_truncated_at_ms": bounds[1]}
        with open(mde_path, "w") as f:
            json.dump(mde, f, indent=1)
        print(f"MDE scris: {mde_path} (perioadă {iso(start_ms)} → {iso(end_ms)} UTC)")
        for v, m in mde["variants"].items():
            print(f"  {v}: n_train={m['n_train']} σ={m['sd']:.3f}R ({m['sd_source']}) n_req(+0,15R)={m['n_req']} "
                  f"rată={m['train_rate_per_day']:.4f}/zi proiecție OOS={m['projected_oos_n']:.1f} "
                  f"vs necesar {m['n_needed_for_verdict']} -> {'trece' if m['projection_passes'] else 'SUB'}")
    if stage in ("oos", "all"):
        if not os.path.exists(mde_path):
            sys.exit("REFUZ: lipsește PB6-mde.json — rulează întâi --stage mde (brief §5).")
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
        rpath = os.path.join(out_dir, "PB6-backtest-results.md")
        with open(rpath, "w") as f:
            f.write(md)
        lpath = os.path.join(out_dir, "PB6-signal-log.csv")
        with open(lpath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["variant", "sym", "t_utc", "dir", "side", "close", "ch_hi", "ch_lo", "ema200", "atr14",
                        "ema_ok", "entry", "stop", "sl_pct", "cost_r", "traded", "reasons", "exit_reason", "r_net"])
            w.writerows(logrows)
        print(f"Raport: {rpath}\nJurnal semnale: {lpath}")


if __name__ == "__main__":
    main()
