"""Entrypoint backtest PB5: funding real -> perioadă -> (etapa mde) -> (etapa oos) -> raport.

  python3 -m backtests.pb5.run --stage mde   # descarcă date; măsoară acoperirea funding/OI; simulează DOAR
                                             # blocul de antrenare; scrie PB5-mde.json (de comis ÎNAINTE de OOS)
  python3 -m backtests.pb5.run --stage oos   # refuză fără PB5-mde.json; OOS + raport + jurnal semnale
  python3 -m backtests.pb5.run --synthetic   # rulare uscată fără rețea/credențiale

Etapa `mde` nu evaluează evenimente după granița antrenare/OOS. Etapa `oos` verifică amprenta datelor,
granițele și reproduce numărul de trade-uri de antrenare din MDE; sonda OI se citește din MDE (nu se repetă).
Infrastructura (date bare, statistici, formula MDE) e reutilizată din PB2/PB3 fără modificări.
"""

import argparse
import csv
import hashlib
import json
import os
import sys

from backtests.pb2 import stats
from backtests.pb3 import data as d3
from backtests.pb3.run import SYMBOLS, WARMUP_MS, default_end_ms, iso, mde_stage  # noqa: F401

from . import data, report, sim

VARIANTS = {
    "main": {"enter_hi": 0.95, "enter_lo": 0.05, "desc": "varianta principală (funding ≥95% / ≤5%)"},
    "b_p90": {"enter_hi": 0.90, "enter_lo": 0.10, "desc": "(b) praguri mai largi: percentila ≥90% / ≤10%"},
}
TOTAL_VARIANTS_PROJECT = 12  # declarat: PB2–PB5 câte 3 (varianta (a) OI numărată chiar dacă nerulabilă)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS = os.path.join(ROOT, "docs", "briefs", "results")
CACHE = os.path.join(ROOT, "backtests", "pb5", ".cache")


def simulate(dataset, start_ms, eval_end_ms):
    """{variantă: {log, trades, episodes}}; funding-ul din `dataset[sym]['funding']` (real, ≤ end)."""
    res = {v: {"log": [], "trades": [], "episodes": []} for v in VARIANTS}
    for sym, d in dataset.items():
        for v, cfg in VARIANTS.items():
            events, episodes = sim.build_events(d["b15"], d["b4"], d["funding"], cfg)
            lg, tr = sim.process_events(sym, d["b15"], events, d["funding"], start_ms, eval_end_ms)
            for row in lg:
                row["variant"] = v
            res[v]["log"].extend(lg)
            res[v]["trades"].extend(tr)
            res[v]["episodes"].extend(dict(e, sym=sym) for e in episodes
                                      if e["t_start"] >= start_ms - data.SETTLE_MS
                                      and (eval_end_ms is None or e["t_start"] < eval_end_ms))
    return res


