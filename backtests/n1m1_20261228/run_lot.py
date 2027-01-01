"""Lot N1 (contor 88 -> 89): M1 + latimea pietei. Reguli: preinregistrare-2026-12-28.md (publicata inainte de rulare)."""
import json, math
from datetime import datetime, timezone
from n1 import *  # noqa
from backtests.search import stats2

mean = lambda xs: sum(xs) / len(xs) if xs else None
month = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).strftime("%Y-%m")
yr = lambda t: datetime.fromtimestamp(t["known_ts"] / 1000, timezone.utc).year

def cl_diff(sub, comp, keyf):
    g = {}
    for t in sub: x = g.setdefault(keyf(t), [0, 0, 0, 0]); x[0] += t["R"]; x[1] += 1
    for t in comp: x = g.setdefault(keyf(t), [0, 0, 0, 0]); x[2] += t["R"]; x[3] += 1
    ms, mc = mean([t["R"] for t in sub]), mean([t["R"] for t in comp]); ns, nc = len(sub), len(comp)
    inf = [(a - ms * b) / ns - (c - mc * d) / nc for a, b, c, d in g.values()]; G = len(inf)
    se = math.sqrt(G / (G - 1) * sum(x * x for x in inf)); tq = stats2.t_ppf(0.975, G - 1); dd = ms - mc
    return {"diff": dd, "ci": [dd - tq * se, dd + tq * se], "G": G, "p": stats2.t_two_sided_p(dd / se, G - 1)}

def summ(ts, months):
    rs = [t["R"] for t in ts]
    return {"n": len(ts), "exp": mean(rs), "sumR": sum(rs), "r_per_month": sum(rs) / months if months else None}

def evaluate(trades, br, months):
    k = [t for t in trades if keep(t, br)]; e = [t for t in trades if not keep(t, br)]
    return {"kept": summ(k, months), "excl": summ(e, months), "base": summ(trades, months),
            "diff_month": cl_diff(k, e, month), "diff_day": cl_diff(k, e, lambda t: t["known_ts"] // DAY),
            "kept_long": summ([t for t in k if t["dir"] == 1], months), "kept_short": summ([t for t in k if t["dir"] == -1], months),
            "excl_long": summ([t for t in e if t["dir"] == 1], months), "excl_short": summ([t for t in e if t["dir"] == -1], months),
            "by_year": {y: [mean([t["R"] for t in k if yr(t) == y]), mean([t["R"] for t in e if yr(t) == y])] for y in sorted({yr(t) for t in trades})},
            "by_symbol_kept": {s: [sum(1 for t in k if t["symbol"] == s), mean([t["R"] for t in k if t["symbol"] == s])] for s in sorted({t["symbol"] for t in k})}}

if __name__ == "__main__":
    tr = m1_trades(); dec12, conf, straddle = split(tr); br = Breadth()
    ex, missing, cover = m1_trades_extra()
    dec = dec12 + ex
    m_conf = (m1.END_MS - SPLIT) / (30.4375 * DAY)
    out = {"straddle_excluded": straddle, "extra_used": sorted(cover), "extra_missing": missing,
           "decisive": evaluate(dec, br, None), "decisive_12_2020_2023": evaluate(dec12, br, None),
           "decisive_extra32": evaluate(ex, br, None), "confirm_12_2024_2026": evaluate(conf, br, m_conf)}
    d, c = out["decisive"], out["confirm_12_2024_2026"]
    p = d["diff_month"]["p"]
    out["p"] = p; out["holm_m1"] = stats2.holm({"N1": p}, 0.05, 1); out["holm_m89"] = stats2.holm({"N1": p}, 0.05, 89)
    out["verdict"] = {"holm_lot": out["holm_m1"]["N1"], "diff_pos": d["diff_month"]["diff"] > 0,
                      "excl_sumR_le_0": d["excl"]["sumR"] <= 0, "confirm_same_sign": c["diff_month"]["diff"] > 0}
    out["verdict"]["CASTIGATOR"] = all(out["verdict"].values())
    print(json.dumps(out, indent=1, default=str))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_n1.json"), "w"), indent=1, default=str)
