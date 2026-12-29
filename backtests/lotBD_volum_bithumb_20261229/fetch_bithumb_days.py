"""Lot BD: lumanari zilnice Bithumb KRW (API v1 public, compatibil Upbit, fara cheie), 2020-01 -> azi, doar pentru
monedele cu perpetua Binance in universul A + seif (serverul raspunde in ~1,7 s/cerere -> 6 fire paralele).
Ziua Bithumb incepe la 15:00 UTC (00:00 KST); t_ms = inceputul zilei. Iesire: .cache/bithumb/days_XXX.json
[[t_ms, open, high, low, close, valoare_tranzactionata_KRW], ...] crescator. Bias de supravietuire declarat."""
import json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "bithumb"); os.makedirs(OUT, exist_ok=True)
API = "https://api.bithumb.com/v1"
T_MIN = "2020-01-01T00:00:00"


def get(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(2.0 * (k + 1))
    raise RuntimeError("esec la " + url)


def days(market):
    out, to = {}, None
    for _ in range(40):
        rows = get(f"{API}/candles/days?market={market}&count=200" + (f"&to={to}" if to else ""))
        if not rows: break
        for r in rows:
            t = int(datetime.strptime(r["candle_date_time_utc"], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp() * 1000)
            out[t] = [t, r["opening_price"], r["high_price"], r["low_price"], r["trade_price"], r["candle_acc_trade_price"]]
        earliest = min(rows, key=lambda r: r["candle_date_time_utc"])["candle_date_time_utc"]
        if len(rows) < 200 or earliest < T_MIN: break
        to = earliest.replace("T", "%20")
    return [out[k] for k in sorted(out)]


def bases():
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    out = set()
    for r in u["A"] + u["B_seif"]:
        sym = r["symbol"] if isinstance(r, dict) else r
        cut = 7 if sym.startswith("1000000") else 4 if sym.startswith("1000") else 0
        out.add(r["base"] if isinstance(r, dict) else sym[:-4][cut:])
    return out


def one(m):
    p = os.path.join(OUT, f"days_{m[4:]}.json")
    if os.path.exists(p): return 0
    rows = days(m); json.dump(rows, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
    return 1


if __name__ == "__main__":
    want = bases()
    mk = [m["market"] for m in get(f"{API}/market/all?isDetails=false") if m["market"].startswith("KRW-") and m["market"][4:] in want]
    print("piete KRW cu perpetua Binance:", len(mk), flush=True)
    done = 0
    with ThreadPoolExecutor(6) as ex:
        for k in ex.map(one, mk):
            done += 1
            if done % 25 == 0: print(done, len(mk), flush=True)
    print("gata", len(mk))
