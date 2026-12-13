"""Entrypoint backtest PB2: date -> simulare -> MDE -> OOS -> raport.

  python3 -m backtests.pb2.run --stage mde    # date + simulare + MDE (doar blocul de antrenare)
  python3 -m backtests.pb2.run --stage oos    # citește MDE-ul înghețat, calculează OOS + raport
  python3 -m backtests.pb2.run --stage all    # ambele, în ordine
  python3 -m backtests.pb2.run --synthetic    # rulare uscată fără rețea/credențiale

Etapa `oos` REFUZĂ să ruleze fără fișierul MDE (ordinea din brief §5:
MDE scris înainte de cifrele OOS) și verifică amprenta datelor.
"""

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timezone

from . import data, report, signals, sim, stats

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT"]
# Primul settle din istoricul de funding MEXC e 2025-06-21 16:00 UTC: începem
# după el ca funding-ul să fie REAL pe toată perioada evaluată.
START_MS = int(datetime(2025, 6, 22, tzinfo=timezone.utc).timestamp() * 1000)
WARMUP_MS = 75 * 86_400_000  # pentru regim 4h (300 bare) + EMA/pivoturi
VARIANTS = {
    "main": {"choch": True, "cvd_window": 12, "desc": "BOS+CHoCH, CVD 12 bare (varianta principală)"},
    "a_bos_only": {"choch": False, "cvd_window": 12, "desc": "(a) doar BOS, CVD 12 bare"},
    "b_cvd6": {"choch": True, "cvd_window": 6, "desc": "(b) BOS+CHoCH, CVD 6 bare"},
}
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS = os.path.join(ROOT, "docs", "briefs", "results")
CACHE = os.path.join(ROOT, "backtests", "pb2", ".cache")


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def load_real(end_ms, cache):
    """Bare + funding reale per simbol (cache pe disc, cheie = perioadă)."""
    out, parity = {}, {}
    now = int(time.time() * 1000)
    for sym in SYMBOLS:
        tag = f"{sym}_{START_MS}_{end_ms}"
        b15 = data.cached(os.path.join(cache, f"{tag}_15m.json"), lambda: data.fetch_binance(
            sym, "15m", START_MS - WARMUP_MS, end_ms, now))
        b4 = data.cached(os.path.join(cache, f"{tag}_4h.json"), lambda: data.fetch_binance(
            sym, "4h", START_MS - WARMUP_MS, end_ms, now))
        fund = data.cached(os.path.join(cache, f"{sym}_funding_{end_ms}.json"),
                           lambda: data.fetch_mexc_funding(sym))
        mx = data.cached(os.path.join(cache, f"{sym}_mexc15_{end_ms}.json"),
                         lambda: {str(k): v for k, v in data.fetch_mexc_closes(
                             sym, end_ms - 30 * 86_400_000, end_ms).items()})
        mx = {int(k): v for k, v in mx.items()}
        recent = [b for b in b15 if b["t"] >= end_ms - 30 * 86_400_000]
        parity[sym] = data.parity(recent, mx)
        out[sym] = {"b15": b15, "b4": b4, "funding": fund}
    return out, parity


def load_synthetic():
    out = {}
    for n, sym in enumerate(SYMBOLS):
        b15 = data.synthetic_bars(60 * 96, seed=n + 1, price=100.0 * (n + 1))
        out[sym] = {"b15": b15, "b4": data.aggregate_4h(b15), "funding": []}
    first = out[SYMBOLS[0]]["b15"][0]["t"]
    end = out[SYMBOLS[0]]["b15"][-1]["t"] + data.M15_MS
    return out, first + 20 * 86_400_000, end


def simulate(dataset, start_ms, cache, tagfn):
    """{variant: {"log": [...], "trades": [...]}} pentru toate simbolurile."""
    res = {v: {"log": [], "trades": []} for v in VARIANTS}
    for sym, d in dataset.items():
        reg4 = None
        if cache:
            reg4 = data.cached(os.path.join(cache, f"{tagfn(sym)}_reg4_{data.bars_hash(d['b4'])}.json"),
                               lambda: signals.regime_per_4h(d["b4"]))
        else:
            reg4 = signals.regime_per_4h(d["b4"])
        for v, cfg in VARIANTS.items():
            lg, tr = sim.run_symbol(sym, d["b15"], d["b4"], d["funding"], cfg, start_ms, reg4)
            for row in lg:
                row["variant"] = v
            res[v]["log"].extend(lg)
            res[v]["trades"].extend(tr)
    return res


