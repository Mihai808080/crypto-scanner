"""Lot HD (2026-12-31): trendul DXY fata de media de 200 de zile -> BTC 72h. Reguli: preinregistrare-lotHD.md.
dist(D) = DXY/MA200 - 1. H1 spargere in sus -> SHORT 72h; H2 spargere in jos -> LONG 72h (pauza 3z);
H3 regim permanent: la fiecare 3 zile SHORT daca dist>0, LONG daca dist<=0. Intrare D+1 01:00 UTC. Motor sig2 din lotul ET."""
import glob, json, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 3, 500
S.HZ = {"72": 72 * S.H}; S.PRIM = "72"
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHD")


def score():
    j = json.load(open(os.path.join(CD, "dxy.json")))["chart"]["result"][0]
    px = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0: px[S.ms(datetime.fromtimestamp(t, timezone.utc).date().isoformat())] = c
    ks = sorted(px); dist = {}
    for i in range(199, len(ks)):
        ma = sum(px[k] for k in ks[i - 199:i + 1]) / 200; dist[ks[i]] = px[ks[i]] / ma - 1
    dk = sorted(dist)
    return {dk[i]: (dist[dk[i]], dist[dk[i - 1]]) for i in range(1, len(dk))}


def ev(tag, is_ev, is_norm, d):
    return S.events(score(), is_ev, is_norm, d, 1, "HD-" + tag, START, cool_days=3, sym="BTCUSDT")


def h1(): return ev("H1", lambda s: s[0] > 0 >= s[1], lambda s: abs(s[0]) >= 0.02, -1)
def h2(): return ev("H2", lambda s: s[0] < 0 <= s[1], lambda s: abs(s[0]) >= 0.02, +1)


def h3():
    a, ia = ev("H3s", lambda s: s[0] > 0, lambda s: s[0] <= 0, -1)
    b, ib = ev("H3l", lambda s: s[0] <= 0, lambda s: s[0] > 0, +1)
    out, last = [], -10 ** 15
    for e in sorted(a + b, key=lambda e: e["t"]):
        if e["t"] - last >= 3 * S.DAY: out.append(e); last = e["t"]
    return out, {"days_with_score": ia["days_with_score"], "events": len(out), "short": sum(1 for e in out if e in a)}


HYPS = {"H1": h1, "H2": h2, "H3": h3}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HD.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHD.json"))
