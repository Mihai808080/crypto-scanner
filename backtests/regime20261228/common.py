"""Lot regim P3+P4 (2026-12-28): date si constante comune (copiate din backtests/lunar20261228/common.py, identice)."""
import math, os, sys, time
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO); os.chdir(REPO)
sys.path.insert(0, os.path.join(REPO, "backtests", "calendar20261228"))
import journal2  # noqa: F401
import backtest_calendar as bc  # faza lunii si V2 IDENTICE cu testul din 28 dec.
from backtests.search import data, hypotheses as H
from backtests.pb3 import data as d3
from backtests.pb3.data import cached

CACHE = os.path.join(REPO, "backtests/search/.cache")
SYMBOLS = H.SYMBOLS
END_MS = bc.END_MS
LOT6_START = data.window_start("1h", END_MS, H.BY_ID_LOT6["DCA-1H"]["months"])  # inceputul ferestrei lot 6 (vazuta)
P1_START = 1577836800000          # 2020-01-01 00:00 UTC
P1_FETCH_END = LOT6_START + 60 * 86400000  # bare dupa granita doar ca trade-urile sa se poata rezolva; cele care ies dupa granita se exclud
P2_START = 1502928000000          # 2017-08-17 00:00 UTC (primele bare daily Binance)
STEP = {"1h": 3600000, "4h": 14400000, "1d": 86400000}
WARM = {"1h": 800, "4h": 800}
SYN = bc.SYNODIC


def fetch(sym, tf, lo, hi):
    now = int(time.time() * 1000)
    def produce():
        bars, src = d3.with_fallback(sym, tf, lo, hi, now)
        return {"src": src, "rows": [[b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b["tb"]]
                                     for b in bars if b["t"] + STEP[tf] <= hi]}
    return cached(os.path.join(CACHE, f"lunar_{tf}_{sym}_{lo}_{hi}.json"), produce)


def p1_data():
    """{sym: (bars1h, bars4h, eval_start)}; eval_start = max(2020-01-01, prima bara 1h + 800, prima bara 4h + 800)."""
    out = {}
    for s in SYMBOLS:
        lo1 = P1_START - WARM["1h"] * STEP["1h"]; lo4 = P1_START - WARM["4h"] * STEP["4h"]
        b1 = fetch(s, "1h", lo1, P1_FETCH_END); b4 = fetch(s, "4h", lo4, P1_FETCH_END)
        if not b1["rows"] or not b4["rows"]:
            continue
        ev = max(P1_START, b1["rows"][0][0] + WARM["1h"] * STEP["1h"], b4["rows"][0][0] + WARM["4h"] * STEP["4h"])
        if ev >= LOT6_START:
            continue
        out[s] = (data.to_bars(b1["rows"]), data.to_bars(b4["rows"]), ev, b1["src"])
    return out


def p2_data():
    return {s: fetch(s, "1d", P2_START, END_MS) for s in SYMBOLS}


def new_moons(lo_ms, hi_ms):
    """Momentele de luna noua (formula medie, identica cu V2) in [lo, hi]."""
    k = math.floor(((lo_ms / 1000 - bc.REF_NEW) / 86400) / SYN)
    out = []
    while True:
        t = (bc.REF_NEW + k * SYN * 86400) * 1000
        if t > hi_ms:
            return out
        if t >= lo_ms:
            out.append(int(t))
        k += 1
