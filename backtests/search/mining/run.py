"""Entrypoint SEARCH lot 1 (ipoteze minate din GitHub): registru -> mde -> oos.

  python3 -m backtests.search.run --stage registry   # scrie docs/search/registry.{json,md} (de comis ÎNAINTE de OOS)
  python3 -m backtests.search.run --stage mde        # descarcă date; simulează DOAR blocul de antrenare;
                                                     # scrie docs/search/SEARCH-mde.json (σ, n necesar, cost_R, proiecție)
  python3 -m backtests.search.run --stage oos        # refuză fără registru + MDE; verifică amprentele; OOS + raport + jurnal
  python3 -m backtests.search.run --synthetic        # rulare uscată fără rețea/credențiale (nu scrie în docs/)
  python3 -m backtests.search.run --stage probe      # sondă cost_R per timeframe (fără rezultate de trading)

Etapa `mde` nu vede nicio bară după granița antrenare/OOS (serii tăiate; pozițiile rămase deschise la tăiere se elimină —
în rularea completă ele traversează granița și sunt purge-uite). Infrastructura statistică (CI cluster-zi, MDE, purge/embargo)
e reutilizată din PB2 fără modificări.
"""

import argparse
import csv
import gzip
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone

from backtests.pb2 import stats
from backtests.pb3.run import SYMBOLS

from . import data, report, sim, strategies as S

MONTHS = 36
N_BEFORE = 21                    # contor cumulativ la pornirea programului (PB1–PB6, PB2b, PB1X)
OPEN_RATIO = 0.5                 # OOS se deschide dacă proiecția >= 0,5 × n necesar (regulă scrisă în registru)
STRUCT_COST_R = 0.35             # cost_R median de antrenare peste care ipoteza e marcată structural dezavantajată
ALPHA = 0.05
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "docs", "search")
CACHE = os.path.join(ROOT, "backtests", "search", ".cache")

DECISION_RULES = {
    "walk_forward": "5 blocuri cronologice egale; blocul 1 = antrenare (doar σ, rata, cost_R), 4 fold-uri OOS; atribuire după entry, "
                    "purge dacă exit-ul trece o graniță, embargo 1 zi (pb2.stats.assign_folds, nemodificat).",
    "mde": "n necesar = ((z_.975+z_.80)·σ/0,15)², σ din blocul de antrenare (fallback 1,2R la <30 trade-uri); proiecție OOS = rata de antrenare × zilele OOS.",
    "open_oos_rule": f"OOS se deschide DOAR dacă proiecția OOS >= {OPEN_RATIO} × max(100, n necesar). Altfel: SUB-POWERED ANTICIPAT, cifrele OOS nu se calculează în raport.",
    "structural_cost": f"cost_R median pe semnalele din antrenare (înainte de poarta de cost) > {STRUCT_COST_R} => marcată structural dezavantajată (se raportează; regula de deschidere OOS rămâne aceeași).",
    "standard_gates": "OOS agregat: (1) expectancy>0 ȘI CI95 cluster-zi jos>0; (2) efect > MDE_R(n_OOS); (3) n >= max(100, n necesar).",
    "multiplicity": f"N_lot = numărul de ipoteze declarate în lot (toate, inclusiv cele neexecutate => p=1). Holm–Bonferroni pe familia N_lot cu α={ALPHA} "
                    "(p bilateral din t cluster-zi, aproximare normală); poarta CI Bonferroni la nivel 1−α/N_lot. Câștigător = porți standard ȘI Holm.",
    "winner_path": "Un câștigător intră DOAR în lane-ul exploratoriu v2 (sizing 0); promovare la n>=50 + P(edge>0)>=0,90 + expectancy>0, decizia lui Mihai.",
    "costs": "fee 0,05%/leg + slippage 0,02%/leg + funding (real MEXC unde există, altfel estimare marcată); model standard (taker) pentru toate; "
             "varianta maker pentru 1m/5m nu se execută în lotul 1.",
    "no_retune": "Fără retunare, fără variante în afara celor declarate; parametrii sunt cei canonici scriși în registru.",
}


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def default_end_ms():
    return int(time.time() * 1000) // DAY_MS * DAY_MS


DAY_MS = 86_400_000


def spec_hash():
    """sha256 al specificațiilor înghețate (regulile + parametrii), ca OOS să refuze dacă s-au schimbat."""
    canon = json.dumps([{k: v for k, v in s.items()} for s in S.SPECS], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canon.encode()).hexdigest()[:16]


def load_rejected():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rejected.json")) as f:
        return json.load(f)


