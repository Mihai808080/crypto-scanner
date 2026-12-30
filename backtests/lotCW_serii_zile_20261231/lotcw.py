"""Lot CW (2026-12-31): serii de zile consecutive in acelasi sens, contra. Reguli: preinregistrare-lotCW.md.
r(D) = open(D+1)/open(D) - 1 (00:00 UTC). Seria = numarul de zile consecutive cu acelasi semn care se termina in D.
H1: seria verde ajunge la 7 -> SHORT; H2: seria rosie ajunge la 7 -> LONG. Intrare D+1 01:00 UTC, iesire 72h (primar).
Null B: zile aleatoare (acelasi an, aceeasi parte a EMA200 1h). Null C: zile cu randament pe 7 zile apropiat (acelasi semn,
|dif| <= max(2 pp, 20%)) dar fara serie (cea mai lunga serie din cele 7 zile <= 3), acelasi sens."""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sigcore as S  # noqa
K = S.K; H, DAY = S.H, S.DAY
S.HZ = {"24": 24 * H, "72": 72 * H, "168": 168 * H}; S.PRIM = "72"
S.PRIMS.update({"H1": "72", "H2": "72"})
M_LOT, M_CUM = 2, 280
RUN_HYPS = ("H1", "H2")
START, LAST = S.ms("2020-03-01"), S.LAST
L, NOSTREAK = 7, 3
YEAR = S.YEAR


def mk(c, em, e0, d):
    e = c.event(e0 - H, e0, d, S.HZ)
    if e is None or em[c.idx[e0] - 1] is None: return None
    return e


def job(sym):
    c = K.Coin(sym); R = c.rows
    if len(R) < 2000: return []
    D0 = R[0][0] // DAY * DAY + DAY; D1 = R[-1][0] // DAY * DAY
    r = {}
    D = D0
    while D < D1:
        a, b = c.open_at(D), c.open_at(D + DAY)
        if a and b: r[D] = b / a - 1
        D += DAY
    run, cum, mx = {}, {}, {}
    for D in sorted(r):
        p = D - DAY
        s = 1 if r[D] > 0 else (-1 if r[D] < 0 else 0)
        run[D] = (run[p] + s if p in run and s != 0 and (run[p] > 0) == (s > 0) and run[p] != 0 else s)
        ks = [D - k * DAY for k in range(L)]
        if all(k in r for k in ks):
            g = 1.0
            for k in ks: g *= 1 + r[k]
            cum[D] = g - 1; mx[D] = max(abs(run[k]) for k in ks if k in run)
    em = S.ema([x[4] for x in R]); side = lambda t: R[c.idx[t] - 1][4] > em[c.idx[t] - 1]
    pool_b = [D + DAY + H for D in r if START <= D <= LAST]
    ev = []
    for h, d, sg in (("H1", -1, 1), ("H2", +1, -1)):
        for D in sorted(run):
            if not START <= D <= LAST or run[D] != sg * L or D not in cum: continue
            e0 = D + DAY + H
            if e0 not in c.idx: continue
            e = mk(c, em, e0, d)
            if e is None: continue
            e["hyp"] = h; e["cum7"] = cum[D]; rng = random.Random(f"CW-{h}-{sym}-{D}"); above = side(e0)
            pb = [t for t in pool_b if abs(t - e0) > 14 * DAY and YEAR(t) == YEAR(e0) and t in c.idx and em[c.idx[t] - 1] is not None and side(t) == above]
            e["nullB"] = {nm: [] for nm in S.HZ}
            for _ in range(S.NNULL if pb else 0):
                y = mk(c, em, pb[rng.randrange(len(pb))], d)
                if y:
                    for nm in S.HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
            tol = max(0.02, 0.2 * abs(cum[D]))
            pc = [Q + DAY + H for Q in cum if mx[Q] <= NOSTREAK and (cum[Q] > 0) == (cum[D] > 0) and abs(cum[Q] - cum[D]) <= tol
                  and abs(Q - D) > 14 * DAY and START <= Q <= LAST]
            rng.shuffle(pc); e["nullC"] = {nm: [] for nm in S.HZ}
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
    if a == ["mde"]: S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_CW.json"))
    elif a == ["run"]: S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCW.json"))
