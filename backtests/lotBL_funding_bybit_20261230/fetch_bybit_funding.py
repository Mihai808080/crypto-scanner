"""Lot BL: istoricul de funding Bybit USDT perpetual (API public v5, fara cheie), acelasi simbol ca Binance.
Iesire: .cache/bybit/fund_SYM.json [[t_ms, rate], ...] crescator."""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
OUT = os.path.join(K.data.CACHE, "bybit"); os.makedirs(OUT, exist_ok=True)
T0 = 1577836800000


def get(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (k + 1))
    raise RuntimeError(url)


def one(sym):
    p = os.path.join(OUT, f"fund_{sym}.json")
    if os.path.exists(p): return sym, -1
    if not sym.isascii(): return sym, -2
    try:
        out, end = {}, 1796256000000
        for _ in range(200):
            d = get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&limit=200&endTime={end}")
            rows = (d.get("result") or {}).get("list") or []
            if not rows: break
            for r in rows: out[int(r["fundingRateTimestamp"])] = float(r["fundingRate"])
            first = min(int(r["fundingRateTimestamp"]) for r in rows)
            if len(rows) < 200 or first <= T0: break
            end = first - 1; time.sleep(0.15)
        json.dump([[t, out[t]] for t in sorted(out)], open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
        return sym, len(out)
    except Exception:
        return sym, -3


if __name__ == "__main__":
    syms = K.universe("A") + K.universe("B")
    with ThreadPoolExecutor(4) as ex:
        for i, (s, n) in enumerate(ex.map(one, syms)):
            if i % 100 == 0: print(i, len(syms), s, n, flush=True)
    print("gata", len(syms))
