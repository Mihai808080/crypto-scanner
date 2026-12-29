"""Lot BI: lumanari zilnice Bybit USDT perpetual (API public v5, fara cheie) pentru simbolurile din universul A + seif.
Ziua Bybit = 00:00-24:00 UTC. Iesire: .cache/bybit/days_SYM.json [[t_ms, o, h, l, c, turnover_USDT], ...] crescator."""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
OUT = os.path.join(K.data.CACHE, "bybit"); os.makedirs(OUT, exist_ok=True)
T0 = 1577836800000  # 2020-01-01


def get(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(2 * (k + 1))
    raise RuntimeError(url)


def one(sym):
    p = os.path.join(OUT, f"days_{sym}.json")
    if os.path.exists(p): return sym, -1
    if not sym.isascii(): return sym, -2
    try:
        return _one(sym, p)
    except Exception:
        return sym, -3


def _one(sym, p):
    out, end = {}, 1796256000000   # 2026-12-03
    for _ in range(10):
        d = get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={sym}&interval=D&limit=1000&end={end}")
        rows = (d.get("result") or {}).get("list") or []
        if not rows: break
        for r in rows: out[int(r[0])] = [int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[6])]
        first = min(int(r[0]) for r in rows)
        if len(rows) < 1000 or first <= T0: break
        end = first - 1; time.sleep(0.1)
    rows = [out[k] for k in sorted(out)]
    json.dump(rows, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
    return sym, len(rows)


if __name__ == "__main__":
    syms = K.universe("A") + K.universe("B")
    with ThreadPoolExecutor(4) as ex:
        for i, (s, n) in enumerate(ex.map(one, syms)):
            if i % 100 == 0: print(i, len(syms), s, n, flush=True)
    print("gata", len(syms))
