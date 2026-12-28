"""Lot B: trei filtre economice pe M1 (jumatatea A). Reguli: preinregistrare-lotB.md.
Trade-urile M1 sunt EXACT cele din lotul A (lota.run); aici doar caracteristici calculate la known_ts, fara lookahead."""
import bisect, math, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lotA_m1_20261228"))
from lota import *  # noqa

H = 3600000


def features(sym):
    rows = [r for r in data.klines(sym) if r[0] < END_MS]
    D = load(sym); tr = run(sym, D)
    ts = [r[0] for r in rows]
    # randamente zilnice (close UTC) pentru volatilitatea realizata pe 30 de zile
    dc = {}
    for r in rows: dc[r[0] // DAY] = r[4]
    days = sorted(dc); rets = {}
    for a, b in zip(days, days[1:]):
        if b == a + 1 and dc[a] > 0: rets[b] = math.log(dc[b] / dc[a])
    rv = {}
    for d in days:
        w = [rets[x] for x in range(d - 29, d + 1) if x in rets]
        if len(w) >= 25: rv[d] = statistics.pstdev(w)
    rvd = sorted(rv)
    fts, frs = D["fund_ts"], D["fund_r"]
    out = []
    for t in tr:
        k = t["known_ts"]; sig0 = t["signal_ts"]
        # B1: fluxul taker pe bara de semnal 8h (orele [signal_ts, signal_ts+8h))
        i0 = bisect.bisect_left(ts, sig0); i1 = bisect.bisect_left(ts, sig0 + H8)
        q = sum(r[5] for r in rows[i0:i1]); tb = sum(r[6] for r in rows[i0:i1])
        t["taker_share"] = tb / q if q > 0 else None
        # B2: ultimul funding decontat <= known_ts vs percentila 90 (in directia trade-ului) pe 90 de zile
        j = bisect.bisect_right(fts, k) - 1; lo = bisect.bisect_left(fts, k - 90 * DAY)
        hist = frs[lo:j + 1]
        if j >= 0 and len(hist) >= 30:
            sd = sorted(t["dir"] * x for x in hist); p90 = sd[int(0.9 * (len(sd) - 1))]
            t["crowded"] = t["dir"] * frs[j] > p90
        else: t["crowded"] = None
        # B3: volatilitatea realizata 30z la ultima zi inchisa vs ultimele 365 de zile ale aceleiasi serii
        dk = k // DAY - 1; p = bisect.bisect_right(rvd, dk) - 1
        if p >= 0 and rvd[p] >= dk - 2:
            win = [rv[x] for x in rvd[bisect.bisect_left(rvd, dk - 365):p + 1]]
            if len(win) >= 180:
                cut = sorted(win)[int(0.8 * (len(win) - 1))]; t["volshock"] = rv[rvd[p]] > cut
            else: t["volshock"] = None
        else: t["volshock"] = None
        out.append({x: t[x] for x in ("symbol", "dir", "known_ts", "net", "taker_share", "crowded", "volshock")})
    return out


def keep_b1(t):
    s = t["taker_share"]
    if s is None: return True
    return (t["dir"] == 1 and s > 0.5) or (t["dir"] == -1 and s < 0.5)

def keep_b2(t):
    return t["crowded"] is not True

def keep_b3(t):
    return t["volshock"] is not True

FILTERS = {"B1": keep_b1, "B2": keep_b2, "B3": keep_b3}