def registry_stage(out_dir):
    rej = load_rejected()
    n_lot = len(S.SPECS)
    reg = {"program": "SEARCH", "lot": "mining-1", "date": "2026-12-14",
           "counter_before": N_BEFORE, "n_lot": n_lot, "counter_after": N_BEFORE + n_lot,
           "spec_sha256": spec_hash(), "universe": SYMBOLS, "months": MONTHS,
           "decision_rules": DECISION_RULES, "hypotheses": S.SPECS,
           "rejected_or_blocked": rej["items"], "not_run_notes": rej["notes"]}
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "registry.json"), "w") as f:
        json.dump(reg, f, indent=1, ensure_ascii=False)
    with open(os.path.join(out_dir, "registry.md"), "w") as f:
        f.write(report.registry_md(reg))
    print(f"Registru scris: {out_dir}/registry.json (N_lot={n_lot}, contor {N_BEFORE} -> {N_BEFORE + n_lot}, sha {reg['spec_sha256']})")


def simulate(dataset, start_ms, eval_end_ms, truncate_ms=None):
    """{id: {log, trades}}. Cu `truncate_ms`: serii tăiate; pozițiile rămase deschise (period_end artificial) se elimină."""
    res = {s["id"]: {"log": [], "trades": []} for s in S.SPECS}
    for spec in S.SPECS:
        step = S.TF_MS[spec["tf"]]
        for sym, d in dataset.items():
            bars = data.get_bars(d, spec["tf"])
            if truncate_ms is not None:
                bars = [b for b in bars if b["t"] + step <= truncate_ms]
            if len(bars) < spec["min_i"] + 5:
                continue
            ctx = S.prep(bars, spec)
            lg, tr = sim.process(sym, bars, ctx, spec, d["funding"], start_ms, eval_end_ms)
            if truncate_ms is not None:
                dead = {id(t["row"]) for t in tr if t["period_end"]}
                tr = [t for t in tr if not t["period_end"]]
                for row in lg:
                    if id(row) in dead:
                        row["traded"], row["exit_reason"], row["r_net"] = False, None, None
                        row["reasons"].append("cut_at_boundary")
            for row in lg:
                row["hid"] = spec["id"]
            res[spec["id"]]["log"].extend(lg)
            res[spec["id"]]["trades"].extend(tr)
    return res


