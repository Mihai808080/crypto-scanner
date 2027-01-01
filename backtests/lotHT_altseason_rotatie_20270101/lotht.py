"""Lot HT (2027-01-01): 'altcoin season index' extrem -> rotatie BTC vs cos de altcoins. Reguli: preinregistrare-lotHT.md.
A(D) = fractiunea din top 50 altcoins perpetue (lichiditate mediana 30z, cu delistate, fara stable/non-crypto; cosul si perechea din lotCL,
neschimbate) al caror randament pe 90 de zile (open 00:00 D+1 / open 00:00 D+1-90z) bate randamentul BTC pe aceeasi fereastra (>= 30 de monede).
Definitia publica: A >= 0,75 = 'altseason', A <= 0,25 = 'bitcoin season'.
Perechea u = 0,5*BTC - 0,5*cos (intrare D+1 06:00, cost pe capitalul total, funding real), primar 72h, 168h descriptiv.
H1 altseason -> LONG BTC / SHORT cos (revenire)   H2 altseason -> LONG cos / SHORT BTC (continuare)
H3 bitcoin season -> LONG cos / SHORT BTC (revenire)   H4 bitcoin season -> LONG BTC / SHORT cos (continuare)
Pauza 3 zile. Null B: acelasi an, aceeasi parte a EMA200 BTC. Null C: 0,35 <= A <= 0,65 si randamentul relativ al zilei D potrivit."""
import glob, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotCL_*"))[0])
import lotcl as L  # noqa
S = L.S; H, DAY = S.H, S.DAY
S.HZ = {"72": 72 * H, "168": 168 * H}; S.PRIM = "72"
M_LOT, M_CUM = 4, 500
START = S.ms("2020-10-01"); LAST = S.LAST  # 90 de zile de istoric + cos >= 30 de monede
_P = {}


def panel():
    if _P: return _P
    cm = L.load()["cmp"]; o = cm["BTCUSDT"]["o00"]; ks = sorted(o); em = S.ema([o[k] for k in ks])
    side = {k: o[k] > e for k, e in zip(ks, em) if e is not None}
    D = START - 10 * DAY
    while D <= LAST:
        bk = L.basket(D); t1, t0 = D + DAY, D + DAY - 90 * DAY
        if len(bk) >= L.MINCOINS and o.get(t1) and o.get(t0) and (t1 in side):
            rb = o[t1] / o[t0] - 1; n = up = 0
            for s in bk:
                a, b = cm[s]["o00"].get(t0), cm[s]["o00"].get(t1)
                if a and b: n += 1; up += (b / a - 1) > rb
            p = L.pair(D, bk) if n >= L.MINCOINS else None
            if p is not None:
                rel = [cm[s]["o00"][t1] / cm[s]["o00"][D] - 1 for s in bk if cm[s]["o00"].get(D) and cm[s]["o00"].get(t1)]
                bt = o[t1] / o[D] - 1 if o.get(D) else None
                if bt is not None and rel:
                    _P[D] = {"A": up / n, "n": n, "side": side[t1], "rel": sum(rel) / len(rel) - bt, "p": p}
        D += DAY
    return _P


def events(cond, d, tag, cool_days=3):
    P = panel(); ev, last = [], -10 ** 15
    norm = lambda r: 0.35 <= r["A"] <= 0.65
    for D in sorted(P):
        r = P[D]
        if D < START or not cond(r) or D - last < cool_days * DAY: continue
        last = D; p = r["p"]
        e = {"symbol": "PAIR", "t": D + DAY, "e0": D + DAY + 6 * H, "dir": d, "cost": p["cost"], "A": r["A"]}
        for nm in S.HZ: e["u" + nm] = p["u" + nm]; e["f" + nm] = 0.0; e["r" + nm] = d * p["u" + nm]
        rng = random.Random(f"{tag}-{D}"); yr = S.YEAR(D)
        pool = [t for t in P if S.YEAR(t) == yr and abs(t - D) > 14 * DAY and P[t]["side"] == r["side"]]
        e["nullB"] = {nm: [] for nm in S.HZ}
        for _ in range(S.NNULL if pool else 0):
            q = P[pool[rng.randrange(len(pool))]]["p"]
            for nm in S.HZ: e["nullB"][nm].append(d * q["u" + nm] - q["cost"])
        band = max(0.005, 0.25 * abs(r["rel"]))
        cp = [t for t in P if norm(P[t]) and abs(P[t]["rel"] - r["rel"]) <= band and abs(t - D) > 7 * DAY]
        rng.shuffle(cp); e["nullC"] = {nm: [] for nm in S.HZ}
        for t in cp[:S.NCTL]:
            q = P[t]["p"]
            for nm in S.HZ: e["nullC"][nm].append(d * q["u" + nm] - q["cost"])
        ev.append(e)
    return ev, {"days_panel": len(P), "events": len(ev)}


ALT, BTCS = (lambda r: r["A"] >= 0.75), (lambda r: r["A"] <= 0.25)
HYPS = {"H1": lambda: events(ALT, +1, "HT-H1"), "H2": lambda: events(ALT, -1, "HT-H2"),
        "H3": lambda: events(BTCS, -1, "HT-H3"), "H4": lambda: events(BTCS, +1, "HT-H4")}

if __name__ == "__main__":
    if sys.argv[1] == "mde":
        S.NNULL = 0; S.NCTL = 0
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HT.json"))
        import statistics as st; P = panel(); A = [r["A"] for r in P.values()]
        print("zile panel", len(P), "A median %.2f" % st.median(A), "zile A>=0,75:", sum(a >= 0.75 for a in A), "A<=0,25:", sum(a <= 0.25 for a in A))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHT.json"))
