"""Date SEARCH: bare 1h/4h/1d din mirror-ul Binance spot (`data-api.binance.vision`) + funding MEXC (doar taxare).

Reutilizează `backtests.pb2.data` (descărcare paginată, cache, amprentă) fără a-l modifica; doar extinde dicționarul
de intervale cu 1h/1d la importare. Serii tăiate strict la `end_ms` (doar bare închise). O singură încercare pe
403/451 pentru MEXC (în pb2.data); mirror-ul are retry blând pe erori de rețea. Fără fallback MEXC pentru bare:
dacă un simbol începe târziu (ex. ARB listat în 2023), indicatorii se încălzesc mai târziu (min_i) — nimic inventat.
"""

from concurrent.futures import ThreadPoolExecutor
import os
import time

from backtests.pb2 import data as d2
from backtests.pb2.data import ACCESS_LOG, bars_hash, cached  # noqa: F401
from backtests.pb3.data import months_back  # noqa: F401

from . import strategies as S

d2.INTERVAL_MS.setdefault("1h", S.H)
d2.INTERVAL_MS.setdefault("1d", S.DAY_MS)
DAY_MS = S.DAY_MS


def load_bars(sym, tf, start_ms, end_ms, cache, now_ms):
    lo = start_ms - S.WARMUP_DAYS[tf] * DAY_MS
    path = os.path.join(cache, f"{sym}_{tf}_{lo}_{end_ms}.json")
    bars = cached(path, lambda: d2.fetch_binance(sym, tf, lo, end_ms, now_ms))
    step = S.TF_MS[tf]
    return [b for b in bars if b["t"] + step <= end_ms]


def load_real(symbols, tfs, start_ms, end_ms, cache):
    now = int(time.time() * 1000)
    jobs = [(s, tf) for s in symbols for tf in tfs]
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(lambda j: load_bars(j[0], j[1], start_ms, end_ms, cache, now), jobs))
    out = {s: {"bars": {}, "funding": []} for s in symbols}
    for (s, tf), bars in zip(jobs, res):
        out[s]["bars"][tf] = bars
    for s in symbols:
        out[s]["funding"] = cached(os.path.join(cache, f"{s}_funding_{end_ms}.json"), lambda s=s: d2.fetch_mexc_funding(s))
    return out


def aggregate(bars15, step_ms):
    """Agregă M15 în pași mai mari (doar ferestre complete) — pentru date sintetice/teste."""
    per = step_ms // d2.M15_MS
    out, cur = [], None
    for b in bars15:
        slot = b["t"] // step_ms * step_ms
        if cur is None or cur["t"] != slot:
            if cur is not None and cur["n"] == per:
                out.append({k: cur[k] for k in ("t", "o", "h", "l", "c", "v", "tb")})
            cur = {"t": slot, "o": b["o"], "h": b["h"], "l": b["l"], "c": b["c"], "v": b["v"], "tb": b["tb"], "n": 1}
        else:
            cur["h"], cur["l"], cur["c"] = max(cur["h"], b["h"]), min(cur["l"], b["l"]), b["c"]
            cur["v"] += b["v"]
            cur["tb"] += b["tb"]
            cur["n"] += 1
    if cur is not None and cur["n"] == per:
        out.append({k: cur[k] for k in ("t", "o", "h", "l", "c", "v", "tb")})
    return out


def synthetic(seed=1, days=700, price=100.0):
    """Serie sintetică (nu e piață!) pe 1h/4h/1d, pentru teste și rularea uscată fără rețea."""
    b15 = d2.synthetic_bars(days * 96, seed=seed, price=price, start_ms=1_700_000_000_000 // DAY_MS * DAY_MS)
    return {"1h": aggregate(b15, S.H), "4h": aggregate(b15, 4 * S.H), "1d": aggregate(b15, DAY_MS)}
