"""Lot IB (2027-01-02, idee Mihai #3): cosul de mineri MARA+RIOT+CLSK, randamentul in exces fata de BTC in ziua D -> BTC 24h.
Reguli: preinregistrare-lotIB.md. Zi D = zi de tranzactionare la New York.
s(D) = media egala a randamentelor inchidere/inchidere (Yahoo, ajustat la split) ale celor 3 actiuni;
b(D) = BTCUSDT perp la 16:00 New York in D / la 16:00 New York in ziua de tranzactionare anterioara - 1; x(D) = s(D) - b(D).
q(D) = percentila lui x(D) in cele 252 de zile de tranzactionare anterioare (minimum 120).
Intrare la inchiderea SUA + 1h (ora intreaga UTC), iesire 24h, pauza 1 zi.
H1: q >= 0,80 (minerii au batut BTC) -> LONG BTC (BTC recupereaza); H2: q <= 0,20 -> SHORT BTC.
Null B (sig2): zile aleatoare din acelasi an, > 14 zile, aceeasi parte a EMA200. Null C: 0,40 <= q <= 0,60, potrivit pe randamentul BTC."""
import bisect, glob, json, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {"H1": "24", "H2": "24"}
NY = ZoneInfo("America/New_York"); H, DAY = S.H, S.DAY
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotIB")
TK = ("MARA", "RIOT", "CLSK"); WIN, MINW = 252, 120


def yahoo(tk):
    j = json.load(open(os.path.join(CD, tk + ".json"), encoding="utf-8"))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0:
            d = datetime.fromtimestamp(t, NY).date()
            out[int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)] = c
    return out


def close_utc(D):
    d = datetime.fromtimestamp(D / 1000, timezone.utc).date()
    return int(datetime(d.year, d.month, d.day, 16, 0, tzinfo=NY).astimezone(timezone.utc).timestamp() * 1000)


def close_off(D):
    """ore dupa D+1 00:00 UTC: inchiderea SUA (16:00 NY) + 1h."""
    return (close_utc(D) - D) // H + 1 - 24


_SC = {}
def score():
    if not _SC:
        px = [yahoo(t) for t in TK]; ks = sorted(set.intersection(*(set(p) for p in px)))
        btc = S.coin("BTCUSDT")[0]; xs, keys = [], []
        for i in range(1, len(ks)):
            a, b = btc.open_at(close_utc(ks[i - 1])), btc.open_at(close_utc(ks[i]))
            if not a or not b: continue
            s = sum(p[ks[i]] / p[ks[i - 1]] - 1 for p in px) / len(px)
            xs.append(s - (b / a - 1)); keys.append(ks[i])
        for i in range(len(xs)):
            prev = sorted(xs[max(0, i - WIN):i])
            if len(prev) < MINW: continue
            _SC[keys[i]] = (xs[i], bisect.bisect_left(prev, xs[i]) / len(prev))
    return _SC


def mk(tag, up):
    ev = (lambda v: v[1] >= 0.80) if up else (lambda v: v[1] <= 0.20)
    def f():
        e, info = S.events(score(), ev, lambda v: 0.40 <= v[1] <= 0.60, 1 if up else -1, close_off, "IB-" + tag,
                           S.ms("2020-01-01"), cool_days=1, sym="BTCUSDT")
        return e, info
    return f


HYPS = {"H1": mk("H1", True), "H2": mk("H2", False)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_IB.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIB.json"))
