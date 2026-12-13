"""Date PB3: bare M15/4h (mirror Binance spot, taker-buy real) + fallback MEXC + funding MEXC.

Reutilizează `backtests.pb2.data` (descărcare, cache, paritate, amprentă) fără
a-l modifica. Adaugă doar fallback-ul MEXC kline (brief §2): folosit DOAR dacă
mirror-ul nu acoperă începutul perioadei pentru un simbol; barele MEXC au
tb=None (CVD marcat lipsă, nu inventat). O singură încercare, fără retry.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import os
import time

import requests

from backtests.pb2 import data as d2
from backtests.pb2.data import (ACCESS_LOG, H4_MS, M15_MS, aggregate_4h, bars_hash, cached,  # noqa: F401
                                parity, synthetic_bars)

MEXC_IV = {"15m": ("Min15", M15_MS), "4h": ("Hour4", H4_MS)}
TOL_BARS = 2  # toleranță la începutul seriei înainte de a declara „lipsă”


def months_back(end_ms, months):
    """Data de acum `months` luni calendaristice (UTC, la miezul nopții)."""
    e = datetime.fromtimestamp(end_ms / 1000, tz=timezone.utc)
    y, m = divmod(e.year * 12 + (e.month - 1) - months, 12)
    return int(e.replace(year=y, month=m + 1, day=min(e.day, 28)).timestamp() * 1000)


def fetch_mexc_klines(symbol, interval, start_ms, end_ms, now_ms=None, session=None):
    """Bare MEXC futures închise (tb=None). Gol + log la 403/eroare (o singură încercare)."""
    sess = session or requests
    code, step = MEXC_IV[interval]
    sym = symbol[:-4] + "_USDT"
    now_ms = now_ms or int(time.time() * 1000)
    out, cur = [], start_ms
    while cur < end_ms:
        stop = min(end_ms, cur + 1900 * step)
        try:
            r = sess.get(d2.MEXC_KLINE.format(sym=sym),
                         params={"interval": code, "start": cur // 1000, "end": stop // 1000}, timeout=20)
        except requests.RequestException as e:
            d2._note("contract.mexc.com", f"kline {sym} {interval}", "exc", str(e)[:80])
            break
        if r.status_code != 200:
            d2._note("contract.mexc.com", f"kline {sym} {interval}", r.status_code,
                     "fallback: o singură încercare, fără retry")
            break
        k = r.json().get("data") or {}
        for t, o, h, l, c, v in zip(k.get("time") or [], k.get("open") or [], k.get("high") or [],
                                    k.get("low") or [], k.get("close") or [], k.get("vol") or []):
            t = int(t) * 1000
            if t + step <= now_ms:
                out.append({"t": t, "o": float(o), "h": float(h), "l": float(l),
                            "c": float(c), "v": float(v), "tb": None})
        cur = stop + step
    seen, clean = set(), []
    for b in sorted(out, key=lambda b: b["t"]):
        if b["t"] not in seen:
            seen.add(b["t"])
            clean.append(b)
    return clean


def with_fallback(symbol, interval, start_ms, end_ms, now_ms, fetch_primary=None, fetch_fallback=None):
    """(bare, src). Mirror-ul întâi; dacă seria începe târziu, completează înaintea ei din MEXC."""
    step = MEXC_IV[interval][1]
    fp = fetch_primary or d2.fetch_binance
    ff = fetch_fallback or fetch_mexc_klines
    bars = fp(symbol, interval, start_ms, end_ms, now_ms)
    if bars and bars[0]["t"] <= start_ms + TOL_BARS * step:
        return bars, "binance_spot"
    gap_end = (bars[0]["t"] - step) if bars else end_ms
    pre = ff(symbol, interval, start_ms, gap_end, now_ms)
    if not pre:
        return bars, "binance_spot" if bars else "indisponibil"
    return pre + bars, ("mexc_fallback" if not bars else "mexc_fallback+binance_spot")


def load_symbol(sym, start_ms, warmup_ms, end_ms, cache, now_ms):
    tag = f"{sym}_{start_ms}_{end_ms}"
    lo = start_ms - warmup_ms
    b15 = cached(os.path.join(cache, f"{tag}_15m.json"), lambda: list(with_fallback(sym, "15m", lo, end_ms, now_ms)))
    b4 = cached(os.path.join(cache, f"{tag}_4h.json"), lambda: list(with_fallback(sym, "4h", lo, end_ms, now_ms)))
    fund = cached(os.path.join(cache, f"{sym}_funding_{end_ms}.json"), lambda: d2.fetch_mexc_funding(sym))
    mx = cached(os.path.join(cache, f"{sym}_mexc15_{end_ms}.json"),
                lambda: {str(k): v for k, v in d2.fetch_mexc_closes(sym, end_ms - 30 * 86_400_000, end_ms).items()})
    mx = {int(k): v for k, v in mx.items()}
    (bars15, src15), (bars4, src4) = b15, b4
    recent = [b for b in bars15 if b["t"] >= end_ms - 30 * 86_400_000]
    return {"b15": bars15, "b4": bars4, "funding": fund, "src15": src15, "src4": src4}, parity(recent, mx)


def load_real(symbols, start_ms, warmup_ms, end_ms, cache):
    now = int(time.time() * 1000)
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(lambda s: load_symbol(s, start_ms, warmup_ms, end_ms, cache, now), symbols))
    return {s: r[0] for s, r in zip(symbols, res)}, {s: r[1] for s, r in zip(symbols, res)}
