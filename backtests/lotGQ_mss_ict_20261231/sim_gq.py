"""Lot GQ — simulare pe simbol (motorul scannerului), cache in .cache/lotGQ/<sym>.json. Uz: python sim_gq.py [nproc]"""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotgq as G
from multiprocessing import Pool
OUT = os.path.join(G.CACHE5, "lotGQ"); HYPS = ("REF", "A", "C", "B15", "B1H")
SEARCH12 = set(G.H.SYMBOLS)


def one(sym):
    p = os.path.join(OUT, f"{sym}.json")
    if os.path.exists(p): return sym, "cache"
    L = G.load(sym)
    if L is None: return sym, "lipsa"
    rows, fund, dv = L; dk = sorted(dv)
    if len(rows) < 5000: return sym, "prea_putine_bare"
    b = {"15m": G.agg(rows, 900000), "1h": G.agg(rows, 3600000), "4h": G.agg(rows, 14400000)}
    res = {}
    for h in HYPS:
        hy = G.hyp(h); tf = hy["tf"]
        _, tr = G.engine.process(sym, b[tf], fund, hy, b[tf][0]["t"], None, ctx_bars=b["4h"])
        out = []
        for t in tr:
            if t["period_end"]: continue
            lq = G.liq_at(dv, dk, t["entry_ts"])
            if lq is None or lq < G.MIN_LIQ: continue
            taker_exit = t["exit_reason"] not in ("TP",)
            extra = (G.slip_for(lq) - 0.0002) / t["sl_pct"] * t.get("risk_filled_share", 1.0) if taker_exit else 0.0
            out.append({"t": t["entry_ts"], "dir": t["dir"] if "dir" in t else None, "r": t["r_net"] - extra, "r_eng": t["r_net"], "why": t["exit_reason"],
                        "fill": t.get("risk_filled_share", 1.0), "liq": lq})
        res[h] = out
    json.dump(res, open(p, "w")); return sym, sum(len(v) for v in res.values())


if __name__ == "__main__":
    syms = sorted(os.path.basename(f)[3:-8] for f in glob.glob(os.path.join(G.CACHE5, "k5_*.json.gz")))
    syms = [s for s in syms if s not in SEARCH12]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as pool:
        for k, (s, r) in enumerate(pool.imap_unordered(one, syms), 1):
            print(k, len(syms), s, r, flush=True)
