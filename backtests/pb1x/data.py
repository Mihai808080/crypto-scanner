"""Date PB1X: bare M5 (mirror Binance spot, taker-buy real) + funding MEXC + paritate 30 de zile.

Reutilizează `backtests.pb2.data` (parsare bară, jurnal de acces, amprentă, paritate) fără modificări.
Diferențe față de PB3/PB6: interval 5m (descărcare proprie, aceeași logică ca `pb2.data.fetch_binance`),
cache comprimat (≈315k bare/simbol), fallback MEXC `Min5` DOAR dacă mirror-ul lipsește la începutul
perioadei; barele de fallback n-au taker-buy → CVD proxy declarat (vezi `cvd_proxy_fill`), marcat în `src`.
O singură încercare pe 403/451, fără retry agresiv (pb2/pb3.data).
"""

from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import os
import time

import requests

from backtests.pb2 import data as d2
from backtests.pb2.data import ACCESS_LOG, bars_hash, parity, synthetic_bars  # noqa: F401
from backtests.pb3.data import months_back  # noqa: F401

M5_MS = 5 * 60 * 1000
DAY_MS = 86_400_000
WARMUP_MS = 5 * DAY_MS        # încălzire pentru PDH/PDL + equal highs (nu se evaluează semnale în ea)
STEP_WARM_MS = 30 * DAY_MS    # primele 30 de zile: DOAR pentru ROUND_STEP (brief §3) — nu se evaluează în ele
PARITY_DAYS = 30
TOL_BARS = 2


def fetch_binance_5m(symbol, start_ms, end_ms, now_ms=None, session=None):
    """Bare M5 ÎNCHISE Binance spot în [start_ms, end_ms], paginat (1000/cerere); retry blând doar pe eroare/5xx."""
    sess = session or requests
    now_ms = now_ms or int(time.time() * 1000)
    out, cur = [], start_ms
    while cur <= end_ms:
        params = {"symbol": symbol, "interval": "5m", "startTime": cur, "endTime": end_ms, "limit": 1000}
        rows = None
        for attempt in range(3):
            try:
                r = sess.get(d2.BINANCE, params=params, timeout=30)
                if r.status_code == 200:
                    rows = r.json()
                    break
                d2._note("data-api.binance.vision", f"{symbol} 5m", r.status_code)
            except requests.RequestException as e:
                d2._note("data-api.binance.vision", f"{symbol} 5m", "exc", str(e)[:80])
            time.sleep(2 * (attempt + 1))
        if rows is None:
            raise RuntimeError(f"Binance mirror indisponibil pentru {symbol} 5m")
        if not rows:
            break
        out.extend(d2._bar(k) for k in rows)
        nxt = int(rows[-1][0]) + M5_MS
        if nxt <= cur:
            break
        cur = nxt
    seen, clean = set(), []
    for b in out:
        if b["t"] in seen or b["t"] + M5_MS > now_ms or b["t"] + M5_MS > end_ms:
            continue
        seen.add(b["t"])
        clean.append(b)
    clean.sort(key=lambda b: b["t"])
    return clean


