"""Lot HU (2027-01-02): expirarea lunara a futures-urilor CME Bitcoin -> revenire / continuare a miscarii din saptamana expirarii.
Reguli: preinregistrare-lotHU.md. Motorul orar sigh.py din lotul HO, neschimbat.
Expirarea CME BTC: ultima vineri a lunii, 16:00 Londra; daca nu e zi lucratoare si la Londra si in SUA -> ziua lucratoare anterioara.
Bara-semnal = ora care se inchide la 16:00 Londra (15:00 UTC iarna, 14:00 UTC vara/BST). Intrarea la 16:00 Londra (open-ul barei urmatoare).
r = randamentul perpetuei BTCUSDT pe cele 112 ore pana la decontare (luni 00:00 -> vineri 16:00 UTC, iarna).
H1 revenire 24h (-semn r), H2 continuare 24h (+semn r), H3 revenire 72h, H4 continuare 72h. Pauza = orizontul (nu se suprapun oricum).
Null C = celelalte vineri (ne-expirare) la aceeasi ora Londra, cu r potrivit (banda motorului), acelasi sens."""
import glob, os, sys
from datetime import date, datetime, timedelta, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotHO_*"))[0])
import sigh  # noqa
S = sigh.S; H = S.H
M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * H, "72": 72 * H}
S.PRIMS = {"H1": "24", "H2": "24", "H3": "72", "H4": "72"}
START = S.ms("2019-10-01"); SYMS = ("BTCUSDT",); W = 112
GOOD_FRI = {date(2019, 4, 19), date(2020, 4, 10), date(2021, 4, 2), date(2022, 4, 15), date(2023, 4, 7), date(2024, 3, 29),
            date(2025, 4, 18), date(2026, 4, 3)}


def holiday(d):
    return d.weekday() >= 5 or d in GOOD_FRI or (d.month, d.day) in ((12, 25), (12, 26), (1, 1)) or (d.month == 7 and d.day == 4)


def last_sunday(y, m):
    d = date(y, m + 1, 1) - timedelta(days=1) if m < 12 else date(y, 12, 31)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def bst(d):
    return last_sunday(d.year, 3) <= d < last_sunday(d.year, 10)


def expiry(y, m):
    d = (date(y, m + 1, 1) if m < 12 else date(y + 1, 1, 1)) - timedelta(days=1)
    while d.weekday() != 4: d -= timedelta(days=1)
    while holiday(d): d -= timedelta(days=1)
    return d


def sig_bar(d):  # inceputul barei care se inchide la 16:00 Londra
    hh = 14 if bst(d) else 15
    return int(datetime(d.year, d.month, d.day, hh, tzinfo=timezone.utc).timestamp() * 1000)


EXP = {expiry(y, m) for y in range(2019, 2027) for m in range(1, 13)}
_P = {}


def score(sym):
    if sym not in _P:
        sc = {}; d = date(2019, 6, 7)
        while d <= date(2026, 11, 30):
            if d.weekday() == 4 and d not in EXP: sc[sig_bar(d)] = 0
            d += timedelta(days=1)
        for d in EXP: sc[sig_bar(d)] = 1
        _P[sym] = sc
    return _P[sym]


def mk(tag, sgn, cool):
    def one(sym):
        c, _ = S.coin(sym)
        def d(t):
            r = sigh.window_ret(c, t, W)
            return 0 if not r else (sgn if r > 0 else -sgn)
        return sigh.events_h(score(sym), lambda v: v == 1, lambda v: v == 0, d, "HU-" + tag, START, cool, sym, w=W)
    return sigh.pooled(SYMS, one)


HYPS = {"H1": mk("H1", -1, 24), "H2": mk("H2", +1, 24), "H3": mk("H3", -1, 72), "H4": mk("H4", +1, 72)}

if __name__ == "__main__":
    if sys.argv[1] == "dates":
        print(sorted(str(d) for d in EXP if d.weekday() != 4))
    elif sys.argv[1] == "mde":
        S.NNULL = 0; S.NCTL = 0
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HU.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHU.json"))
