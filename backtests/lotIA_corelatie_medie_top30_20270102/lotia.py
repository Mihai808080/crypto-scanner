"""Lot IA (2027-01-02, idee Mihai #2): regimul de corelatie - corelatia medie pe perechi intre top 30 perpetue -> BTC 72h,
continuare contra revenire. Reguli: preinregistrare-lotIA.md. Date: .cache/lotCL/compact.json (open la 06:00 UTC, volum zilnic).
Ziua D (06:00 UTC): universul = top 30 dupa mediana volumului zilnic pe D-30..D-1 (>= MIN_LIQ, >= 20 de zile), fara
stablecoin-uri / active non-cripto / indici (aceleasi liste ca lotul HQ), cu toate cele 30 de randamente zilnice o06 din fereastra.
c(D) = media corelatiilor Pearson pe toate perechile, randamente zilnice o06(t)/o06(t-1)-1, t = D-29..D.
z(D) = z fata de c din cele 90 de zile anterioare (minimum 60). p7 = BTC o06(D)/o06(D-7) - 1.
Intrare D 06:00 UTC, iesire 72h, pauza 3 zile. Directia: continuare = semnul lui p7, revenire = opusul.
H1 z >= +2 continuare; H2 z >= +2 revenire; H3 z <= -2 continuare; H4 z <= -2 revenire.
Null B (sig2): zile aleatoare din acelasi an, > 14 zile, aceeasi parte a EMA200. Null C: |z| < 1 cu acelasi semn al lui p7."""
import glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
K = S.K
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotHQ_*"))[0])
import lothq as Q  # noqa  (liste de excludere si filtrul de lichiditate)

M_LOT, M_CUM = 4, 500
S.HZ = {"72": 72 * S.H}; S.PRIM = "72"
S.PRIMS = {h: "72" for h in ("H1", "H2", "H3", "H4")}
DAY = S.DAY; START = S.ms("2020-06-01"); TOPN, WIN = 30, 30
CACHE = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotIA", "corr_IA.json")


def series():
    if os.path.exists(CACHE):
        return {int(k): v for k, v in json.load(open(CACHE)).items()}
    D = Q.load(); days = sorted(D["BTCUSDT"]["o06"]); out = {}
    for d0 in days:
        cand = []
        for s, x in D.items():
            o = x["o06"]
            if not all((d0 - i * DAY) in o for i in range(WIN + 1)): continue
            l = Q.liq(x, d0)
            if l is None or l < Q.MINLIQ: continue
            cand.append((l, s))
        top = [s for _, s in sorted(cand, reverse=True)[:TOPN]]
        if len(top) < TOPN: continue
        M = np.array([[D[s]["o06"][d0 - i * DAY] for i in range(WIN, -1, -1)] for s in top])
        R = M[:, 1:] / M[:, :-1] - 1; C = np.corrcoef(R); iu = np.triu_indices(TOPN, 1)
        out[d0] = float(np.nanmean(C[iu]))
    json.dump({str(k): v for k, v in out.items()}, open(CACHE, "w"))
    return out


_SC = {}
def score():
    """cheia = D - 1 zi, ca intrarea sig2 (cheie + 1 zi + 6h) sa fie D 06:00 UTC."""
    if not _SC:
        c = series(); z = S.z_prior(c, 90, 60); o = Q.load()["BTCUSDT"]["o06"]
        for d0, v in z.items():
            if d0 - 7 * DAY in o: _SC[d0 - DAY] = (v, o[d0] / o[d0 - 7 * DAY] - 1)
    return _SC


def mk(tag, up, cont):
    def f():
        ev = []
        for sgn in (1, -1):
            d = sgn if cont else -sgn
            hit = (lambda v, g=sgn: v[0] >= 2 and g * v[1] > 0) if up else (lambda v, g=sgn: v[0] <= -2 and g * v[1] > 0)
            e, _ = S.events(score(), hit, lambda v, g=sgn: abs(v[0]) < 1 and g * v[1] > 0, d, 6, f"IA-{tag}-{sgn}", START,
                            cool_days=3, sym="BTCUSDT")
            ev += e
        ev.sort(key=lambda e: e["t"])
        return ev, {"days_scored": len(score()), "events": len(ev), "long": sum(1 for e in ev if e["dir"] == 1)}
    return f


HYPS = {"H1": mk("H1", True, True), "H2": mk("H2", True, False), "H3": mk("H3", False, True), "H4": mk("H4", False, False)}

if __name__ == "__main__":
    if sys.argv[1] == "series":
        c = series(); v = sorted(c.values()); print(len(c), "min %.3f med %.3f max %.3f" % (v[0], v[len(v) // 2], v[-1]))
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IA.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIA.json"))
