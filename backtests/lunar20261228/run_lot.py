"""Lot lunar P1 + P2 (contor 84 -> 86). Reguli: preinregistrare-2026-12-28.md (scrisa si publicata inainte de rulare)."""
import json, math, statistics as st
from datetime import datetime, timezone
from common import *  # noqa
from backtests.search import engine, stats2
from backtests.pb2 import stats

DAY = 86400000
yr = lambda ts: datetime.fromtimestamp(ts / 1000, timezone.utc).year
mean = lambda xs: sum(xs) / len(xs) if xs else None
cycle = lambda ts: int(((ts / 1000 - bc.REF_NEW) / 86400 + SYN / 4) // SYN)

def cl_mean(rs, keys):
    g = {}
    for r, k in zip(rs, keys): g.setdefault(k, []).append(r)
    m, n, G = mean(rs), len(rs), len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}

def cl_diff(sub, comp, keyf):
    g = {}
    for t in sub: x = g.setdefault(keyf(t), [0, 0, 0, 0]); x[0] += t["r_net"]; x[1] += 1
    for t in comp: x = g.setdefault(keyf(t), [0, 0, 0, 0]); x[2] += t["r_net"]; x[3] += 1
    ms, mc = mean([t["r_net"] for t in sub]), mean([t["r_net"] for t in comp]); ns, nc = len(sub), len(comp)
    inf = [(a - ms * b) / ns - (c - mc * d) / nc for a, b, c, d in g.values()]; G = len(inf)
    se = math.sqrt(G / (G - 1) * sum(x * x for x in inf)); tq = stats2.t_ppf(0.975, G - 1); dd = ms - mc
    return {"diff": dd, "ci": [dd - tq * se, dd + tq * se], "G": G, "p": stats2.t_two_sided_p(dd / se, G - 1)}

def p1():
    hyp = H.BY_ID_LOT6["DCA-1H"]
    fund = data.load_funding(END_MS, CACHE)
    trades, purged = [], 0
    for s, (b1, b4, ev, _src) in p1_data().items():
        _, tr = engine.process(s, b1, fund.get(s, []), hyp, ev, LOT6_START, ctx_bars=b4)
        for t in tr:
            if t.get("period_end") or t["exit_ts"] > LOT6_START:
                purged += 1
            else:
                trades.append(t)
    sub = [t for t in trades if bc.v2(t)]; comp = [t for t in trades if not bc.v2(t)]
    months = (LOT6_START - P1_START) / (30.4375 * DAY)
    rs = lambda ts: [t["r_net"] for t in ts]
    res = {"n_all": len(trades), "purged": purged, "months_calendar": months,
           "primary_diff_cycle": cl_diff(sub, comp, lambda t: cycle(t["sig_ts"])),
           "v2_mean_cycle": cl_mean(rs(sub), [cycle(t["sig_ts"]) for t in sub]),
           "desc": {"base_day": cl_mean(rs(trades), [stats.day_key(t["entry_ts"]) for t in trades]),
                    "complement_mean": mean(rs(comp)), "n_comp": len(comp),
                    "diff_day": cl_diff(sub, comp, lambda t: stats.day_key(t["entry_ts"])),
                    "v2_sumR": sum(rs(sub)), "base_sumR": sum(rs(trades)),
                    "v2_long": mean([t["r_net"] for t in sub if t["dir"] == 1]), "n_v2_long": sum(1 for t in sub if t["dir"] == 1),
                    "v2_short": mean([t["r_net"] for t in sub if t["dir"] == -1]), "n_v2_short": sum(1 for t in sub if t["dir"] == -1),
                    "v2_by_year": {y: [sum(1 for t in sub if yr(t["sig_ts"]) == y), mean([t["r_net"] for t in sub if yr(t["sig_ts"]) == y])] for y in sorted({yr(t["sig_ts"]) for t in sub})},
                    "comp_by_year": {y: [sum(1 for t in comp if yr(t["sig_ts"]) == y), mean([t["r_net"] for t in comp if yr(t["sig_ts"]) == y])] for y in sorted({yr(t["sig_ts"]) for t in comp})},
                    "v2_by_symbol": {s: [sum(1 for t in sub if t["sym"] == s), mean([t["r_net"] for t in sub if t["sym"] == s])] for s in sorted({t["sym"] for t in sub})}}}
    # placebo descriptiv (ca in diag_v2): faza decalata, fara suprapunere cu fereastra reala
    pl = []
    for i in range(118):
        phi = i * SYN / 118
        if min(phi, SYN - phi) <= 3: continue
        f = lambda t: bc.dist_days(bc.moon_age_days(t["sig_ts"]), (SYN / 2 + phi) % SYN) <= 3 if t["dir"] == 1 else bc.dist_days(bc.moon_age_days(t["sig_ts"]), phi) <= 3
        a = [t["r_net"] for t in trades if f(t)]; b = [t["r_net"] for t in trades if not f(t)]
        pl.append(mean(a) - mean(b))
    res["desc"]["placebo"] = {"k": len(pl), "ge_real": sum(1 for x in pl if x >= res["primary_diff_cycle"]["diff"]),
                              "median": st.median(pl), "p95": sorted(pl)[int(0.95 * len(pl))], "max": max(pl)}
    return res

