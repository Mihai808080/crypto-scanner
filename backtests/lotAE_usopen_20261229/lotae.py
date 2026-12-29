"""Lot AE: efectul orei de deschidere US pe altcoin-uri (perpetue Binance, jumatatea A; seiful B doar la confirmare).
Fereastra: prima ora completa dupa deschiderea bursei din New York, 10:00-11:00 ET (14:00-15:00 UTC vara / EDT,
15:00-16:00 UTC iarna / EST; ora de vara US: a doua duminica din martie -> prima duminica din noiembrie).
Zile: luni-vineri (sarbatorile NYSE NU sunt scoase, ~3-4% din zile; declarat). Fara BTC si ETH.
AE1: SHORT fix in fereastra ("caderea de la 10" atribuita fluxurilor din orele US).
AE2: semn adaptiv: directia = semnul mediei ferestrei (cos egal ponderat, toate monedele jumatatii) pe ultimele 250 de
     zile lucratoare STRICT anterioare; primele 250 de zile lucratoare nu se tranzactioneaza.
Intrare la open-ul barei de 10:00 ET, iesire la open-ul barei de 11:00 ET; costuri evkit (comision 0,05%/parte +
slippage pe benzi), funding real (inclusiv decontarea de la 16:00 UTC care cade exact la iesirea de iarna). Reguli:
preinregistrare-lotAE.md."""
import os, sys
from datetime import datetime, timezone, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa

EXCL = {"BTCUSDT", "ETHUSDT"}
WARM = 250


def _nth_sunday(y, m, k):
    d = datetime(y, m, 1, tzinfo=timezone.utc)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=k - 1)


def edt(y):
    """intervalul UTC al orei de vara US: 2:00 locala = 07:00 UTC (in martie), 06:00 UTC (in noiembrie)."""
    return _nth_sunday(y, 3, 2) + timedelta(hours=7), _nth_sunday(y, 11, 1) + timedelta(hours=6)


def window_start(day_ms):
    """ms UTC pentru 10:00 ET in ziua UTC data, sau None daca e weekend."""
    d = datetime.fromtimestamp(day_ms / 1000, timezone.utc)
    if d.weekday() >= 5: return None
    a, b = edt(d.year)
    t = d.replace(hour=14)
    return int((t if a <= t < b else d.replace(hour=15)).timestamp() * 1000)


def events(sym):
    if sym in EXCL: return []
    c = Coin(sym)
    if len(c.rows) < 24 * 40: return []
    out = []
    for dk in c.dk:
        e0 = window_start(dk * DAY)
        if e0 is None: continue
        ev = c.event(e0, e0, -1, {"1": H})
        if ev is None: continue
        # placebo descriptiv: aceeasi tranzactie (short, 1h) la celelalte ore ale aceleiasi zile UTC
        pl = []
        for h in range(24):
            t = dk * DAY + h * H
            if t == e0: continue
            o0, o1 = c.open_at(t), c.open_at(t + H)
            if o0 and o1: pl.append(o1 / o0 - 1 + c.fund_long(t, t + H))
        ev["u_pl"] = sum(pl) / len(pl) if len(pl) >= 20 else None
        out.append(ev)
    return out


def adaptive(ev):
    """AE2: semnul mediei cosului din ultimele WARM zile lucratoare anterioare. Intoarce evenimente noi cu dir/r2."""
    by = {}
    for e in ev: by.setdefault(e["t"], []).append(e["u1"] + e["f1"])
    days = sorted(by); bm = [sum(by[t]) / len(by[t]) for t in days]
    sign = {}
    run = 0.0
    for i, t in enumerate(days):
        if i >= WARM:
            run_mean = sum(bm[i - WARM:i]) / WARM
            sign[t] = 1 if run_mean > 0 else -1
    out = []
    for e in ev:
        s = sign.get(e["t"])
        if s is None: continue
        x = dict(e); x["dir"] = s; x["u2"], x["f2"] = e["u1"], e["f1"]; x["r2"] = s * (e["u1"] + e["f1"])
        out.append(x)
    return out


if __name__ == "__main__":
    import json
    for s in universe("A")[:3]:
        ev = events(s); print(s, len(ev), ev[:1])
    print(edt(2024), datetime.fromtimestamp(window_start(int(datetime(2024, 7, 3, tzinfo=timezone.utc).timestamp() * 1000)) / 1000, timezone.utc),
          datetime.fromtimestamp(window_start(int(datetime(2024, 12, 3, tzinfo=timezone.utc).timestamp() * 1000)) / 1000, timezone.utc))