def fetch_mexc_5m(symbol, start_ms, end_ms, now_ms=None, session=None):
    """Fallback: bare MEXC futures Min5 (fără taker-buy → tb=None). O singură încercare, gol + log la 403."""
    sess = session or requests
    sym = symbol[:-4] + "_USDT"
    now_ms = now_ms or int(time.time() * 1000)
    out, cur = [], start_ms
    while cur < end_ms:
        stop = min(end_ms, cur + 1900 * M5_MS)
        try:
            r = sess.get(d2.MEXC_KLINE.format(sym=sym),
                         params={"interval": "Min5", "start": cur // 1000, "end": stop // 1000}, timeout=20)
        except requests.RequestException as e:
            d2._note("contract.mexc.com", f"kline {sym} 5m", "exc", str(e)[:80])
            break
        if r.status_code != 200:
            d2._note("contract.mexc.com", f"kline {sym} 5m", r.status_code, "fallback: o singură încercare")
            break
        k = r.json().get("data") or {}
        for t, o, h, l, c, v in zip(k.get("time") or [], k.get("open") or [], k.get("high") or [],
                                    k.get("low") or [], k.get("close") or [], k.get("vol") or []):
            t = int(t) * 1000
            if t + M5_MS <= min(now_ms, end_ms):
                out.append({"t": t, "o": float(o), "h": float(h), "l": float(l),
                            "c": float(c), "v": float(v), "tb": None})
        cur = stop + M5_MS
    seen, clean = set(), []
    for b in sorted(out, key=lambda b: b["t"]):
        if b["t"] not in seen:
            seen.add(b["t"])
            clean.append(b)
    return clean


def with_fallback(symbol, lo_ms, end_ms, now_ms, fetch_primary=None, fetch_fallback=None):
    """(bare, src). Mirror-ul întâi; dacă seria începe târziu, completează înaintea ei din MEXC."""
    bars = (fetch_primary or fetch_binance_5m)(symbol, lo_ms, end_ms, now_ms)
    if bars and bars[0]["t"] <= lo_ms + TOL_BARS * M5_MS:
        return bars, "binance_spot"
    gap_end = (bars[0]["t"] - M5_MS) if bars else end_ms
    pre = (fetch_fallback or fetch_mexc_5m)(symbol, lo_ms, gap_end, now_ms)
    if not pre:
        return bars, "binance_spot" if bars else "indisponibil"
    return pre + bars, ("mexc_fallback" if not bars else "mexc_fallback+binance_spot")


def cvd_proxy_fill(bars):
    """Barele fără taker-buy (MEXC) primesc proxy-ul de range al lui `sfp.cvd_series` exprimat ca tb
    (tb = v·(c−l)/(h−l) ⇒ delta = 2·tb − v = ((c−l)−(h−c))/(h−l)·v, aceeași formulă ca ramura proxy din sfp).
    Întoarce numărul de bare completate; ele sunt DECLARATE în raport (nu se ascund)."""
    n = 0
    for b in bars:
        if b["tb"] is None:
            rng = (b["h"] - b["l"]) or 1
            b["tb"] = b["v"] * (b["c"] - b["l"]) / rng
            n += 1
    return n


def _save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wt") as f:
        json.dump(obj, f)


def _load(path):
    with gzip.open(path, "rt") as f:
        return json.load(f)


def cached_gz(path, producer):
    if os.path.exists(path):
        return _load(path)
    val = producer()
    _save(path, val)
    return val


def load_symbol(sym, start_ms, end_ms, cache, now_ms):
    lo = start_ms - WARMUP_MS
    tag = f"{sym}_{lo}_{end_ms}"
    packed = cached_gz(os.path.join(cache, f"{tag}_5m.json.gz"), lambda: _pack(*with_fallback(sym, lo, end_ms, now_ms)))
    bars = [{"t": r[0], "o": r[1], "h": r[2], "l": r[3], "c": r[4], "v": r[5], "tb": r[6]} for r in packed["rows"]]
    n_proxy = cvd_proxy_fill(bars)
    fund = d2.cached(os.path.join(cache, f"{sym}_funding_{end_ms}.json"), lambda: d2.fetch_mexc_funding(sym))
    p0 = end_ms - PARITY_DAYS * DAY_MS
    mx = d2.cached(os.path.join(cache, f"{sym}_mexc15_{end_ms}.json"),
                   lambda: {str(k): v for k, v in d2.fetch_mexc_closes(sym, p0, end_ms).items()})
    mx = {int(k): v for k, v in mx.items()}
    b15 = d2.cached(os.path.join(cache, f"{sym}_bin15_{end_ms}.json"),
                    lambda: d2.fetch_binance(sym, "15m", p0, end_ms, now_ms))
    b15 = [b for b in b15 if b["t"] + d2.M15_MS <= end_ms]
    return ({"b5": bars, "funding": fund, "src5": packed["src"], "cvd_proxy_bars": n_proxy},
            parity(b15, mx))


def _pack(bars, src):
    return {"src": src, "rows": [[b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b["tb"]] for b in bars]}


def load_real(symbols, start_ms, end_ms, cache):
    now = int(time.time() * 1000)
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(lambda s: load_symbol(s, start_ms, end_ms, cache, now), symbols))
    return {s: r[0] for s, r in zip(symbols, res)}, {s: r[1] for s, r in zip(symbols, res)}
