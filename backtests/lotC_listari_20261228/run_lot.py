"""Lot C (contor 93 -> 94 dupa lotul B; numar de ordine in plan): short pe listari noi. Reguli: preinregistrare-lotC.md."""
import json, math
from lotc import *  # noqa
from backtests.search import stats2

mean = lambda xs: sum(xs) / len(xs) if xs else None
mon = lambda t: datetime.fromtimestamp(t["t0"] / 1000, timezone.utc).strftime("%Y-%m")
yr = lambda t: datetime.fromtimestamp(t["t0"] / 1000, timezone.utc).year


def cl_mean(ts, key="net", kf=mon):
    g = {}
    for t in ts: g.setdefault(kf(t), []).append(t[key])
    m = mean([t[key] for t in ts]); n = len(ts); G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


def daily(rows):
    d = {}
    for r in rows:
        k = (r[0] // DAY) * DAY
        if k not in d: d[k] = [k, r[1], r[2], r[3], r[4], r[5], r[6]]
        else:
            x = d[k]; x[2] = max(x[2], r[2]); x[3] = min(x[3], r[3]); x[4] = r[4]; x[5] += r[5]
    return [d[k] for k in sorted(d)]


if __name__ == "__main__":
    syms = universe("A"); new = []; info = {}
    for s in syms:
        rows = data.klines(s); fund = data.funding(s)
        if not rows: continue
        t = trade(s, rows, fund)
        if t and "skip" not in t: new.append(t)
        dr = daily(rows)
        # comparatia descriptiva ruleaza pe bare zilnice (bpd=1), ca sa incapa in memorie
        info[s] = (dr, fund, rows[0][0])
    # comparatie (DESCRIPTIV, bare zilnice): short pe monedele vechi (listate cu >= 365 zile inainte) in aceeasi fereastra
    pairs = []
    for t in new:
        vals = []
        for s, (dr, fund, first) in info.items():
            if s == t["sym"] or first > t["t0"] - 365 * DAY: continue
            m = trade(s, dr, fund, t0=(t["t0"] // DAY) * DAY, bpd=1)
            if m and "skip" not in m: vals.append(m["net"])
        if len(vals) >= 5: t["matched"] = mean(vals); pairs.append(t)
    for t in pairs: t["diff"] = t["net"] - t["matched"]
    prim = cl_mean(new)
    years = {y: [sum(1 for t in new if yr(t) == y), mean([t["net"] for t in new if yr(t) == y])] for y in sorted({yr(t) for t in new})}
    yok = [v for v in years.values() if v[0] >= 10]
    srt = sorted(t["net"] for t in new)
    out = {"n": len(new), "primary": prim, "holm_m1": stats2.holm({"C1": prim["p"]}, 0.05, 1),
           "holm_m94": stats2.holm({"C1": prim["p"]}, 0.05, 94),
           "paired_vs_old_shorts": cl_mean(pairs, key="diff") if pairs else None,
           "old_shorts_same_windows": cl_mean(pairs, key="matched") if pairs else None,
           "years": years, "years_pos_share_n10": sum(1 for v in yok if v[1] > 0) / len(yok) if yok else None,
           "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]),
           "components": {k: mean([t[k] for t in new]) for k in ("gross", "fund", "cost", "net")},
           "reasons": {r: sum(1 for t in new if t["reason"] == r) for r in ("time", "stop", "delist")},
           "win": mean([1.0 if t["net"] > 0 else 0.0 for t in new]), "median_net": sorted(t["net"] for t in new)[len(new) // 2],
           "day_cluster_p": cl_mean(new, kf=lambda t: t["t0"] // DAY)["p"]}
    c = {"holm_lot": out["holm_m1"]["C1"] and prim["mean"] > 0,
         "beats_old_shorts": bool(pairs) and out["paired_vs_old_shorts"]["mean"] > 0,
         "years_2of3": (out["years_pos_share_n10"] or 0) >= 2 / 3, "no_top5_pos": out["mean_without_top5pct"] > 0}
    c["CASTIGATOR"] = all(c.values()); out["verdict"] = c
    json.dump(out, open("results_lotC.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
