"""Lot CV (2026-12-31): raportul volum perpetuu / volum spot (speculatia pe levier), contra. Reguli: preinregistrare-lotCV.md.
Ziua D: x = log(volum perpetuu Binance / volum spot Binance, acelasi simbol), doar zile complete (24 bare 1h, 6 bare spot 4h).
z = (x - media pe D-30..D-1) / abaterea (>= 20 valide). H1: z >= 2,5 -> SHORT; H2: z <= -2,5 -> LONG.
Intrare D+1 01:00 UTC, iesire 72h (primar). Pauza 3 zile. Null B: zile aleatoare (acelasi an, aceeasi parte a EMA200 1h).
Null C: zile ale aceleiasi monede cu |z| < 1 si randament zilnic apropiat (|dr| <= 2 pp), acelasi sens."""
import gzip, json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sigcore as S  # noqa
K = S.K; H, DAY = S.H, S.DAY
S.HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; S.PRIM = "72"
S.PRIMS.update({"H1": "72", "H2": "72"})
M_LOT, M_CUM = 2, 280
RUN_HYPS = ("H1", "H2")
START, LAST = S.ms("2020-03-01"), S.LAST
ZT, WIN, MINW, COOL = 2.5, 30, 20, 3
SPOT = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCP", "spot4h")
YEAR = S.YEAR


def mk(c, em, e0, d):
    e = c.event(e0 - H, e0, d, S.HZ)
    if e is None or em[c.idx[e0] - 1] is None: return None
    return e


def job(sym):
    p = os.path.join(SPOT, sym + ".json.gz")
    if not os.path.exists(p): return []
    c = K.Coin(sym); R = c.rows
    if len(R) < 2000: return []
    sp = {}
    for r in json.load(gzip.open(p, "rt")):
        D = int(r[0]) // DAY * DAY; sp.setdefault(D, []).append(float(r[5]))
    pv = {}
    for r in R:
        D = r[0] // DAY * DAY; pv.setdefault(D, []).append(r[5])
    days = sorted(D for D in pv if len(pv[D]) == 24 and len(sp.get(D, [])) == 6 and sum(sp[D]) > 0 and sum(pv[D]) > 0)
    x = {D: math.log(sum(pv[D]) / sum(sp[D])) for D in days}
    dr = {D: (c.open_at(D + DAY) / c.open_at(D) - 1) for D in days if c.open_at(D) and c.open_at(D + DAY)}
    z = {}
    for D in days:
        pr = [x[D - k * DAY] for k in range(1, WIN + 1) if D - k * DAY in x]
        if len(pr) < MINW: continue
        m = sum(pr) / len(pr); sd = math.sqrt(sum((v - m) ** 2 for v in pr) / (len(pr) - 1))
        if sd > 0: z[D] = (x[D] - m) / sd
    em = S.ema([r[4] for r in R]); side = lambda t: R[c.idx[t] - 1][4] > em[c.idx[t] - 1]
    pool_b = [D + DAY + H for D in z if START <= D <= LAST]
    ev = []
    for h, d, cond in (("H1", -1, lambda v: v >= ZT), ("H2", +1, lambda v: v <= -ZT)):
        last = -10 ** 18
        for D in sorted(z):
            if not START <= D <= LAST or not cond(z[D]) or D - last < COOL * DAY: continue
            e0 = D + DAY + H
            if e0 not in c.idx: continue
            e = mk(c, em, e0, d)
            if e is None: continue
            last = D; e["hyp"] = h; e["z"] = z[D]; rng = random.Random(f"CV-{h}-{sym}-{D}"); above = side(e0)
            pb = [t for t in pool_b if abs(t - e0) > 14 * DAY and YEAR(t) == YEAR(e0) and t in c.idx and em[c.idx[t] - 1] is not None and side(t) == above]
            e["nullB"] = {nm: [] for nm in S.HZ}
            for _ in range(S.NNULL if pb else 0):
                y = mk(c, em, pb[rng.randrange(len(pb))], d)
                if y:
                    for nm in S.HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
            e["nullC"] = {nm: [] for nm in S.HZ}
            if D in dr:
                pc = [Q + DAY + H for Q in z if abs(z[Q]) < 1 and Q in dr and abs(dr[Q] - dr[D]) <= 0.02 and abs(Q - D) > 7 * DAY and START <= Q <= LAST]
                rng.shuffle(pc)
                for t in pc[:S.NCTL * 2]:
                    if t not in c.idx: continue
                    y = mk(c, em, t, d)
                    if y:
                        for nm in S.HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
                    if len(e["nullC"][S.PRIM]) >= S.NCTL: break
            ev.append(e)
    return ev


_EV = {}
def all_coin_events():
    if "x" not in _EV:
        from multiprocessing import Pool
        U = list(dict.fromkeys(K.universe("A") + K.universe("B")))
        with Pool(4) as p: res = p.map(job, U)
        _EV["x"] = [e for r in res for e in r]; _EV["n"] = len(U)
    return _EV["x"]


def pick(hyp):
    s = [e for e in all_coin_events() if e["hyp"] == hyp]
    return s, {"coins": _EV["n"], "coins_with_events": len({e["symbol"] for e in s}), "events": len(s),
               "with_nullC": sum(1 for e in s if e["nullC"][S.PRIM])}


HYPS = {"H1": lambda: pick("H1"), "H2": lambda: pick("H2")}

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["mde"]: S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_CV.json"))
    elif a == ["run"]: S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCV.json"))
