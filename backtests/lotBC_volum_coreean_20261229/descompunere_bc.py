"""Lot BC, DESCRIPTIV post-hoc: descompunerea semnalului. Pentru fiecare eveniment BC (z>=2,5, 72h), z propriu pe 30 de
zile al log(volum Upbit) si al log(volum Binance), fiecare fata de propria istorie. Arata daca efectul vine din saltul
volumului coreean (mecanismul presupus) sau din caderea volumului Binance. NU schimba verdictul."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotbc as B  # noqa
K = B.K; DAY = B.DAY


def own_z(series, D):
    prev = [series[d] for d in series if D - 30 * DAY <= d < D]
    if len(prev) < 20: return None
    m = sum(prev) / len(prev); sd = math.sqrt(sum((v - m) ** 2 for v in prev) / (len(prev) - 1))
    return (series[D] - m) / sd if sd > 0 and D in series else None


if __name__ == "__main__":
    ev, _ = B.events()
    pr = B.pairs(); cache = {}
    rows = []
    for e in ev:
        b = e["base"]
        if b not in cache:
            c = K.Coin(pr[b][0]); bv = {}
            for r in c.rows: bv[r[0] // DAY * DAY] = bv.get(r[0] // DAY * DAY, 0.0) + r[5]
            up = json.load(open(os.path.join(B.UPDIR, f"days_{b}.json")))
            cache[b] = ({t: math.log(v) for t, v in bv.items() if v > 0}, {r[0]: math.log(r[5]) for r in up if r[5] > 0})
        lb, lu = cache[b]; D = e["t"] - DAY
        zu, zb = own_z(lu, D), own_z(lb, D)
        if zu is not None and zb is not None: rows.append((zu, zb, e["r72"] - e["cost"], K.day_key(e)))
    def s(sel, tag):
        x = [r for r in rows if sel(r)]
        if len(x) < 20: return {tag: {"n": len(x)}}
        q = K.cl([r[2] for r in x], [r[3] for r in x])
        return {tag: {"n": q["n"], "mean": round(q["mean"], 4), "p": round(q["p"], 4)}}
    out = {"n_total": len(rows), "median_z_upbit": sorted(r[0] for r in rows)[len(rows) // 2],
           "median_z_binance": sorted(r[1] for r in rows)[len(rows) // 2]}
    for sel, tag in ((lambda r: r[0] >= 2, "upbit_z>=2"), (lambda r: r[0] < 2, "upbit_z<2"),
                     (lambda r: r[1] <= -1, "binance_z<=-1"), (lambda r: r[1] > -1, "binance_z>-1"),
                     (lambda r: r[0] >= 2 and r[1] > -1, "upbit_sus_binance_normal"),
                     (lambda r: r[0] < 2 and r[1] <= -1, "upbit_normal_binance_jos")):
        out.update(s(sel, tag))
    json.dump(out, open(os.path.join(HERE, "descompunere_bc.json"), "w"), indent=1); print(json.dumps(out, indent=1))
