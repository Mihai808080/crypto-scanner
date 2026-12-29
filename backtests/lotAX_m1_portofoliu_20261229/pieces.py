"""Lot AX, descriptiv (de dupa rezultate, fara contor): R-ul fiecarui ordin limita luat separat (0,382 / 0,5 / 0,618),
cu aceleasi iesiri (stop si tinta fixe, independente de umplerile ulterioare). Cost aproximat: comision pe ambele parti +
slippage la stop/timp, dupa lichiditate; funding ignorat (mic, ~0,003R in lotul A)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lotax as X
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]
slip = lambda q: next(s for thr, s in SLIP if q >= thr)
res = {}
for h in ("A", "B"):
    for t in json.load(open(os.path.join(X.CACHE, f"trades_{h}.json"))):
        d, st, ex = t["dir"], t["stop"], t["exit"]
        for k, (w, p, ts) in enumerate(t["fills"]):
            risk = abs(p - st)
            if risk <= 0: continue
            g = d * (ex - p) / risk; c = 0.0005 * (p + ex) / risk + (slip(t["liq"]) * ex / risk if t["exit_reason"] in ("stop", "stop_gap", "time") else 0)
            res.setdefault(k, []).append((g - c, X.MON(ts)))
allsetups = sum(1 for h in ("A", "B") for _ in json.load(open(os.path.join(X.CACHE, f"trades_{h}.json"))))
for k in sorted(res):
    v = res[k]; c = X.cl([a for a, _ in v], [b for _, b in v])
    print("nivel", ("0,382", "0,5", "0,618")[k], "umplut in %.0f%% din setup-uri" % (100 * len(v) / allsetups), "R net %.3f [%.3f;%.3f] p=%.3g n=%d" % (c["mean"], *c["ci"], c["p"], c["n"]))
