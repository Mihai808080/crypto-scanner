"""Lot CP (2026-12-31): (H1-H2) divergenta pret vs CVD spot pe 4h la extreme; (H3-H4) retest de nivel dupa spargere cu volum
pe 4h; (H5-H8) sezonalitate orara BTC/ETH cu costuri maker (ora aleasa pe 2020-2023, testata pe 2024-2026).
Reguli: preinregistrare-lotCP.md. Univers A U seif (perpetue Binance USDT-M); tranzactionat pe perpetuu, bani pe notional."""
import gzip, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sigcore as S  # noqa
K = S.K; H, DAY = S.H, S.DAY
H4 = 4 * H
S.HZ = {"1": H, "24": 24 * H, "72": 72 * H}; S.PRIM = "24"
S.PRIMS.update({"H1": "24", "H2": "24", "H3": "24", "H4": "24", "H5": "1", "H6": "1", "H7": "1", "H8": "1"})
M_LOT, M_CUM = 8, 240
RUN_HYPS = ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8")
SPOT = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCP", "spot4h")
START, LAST = S.ms("2020-03-01"), S.LAST
N, VOLX, RT, COOL = 20, 2.0, 6, 6          # fereastra 20 bare 4h, volum >= 2x mediana, retest in <= 6 bare, pauza 6 bare
IS0, IS1, OOS0 = S.ms("2020-01-01"), S.ms("2024-01-01"), S.ms("2024-01-01")
MAKER = 2 * 0.0002
YEAR = S.YEAR


def bars4(rows):
    """bare 4h aliniate la 00/04/.../20 UTC, doar complete (4 ore): [ts, o, h, l, c, qv]."""
    out, cur = [], []
    for r in rows:
        if r[0] % H4 == 0: cur = [r]
        elif cur and r[0] - cur[-1][0] == H: cur.append(r)
        else: cur = []
        if len(cur) == 4:
            out.append([cur[0][0], cur[0][1], max(x[2] for x in cur), min(x[3] for x in cur), cur[-1][4], sum(x[5] for x in cur)]); cur = []
    return out


def spot_name(sym):
    return sym  # fara prefixe 1000/1M: astfel de perpetue nu au pereche spot cu acelasi nume si sunt sarite


def mk(c, em, T, e0, d, cost=None):
    e = c.event(T, e0, d, S.HZ)
    if e is None or em[c.idx[e0] - 1] is None: return None
    if cost is not None: e["cost"] = cost
    return e


def add_nulls(e, c, em, d, pool_b, pool_c, tag, cost=None):
    """null B: 100 intrari aleatoare din acelasi an si de aceeasi parte a EMA200 orare; null C: lista data (deja potrivita)."""
    R = c.rows; side = lambda t: R[c.idx[t] - 1][4] > em[c.idx[t] - 1]
    above = side(e["e0"]); rng = random.Random(tag)
    pb = [t for t in pool_b if abs(t - e["e0"]) > 14 * DAY and YEAR(t) == YEAR(e["e0"]) and t in c.idx and em[c.idx[t] - 1] is not None and side(t) == above]
    e["nullB"] = {nm: [] for nm in S.HZ}
    for _ in range(S.NNULL if pb else 0):
        y = mk(c, em, 0, pb[rng.randrange(len(pb))], d, cost)
        if y:
            for nm in S.HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
    pc = list(pool_c); rng.shuffle(pc); e["nullC"] = {nm: [] for nm in S.HZ}
    for t in pc[:S.NCTL * 2]:
        y = mk(c, em, 0, t, d, cost)
        if y:
            for nm in S.HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
        if len(e["nullC"]["24"]) >= S.NCTL: break


