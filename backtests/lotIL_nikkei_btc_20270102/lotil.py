"""Lot IL (2027-01-02, idee Mihai #1): miscarea zilnica extrema a Nikkei 225 -> BTC 24h. Reguli: preinregistrare-lotIL.md.
Pas 'dup': suprapunerea cu socurile KOSPI din FP (acelasi semn). p(D) = percentila lui ln(N225 D/D-1) pe 90 de zile calendaristice."""
import glob, json, math, os, sys, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {h: "24" for h in ("H1", "H2", "H3", "H4")}
START = S.ms("2019-01-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotIL"); TOK = ZoneInfo("Asia/Tokyo")


def px():
    p = os.path.join(CD, "n225.json")
    if not os.path.exists(p):
        u = "https://query1.finance.yahoo.com/v8/finance/chart/%5EN225?period1=1483228800&period2=1798761600&interval=1d"
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
            open(p, "wb").write(r.read())
    j = json.load(open(p))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0: out[S.ms(datetime.fromtimestamp(t, TOK).date().isoformat())] = c
    return out


_P = {}
def pct():
    if not _P:
        o = px(); ks = sorted(o)
        x = {ks[i]: math.log(o[ks[i]] / o[ks[i - 1]]) for i in range(1, len(ks)) if ks[i] - ks[i - 1] <= 6 * S.DAY}
        _P.update(S.pct_prior(x, 90, 50))
    return _P


def mk(tag, up, d):
    ev = (lambda q: q >= 0.80) if up else (lambda q: q <= 0.20)
    return lambda: S.events(pct(), ev, lambda q: 0.3 <= q <= 0.7, d, -17, "IL-" + tag, START, cool_days=1, sym="BTCUSDT")


HYPS = {"H1": mk("H1", True, 1), "H2": mk("H2", True, -1), "H3": mk("H3", False, -1), "H4": mk("H4", False, 1)}


def dup():
    sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotFP_*"))[0])
    import lotfp as F  # noqa
    k = F.score("^KS11", F.SEO); n = pct(); st = F.START; res = {}
    for side, f, sg in (("sus", lambda q: q >= 0.80, 1), ("jos", lambda q: q <= 0.20, -1)):
        ds = [D for D in n if st <= D <= S.LAST and f(n[D])]
        both = [D for D in ds if D in k and k[D][1] >= 0.8 and sg * k[D][0] > 0]
        res[side] = {"zile_nikkei": len(ds), "si_kospi": len(both), "fractie": round(len(both) / len(ds), 3)}
    res["duplicat"] = all(res[s]["fractie"] >= 0.50 for s in ("sus", "jos"))
    print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, "dup_IL.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IL.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIL.json"))
