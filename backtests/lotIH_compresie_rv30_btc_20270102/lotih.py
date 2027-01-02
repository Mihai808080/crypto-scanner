"""Lot IH (2027-01-02, idee Mihai #3): compresia volatilitatii realizate BTC pe 30 de zile -> directia miscarii urmatoare.
Reguli: preinregistrare-lotIH.md. rv(D) = abaterea standard a randamentelor log zilnice BTCUSDT (open 00:00 UTC) pe D-29..D;
p(D) = percentila lui rv fata de cele 365 de zile anterioare (minimum 250). Eveniment p < 0,10. rv(D) foloseste open-urile pana la D+1 00:00 inclusiv; cheia = D, intrarea = D+1 00:00 UTC.
H1 LONG 72h; H2 SHORT 72h (pauza 3 zile); H3 LONG 7 zile; H4 SHORT 7 zile (pauza 7 zile).
Null C: 0,3 <= p <= 0,7. Nu e CY (squeeze Bollinger/Keltner pe 4h, 562 de monede, executie pe spargere)."""
import glob, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"72": 72 * S.H, "168": 168 * S.H}; S.PRIM = "72"
S.PRIMS = {"H1": "72", "H2": "72", "H3": "168", "H4": "168"}
DAY = S.DAY

_P = {}
def pct():
    if not _P:
        c = S.coin("BTCUSDT")[0]; t0 = (c.rows[0][0] // DAY + 1) * DAY; o = {}
        t = t0
        while t <= c.rows[-1][0]:
            v = c.open_at(t)
            if v: o[t] = v
            t += DAY
        r = {t: math.log(o[t] / o[t - DAY]) for t in o if t - DAY in o}; rv = {}
        for t in r:
            w = [r[t - i * DAY] for i in range(30) if t - i * DAY in r]
            if len(w) == 30:
                m = sum(w) / 30; rv[t - DAY] = math.sqrt(sum((x - m) ** 2 for x in w) / 29)
        _P.update(S.pct_prior(rv, 365, 250))
    return _P


def mk(tag, d, cool):
    return lambda: S.events(pct(), lambda q: q < 0.10, lambda q: 0.3 <= q <= 0.7, d, 0, "IH-" + tag, S.ms("2019-01-01"),
                            cool_days=cool, sym="BTCUSDT")


HYPS = {"H1": mk("H1", 1, 3), "H2": mk("H2", -1, 3), "H3": mk("H3", 1, 7), "H4": mk("H4", -1, 7)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IH.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIH.json"))
