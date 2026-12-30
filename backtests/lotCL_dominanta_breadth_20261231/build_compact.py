"""Lot CL: date zilnice compacte din klines 1h Binance USDT-M (toate monedele din cache, inclusiv delistate).
Pe zi (cheia = ms la 00:00 UTC): o00 = open-ul barei de 00:00, o06 = open-ul barei de 06:00, dv = volumul zilei (ca evkit),
fc06 = suma cumulata a funding-ului cu ts <= ziua 06:00. Iesire: .cache/lotCL/compact.json"""
import bisect, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K, data  # noqa

H, DAY = K.H, K.DAY
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCL", "compact.json")
syms = sorted(f[2:-8] for f in os.listdir(data.CACHE) if f.startswith("k_") and f.endswith(".json.gz"))
res = {}
for n, s in enumerate(syms):
    rows = [r for r in data.klines(s) if r[0] < K.END_MS]
    if not rows: continue
    o00, o06, dv = {}, {}, {}
    for r in rows:
        d = r[0] // DAY * DAY; dv[d] = dv.get(d, 0.0) + r[5]
        if r[0] == d: o00[d] = r[1]
        elif r[0] == d + 6 * H: o06[d] = r[1]
    f = data.funding(s); fts = [x[0] for x in f]; cs = [0.0]
    for x in f: cs.append(cs[-1] + x[1])
    fc = {d: cs[bisect.bisect_right(fts, d + 6 * H)] for d in o06}
    res[s] = {"o00": o00, "o06": o06, "dv": dv, "fc06": fc}
    if n % 50 == 0: print(n, s, len(rows), flush=True)
json.dump(res, open(OUT, "w"))
print("gata", len(res))
