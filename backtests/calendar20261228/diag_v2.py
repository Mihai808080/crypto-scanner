"""Diagnostic V2 (nu variante noi): reproducere, cluster pe fereastra/ciclu lunar, concentrare, placebo faza."""
import json, math, os, sys, statistics as st
from datetime import datetime, timezone
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); sys.path.insert(0, REPO); os.chdir(REPO)
sys.path.insert(0, os.path.join(REPO, "backtests", "calendar20261228"))
import backtest_calendar as bc
from backtests.search import data, engine, hypotheses as H
from backtests.pb2 import stats
CACHE = os.path.join(REPO, "backtests/search/.cache")
S = bc.SYNODIC
def age(ts): return bc.moon_age_days(ts)
# 1) formula faza vs faze reale cunoscute (UTC)
for lbl, iso, tgt in [("plina", "2024-12-15T09:02", S/2), ("noua", "2024-12-30T22:27", 0), ("plina", "2026-01-03T10:03", S/2), ("noua", "2025-06-25T10:31", 0)]:
    t = datetime.fromisoformat(iso).replace(tzinfo=timezone.utc).timestamp()*1000
    print("faza", lbl, iso, "eroare zile", round(bc.dist_days(age(t), tgt), 2))
hyp = H.BY_ID_LOT6["DCA-1H"]
ds1 = data.load_tf("1h", bc.END_MS, CACHE); ds4 = data.load_tf("4h", bc.END_MS, CACHE); fund = data.load_funding(bc.END_MS, CACHE)
start = data.window_start("1h", bc.END_MS, hyp["months"]); bounds = stats.fold_bounds(start, bc.END_MS)
trades = []
for sym, d in ds1.items():
    _, tr = engine.process(sym, data.to_bars(d["rows"]), fund.get(sym, []), hyp, start, None, ctx_bars=data.to_bars(ds4[sym]["rows"]))
    trades.extend(tr)
folds, _ = stats.assign_folds(trades, bounds); oos = [t for f in range(1, 5) for t in folds[f]]
mean = lambda xs: sum(xs)/len(xs)
def cl_mean(rs, keys):
    g = {}
    for r, k in zip(rs, keys): g.setdefault(k, []).append(r)
    m = mean(rs); n = len(rs); G = len(g)
    se = math.sqrt(G/(G-1)*sum((sum(v)-m*len(v))**2 for v in g.values()))/n
    tq = stats.t_quantile(0.975, G-1); return m, m-tq*se, m+tq*se, G
def cl_diff(sub, comp, keyf):
    g = {}
    for t in sub: g.setdefault(keyf(t), [0, 0, 0, 0]); g[keyf(t)][0] += t["r_net"]; g[keyf(t)][1] += 1
    for t in comp: g.setdefault(keyf(t), [0, 0, 0, 0]); g[keyf(t)][2] += t["r_net"]; g[keyf(t)][3] += 1
    ms = mean([t["r_net"] for t in sub]); mc = mean([t["r_net"] for t in comp]); ns, nc = len(sub), len(comp)
    inf = [(a-ms*b)/ns-(c-mc*d)/nc for a, b, c, d in g.values()]; G = len(inf)
    se = math.sqrt(G/(G-1)*sum(x*x for x in inf)); tq = stats.t_quantile(0.975, G-1); dd = ms-mc
    return dd, dd-tq*se, dd+tq*se, G
cycle = lambda t: int(((t["sig_ts"]/1000-bc.REF_NEW)/86400 + S/4)//S)  # ciclu lunar, granite la sfert (nu taie ferestrele)
def win_id(t):
    a = age(t["sig_ts"]); typ = "P" if bc.dist_days(a, S/2) <= 3 else "N"; return (cycle(t), typ)
print("reproducere: oos n", len(oos), "exp", round(mean([t["r_net"] for t in oos]), 4))
sub = [t for t in oos if bc.v2(t)]; comp = [t for t in oos if not bc.v2(t)]
rs = [t["r_net"] for t in sub]
print("V2 n", len(sub), "exp", round(mean(rs), 4), "sumR", round(sum(rs), 1))
for nm, kf in [("zi", lambda t: stats.day_key(t["entry_ts"])), ("fereastra", win_id), ("ciclu", cycle)]:
    m, lo, hi, G = cl_mean(rs, [kf(t) for t in sub]); print("V2 CI cluster", nm, "G", G, [round(lo, 3), round(hi, 3)])
for nm, kf in [("zi", lambda t: stats.day_key(t["entry_ts"])), ("ciclu", cycle)]:
    dd, lo, hi, G = cl_diff(sub, comp, kf); print("diff vs complement cluster", nm, "G", G, round(dd, 3), [round(lo, 3), round(hi, 3)])
# concentrare pe ferestre
w = {}
for t in sub: w.setdefault(win_id(t), []).append(t["r_net"])
ws = sorted(((sum(v), len(v), k) for k, v in w.items()), reverse=True)
print("ferestre", len(ws), "pozitive", sum(1 for s, _, _ in ws if s > 0), "trade/fereastra median", st.median(n for _, n, _ in ws))
tot = sum(s for s, _, _ in ws)
for k in (1, 3, 5): print(f"top{k} ferestre % din sumR", round(100*sum(s for s, _, _ in ws[:k])/tot, 1))
for k in (3, 5):
    drop = {x[2] for x in ws[:k]}; rest = [t["r_net"] for t in sub if win_id(t) not in drop]
    print(f"fara top{k} ferestre: n", len(rest), "exp", round(mean(rest), 3))
print("top5", [(k, round(s, 1), n) for s, n, k in ws[:5]])
# placebo: decalez faza cu phi zile (decalaj circular, pastreaza autocorelatia)
res = []
for i in range(0, 118):
    phi = i*S/118
    f = lambda t: bc.dist_days(age(t["sig_ts"]), (S/2+phi) % S) <= 3 if t["dir"] == 1 else bc.dist_days(age(t["sig_ts"]), phi % S) <= 3
    s2 = [t for t in oos if f(t)]; c2 = [t for t in oos if not f(t)]
    res.append((phi, len(s2), mean([t["r_net"] for t in s2]), mean([t["r_net"] for t in s2])-mean([t["r_net"] for t in c2])))
real = res[0][3]; better = sum(1 for r in res[1:] if r[3] >= real)
print("placebo: decalaje", len(res)-1, "cu diff >= real", better, "rang real", 1+better, "din", len(res))
excl = [r for r in res if min(r[0], S-r[0]) > 3]  # decalaje care nu se suprapun cu fereastra reala
print("placebo fara suprapunere (|phi|>3z):", len(excl), "cu diff >= real", sum(1 for r in excl if r[3] >= real),
      "diff median", round(st.median(r[3] for r in excl), 3), "p95", round(sorted(r[3] for r in excl)[int(0.95*len(excl))], 3), "max", round(max(r[3] for r in excl), 3))
json.dump([[round(a, 3), b, round(c, 4), round(d, 4)] for a, b, c, d in res], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "placebo.json"), "w"))
