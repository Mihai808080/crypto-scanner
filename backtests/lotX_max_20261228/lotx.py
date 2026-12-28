"""Lot X: efectul "loterie" (MAX) cross-sectional, neutru fata de piata (idee noua, rationament economic: cumparatorii de
"loterie" platesc prea mult pentru monedele cu zile de crestere extreme, care apoi raman in urma). Aceeasi constructie de
portofoliu ca lotul P / D (luni 00:00 UTC, 20% / 20%, tinere 7 zile, aceleasi costuri), dar clasamentul e dupa
MAX = cel mai mare randament zilnic (00:00 -> 00:00 UTC) din ultimele 28 de zile: LONG pe cele mai mici 20% MAX,
SHORT pe cele mai mari 20% MAX. Reguli: preinregistrare-lotX.md."""
import bisect, json, os, random, statistics, sys
from array import array
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import data  # noqa

H = 3600000; DAY = 86400000; WEEK = 7 * DAY
START = int(datetime(2020, 6, 1, tzinfo=timezone.utc).timestamp() * 1000)
END_MS = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp() * 1000)
LOOKBACK = 14 * DAY; MIN_HIST = 60 * DAY; MIN_LIQ = 5e6; QUANT = 0.2; MIN_ELIG = 25
FEE = 0.0005
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def first_monday(t):
    d = datetime.fromtimestamp(t / 1000, timezone.utc); t = (t // DAY) * DAY
    return t + ((7 - d.weekday()) % 7) * DAY


class Coin:
    def __init__(self, sym):
        rows = data.klines(sym); f = data.funding(sym)
        # array-uri compacte: 320 de monede x ~20k ore incap in memorie
        self.sym = sym; self.ts = array('q', (r[0] for r in rows)); self.o = array('d', (r[1] for r in rows))
        self.c = array('d', (r[4] for r in rows)); self.qv = array('d', (r[5] for r in rows))
        self.fts = array('q', (x[0] for x in f)); self.fr = array('d', (x[1] for x in f))
        self.first = self.ts[0] if self.ts else None; self.last = self.ts[-1] if self.ts else None

    def px(self, t):
        """deschiderea barei 1h de la t (sau None daca nu exista bara exact la t +- 2h)"""
        i = bisect.bisect_left(self.ts, t)
        if i < len(self.ts) and self.ts[i] - t <= 2 * H: return self.o[i]
        return None

    def liq(self, t):
        i = bisect.bisect_left(self.ts, t); j = bisect.bisect_left(self.ts, t - 30 * DAY)
        v = self.qv[j:i]
        return sum(v) / 30 if len(v) >= 24 * 20 else 0.0

    def hold(self, t0, t1):
        """randament long t0->t1 (la delistare: ultimul close), funding cumulat long"""
        p0 = self.px(t0)
        if p0 is None: return None
        p1 = self.px(t1)
        if p1 is None: p1 = self.c[bisect.bisect_left(self.ts, t1) - 1]
        a = bisect.bisect_right(self.fts, t0); b = bisect.bisect_right(self.fts, t1)
        return p1 / p0 - 1, sum(self.fr[a:b])


def weeks():
    t = first_monday(START)
    while t + WEEK <= END_MS:
        yield t; t += WEEK


def portfolio(coins, rng=None):
    """lista de saptamani: (t, ret_net, n_elig, long_syms, short_syms)"""
    out = []; prev_l, prev_s = set(), set()
    for t in weeks():
        el = []
        for c in coins:
            if c.first is None or c.first > t - MIN_HIST or c.last < t: continue
            ps = [c.px(t - j * DAY) for j in range(29)]
            if None in ps: continue
            mx = max(ps[j] / ps[j + 1] - 1 for j in range(28))
            lq = c.liq(t)
            if lq < MIN_LIQ: continue
            el.append((-mx, c, lq))
        if len(el) < MIN_ELIG:
            prev_l, prev_s = set(), set(); continue
        el.sort(key=lambda x: x[0])
        if rng is not None:
            rng.shuffle(el)  # null: acelasi univers eligibil, clasament aleator
        k = max(1, int(len(el) * QUANT)); shorts = el[:k]; longs = el[-k:]
        def leg(xs, d, prev):
            rs = []
            for _, c, lq in xs:
                h = c.hold(t, t + WEEK)
                if h is None: continue
                r, fsum = h; s = slip_for(lq)
                turn = 0 if c.sym in prev else 1  # intrare noua: cost la intrare; iesirea se plateste la urmatoarea rotatie
                rs.append(d * r - d * fsum - turn * 2 * (FEE + s))
            return sum(rs) / len(rs) if rs else 0.0
        rl = leg(longs, 1, prev_l); rs_ = leg(shorts, -1, prev_s)
        out.append((t, 0.5 * (rl + rs_), len(el), rl, rs_))
        prev_l = {c.sym for _, c, _ in longs}; prev_s = {c.sym for _, c, _ in shorts}
    return out
