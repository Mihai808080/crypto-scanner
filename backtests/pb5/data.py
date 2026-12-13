"""Date PB5: funding real MEXC (semnal + taxare), perioadă ancorată la acoperire, sondă OI.

Bare: reutilizează `backtests.pb3.data` (mirror Binance spot + fallback MEXC) fără modificări.

Perioada (brief §2): start = primul settle real + 540 de settle-uri de încălzire; end = data
rulării (început de zi UTC, înghețat în PB5-mde.json). Un simbol e ELIGIBIL pentru varianta
principală dacă istoricul real are >= 540 + 1080 settle-uri; „12 luni de evaluare” = 360 de zile
= 1080 settle-uri de 8h (luni de 30 de zile, ca „180 de zile × 3/zi” din brief). Interpretare
scrisă înainte de rezultate; funding-ul nu se estimează niciodată.

Sonda OI (varianta (a)): o singură încercare per simbol per sursă, fără retry, loghează 403/451.
Poarta din brief: acoperire >= 80% din zilele perioadei pentru >= 8 simboluri.
"""

import os
import time

import requests

from backtests.pb2 import data as d2
from backtests.pb2.data import ACCESS_LOG, cached  # noqa: F401
from backtests.pb3 import data as d3

WARMUP_SETTLES = 540
EVAL_SETTLES = 1080
SETTLE_MS = 8 * 3600 * 1000
DAY_MS = 86_400_000
BINANCE_OI = "https://fapi.binance.com/futures/data/openInterestHist"
MEXC_TICKER = "https://contract.mexc.com/api/v1/contract/ticker"
OI_MIN_COVERAGE = 0.80
OI_MIN_SYMBOLS = 8


def load_funding(symbols, end_ms, cache):
    """{sym: istoric real complet} — cache pe end_ms (aceeași cheie ca `backtests.pb3.data`)."""
    return {s: cached(os.path.join(cache, f"{s}_funding_{end_ms}.json"), lambda s=s: d2.fetch_mexc_funding(s))
            for s in symbols}


def plan_period(funding, end_ms, warmup=WARMUP_SETTLES, eval_settles=EVAL_SETTLES):
    """Per simbol: {n_real, first_ts, last_ts, start_ms, eligible, reason, eval_days, n_eval}.

    start_ms = al (warmup+1)-lea settle (primul settle real + `warmup` settle-uri). Eligibil dacă
    n_real >= warmup + eval_settles. Funding-ul folosit = settle-urile <= end_ms.
    """
    out = {}
    for sym, rows in funding.items():
        n = len(rows)
        info = {"n_real": n, "first_ts": rows[0]["settleTime"] if rows else None,
                "last_ts": rows[-1]["settleTime"] if rows else None, "start_ms": None, "eligible": False,
                "reason": None, "eval_days": None, "n_eval": 0}
        if n >= warmup + eval_settles:
            info["start_ms"] = rows[warmup]["settleTime"]
            info["eligible"] = True
            info["eval_days"] = (end_ms - info["start_ms"]) / DAY_MS
            info["n_eval"] = sum(1 for r in rows[warmup:] if r["settleTime"] <= end_ms)
        else:
            info["reason"] = f"{n} settle-uri reale < {warmup + eval_settles} (540 încălzire + 12 luni evaluare)"
        out[sym] = info
    return out


def trim_funding(rows, end_ms):
    return [r for r in rows if r["settleTime"] <= end_ms]


def oi_probe(symbols, start_ms, end_ms, session=None):
    """Acoperirea istorică OI măsurată, o singură încercare per simbol per sursă.

    Întoarce {sym: {binance_days, binance_status, mexc_status, mexc_snapshot_only, coverage}}.
    `coverage` = zile OI istorice distincte în perioadă / zilele perioadei. MEXC ticker dă doar
    snapshot-ul curent (holdVol), nu istoric ⇒ 0 zile istorice. Fără proxy-uri/estimări.
    """
    sess = session or requests
    days = max(1, round((end_ms - start_ms) / DAY_MS))
    out = {}
    for s in symbols:
        rec = {"binance_days": 0, "binance_status": None, "mexc_status": None, "mexc_snapshot_only": None,
               "coverage": 0.0}
        try:
            r = sess.get(BINANCE_OI, params={"symbol": s, "period": "1d", "limit": 500,
                                             "startTime": start_ms, "endTime": end_ms}, timeout=15)
            rec["binance_status"] = r.status_code
            if r.status_code == 200:
                ds = {int(x["timestamp"]) // DAY_MS for x in r.json()
                      if start_ms <= int(x["timestamp"]) <= end_ms}
                rec["binance_days"] = len(ds)
            else:
                d2._note("fapi.binance.com", f"OI hist {s}", r.status_code, "o singură încercare, fără retry")
        except requests.RequestException as e:
            rec["binance_status"] = "exc"
            d2._note("fapi.binance.com", f"OI hist {s}", "exc", str(e)[:80])
        try:
            r = sess.get(MEXC_TICKER, params={"symbol": s[:-4] + "_USDT"}, timeout=15)
            rec["mexc_status"] = r.status_code
            rec["mexc_snapshot_only"] = r.status_code == 200 and "holdVol" in ((r.json() or {}).get("data") or {})
            if r.status_code != 200:
                d2._note("contract.mexc.com", f"ticker {s}", r.status_code, "o singură încercare, fără retry")
        except (requests.RequestException, ValueError) as e:
            rec["mexc_status"] = "exc"
            d2._note("contract.mexc.com", f"ticker {s}", "exc", str(e)[:80])
        rec["coverage"] = min(1.0, rec["binance_days"] / days)
        out[s] = rec
    return out


def oi_gate(probe):
    """(trece?, n_simboluri_cu_acoperire>=80%). Brief §2: >= 8 simboluri."""
    n = sum(1 for r in probe.values() if r["coverage"] >= OI_MIN_COVERAGE)
    return n >= OI_MIN_SYMBOLS, n


def load_bars(symbols, start_ms, warmup_ms, end_ms, cache):
    """({sym: {b15, b4, funding (real complet), src15, src4}}, paritate) — via `backtests.pb3.data`.

    Funding-ul e citat din cache-ul creat de `load_funding` (aceeași cheie)."""
    return d3.load_real(symbols, start_ms, warmup_ms, end_ms, cache)
