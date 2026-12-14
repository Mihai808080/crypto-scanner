"""Date SEARCH: bare compacte pe 6 timeframe-uri (mirror Binance spot, fallback MEXC), funding MEXC, paritate.

Reutilizează `backtests.pb2.data` / `backtests.pb3.data` fără a le modifica comportamentul (doar extinde tabelele de
intervale cu timeframe-urile noi — chei adăugate, cele existente neatinse). O singură încercare pe 403/451.
Cache compact (liste [t,o,h,l,c,v,tb]) în `backtests/search/.cache/` (ignorat de git).
"""

from concurrent.futures import ThreadPoolExecutor
import os
import time

from backtests.pb2 import data as d2
from backtests.pb3 import data as d3
from backtests.pb3.data import ACCESS_LOG, bars_hash, cached, months_back, parity  # noqa: F401

from .hypotheses import BINANCE_IV, DATASETS, STEP_MS, SYMBOLS, DAY_MS

# Extindere tabele (chei noi): Binance + MEXC kline pentru 1m/5m/1h/1d.
for _tf, _code in (("1m", "Min1"), ("5m", "Min5"), ("1h", "Min60"), ("1d", "Day1")):
    d2.INTERVAL_MS.setdefault(_tf, STEP_MS[_tf])
    d3.MEXC_IV.setdefault(_tf, (_code, STEP_MS[_tf]))

PARITY_DAYS = 30


def _rows(bars):
    return [[b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b["tb"]] for b in bars]


def to_bars(rows):
    return [{"t": r[0], "o": r[1], "h": r[2], "l": r[3], "c": r[4], "v": r[5], "tb": r[6]} for r in rows]


def window_start(tf, end_ms, months=None):
    return months_back(end_ms, months or DATASETS[tf]["months"])


def fetch_symbol_tf(sym, tf, end_ms, cache, now_ms):
    """{"src", "rows"} pentru (simbol, tf): bare închise cu t+step <= end_ms, inclusiv încălzirea."""
    step = STEP_MS[tf]
    cfg = DATASETS[tf]
    lo = window_start(tf, end_ms) - cfg["warmup_bars"] * step

    def produce():
        bars, src = d3.with_fallback(sym, tf, lo, end_ms, now_ms)
        return {"src": src, "rows": _rows([b for b in bars if b["t"] + step <= end_ms])}
    return cached(os.path.join(cache, f"{tf}_{sym}_{end_ms}.json"), produce)


def load_tf(tf, end_ms, cache, symbols=SYMBOLS):
    now = int(time.time() * 1000)
    with ThreadPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(lambda s: fetch_symbol_tf(s, tf, end_ms, cache, now), symbols))
    return {s: r for s, r in zip(symbols, res)}


def load_funding(end_ms, cache, symbols=SYMBOLS):
    def one(s):
        return cached(os.path.join(cache, f"funding_{s}_{end_ms}.json"), lambda: d2.fetch_mexc_funding(s))
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(one, symbols))
    out = {}
    for s, f in zip(symbols, res):
        out[s] = [x for x in f if x["settleTime"] <= end_ms]
    return out


def fingerprint(ds):
    """{simbol: {hash, n, src, first_t, last_t, gaps}} — gaps = nr. de goluri față de pasul nominal."""
    out = {}
    for s, d in ds.items():
        bars = to_bars(d["rows"])
        out[s] = {"hash": bars_hash(bars), "n": len(bars), "src": d["src"],
                  "first_t": bars[0]["t"] if bars else None, "last_t": bars[-1]["t"] if bars else None}
    return out


def count_gaps(rows, step):
    return sum(1 for a, b in zip(rows, rows[1:]) if b[0] - a[0] != step)


def load_parity(end_ms, cache, ds15, symbols=SYMBOLS):
    """Paritate spot–perp 30 de zile pe M15 (close, bps), ca în PB3–PB6."""
    p0 = end_ms - PARITY_DAYS * DAY_MS

    def one(s):
        mx = cached(os.path.join(cache, f"mexc15_{s}_{end_ms}.json"),
                    lambda: {str(k): v for k, v in d2.fetch_mexc_closes(s, p0, end_ms).items()})
        mx = {int(k): v for k, v in mx.items()}
        recent = [b for b in to_bars(ds15[s]["rows"]) if b["t"] >= p0]
        return parity(recent, mx)
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(one, symbols))
    return dict(zip(symbols, res))


def synthetic_bars(n, step, seed=1, price=100.0):
    """Serie sintetică deterministă (regimuri alternante) aliniată la miezul nopții UTC — doar pentru teste/dry-run.
    NU e o piață. Volum aleator; `tb` = 55% din volum."""
    import random
    rnd = random.Random(seed)
    t0 = 1_700_006_400_000 // DAY_MS * DAY_MS  # început de zi UTC
    scale = (step / 900_000) ** 0.5  # volatilitate ~ sqrt(timp) față de 15m
    bars, p, drift = [], price, 0.0
    for i in range(n):
        if i % max(20, int(500 * 900_000 / step) // 4) == 0:
            drift = rnd.choice([-0.0006, 0.0, 0.0006, 0.0010]) * scale
        o = p
        c = max(o * (1 + drift + rnd.gauss(0, 0.0035 * scale)), 0.01)
        h = max(o, c) * (1 + abs(rnd.gauss(0, 0.0015 * scale)))
        l = min(o, c) * (1 - abs(rnd.gauss(0, 0.0015 * scale)))
        v = 100 + rnd.random() * 50
        bars.append({"t": t0 + i * step, "o": o, "h": h, "l": l, "c": c, "v": v, "tb": v * 0.55})
        p = c
    return bars


def synthetic_funding(first_t, last_t, seed=5):
    import random
    rnd = random.Random(seed)
    out, t = [], (first_t // 28_800_000 + 1) * 28_800_000
    while t <= last_t:
        out.append({"settleTime": t, "fundingRate": rnd.choice([0.0001, 0.0001, 0.00005, -0.00003, 0.0004, -0.0002])
                    + rnd.gauss(0, 0.00005)})
        t += 28_800_000
    return out
