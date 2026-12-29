"""Lot Z: confirmarea M1 pe SEIF (jumatatea B) + Z2 executie limita pesimista. Reguli: preinregistrare-lotZ.md.
Motorul si costurile sunt cele din lotul A (lota.py), neschimbate."""
import json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lotA_m1_20261228"))
import lota  # noqa
from lota import *  # noqa

# Z2: ordinul limita se umple doar daca pretul TRECE de nivel cu >= 0,1% (nu la simpla atingere)
_src = open(lota._spec.origin, encoding="utf-8").read()
_a1 = "                    if d==1 and l<=lvl:\n"; _a2 = "                    elif d==-1 and h>=lvl:\n"
assert _src.count(_a1) == 1 and _src.count(_a2) == 1
_p = _src.replace(_a1, "                    if d==1 and l<=lvl*(1-0.001):\n").replace(_a2, "                    elif d==-1 and h>=lvl*(1+0.001):\n")
_p = _p.replace('if __name__=="__main__": main()', "")
PESS = {"__name__": "m1pess", "__file__": lota._spec.origin}
exec(compile(_p, lota._spec.origin, "exec"), PESS)
PESS["close_trade"] = lota._close_trade


def universe_B():
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return u["B_seif"]


def run_pess(sym, D):
    out = []
    for t in PESS["run_symbol"](sym, D["bars"], CFG):
        if t["exit_ts"] >= END_MS: continue
        c = costs(t, D)
        if c["liq"] < MIN_LIQ: continue
        t.update(c); t["known_ts"] = t["signal_ts"] + H8; t.pop("fills", None); out.append(t)
    return out


def capped_portfolio(trades, cap=20, risk=0.01):
    """DESCRIPTIV: maximum `cap` pozitii simultane (primele venite, dupa known_ts), risc fix pe trade."""
    ev = sorted(trades, key=lambda t: t["known_ts"]); open_ = []; taken = []
    for t in ev:
        open_ = [x for x in open_ if x > t["known_ts"]]
        if len(open_) < cap: open_.append(t["exit_ts"]); taken.append(t)
    bym = {}
    for t in taken:
        m = datetime.fromtimestamp(t["exit_ts"] / 1000, timezone.utc).strftime("%Y-%m"); bym[m] = bym.get(m, 0) + t["net"] * risk
    eq = peak = dd = 0.0
    for m in sorted(bym): eq += bym[m]; peak = max(peak, eq); dd = max(dd, peak - eq)
    yrs = len(bym) / 12
    return {"cap": cap, "risk": risk, "taken": len(taken), "of": len(trades), "mean_R_taken": sum(t["net"] for t in taken) / len(taken),
            "total_simple": eq, "per_year_simple": eq / yrs if yrs else None, "maxDD_simple": dd,
            "neg_months": sum(1 for v in bym.values() if v < 0), "months": len(bym), "worst_month": min(bym.values())}
