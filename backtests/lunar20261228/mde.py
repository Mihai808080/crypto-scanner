"""MDE INAINTE de orice rezultat OOS: nu calculeaza niciun R si niciun randament conditionat de luna."""
import json, math, statistics as st
from common import *  # noqa
from backtests.pb2 import stats

Z = lambda a: st.NormalDist().inv_cdf(a)
def zsum(alpha): return Z(1 - alpha / 2) + Z(0.80)
A_LOT, A_CUM = 0.05 / 2, 0.05 / 86   # primul pas Holm: m=2 in lot, m=86 cumulat
out = {}
# P1: n asteptat din rata bazei lot 6 (1002 trade-uri / 12 simboluri / 28,81 luni), fara a rula motorul
rate = 1002 / 12 / 28.81
d1 = p1_data()
sym_months = {s: (LOT6_START - v[2]) / (30.4375 * 86400000) for s, v in d1.items()}
n_exp = rate * sum(sym_months.values()); nv2 = 0.20 * n_exp; nc = n_exp - nv2
sd = 1.106  # sigma antrenare lot 6 (raport calendar 28 dec.)
se_diff = sd * math.sqrt(1 / nv2 + 1 / nc)
out["P1"] = {"eval_start": {s: v[2] for s, v in d1.items()}, "src": {s: v[3] for s, v in d1.items()},
             "sym_months": sym_months, "n_expected": n_exp, "n_v2_expected": nv2,
             "mde_diff_alpha05": zsum(0.05) * se_diff, "mde_diff_holm_lot": zsum(A_LOT) * se_diff,
             "mde_diff_holm_cum86": zsum(A_CUM) * se_diff,
             "mde_v2_mean_alpha05": stats.mde_effect(sd, round(nv2))}
# P2: sigma din randamente 7 zile NECONDITIONATE (toate ferestrele de 7 zile care nu se suprapun, 4 decalaje), perioada primara
d2 = p2_data()
LOT6 = LOT6_START
closes = {s: {r[0]: r[1] for r in d["rows"]} for s, d in d2.items()}  # open pe zi
days = sorted({t for c in closes.values() for t in c if P2_START <= t < LOT6})
rets = []
for off in range(7):
    for i in range(off, len(days) - 7, 7):
        a, b = days[i], days[i] + 7 * 86400000
        rr = [math.log(c[b] / c[a]) for c in closes.values() if a in c and b in c]
        if rr: rets.append(sum(rr) / len(rr))
sd7 = st.pstdev(rets); sd_d = math.sqrt(2) * sd7
n_cyc = len([t for t in new_moons(P2_START, LOT6) if t + (SYN / 2 + 8) * 86400000 < LOT6])
out["P2"] = {"sd7": sd7, "sd_D": sd_d, "n_cycles": n_cyc, "src": {s: d["src"] for s, d in d2.items()},
             "first_day": {s: d["rows"][0][0] for s, d in d2.items() if d["rows"]},
             "mde_D_alpha05": zsum(0.05) * sd_d / math.sqrt(n_cyc), "mde_D_holm_lot": zsum(A_LOT) * sd_d / math.sqrt(n_cyc),
             "mde_D_holm_cum86": zsum(A_CUM) * sd_d / math.sqrt(n_cyc)}
out["LOT6_START"] = LOT6
print(json.dumps(out, indent=1, default=str))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mde.json"), "w"), indent=1)
