"""Lot GU. Uz: python run_gu.py build | mde | run   (build salveaza seriile in cache; mde foloseste doar abaterea standard)."""
import os, sys, json, math, datetime as dt, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotgu as G
CACHE = os.path.join(G.C, "lotGU"); os.makedirs(CACHE, exist_ok=True); P = os.path.join(CACHE, "serii.json")
Z = st.NormalDist().inv_cdf; DEFF = 1 + 23 * 0.2; GATE = 0.0005


def cl(x, keys):
    g = {}
    for a, k in zip(x, keys): g.setdefault(k, []).append(a)
    n = len(x); m = sum(x) / n; Gn = len(g)
    return math.sqrt(Gn / (Gn - 1) * sum((sum(a) - m * len(a)) ** 2 for a in g.values())) / n


if sys.argv[1] == "build":
    t0, names, R, liq, S, S0 = G.build(20)
    h1 = G.portfolio(R, liq, S); nu = G.portfolio(R, liq, S0)
    json.dump({"t0": t0, "h1": h1, "null": nu, "monede": len(names)}, open(P, "w")); print("ore", len(h1), len(nu), "monede", len(names))
elif sys.argv[1] == "mde":
    d = json.load(open(P)); x = [a[1] - G.COST for a in d["h1"]]; n = len(x); sd = st.pstdev(x)
    mde = (Z(0.975) + Z(0.8)) * sd * math.sqrt(DEFF / n)
    o = {"ore": n, "monede_medii": sum(a[2] for a in d["h1"]) / n, "sd_pct": sd * 100, "deff": DEFF, "mde_pct": mde * 100, "poarta_pct": GATE * 100, "trece": mde <= GATE}
    print(o); json.dump(o, open(os.path.join(HERE, "mde_GU.json"), "w"), indent=1)
else:
    M = json.load(open(os.path.join(HERE, "mde_GU.json"))); assert M["trece"], "sub poarta"
    d = json.load(open(P)); t0 = d["t0"]; ts = lambda t: dt.datetime.fromtimestamp((t0 + t * 3600000) / 1000, dt.timezone.utc)
    H = {a[0]: a[1] for a in d["h1"]}; N0 = {a[0]: a[1] for a in d["null"]}
    keys = sorted(H); x = [H[t] - G.COST for t in keys]; g = [H[t] for t in keys]; day = [t // 24 for t in keys]; n = len(x)
    m = sum(x) / n; se = cl(x, day); p = 2 * (1 - st.NormalDist().cdf(abs(m / se)))
    both = [t for t in keys if t in N0]; dif = [H[t] - N0[t] for t in both]; md = sum(dif) / len(dif); sed = cl(dif, [t // 24 for t in both]); pd = 2 * (1 - st.NormalDist().cdf(abs(md / sed)))
    ys = {}
    for t, v in zip(keys, x): ys.setdefault(ts(t).year, []).append(v)
    half = n // 2; srt = sorted(x)
    c = {"p_ok": p <= 0.05 and m > 0, "bate_null": pd <= 0.05 and md > 0, "ani_2din3": sum(1 for a in ys.values() if sum(a) > 0) / len(ys) >= 2 / 3,
         "ambele_jumatati": sum(x[:half]) > 0 and sum(x[half:]) > 0, "fara_top1_pozitiv": sum(srt[: int(n * 0.99)]) > 0}
    c["CASTIGATOR"] = all(c.values())
    o = {"ore": n, "net_pct_ora": m * 100, "ci": [(m - 1.96 * se) * 100, (m + 1.96 * se) * 100], "p": p, "brut_pct_ora": sum(g) / n * 100,
         "null_brut_pct_ora": sum(N0[t] for t in both) / len(both) * 100, "h1_minus_null_pct": md * 100, "p_vs_null": pd,
         "ani": {y: [len(a), sum(a) / len(a) * 100] for y, a in sorted(ys.items())}, "jum": [sum(x[:half]) / half * 100, sum(x[half:]) / (n - half) * 100],
         "cost_suportat_pct": sum(g) / n * 100, "criterii": c}
    print(json.dumps(o, indent=1)); json.dump(o, open(os.path.join(HERE, "results_lotGU.json"), "w"), indent=1)
