"""Lot HJ (2026-12-31): zilele de anunt macro SUA (Savor-Wilson 2013) -> LONG BTC 24h. Reguli: preinregistrare-lotHJ.md.
Zile: CPI si Employment Situation (NFP) din arhiva BLS, deciziile FOMC programate (calendarul din lotul CN).
Calendarul e cunoscut dinainte: intrare in ziua anuntului A la 01:00 UTC (D = A-1, off 1h), iesire 24h (prinde 13:30 si 19:00 UTC).
H1 CPI; H2 NFP; H3 FOMC; H4 reuniunea CPI u NFP u FOMC. Null C: zile fara niciun anunt. Motor sig2 din lotul ET."""
import glob, json, os, sys
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotCN_*"))[0])
import sig2 as S  # noqa
import lotcn as CN  # noqa  (doar fomc_dates)

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "24", "H2": "24", "H3": "24", "H4": "24"}
START = S.ms("2019-10-01")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotHJ")


def days():
    j = json.load(open(os.path.join(CD, "dates.json")))
    f = lambda s: {S.ms("%s-%s-%s" % (x[4:], x[:2], x[2:4])) for x in s.split(",")}
    out = {"cpi": f(j["cpi"]), "nfp": f(j["nfp"]), "fomc": {S.ms(d.isoformat()) for d in CN.fomc_dates()}}
    out["all"] = out["cpi"] | out["nfp"] | out["fomc"]; return out


def score(kind):
    A = days(); ev = A[kind]; allA = A["all"]; out = {}
    for D in range(START - S.DAY, S.LAST + S.DAY, S.DAY):
        out[D] = 1 if D + S.DAY in ev else (-1 if D + S.DAY in allA else 0)
    return out


def mk(kind):
    def f():
        return S.events(score(kind), lambda q: q == 1, lambda q: q == 0, +1, 1, "HJ-" + kind, START, cool_days=1, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("cpi"), "H2": mk("nfp"), "H3": mk("fomc"), "H4": mk("all")}

if __name__ == "__main__":
    if sys.argv[1] == "days":
        A = days(); print({k: len([d for d in v if START <= d <= S.LAST]) for k, v in A.items()})
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HJ.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHJ.json"))
