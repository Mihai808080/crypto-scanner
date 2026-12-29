"""Lot AQ (2026-12-29): robustetea M1 pe intervalele vecine (4h, 12h, 1D) — aceleasi reguli, in BARE, ca pe 8h.
Motorul M1 (backtests/m1mm2), costurile reale (lota.costs) si null-ul de regim (lotao.coin) sunt NESCHIMBATE; aici
se schimba doar agregarea barelor (bare complete, aliniate UTC, ca to_8h). Reguli: preinregistrare-lotAQ.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotAO_m1_nullregim_20261229"))
import lotao  # noqa
import lota  # noqa
from lota import m1, data, END_MS, DAY  # noqa

H1 = 3600000
TFS = {"4h": 4, "8h": 8, "12h": 12, "1d": 24}


def to_tf(rows1h, hrs):
    step = hrs * H1; out = {}
    for ts, o, h, l, c in rows1h:
        b = ts - (ts % step)
        if b not in out: out[b] = [b, o, h, l, c, 1]
        else:
            x = out[b]; x[2] = max(x[2], h); x[3] = min(x[3], l); x[4] = c; x[5] += 1
    return [v[:5] for k, v in sorted(out.items()) if v[5] == hrs]


def make_load(hrs):
    def load(sym):
        rows = data.klines(sym); fund = data.funding(sym)
        rows = [r for r in rows if r[0] < END_MS]
        bars = to_tf([r[:5] for r in rows], hrs)
        dq = {}
        for r in rows: dq[r[0] // DAY] = dq.get(r[0] // DAY, 0.0) + r[5]
        days = sorted(dq)
        return {"bars": bars, "fund_ts": [f[0] for f in fund], "fund_r": [f[1] for f in fund],
                "days": days, "dq": [dq[d] for d in days]}
    return load


def coin_tf(args):
    sym, tf, mode = args
    hrs = TFS[tf]; lotao.load = make_load(hrs); lota.H8 = hrs * H1  # known_ts = semnal + 1 bara
    if mode == "mde":
        try:
            D = lotao.load(sym)
        except Exception:
            return None
        if len(D["bars"]) < 300: return None
        tr = lotao.run(sym, D)
        return [{"net": t["net"], "gross": t["gross"], "known_ts": t["known_ts"], "dir": t["dir"],
                 "fee": t["fee"], "slip": t["slip"]} for t in tr]
    r = lotao.coin(sym, seed=f"AQ-{tf}")
    if r is None: return None
    for t in r["real"]: t["tf"] = tf
    return r
