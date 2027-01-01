"""Lot regim P3 + P4 (contor 86 -> 88). Reguli: preinregistrare-2026-12-28.md (publicata inainte de rulare)."""
import json, math, statistics as st
from datetime import datetime, timezone
from filters import *  # noqa
from backtests.search import stats2

mean = lambda xs: sum(xs) / len(xs) if xs else None
month = lambda t: datetime.fromtimestamp(t["sig_ts"] / 1000, timezone.utc).strftime("%Y-%m")
yr = lambda t: datetime.fromtimestamp(t["sig_ts"] / 1000, timezone.utc).year

def cl_diff(sub, comp, keyf):
    g = {}
    for t in sub: x = g.setdefault(keyf(t), [0, 0, 0, 0]); x[0] += t["r_net"]; x[1] += 1
    for t in comp: x = g.setdefault(keyf(t), [0, 0, 0, 0]); x[2] += t["r_net"]; x[3] += 1
    ms, mc = mean([t["r_net"] for t in sub]), mean([t["r_net"] for t in comp]); ns, nc = len(sub), len(comp)
    inf = [(a - ms * b) / ns - (c - mc * d) / nc for a, b, c, d in g.values()]; G = len(inf)
    se = math.sqrt(G / (G - 1) * sum(x * x for x in inf)); tq = stats2.t_ppf(0.975, G - 1); dd = ms - mc
    return {"diff": dd, "ci": [dd - tq * se, dd + tq * se], "G": G, "p": stats2.t_two_sided_p(dd / se, G - 1)}

def summary(ts, months):
    rs = [t["r_net"] for t in ts]
    return {"n": len(ts), "exp": mean(rs), "sumR": sum(rs), "r_per_month": sum(rs) / months}

def evaluate(trades, keep, months):
    k = [t for t in trades if keep(t)]; e = [t for t in trades if not keep(t)]
    return {"kept": summary(k, months), "excl": summary(e, months), "base": summary(trades, months),
            "diff_month": cl_diff(k, e, month), "diff_day": cl_diff(k, e, lambda t: t["entry_ts"] // DAY),
            "kept_long": summary([t for t in k if t["dir"] == 1], months), "kept_short": summary([t for t in k if t["dir"] == -1], months),
            "excl_long": summary([t for t in e if t["dir"] == 1], months), "excl_short": summary([t for t in e if t["dir"] == -1], months),
            "by_year": {y: [summary([t for t in k if yr(t) == y], 1)["exp"], summary([t for t in e if yr(t) == y], 1)["exp"]]
                        for y in sorted({yr(t) for t in trades})}}

if __name__ == "__main__":
    un, purged, b1u = trades_unseen(); oos, m_oos, b1o = trades_lot6_oos()
    m_un = (LOT6_START - P1_START) / (30.4375 * DAY)
    br = Breadth(); msu = MSS8h(b1u); mso = MSS8h(b1o)
    out = {"purged": purged, "months_unseen": m_un, "months_oos": m_oos}
    for name, fu, fo in [("P3", lambda t: p3_keep(t, br), lambda t: p3_keep(t, br)),
                         ("P4", lambda t: p4_keep(t, msu), lambda t: p4_keep(t, mso))]:
        out[name] = {"unseen": evaluate(un, fu, m_un), "oos_lot6": evaluate(oos, fo, m_oos)}
    pv = {n: out[n]["unseen"]["diff_month"]["p"] for n in ("P3", "P4")}
    out["pvals"] = pv; out["holm_m2"] = stats2.holm(pv, 0.05, 2); out["holm_m88"] = stats2.holm(pv, 0.05, 88)
    out["verdict"] = {}
    for n in ("P3", "P4"):
        u, o = out[n]["unseen"], out[n]["oos_lot6"]
        out["verdict"][n] = {"holm_lot": out["holm_m2"][n], "diff_pos": u["diff_month"]["diff"] > 0,
                             "rpm_ge_base": u["kept"]["r_per_month"] >= u["base"]["r_per_month"],
                             "oos_same_sign": o["diff_month"]["diff"] > 0}
        out["verdict"][n]["CASTIGATOR"] = all(out["verdict"][n].values())
    print(json.dumps(out, indent=1, default=str))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_regime.json"), "w"), indent=1, default=str)
