"""Motor orar pentru loturile HO/HP (2027-01-01): aceeasi logica ca sig2.events (lotul ET, neschimbat), dar pe bare de 1h.
score: {t: valoare}, t = inceputul barei-semnal (cunoscuta la t+1h). Intrarea la open-ul barei t+1h, directia d(t).
Null B: ore din acelasi an, aceeasi parte a EMA200 orare, la > 3 zile distanta (100 de extrageri).
Null C: ore cu scor 'normal' si randament al ferestrei apropiat (banda max(0,25%, 25% din |r|)), la > 1 zi, pana la 20.
Pauza (cool_h) pe moneda = orizontul ipotezei, deci tranzactiile aceleiasi monede nu se suprapun."""
import bisect, glob, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
K = S.K; H, DAY = S.H, S.DAY
LAST = K.END_MS - 2 * DAY


def window_ret(c, t, w):
    i, j = c.idx.get(t), c.idx.get(t - (w - 1) * H)
    return None if i is None or j is None else c.rows[i][4] / c.rows[j][1] - 1


def events_h(score, is_ev, is_norm, dfun, tag, start, cool_h, sym, w=1, hz=None):
    hz = hz or S.HZ; c, em = S.coin(sym); R, idx = c.rows, c.idx
    ret = {t: r for t in score for r in [window_ret(c, t, w)] if r is not None}
    ok = lambda t: (t + H) in idx and em[idx[t + H] - 1] is not None
    side = lambda t: R[idx[t + H] - 1][4] > em[idx[t + H] - 1]
    pools = {}
    for t in ret:
        if ok(t): pools.setdefault((S.YEAR(t), side(t)), []).append(t)
    norm = sorted((ret[t], t) for t in ret if is_norm(score[t]) and ok(t)); nk = [x[0] for x in norm]
    ev, last = [], -10 ** 15
    for t in sorted(score):
        if not (start <= t <= LAST) or t not in ret or not is_ev(score[t]) or t - last < cool_h * H or not ok(t): continue
        d = dfun(t)
        if d == 0: continue
        e = c.event(t, t + H, d, hz)
        if e is None: continue
        last = t; e.update({"s": score[t], "ret_D": ret[t]})
        rng = random.Random(f"{tag}-{sym}-{t}"); pool = pools.get((S.YEAR(t), side(t)), [])
        e["nullB"] = {nm: [] for nm in hz}; tries = 0
        while pool and len(e["nullB"][S.PRIMS.get(tag.split('-')[-1], S.PRIM)]) < S.NNULL and tries < 4 * S.NNULL:
            tries += 1; u = pool[rng.randrange(len(pool))]
            if abs(u - t) <= 3 * DAY: continue
            y = c.event(u, u + H, d, hz)
            if y:
                for nm in hz: e["nullB"][nm].append(y["r" + nm] - y["cost"])
        band = max(0.0025, 0.25 * abs(ret[t])); a, b = bisect.bisect_left(nk, ret[t] - band), bisect.bisect_right(nk, ret[t] + band)
        cand = [norm[k][1] for k in range(a, b) if abs(norm[k][1] - t) > DAY]; rng.shuffle(cand)
        e["nullC"] = {nm: [] for nm in hz}
        for u in cand[:2 * S.NCTL]:
            y = c.event(u, u + H, d, hz)
            if y:
                for nm in hz: e["nullC"][nm].append(y["r" + nm] - y["cost"])
            if len(e["nullC"][S.PRIM]) >= S.NCTL: break
        ev.append(e)
    return ev, {"ore_cu_scor": len(score), "events": len(ev)}


def pooled(syms, fn):
    def f():
        allv, info = [], {}
        for s in syms:
            v, i = fn(s); allv += v; info[s] = i["events"]
        allv.sort(key=lambda e: e["t"]); info["events"] = len(allv); return allv, info
    return f


def pct_prior_h(x, win_h, minw):
    """percentila lui x[t] fata de valorile din cele win_h ore anterioare (fara t), >= minw valori."""
    ks = sorted(x); out = {}; import collections
    dq = collections.deque(); srt = []
    for t in ks:
        while dq and dq[0] < t - win_h * H:
            o = dq.popleft(); srt.pop(bisect.bisect_left(srt, x[o]))
        if len(srt) >= minw: out[t] = bisect.bisect_left(srt, x[t]) / len(srt)
        dq.append(t); bisect.insort(srt, x[t])
    return out
