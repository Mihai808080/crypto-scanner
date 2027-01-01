"""Lot ID (2027-01-02, idee Mihai #2): Hang Seng in exces fata de BTC in fereastra asiatica -> BTC 24h.
Reguli: preinregistrare-lotID.md. CSI 300 fara istoric gratuit accesibil (Yahoo un singur punct, Stooq cere verificare de browser).
Zi D = zi de tranzactionare la Hong Kong. s(D) = ^HSI inchidere D / inchidere in ziua de tranzactionare anterioara - 1 (Yahoo).
b(D) = BTCUSDT perp la 08:00 UTC (16:00 HKT, inchiderea) in D / la 08:00 UTC in ziua anterioara de tranzactionare - 1; x = s - b.
q(D) = percentila lui x in cele 252 de zile de tranzactionare anterioare (minimum 120). Intrare D 09:00 UTC, 24h (72h descriptiv), pauza 1 zi.
H1: q >= 0,80 -> LONG BTC (BTC recupereaza); H2: q <= 0,20 -> SHORT BTC.
Null B (sig2): zile aleatoare din acelasi an, > 14 zile, aceeasi parte a EMA200. Null C: 0,40 <= q <= 0,60, potrivit pe randamentul BTC."""
import bisect, glob, json, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 2, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {"H1": "24", "H2": "24"}
HK = ZoneInfo("Asia/Hong_Kong"); H, DAY = S.H, S.DAY
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotID")
WIN, MINW, CLOSE_H = 252, 120, 8


def hsi():
    j = json.load(open(os.path.join(CD, "HSI.json"), encoding="utf-8"))["chart"]["result"][0]; out = {}
    for t, c in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if c is not None and c > 0:
            d = datetime.fromtimestamp(t, HK).date()
            out[int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)] = c
    return out


_SC = {}
def score():
    if not _SC:
        px = hsi(); ks = sorted(px); btc = S.coin("BTCUSDT")[0]; xs, keys = [], []
        for i in range(1, len(ks)):
            a, b = btc.open_at(ks[i - 1] + CLOSE_H * H), btc.open_at(ks[i] + CLOSE_H * H)
            if not a or not b: continue
            xs.append(px[ks[i]] / px[ks[i - 1]] - 1 - (b / a - 1)); keys.append(ks[i])
        for i in range(len(xs)):
            prev = sorted(xs[max(0, i - WIN):i])
            if len(prev) < MINW: continue
            _SC[keys[i]] = (xs[i], bisect.bisect_left(prev, xs[i]) / len(prev))
    return _SC


def mk(tag, up):
    ev = (lambda v: v[1] >= 0.80) if up else (lambda v: v[1] <= 0.20)
    def f():
        return S.events(score(), ev, lambda v: 0.40 <= v[1] <= 0.60, 1 if up else -1, CLOSE_H + 1 - 24, "ID-" + tag,
                        S.ms("2019-01-01"), cool_days=1, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", True), "H2": mk("H2", False)}

if __name__ == "__main__":
    if sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_ID.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotID.json"))