def mde_stage(res, bounds, fingerprint):
    out = {"bounds": bounds, "fingerprint": fingerprint, "variants": {},
           "params": {"target_r": stats.TARGET_R, "alpha": stats.ALPHA, "power": stats.POWER,
                      "sd_fallback": stats.SD_FALLBACK, "min_train_n": stats.MIN_TRAIN_N}}
    for v, r in res.items():
        folds, cnt = stats.assign_folds(r["trades"], bounds)
        train = folds[0]
        rs = [t["r_net"] for t in train]
        m, sd = stats.mean_sd(rs)
        src = "bloc antrenare"
        if len(rs) < stats.MIN_TRAIN_N or sd is None:
            sd, src = stats.SD_FALLBACK, "fallback v1 (antrenare <30 trade-uri)"
        out["variants"][v] = {"n_train": len(rs), "sd": sd, "sd_source": src,
                              "n_req": stats.mde_n(sd), "mde_r_formula": "(z_.975+z_.80)*sd/sqrt(n)"}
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
        out_dir = a.out or os.path.join(ROOT, "backtests", "pb2", "out_dry")
        parity, cache = {}, None
        stage = "all"
    else:
        end_ms = a.end_ms or (int(time.time() * 1000) // data.M15_MS * data.M15_MS)
        dataset, parity = load_real(end_ms, a.cache)
        start_ms, out_dir, cache, stage = START_MS, a.out or RESULTS, a.cache, a.stage
    os.makedirs(out_dir, exist_ok=True)
    fingerprint = {s: {"15m": data.bars_hash(d["b15"]), "4h": data.bars_hash(d["b4"]),
                       "n15": len(d["b15"]), "funding_n": len(d["funding"])}
                   for s, d in dataset.items()}
    bounds = stats.fold_bounds(start_ms, end_ms)
    mde_path = os.path.join(out_dir, "PB2-mde.json")

    res = simulate(dataset, start_ms, cache, lambda s: f"{s}_{start_ms}_{end_ms}")
    if stage in ("mde", "all"):
        mde = mde_stage(res, bounds, fingerprint)
        with open(mde_path, "w") as f:
            json.dump(mde, f, indent=1)
        print(f"MDE scris: {mde_path}")
        for v, m in mde["variants"].items():
            print(f"  {v}: n_train={m['n_train']} sd={m['sd']:.3f} ({m['sd_source']}) "
                  f"=> n_req(+0,15R)={m['n_req']}")
    if stage in ("oos", "all"):
        if not os.path.exists(mde_path):
            sys.exit("REFUZ: lipsește PB2-mde.json — rulează întâi --stage mde (brief §5).")
        with open(mde_path) as f:
            mde = json.load(f)
        if mde["fingerprint"] != fingerprint or mde["bounds"] != bounds:
            sys.exit("REFUZ: datele/perioada diferă de cele din MDE — rulează din nou --stage mde.")
        md, logrows = report.build(res, mde, bounds, dataset, parity, data.ACCESS_LOG,
                                   VARIANTS, synthetic=a.synthetic, iso=iso)
        rpath = os.path.join(out_dir, "PB2-backtest-results.md")
        with open(rpath, "w") as f:
            f.write(md)
        lpath = os.path.join(out_dir, "PB2-signal-log.csv")
        with open(lpath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["variant", "sym", "t_utc", "dir", "kind", "regime", "cvd_delta",
                        "depth", "entry", "inval", "sl_pct", "cost_r", "traded", "reasons"])
            for r in logrows:
                w.writerow(r)
        print(f"Raport: {rpath}\nJurnal semnale: {lpath}")


if __name__ == "__main__":
    main()
