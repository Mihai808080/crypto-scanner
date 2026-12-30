"""Lot CU (2026-12-31): mutarea orara extrema pe volum urias, contra. Reguli: preinregistrare-lotCU.md.
Bara orara i a perpetuului: ret = close(i)/close(i-1) - 1; vx = volum(i) / mediana volumului barelor i-24..i-1.
H1 pump: ret >= +8% si vx >= 5 -> SHORT la open(i+1). H2 dump: ret <= -8% si vx >= 5 -> LONG la open(i+1). Primar 24h.
Pauza 24h pe moneda si ipoteza. Null B: 100 de ore aleatoare ale aceleiasi monede (acelasi an, aceeasi parte a EMA200 1h,
la > 14 zile), acelasi sens. Null C: miscari de aceeasi marime (>= 8%) pe volum normal (vx < 3), acelasi sens."""
import os, random, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sigcore as S  # noqa
K = S.K; H, DAY = S.H, S.DAY
S.HZ = {"4": 4 * H, "24": 24 * H, "72": 72 * H}; S.PRIM = "24"
S.PRIMS.update({"H1": "24", "H2": "24"})
M_LOT, M_CUM = 2, 260
RUN_HYPS = ("H1", "H2")
START, LAST = S.ms("2020-03-01"), S.LAST
THR, VX, VXN, COOL = 0.08, 5.0, 3.0, 24
YEAR = S.YEAR


def mk(c, em, e0, d):
    e = c.event(e0 - H, e0, d, S.HZ)  # semnalul = inchiderea barei extreme
    if e is None or em[c.idx[e0] - 1] is None: return None
    return e


def job(sym):
    c = K.Coin(sym); R = c.rows
    if len(R) < 2000: return []
    em = S.ema([r[4] for r in R]); ev = []; cand = {"H1": [], "H2": []}; ctl = {"H1": [], "H2": []}
    for i in range(25, len(R) - 1):
        t = R[i][0]
        if not START <= t <= LAST or R[i - 1][0] != t - H or R[i + 1][0] != t + H: continue
        pv = R[i - 1][4]
        if pv <= 0: continue
        ret = R[i][4] / pv - 1
        if abs(ret) < THR: continue
        med = st.median(r[5] for r in R[i - 24:i])
        if med <= 0: continue
        vx = R[i][5] / med; h = "H1" if ret > 0 else "H2"
        if vx >= VX: cand[h].append(t + H)
        elif vx < VXN: ctl[h].append(t + H)
    pool_b = [r[0] for r in R if START <= r[0] <= LAST]
    side = lambda t: R[c.idx[t] - 1][4] > em[c.idx[t] - 1]
    for h, d in (("H1", -1), ("H2", +1)):
        last = -10 ** 18
        for e0 in cand[h]:
            if e0 - last < COOL * H: continue
            e = mk(c, em, e0, d)
            if e is None: continue
            last = e0; e["hyp"] = h; rng = random.Random(f"CU-{h}-{sym}-{e0}"); above = side(e0)
            pb = [t for t in pool_b if abs(t - e0) > 14 * DAY and YEAR(t) == YEAR(e0) and t in c.idx and em[c.idx[t] - 1] is not None and side(t) == above]
            e["nullB"] = {nm: [] for nm in S.HZ}
            for _ in range(S.NNULL if pb else 0):
                y = mk(c, em, pb[rng.randrange(len(pb))], d)
                if y:
                    for nm in S.HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
            e["nullC"] = {nm: [] for nm in S.HZ}
            pc = [t for t in ctl[h] if abs(t - e0) > DAY]; rng.shuffle(pc)
            for t in pc[:S.NCTL * 2]:
                y = mk(c, em, t, d)
                if y:
                    for nm in S.HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
                if len(e["nullC"]["24"]) >= S.NCTL: break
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
               "with_nullC": sum(1 for e in s if e["nullC"]["24"])}


HYPS = {"H1": lambda: pick("H1"), "H2": lambda: pick("H2")}

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["mde"]: S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_CU.json"))
    elif a == ["run"]: S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCU.json"))
