"""Date pentru backtestul PB2: bare M15/4h cu taker-buy real + funding MEXC.

Surse (brief §2):
- bare: mirror Binance spot (`data-api.binance.vision`) — singura sursă cu
  taker-buy real (câmpul 9), deci singura cu CVD real. MEXC futures kline
  se folosește doar pentru testul de paritate (nu are taker-buy);
- funding: istoric MEXC contract (`funding_rate/history`).

MEXC contract API poate da 403 (Akamai): o singură încercare, log, fallback
(fără retry agresiv). Binance futures (451) nu se folosește deloc.
Toate evenimentele de acces (403/451/erori) se adună în `ACCESS_LOG`, ca
raportul să le poată enumera (fapte verificate, nu presupuneri).
"""

import hashlib
import json
import logging
import os
import random
import time

import requests

log = logging.getLogger("pb2.data")

BINANCE = "https://data-api.binance.vision/api/v3/klines"
MEXC_KLINE = "https://contract.mexc.com/api/v1/contract/kline/{sym}"
MEXC_FUNDING = "https://contract.mexc.com/api/v1/contract/funding_rate/history"

M15_MS = 15 * 60 * 1000
H4_MS = 4 * 3600 * 1000
INTERVAL_MS = {"15m": M15_MS, "4h": H4_MS}

ACCESS_LOG = []  # [{host, what, status, note}]


def _note(host, what, status, note=""):
    ACCESS_LOG.append({"host": host, "what": what, "status": status, "note": note})


def _bar(k):
    return {"t": int(k[0]), "o": float(k[1]), "h": float(k[2]), "l": float(k[3]),
            "c": float(k[4]), "v": float(k[5]), "tb": float(k[9])}


def fetch_binance(symbol, interval, start_ms, end_ms, now_ms=None, session=None):
    """Bare ÎNCHISE Binance spot în [start_ms, end_ms], paginat (1000/cerere).

    Bara în formare (t + interval > acum) se elimină. Retry blând (3
    încercări) doar pe erori de rețea/5xx — mirror-ul nu are problema 403.
    """
    sess = session or requests
    step = INTERVAL_MS[interval]
    now_ms = now_ms or int(time.time() * 1000)
    out, cur = [], start_ms
    while cur <= end_ms:
        params = {"symbol": symbol, "interval": interval, "startTime": cur,
                  "endTime": end_ms, "limit": 1000}
        rows = None
        for attempt in range(3):
            try:
                r = sess.get(BINANCE, params=params, timeout=30)
                if r.status_code == 200:
                    rows = r.json()
                    break
                _note("data-api.binance.vision", f"{symbol} {interval}", r.status_code)
            except requests.RequestException as e:
                _note("data-api.binance.vision", f"{symbol} {interval}", "exc", str(e)[:80])
            time.sleep(2 * (attempt + 1))
        if rows is None:
            raise RuntimeError(f"Binance mirror indisponibil pentru {symbol} {interval}")
        if not rows:
            break
        out.extend(_bar(k) for k in rows)
        nxt = int(rows[-1][0]) + step
        if nxt <= cur:
            break
        cur = nxt
    seen, clean = set(), []
    for b in out:
        if b["t"] in seen or b["t"] + step > now_ms:
            continue
        seen.add(b["t"])
        clean.append(b)
    clean.sort(key=lambda b: b["t"])
    return clean


def fetch_mexc_funding(symbol, session=None):
    """Istoric funding MEXC: [{settleTime, fundingRate}] sau [] la eșec.

    O singură încercare per pagină; la 403 se loghează și se întoarce ce
    s-a strâns până atunci (apelantul marchează estimarea în raport).
    """
    sess = session or requests
    sym = symbol[:-4] + "_USDT"
    rows, page = [], 1
    while True:
        try:
            r = sess.get(MEXC_FUNDING, params={"symbol": sym, "page_num": page,
                                               "page_size": 1000}, timeout=20)
        except requests.RequestException as e:
            _note("contract.mexc.com", f"funding {sym}", "exc", str(e)[:80])
            break
        if r.status_code != 200:
            _note("contract.mexc.com", f"funding {sym}", r.status_code,
                  "o singură încercare, fără retry")
            break
        data = (r.json().get("data") or {})
        batch = data.get("resultList") or []
        rows.extend({"settleTime": int(x["settleTime"]), "fundingRate": float(x["fundingRate"])}
                    for x in batch)
        if page >= int(data.get("totalPage") or 1) or not batch:
            break
        page += 1
    rows.sort(key=lambda x: x["settleTime"])
    return rows


