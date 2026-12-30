"""Lot EN (2026-12-31): prima de varianta DVOL Deribit - volatilitatea realizata pe 30 de zile, BTC si ETH. Reguli: preinregistrare-lotEN.md.
VRP(D) = DVOL la sfarsitul zilei D - volatilitatea realizata anualizata din 720 de ore pana la D+1 00:00 (in puncte), exact formula CO-H2
(acolo cu BVOL Binance). q(D) = percentila fata de cele 180 de zile anterioare (>= 90).
H1: BTC q >= 0,8 -> LONG BTC, DOAR pe zilele dinaintea arhivei BVOL (D <= 2023-06-19): confirmarea lui CO-H2 pe date nevazute.
H2: BTC q <= 0,2 -> SHORT BTC. H3: ETH q >= 0,8 -> LONG ETH. H4: ETH q <= 0,2 -> SHORT ETH (H2-H4 pe toata fereastra).
Intrare D+1 01:00 UTC, 24h primar, 72h descriptiv, pauza 1 zi. Null B: sig2; null C: zile cu 0,3 <= q <= 0,7 (ca CO)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"
START = S.ms("2021-03-24"); BVOL0 = S.ms("2023-06-19")
NORM = lambda q: 0.3 <= q <= 0.7


def vrp(cur, sym):
    d = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotEN", cur + ".json")))
    c, _ = S.coin(sym); out = {}
    for ds, r in d.items():
        if not r or r[0] is None or r[0] <= 0: continue
        D = S.ms(ds); end = D + S.DAY
        if end not in c.idx: continue
        i = c.idx[end]
        if i < 721: continue
        lr = [math.log(c.rows[j][1] / c.rows[j - 1][1]) for j in range(i - 719, i + 1)]
        m = sum(lr) / len(lr); rv = math.sqrt(sum((v - m) ** 2 for v in lr) / (len(lr) - 1)) * math.sqrt(24 * 365) * 100
        out[D] = r[0] - rv
    return S.pct_prior(out, 180, 90)


_C = {}
def sc(cur, sym, until=None):
    if cur not in _C: _C[cur] = vrp(cur, sym)
    q = _C[cur]
    return {D: v for D, v in q.items() if until is None or D <= until}


HYPS = {"H1": lambda: S.events(sc("BTC", "BTCUSDT", BVOL0), lambda q: q >= 0.8, NORM, +1, 1, "EN-H1", START, sym="BTCUSDT"),
        "H2": lambda: S.events(sc("BTC", "BTCUSDT"), lambda q: q <= 0.2, NORM, -1, 1, "EN-H2", START, sym="BTCUSDT"),
        "H3": lambda: S.events(sc("ETH", "ETHUSDT"), lambda q: q >= 0.8, NORM, +1, 1, "EN-H3", START, sym="ETHUSDT"),
        "H4": lambda: S.events(sc("ETH", "ETHUSDT"), lambda q: q <= 0.2, NORM, -1, 1, "EN-H4", START, sym="ETHUSDT")}
RUN = ("H1", "H2", "H3", "H4")

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_EN.json"))
    else: S.stage_run(HYPS, RUN, M_LOT, M_CUM, os.path.join(here, "results_lotEN.json"))