def mde_stage(res, bounds, fingerprint, start_ms, end_ms):
    day = stats.DAY_MS
    train_days = (bounds[1] - bounds[0]) / day
    oos_days = (bounds[-1] - bounds[1]) / day
    out = {"start_ms": start_ms, "end_ms": end_ms, "bounds": bounds, "fingerprint": fingerprint, "spec_sha256": spec_hash(),
           "train_days": train_days, "oos_days": oos_days, "hypotheses": {},
           "params": {"target_r": stats.TARGET_R, "alpha": stats.ALPHA, "power": stats.POWER, "sd_fallback": stats.SD_FALLBACK,
                      "min_train_n": stats.MIN_TRAIN_N, "min_n_gate": 100, "open_ratio": OPEN_RATIO, "struct_cost_r": STRUCT_COST_R}}
    for hid, r in res.items():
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
        crs = sorted(x["cost_r"] for x in r["log"] if x["cost_r"] is not None and x["t"] < bounds[1])
        cmed = crs[len(crs) // 2] if crs else None
        ratio = proj / need
        out["hypotheses"][hid] = {
            "n_train": len(rs), "n_signals_train": sum(1 for x in r["log"] if x["t"] < bounds[1]),
            "sd": sd, "sd_source": src, "n_req": n_req, "n_needed_for_verdict": need, "train_rate_per_day": rate,
            "projected_oos_n": proj, "projection_ratio": ratio, "projection_passes": proj >= need,
            "open_oos": ratio >= OPEN_RATIO, "cost_r_median_train": cmed, "structural_disadvantage": bool(cmed is not None and cmed > STRUCT_COST_R),
            "mde_r_at_projected_n": stats.mde_effect(sd, round(proj)) if proj >= 1 else None}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["registry", "mde", "oos", "probe", "all"], default="all")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--end-ms", type=int)
    ap.add_argument("--cache", default=CACHE)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out_dir = a.out or DOCS

    if a.stage == "registry":
        return registry_stage(out_dir)
    if a.stage == "probe":
        from . import probe
        return probe.main(out_dir, a.cache, a.end_ms or default_end_ms())

    if a.synthetic:
        out_dir = a.out or os.path.join(ROOT, "backtests", "search", "out_dry")
        dataset = {sym: {"bars": data.synthetic(seed=n + 5, price=100.0 * (n + 1), days_5m=60), "funding": []} for n, sym in enumerate(SYMBOLS[:3])}
        end_ms = dataset[SYMBOLS[0]]["bars"]["1d"][-1]["t"] + DAY_MS
        start_ms = dataset[SYMBOLS[0]]["bars"]["1d"][0]["t"] + 330 * DAY_MS
        stage = "all"
        registry_stage(out_dir)
    else:
        reg_file = os.path.join(out_dir, "registry.json")
        mde_file = os.path.join(out_dir, "SEARCH-mde.json")
        if a.stage in ("mde", "oos", "all") and not os.path.exists(reg_file):
            sys.exit("REFUZ: lipsește registry.json — rulează întâi --stage registry și comite-l (Faza A).")
        with open(reg_file) as f:
            if json.load(f)["spec_sha256"] != spec_hash():
                sys.exit("REFUZ: specificațiile din cod diferă de registrul comis (spec_sha256) — nicio modificare după pre-înregistrare.")
        if a.stage == "oos" and not os.path.exists(mde_file):
            sys.exit("REFUZ: lipsește SEARCH-mde.json — rulează întâi --stage mde (Faza B).")
        end_ms = a.end_ms
        if end_ms is None and a.stage == "oos":
            end_ms = json.load(open(mde_file))["end_ms"]
        end_ms = end_ms or default_end_ms()
        start_ms = data.months_back(end_ms, MONTHS)
        dataset = data.load_real(SYMBOLS, sorted({s["tf"] for s in S.SPECS}), start_ms, end_ms, a.cache)
        stage = a.stage
    os.makedirs(out_dir, exist_ok=True)
    fingerprint = {s: data.fingerprint(d) for s, d in dataset.items()}
    bounds = stats.fold_bounds(start_ms, end_ms)
    mde_path = os.path.join(out_dir, "SEARCH-mde.json")

    if stage in ("mde", "all"):
        res = simulate(dataset, start_ms, bounds[1], truncate_ms=bounds[1])
        mde = mde_stage(res, bounds, fingerprint, start_ms, end_ms)
        with open(mde_path, "w") as f:
            json.dump(mde, f, indent=1)
        print(f"MDE scris: {mde_path} (perioadă {iso(start_ms)} → {iso(end_ms)} UTC)")
        for hid, m in mde["hypotheses"].items():
            print(f"  {hid} {S.BY_ID[hid]['name']:<30} n_train={m['n_train']:<5} σ={m['sd']:.2f} n_req={m['n_req']:<5} proj={m['projected_oos_n']:.0f} "
                  f"ratio={m['projection_ratio']:.2f} costR_med={m['cost_r_median_train']} struct={m['structural_disadvantage']} -> "
                  f"{'DESCHIDE OOS' if m['open_oos'] else 'sub-powered anticipat'}")
    if stage in ("oos", "all"):
        with open(mde_path) as f:
            mde = json.load(f)
        if mde["fingerprint"] != fingerprint or mde["bounds"] != bounds or mde["spec_sha256"] != spec_hash():
            sys.exit("REFUZ: datele/perioada/specificațiile diferă de cele din MDE — rulează din nou --stage mde.")
        res = simulate(dataset, start_ms, None)
        for hid, r in res.items():
            n_tr = len(stats.assign_folds(r["trades"], bounds)[0][0])
            if n_tr != mde["hypotheses"][hid]["n_train"]:
                sys.exit(f"REFUZ: {hid}: n antrenare {n_tr} != {mde['hypotheses'][hid]['n_train']} din MDE.")
        md, logrows = report.build(res, mde, bounds, dataset, data.ACCESS_LOG, iso=iso, n_before=N_BEFORE, alpha=ALPHA, synthetic=a.synthetic)
        os.makedirs(os.path.join(out_dir, "results"), exist_ok=True)
        rpath = os.path.join(out_dir, "results", "mining-results.md")
        with open(rpath, "w") as f:
            f.write(md)
        hdr = ["hypothesis", "sym", "t_utc", "dir", "side", "close", "atr14", "entry", "stop", "sl_pct", "cost_r",
               "traded", "reasons", "exit_reason", "r_net", "oos_outcome_withheld"]
        big = {"M17"}  # seria 5m e ~13 MB: se arhivează separat (gzip), restul rămân CSV lizibil în GitHub
        lpath = os.path.join(out_dir, "results", "mining-signal-log.csv")
        with open(lpath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(hdr)
            w.writerows(r for r in logrows if r[0] not in big)
        for hid in sorted(big):
            with gzip.open(os.path.join(out_dir, "results", f"mining-signal-log-{hid}.csv.gz"), "wt", newline="") as f:
                w = csv.writer(f)
                w.writerow(hdr)
                w.writerows(r for r in logrows if r[0] == hid)
        print(f"Raport: {rpath}\nJurnal semnale: {lpath}")


if __name__ == "__main__":
    main()
