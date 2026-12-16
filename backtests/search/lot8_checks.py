"""Verificări obligatorii ÎNAINTE de etapa MDE a lotului 8 (brief lot 8, „Reguli ferme” 2).

  python3 -m backtests.search.lot8_checks [--end-ms 1797206400000] [--out docs/search/lot8-checks.json]

(a) Regresie: cu scara standard declarată explicit (`ladder_levels` = 0,5/0,618/0,786, 1/2/3, armare 0,786), builder-ul
    `mss_retrace` reproduce jurnalul DCA-1H al lotului 6 pe blocul de antrenare (fereastra lotului 6): aceleași rânduri de
    jurnal, aceleași trade-uri, n_train=250, n_signals=2403. σ se raportează cu funding-ul curent (notă, ca la lotul 7).
(b) Trunchiere pe date reale: evenimentele builder-ului de scară (DW1–DW3) pe seriile 1h/4h tăiate la fiecare graniță de
    fold = evenimentele de pe seria completă la indicii comuni (doar bare închise <= tăiere).
(c) Verificare încrucișată cu preview-ul de putere (docs/search/lot8-preview.json): n_train și σ ale DW1–DW3 pe fereastra
    lotului 6 = cele ale preview-ului (care folosea wrappere locale, nu `ladder_levels`). Doar cantități de putere.

Nicio cifră OOS și nicio medie de performanță nu se calculează aici. Fără credențiale.
"""

import argparse
import json
import os
import sys

import journal2  # noqa: F401 — ordinea importurilor (journal2 înaintea backtests.search) evită ciclul

from . import data, hypotheses as H, run, signals

LOT6_END_MS = 1797206400000
PREVIEW_KEYS = {"DW1": "L8-4 scară 0,382/0,5/0,618 (1/2/3), armare 0,618",
                "DW2": "L8-7 scară 0,5/0,618/0,786/0,886 (1/2/3/4), armare 0,886",
                "DW3": "L8-3 ponderi 1/2/5 (0,5/0,618/0,786)"}


def _strip(rows):
    return [{k: v for k, v in r.items() if k != "hyp"} for r in rows]


def check_regression(bars, ctx, fund, end_ms):
    ref = H.BY_ID_LOT6["DCA-1H"]
    st, b = run.hyp_window(ref, end_ms)
    lg_r, tr_r = run.run_hyp(ref, bars, fund, st, end_ms, cut_ms=b[1], ctx_by_sym=ctx)
    std = dict(ref, params=dict(ref["params"], ladder_levels=[list(x) for x in signals.LADDER_DCA1H]))
    lg, tr = run.run_hyp(std, bars, fund, st, end_ms, cut_ms=b[1], ctx_by_sym=ctx)
    m = run.mde_entry(std, lg, tr, b, st)
    m6 = run.read_json(os.path.join(run.DOCS, "SEARCH-mde.json"))["lot6"]["hypotheses"]["DCA-1H"]
    out = {"log_identical": _strip(lg) == _strip(lg_r), "trades_identical": tr == tr_r,
           "n_train": m["n_train"], "n_signals_train": m["n_signals_train"], "sd_current_funding": m["sd"],
           "n_req": m["n_req"], "committed_lot6": {k: m6[k] for k in ("n_train", "n_signals_train", "sd", "n_req")},
           "sd_note": "σ cu funding-ul MEXC curent (fereastră mobilă ~1.620 settle-uri); trade-urile și jurnalul identice "
                      "(acceptat la lotul 7, nu e criteriu)."}
    out["pass"] = (out["log_identical"] and out["trades_identical"] and m["n_train"] == m6["n_train"]
                   and m["n_signals_train"] == m6["n_signals_train"])
    return out, st, b


