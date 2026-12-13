"""Date PB6: bare 4h (mirror Binance spot) + fallback MEXC + funding MEXC + paritate 30 de zile.

Reutilizează `backtests.pb2.data` / `backtests.pb3.data` fără modificări. Diferențe față de PB3–PB5:
doar bare 4h pentru semnale (M15 se descarcă DOAR pentru ultimele 30 de zile, pentru paritate) și
tăierea strictă a seriei la `end_ms` (bare cu t + 4h <= end_ms), ca perioada să fie exactă.
O singură încercare pe 403/451, fără retry agresiv (în pb2/pb3.data).
"""

from concurrent.futures import ThreadPoolExecutor
import os
import time

from backtests.pb2 import data as d2
from backtests.pb3 import data as d3
from backtests.pb3.data import (ACCESS_LOG, H4_MS, M15_MS, bars_hash, cached, months_back,  # noqa: F401
                                parity, synthetic_bars, aggregate_4h)

DAY_MS = 86_400_000
WARMUP_MS = 100 * DAY_MS  # ≈600 bare 4h (brief cere ≥220; EMA200 are astfel semința practic uitată)
PARITY_DAYS = 30


def load_symbol(sym, start_ms, end_ms, cache, now_ms):
    tag = f"{sym}_{start_ms}_{end_ms}"
    lo = start_ms - WARMUP_MS
    b4 = cached(os.path.join(cache, f"{tag}_4h.json"),
                lambda: list(d3.with_fallback(sym, "4h", lo, end_ms, now_ms)))
    fund = cached(os.path.join(cache, f"{sym}_funding_{end_ms}.json"), lambda: d2.fetch_mexc_funding(sym))
    p0 = end_ms - PARITY_DAYS * DAY_MS
    b15 = cached(os.path.join(cache, f"{sym}_bin15_{end_ms}.json"),
                 lambda: d2.fetch_binance(sym, "15m", p0, end_ms, now_ms))
    mx = cached(os.path.join(cache, f"{sym}_mexc15_{end_ms}.json"),
                lambda: {str(k): v for k, v in d2.fetch_mexc_closes(sym, p0, end_ms).items()})
    mx = {int(k): v for k, v in mx.items()}
    bars, src = b4
    bars = [b for b in bars if b["t"] + H4_MS <= end_ms]  # perioadă exactă: doar bare închise până la end_ms
    return {"b4": bars, "funding": fund, "src4": src}, parity([b for b in b15 if b["t"] + M15_MS <= end_ms], mx)


def load_real(symbols, start_ms, end_ms, cache):
    now = int(time.time() * 1000)
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(lambda s: load_symbol(s, start_ms, end_ms, cache, now), symbols))
    return {s: r[0] for s, r in zip(symbols, res)}, {s: r[1] for s, r in zip(symbols, res)}