def moon_ret(opens, t0):
    d0 = -(-t0 // DAY) * DAY  # prima zi UTC care incepe la sau dupa t0
    return d0, d0 + 7 * DAY

def p2_cycles(lo, hi, shift_days=0.0):
    d2 = p2_data(); op = {s: {r[0]: r[1] for r in d["rows"]} for s, d in d2.items()}
    out = []
    for n in new_moons(lo - 40 * DAY, hi):
        n = int(n + shift_days * DAY); f = int(n + SYN / 2 * DAY)
        if n < lo or f + 8 * DAY >= hi: continue
        (a1, b1), (a2, b2) = moon_ret(op, f), moon_ret(op, n)
        coins = [c for c in op.values() if all(x in c for x in (a1, b1, a2, b2))]
        if not coins: continue
        rf = mean([math.log(c[b1] / c[a1]) for c in coins]); rn = mean([math.log(c[b2] / c[a2]) for c in coins])
        out.append({"new": n, "rF": rf, "rN": rn, "D": rf - rn, "k": len(coins)})
    return out

def ttest(xs):
    m, sd, n = mean(xs), st.stdev(xs), len(xs); se = sd / math.sqrt(n); tq = stats2.t_ppf(0.975, n - 1)
    return {"n": n, "mean": m, "sd": sd, "ci": [m - tq * se, m + tq * se], "p": stats2.t_two_sided_p(m / se, n - 1)}

def p2():
    prim = p2_cycles(P2_START, LOT6_START); sec = p2_cycles(LOT6_START, END_MS)
    D = [c["D"] for c in prim]
    pl = []
    for sh in range(4, 26):  # decalaje 4..25 zile (fara suprapunere cu ±3), descriptiv
        pl.append(mean([c["D"] for c in p2_cycles(P2_START, LOT6_START, sh)]))
    return {"primary": ttest(D), "rF_mean": mean([c["rF"] for c in prim]), "rN_mean": mean([c["rN"] for c in prim]),
            "share_D_pos": sum(1 for x in D if x > 0) / len(D), "coins_min_max": [min(c["k"] for c in prim), max(c["k"] for c in prim)],
            "by_year": {y: [sum(1 for c in prim if yr(c["new"]) == y), mean([c["D"] for c in prim if yr(c["new"]) == y])] for y in sorted({yr(c["new"]) for c in prim})},
            "secondary_2024_2026": ttest([c["D"] for c in sec]),
            "placebo": {"k": len(pl), "ge_real": sum(1 for x in pl if x >= mean(D)), "median": st.median(pl), "max": max(pl), "min": min(pl)}}

if __name__ == "__main__":
    r1 = p1(); r2 = p2()
    pv = {"P1": r1["primary_diff_cycle"]["p"], "P2": r2["primary"]["p"]}
    out = {"P1": r1, "P2": r2, "pvals": pv, "holm_m2": stats2.holm(pv, 0.05, 2), "holm_m86": stats2.holm(pv, 0.05, 86)}
    out["verdict"] = {"P1": bool(out["holm_m2"]["P1"] and r1["primary_diff_cycle"]["diff"] > 0 and r1["v2_mean_cycle"]["mean"] > 0),
                      "P2": bool(out["holm_m2"]["P2"] and r2["primary"]["mean"] > 0)}
    print(json.dumps(out, indent=1, default=str))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_lunar.json"), "w"), indent=1, default=str)