def job(sym):
    c = K.Coin(sym)
    if len(c.rows) < 2000: return []
    em = S.ema([r[4] for r in c.rows]); ev = []
    starts = [r[0] for r in c.rows if r[0] % H4 == 0 and START <= r[0] <= LAST]
    # ---- H1/H2: divergenta CVD spot ----
    p = os.path.join(SPOT, spot_name(sym) + ".json.gz")
    if os.path.exists(p):
        sp = json.load(gzip.open(p, "rt")); sp = [r for r in sp if r[5] > 0]
        cand = {"H1": [], "H2": []}; ctl = {"H1": [], "H2": []}
        for i in range(N, len(sp)):
            if sp[i][0] - sp[i - N][0] != N * H4: continue  # fara goluri in fereastra
            cl = sp[i][4]; prev = [x[4] for x in sp[i - N + 1:i]]
            qv = sum(x[5] for x in sp[i - N + 1:i + 1]); fl = sum(2 * x[6] - x[5] for x in sp[i - N + 1:i + 1])
            ratio = fl / qv if qv > 0 else 0
            e0 = sp[i][0] + H4
            if cl > max(prev): (cand if ratio < 0 else ctl)["H1"].append(e0)
            elif cl < min(prev): (cand if ratio > 0 else ctl)["H2"].append(e0)
        for hyp, d in (("H1", -1), ("H2", +1)):
            last = -10 ** 15
            for e0 in cand[hyp]:
                if not (START <= e0 <= LAST) or e0 - last < N * H4: continue
                e = mk(c, em, e0 - H4, e0, d)
                if e is None: continue
                last = e0; e["hyp"] = hyp
                add_nulls(e, c, em, d, starts, [t for t in ctl[hyp] if abs(t - e0) > 7 * DAY], f"CP-{hyp}-{sym}-{e0}")
                ev.append(e)
    # ---- H3/H4: retest dupa spargere cu volum (bare 4h din perpetuu) ----
    B = bars4(c.rows); brk = {"H3": [], "H4": []}; ret = {"H3": [], "H4": []}
    i = N
    while i < len(B) - 1:
        w = B[i - N:i]
        if B[i][0] - w[0][0] != N * H4: i += 1; continue
        vmed = sorted(x[5] for x in w)[N // 2]; hi = max(x[2] for x in w); lo = min(x[3] for x in w)
        typ = None
        if B[i][4] > hi and B[i][5] >= VOLX * vmed: typ, lev = "H3", hi
        elif B[i][4] < lo and B[i][5] >= VOLX * vmed: typ, lev = "H4", lo
        if typ is None: i += 1; continue
        brk[typ].append(B[i][0] + H4)
        j_end = i + 1
        for j in range(i + 1, min(len(B) - 1, i + 1 + RT)):
            if B[j][0] - B[j - 1][0] != H4: j_end = j; break
            j_end = j + 1
            touch = B[j][3] <= lev if typ == "H3" else B[j][2] >= lev
            if touch:
                held = B[j][4] > lev if typ == "H3" else B[j][4] < lev
                if held: ret[typ].append(B[j][0] + H4)
                break
        i = j_end
    for hyp, d in (("H3", +1), ("H4", -1)):
        last = -10 ** 15
        for e0 in ret[hyp]:
            if not (START <= e0 <= LAST) or e0 - last < COOL * H4: continue
            e = mk(c, em, e0 - H4, e0, d)
            if e is None: continue
            last = e0; e["hyp"] = hyp
            add_nulls(e, c, em, d, starts, [t for t in brk[hyp] if abs(t - e0) > 7 * DAY], f"CP-{hyp}-{sym}-{e0}")
            ev.append(e)
    return ev


def best_hours(sym):
    c = K.Coin(sym); acc = {h: [] for h in range(24)}
    for i in range(1, len(c.rows)):
        t = c.rows[i][0]
        if IS0 <= t - H and t < IS1 and c.rows[i - 1][0] == t - H:
            acc[((t - H) % DAY) // H].append(c.rows[i][1] / c.rows[i - 1][1] - 1)
    m = {h: sum(v) / len(v) for h, v in acc.items() if v}
    return max(m, key=m.get), min(m, key=m.get), m


def season(sym, hyp, d):
    hb, hw, _ = best_hours(sym); h = hb if d > 0 else hw
    c = K.Coin(sym); em = S.ema([r[4] for r in c.rows]); ev = []
    for D in range(OOS0, LAST, DAY):
        e = mk(c, em, D, D + h * H, d, MAKER)
        if e is None: continue
        e["hyp"] = hyp; e["hour"] = h
        others = [D + k * H for k in range(24) if k != h]
        rng = random.Random(f"CP-{hyp}-{D}"); e["nullB"] = {nm: [] for nm in S.HZ}
        for _ in range(S.NNULL):
            y = mk(c, em, D, others[rng.randrange(23)], d, MAKER)
            if y:
                for nm in S.HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
        e["nullC"] = {nm: [] for nm in S.HZ}
        for t in others:
            y = mk(c, em, D, t, d, MAKER)
            if y:
                for nm in S.HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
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
    return s, {"coins": _EV["n"], "coins_with_events": len({e["symbol"] for e in s}), "events": len(s)}


def pick_season(sym, hyp, d):
    s = season(sym, hyp, d)
    return s, {"symbol": sym, "hour_utc": s[0]["hour"] if s else None, "events": len(s)}


HYPS = {"H1": lambda: pick("H1"), "H2": lambda: pick("H2"), "H3": lambda: pick("H3"), "H4": lambda: pick("H4"),
        "H5": lambda: pick_season("BTCUSDT", "H5", +1), "H6": lambda: pick_season("BTCUSDT", "H6", -1),
        "H7": lambda: pick_season("ETHUSDT", "H7", +1), "H8": lambda: pick_season("ETHUSDT", "H8", -1)}

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["hours"]:
        for s in ("BTCUSDT", "ETHUSDT"):
            hb, hw, m = best_hours(s); print(s, "cea mai buna ora", hb, "%.5f" % m[hb], "cea mai slaba", hw, "%.5f" % m[hw])
    elif a[:1] == ["mde"]:
        hy = {h: HYPS[h] for h in (a[1].split(",") if len(a) > 1 else HYPS)}
        S.stage_mde(hy, M_LOT, M_CUM, os.path.join(HERE, "mde_CP%s.json" % ("_" + a[1].replace(",", "") if len(a) > 1 else "")))
    elif a == ["run"]:
        S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(HERE, "results_lotCP.json"))