def check_truncation(bars, ctx, end_ms, b):
    res, mis, n_ev = {}, 0, 0
    for h in H.HYPOTHESES_LOT8:
        for sym in bars:
            b1, b4 = bars[sym], ctx[sym]
            full, _ = signals.BUILDERS[h["signal"]](b1, h["params"], {"step": h["step"], "funding": [], "ctx_bars": b4})
            for cut in list(b[1:-1]):
                c1 = [x for x in b1 if x["t"] + h["step"] <= cut]
                c4 = [x for x in b4 if x["t"] + H.STEP_MS["4h"] <= cut]
                tr, _ = signals.BUILDERS[h["signal"]](c1, h["params"], {"step": h["step"], "funding": [], "ctx_bars": c4})
                exp = [e for e in full if e["i"] < len(c1)]
                n_ev += len(exp)
                if exp != tr:
                    mis += 1
                    res.setdefault(h["id"], []).append([sym, cut])
    return {"cuts_ms": list(b[1:-1]), "events_compared": n_ev, "series_mismatches": mis, "cases": res, "pass": mis == 0}


def check_preview(bars, ctx, fund, end_ms, st, b):
    prev = run.read_json(os.path.join(run.DOCS, "lot8-preview.json"))["candidates"]
    out = {}
    for h in H.HYPOTHESES_LOT8:
        lg, tr = run.run_hyp(h, bars, fund, st, end_ms, cut_ms=b[1], ctx_by_sym=ctx)
        m = run.mde_entry(h, lg, tr, b, st)
        p = prev[PREVIEW_KEYS[h["id"]]]
        out[h["id"]] = {"n_train": m["n_train"], "sd": m["sd"], "n_needed_for_verdict": m["n_needed_for_verdict"],
                        "projection_ratio": m["projection_ratio"], "consume_oos": m["consume_oos"],
                        "preview_n_train": p["n_train"], "preview_sd": p["sd"],
                        "equal_to_preview": m["n_train"] == p["n_train"] and abs(m["sd"] - p["sd"]) < 1e-12}
    return {"per_variant": out, "pass": all(v["equal_to_preview"] for v in out.values())}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--end-ms", type=int, default=LOT6_END_MS)
    ap.add_argument("--cache", default=run.CACHE)
    ap.add_argument("--out", default=os.path.join(run.DOCS, "lot8-checks.json"))
    a = ap.parse_args(argv)
    ds = {tf: data.load_tf(tf, a.end_ms, a.cache) for tf in ("1h", "4h")}
    fund = data.load_funding(a.end_ms, a.cache)
    m6fp = run.read_json(os.path.join(run.DOCS, "SEARCH-mde.json"))["lot6"]["fingerprint"]
    fp_ok = {tf: json.loads(json.dumps(data.fingerprint(ds[tf]))) == m6fp[tf] for tf in ds}
    print(f"Amprente date = lotul 6: {fp_ok}", flush=True)
    bars = {s: data.to_bars(d["rows"]) for s, d in ds["1h"].items()}
    ctx = {s: data.to_bars(d["rows"]) for s, d in ds["4h"].items()}
    res = {"end_ms": a.end_ms, "data_fingerprint_equals_lot6": fp_ok}
    print("(a) regresie scară standard vs DCA-1H lotul 6...", flush=True)
    res["a_regression"], st, b = check_regression(bars, ctx, fund, a.end_ms)
    print(json.dumps(res["a_regression"], indent=1), flush=True)
    print("(b) trunchiere builder de scară pe date reale...", flush=True)
    res["b_truncation"] = check_truncation(bars, ctx, a.end_ms, b)
    print(json.dumps(res["b_truncation"], indent=1), flush=True)
    print("(c) verificare încrucișată cu preview-ul de putere...", flush=True)
    res["c_preview"] = check_preview(bars, ctx, fund, a.end_ms, st, b)
    print(json.dumps(res["c_preview"], indent=1), flush=True)
    res["pass"] = all(fp_ok.values()) and all(res[k]["pass"] for k in ("a_regression", "b_truncation", "c_preview"))
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    print(f"TOATE VERIFICĂRILE: {'TRECUTE' if res['pass'] else 'EȘUATE'} → {a.out}")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