def fetch_mexc_closes(symbol, start_ms, end_ms, session=None):
    """Close-uri M15 MEXC futures {t_ms: close} pentru testul de paritate."""
    sess = session or requests
    sym = symbol[:-4] + "_USDT"
    out, cur = {}, start_ms
    while cur < end_ms:
        stop = min(end_ms, cur + 1900 * M15_MS)
        try:
            r = sess.get(MEXC_KLINE.format(sym=sym),
                         params={"interval": "Min15", "start": cur // 1000, "end": stop // 1000},
                         timeout=20)
        except requests.RequestException as e:
            _note("contract.mexc.com", f"kline {sym}", "exc", str(e)[:80])
            return out
        if r.status_code != 200:
            _note("contract.mexc.com", f"kline {sym}", r.status_code,
                  "o singură încercare, fără retry")
            return out
        d = r.json().get("data") or {}
        for t, c in zip(d.get("time") or [], d.get("close") or []):
            out[int(t) * 1000] = float(c)
        cur = stop + M15_MS
    return out


def parity(binance_bars, mexc_closes):
    """Diferența de close spot-vs-perp în puncte de bază: {n, median, p95, max}."""
    diffs = sorted(abs(b["c"] - mexc_closes[b["t"]]) / b["c"] * 1e4
                   for b in binance_bars if b["t"] in mexc_closes)
    if not diffs:
        return {"n": 0, "median_bps": None, "p95_bps": None, "max_bps": None}
    return {"n": len(diffs), "median_bps": diffs[len(diffs) // 2],
            "p95_bps": diffs[int(0.95 * (len(diffs) - 1))], "max_bps": diffs[-1]}


def bars_hash(bars):
    """sha256 scurt al seriei (reproducibilitate: raportul scrie amprenta datelor)."""
    h = hashlib.sha256()
    for b in bars:
        h.update(f"{b['t']}|{b['o']}|{b['h']}|{b['l']}|{b['c']}|{b['v']}|{b['tb']}\n".encode())
    return h.hexdigest()[:16]


def cached(path, producer):
    """Cache JSON simplu pe disc; `producer()` rulează doar când lipsește."""
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    val = producer()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(val, f)
    return val


def aggregate_4h(bars15):
    """4h din M15 (doar pentru date sintetice/teste): doar ferestre complete."""
    out, cur = [], None
    for b in bars15:
        slot = b["t"] // H4_MS * H4_MS
        if cur is None or cur["t"] != slot:
            if cur is not None and cur["n"] == 16:
                out.append({k: cur[k] for k in ("t", "o", "h", "l", "c", "v", "tb")})
            cur = {"t": slot, "o": b["o"], "h": b["h"], "l": b["l"], "c": b["c"],
                   "v": b["v"], "tb": b["tb"], "n": 1}
        else:
            cur["h"] = max(cur["h"], b["h"])
            cur["l"] = min(cur["l"], b["l"])
            cur["c"] = b["c"]
            cur["v"] += b["v"]
            cur["tb"] += b["tb"]
            cur["n"] += 1
    if cur is not None and cur["n"] == 16:
        out.append({k: cur[k] for k in ("t", "o", "h", "l", "c", "v", "tb")})
    return out


def synthetic_bars(n_bars, seed=1, start_ms=1_700_000_000_000 // M15_MS * M15_MS,
                   price=100.0):
    """Serie M15 sintetică deterministă (regimuri alternante) pentru teste/dry-run.

    NU e o piață: servește doar la rularea entrypoint-ului fără rețea și la
    testele de trunchiere. Drift schimbat la ~500 de bare.
    """
    rnd = random.Random(seed)
    bars, p, drift = [], price, 0.0
    for i in range(n_bars):
        if i % 500 == 0:
            drift = rnd.choice([-0.0006, 0.0, 0.0006, 0.0010])
        o = p
        move = drift + rnd.gauss(0, 0.0035)
        c = max(o * (1 + move), 0.01)
        h = max(o, c) * (1 + abs(rnd.gauss(0, 0.0015)))
        l = min(o, c) * (1 - abs(rnd.gauss(0, 0.0015)))
        v = 100 + rnd.random() * 50
        tb = v * min(max(0.5 + (c - o) / o * 40 + rnd.gauss(0, 0.05), 0.05), 0.95)
        bars.append({"t": start_ms + i * M15_MS, "o": o, "h": h, "l": l, "c": c,
                     "v": v, "tb": tb})
        p = c
    return bars