def funding_hash(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(f"{r['settleTime']}|{r['fundingRate']}\n".encode())
    return h.hexdigest()[:16]


def load_synthetic():
    """4 simboluri, ~200 de zile; funding sintetic cu rafale extreme în final (doar pentru rularea uscată)."""
    import random
    out, plan = {}, {}
    for n, sym in enumerate(SYMBOLS[:4]):
        b15 = d3.synthetic_bars(200 * 96, seed=n + 21, price=100.0 * (n + 1))
        first = (b15[0]["t"] // data.SETTLE_MS + 1) * data.SETTLE_MS
        rnd = random.Random(n + 5)
        rows, t = [], first
        while t <= b15[-1]["t"]:
            burst = 3.0 if (len(rows) % 90) > 80 else 1.0
            rows.append({"settleTime": t, "fundingRate": rnd.gauss(0.0001, 0.00005) * burst})
            t += data.SETTLE_MS
        out[sym] = {"b15": b15, "b4": d3.aggregate_4h(b15), "funding": rows, "src15": "sintetic", "src4": "sintetic"}
    end = out[SYMBOLS[0]]["b15"][-1]["t"] + d3.M15_MS
    plan = data.plan_period({s: d["funding"] for s, d in out.items()}, end, eval_settles=30)
    return out, plan, end


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["mde", "oos", "all"], default="all")
    ap.add_argument("--synthetic", action="store_true", help="rulare uscată, fără rețea")
    ap.add_argument("--end-ms", type=int, help="sfârșit fixat (reproducere)")
    ap.add_argument("--cache", default=CACHE)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)

    if a.synthetic:
        dataset, plan, end_ms = load_synthetic()
        out_dir = a.out or os.path.join(ROOT, "backtests", "pb5", "out_dry")
        parity, stage = {}, "all"
        elig = [s for s, p in plan.items() if p["eligible"]]
        start_ms = max(plan[s]["start_ms"] for s in elig)
        oi = {s: {"binance_days": 0, "binance_status": "sintetic", "mexc_status": "sintetic",
                  "mexc_snapshot_only": None, "coverage": 0.0} for s in dataset}
    else:
        out_dir = a.out or RESULTS
        mde_file = os.path.join(out_dir, "PB5-mde.json")
        if a.stage == "oos" and not os.path.exists(mde_file):
            sys.exit("REFUZ: lipsește PB5-mde.json — rulează întâi --stage mde (brief §5).")
        end_ms = a.end_ms
        if end_ms is None and a.stage == "oos":
            end_ms = json.load(open(mde_file))["end_ms"]  # reproducere exactă a perioadei înghețate
        end_ms = end_ms or default_end_ms()
        raw = data.load_funding(SYMBOLS, end_ms, a.cache)
        plan = data.plan_period(raw, end_ms)
        elig = [s for s, p in plan.items() if p["eligible"]]
        if not elig:
            sys.exit("Niciun simbol eligibil (funding real insuficient) — PB5 nerulabil pe date; se raportează ca atare.")
        start_ms = max(plan[s]["start_ms"] for s in elig)
        dataset, parity = data.load_bars(elig, start_ms, WARMUP_MS, end_ms, a.cache)
        for s in dataset:
            dataset[s]["funding"] = data.trim_funding(raw[s], end_ms)
        stage = a.stage
        oi = json.load(open(mde_file))["oi"] if (a.stage == "oos") else data.oi_probe(SYMBOLS, start_ms, end_ms)
    gate_ok, _ = data.oi_gate(oi)
    if gate_ok:
        sys.exit("Poarta OI trecută, dar încărcătorul de istoric OI pentru varianta (a) nu e implementat — "
                 "nu se aproximează; extinde `backtests/pb5/data.py` printr-un brief nou.")
    os.makedirs(out_dir, exist_ok=True)
    fingerprint = {s: {"15m": d3.bars_hash(d["b15"]), "4h": d3.bars_hash(d["b4"]), "n15": len(d["b15"]),
                       "funding_n": len(d["funding"]), "funding_hash": funding_hash(d["funding"]),
                       "src15": d["src15"], "src4": d["src4"]} for s, d in dataset.items()}
    bounds = stats.fold_bounds(start_ms, end_ms)
    mde_path = os.path.join(out_dir, "PB5-mde.json")

    if stage in ("mde", "all"):
        res = simulate(dataset, start_ms, bounds[1])  # DOAR antrenare
        mde = mde_stage(res, bounds, fingerprint, start_ms, end_ms)
        mde["brief"] = "PB5"
        mde["plan"] = plan
        mde["oi"] = oi
        mde["oi_gate"] = {"passes": gate_ok, "min_coverage": data.OI_MIN_COVERAGE, "min_symbols": data.OI_MIN_SYMBOLS,
                          "symbols_ok": data.oi_gate(oi)[1]}
        mde["variants_declared"] = {"run": list(VARIANTS), "a_oi": "nerulabilă pe date" if not gate_ok else "rulabilă",
                                    "cumulative": TOTAL_VARIANTS_PROJECT}
        mde["episodes_train"] = {v: {"n": sum(1 for e in r["episodes"]), "with_reclaim": sum(1 for e in r["episodes"] if e["fired"])}
                                 for v, r in res.items()}
        with open(mde_path, "w") as f:
            json.dump(mde, f, indent=1)
        print(f"MDE scris: {mde_path} (perioadă {iso(start_ms)} → {iso(end_ms)} UTC)")
        print(f"  OI: poarta {'trecută' if gate_ok else 'ESUATĂ'} ({mde["oi_gate"]["symbols_ok"]}/{len(oi)} simboluri ≥80%)")
        for v, m in mde["variants"].items():
            print(f"  {v}: n_train={m['n_train']} σ={m['sd']:.3f}R ({m['sd_source']}) n_req(+0,15R)={m['n_req']} "
                  f"rată={m['train_rate_per_day']:.4f}/zi proiecție OOS={m['projected_oos_n']:.1f} "
                  f"vs necesar {m['n_needed_for_verdict']} -> {'trece' if m['projection_passes'] else 'SUB'}")
    if stage in ("oos", "all"):
        if not os.path.exists(mde_path):
            sys.exit("REFUZ: lipsește PB5-mde.json — rulează întâi --stage mde (brief §5).")
        with open(mde_path) as f:
            mde = json.load(f)
        if mde["fingerprint"] != fingerprint or mde["bounds"] != bounds:
            sys.exit("REFUZ: datele/perioada diferă de cele din MDE — rulează din nou --stage mde.")
        res = simulate(dataset, start_ms, None)
        for v, r in res.items():  # sanitate: antrenarea reproduce MDE-ul înghețat
            n_tr = len(stats.assign_folds(r["trades"], bounds)[0][0])
            if n_tr != mde["variants"][v]["n_train"]:
                sys.exit(f"REFUZ: {v}: n antrenare {n_tr} != {mde['variants'][v]['n_train']} din MDE.")
        md, logrows = report.build(res, mde, bounds, dataset, parity, d3.ACCESS_LOG, VARIANTS, plan, oi,
                                   synthetic=a.synthetic, iso=iso, total_variants=TOTAL_VARIANTS_PROJECT)
        rpath = os.path.join(out_dir, "PB5-backtest-results.md")
        with open(rpath, "w") as f:
            f.write(md)
        lpath = os.path.join(out_dir, "PB5-signal-log.csv")
        with open(lpath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["variant", "kind", "sym", "t_utc", "dir", "side", "outcome", "crowd", "funding_pct",
                        "funding_rate", "ties_in_window", "level", "entry", "stop", "sl_pct", "cost_r", "traded", "reasons"])
            w.writerows(logrows)
        print(f"Raport: {rpath}\nJurnal semnale: {lpath}")


if __name__ == "__main__":
    main()
