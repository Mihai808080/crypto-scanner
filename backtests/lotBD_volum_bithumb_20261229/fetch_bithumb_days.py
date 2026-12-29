"""Lot BD: lumanari zilnice Bithumb KRW (API v1 public, compatibil Upbit) (API public de cotatii, fara cheie), toata istoria, pentru prima idiosincratica.
Ziua Bithumb incepe la 15:00 UTC (00:00 KST); t_ms = inceputul zilei. Iesire: .cache/upbit/days_XXX.json
[[t_ms, open, high, low, close, valoare_tranzactionata_KRW], ...] crescator. Bias de supravietuire declarat (doar piete active)."""
import json, os, time, urllib.request
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "bithumb"); os.makedirs(OUT, exist_ok=True)
API = "https://api.bithumb.com/v1"


def get(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            time.sleep(0.15)
            return data
        except Exception:
            time.sleep(1.5 * (k + 1))
    raise RuntimeError("esec la " + url)


def days(market):
    out, to = {}, None
    for _ in range(60):
        rows = get(f"{API}/candles/days?market={market}&count=200" + (f"&to={to}" if to else ""))
        if not rows: break
        for r in rows:
            t = int(datetime.strptime(r["candle_date_time_utc"], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp() * 1000)
            out[t] = [t, r["opening_price"], r["high_price"], r["low_price"], r["trade_price"], r["candle_acc_trade_price"]]
        if len(rows) < 200: break
        to = min(rows, key=lambda r: r["candle_date_time_utc"])["candle_date_time_utc"].replace("T", "%20")
    return [out[k] for k in sorted(out)]


if __name__ == "__main__":
    mk = [m["market"] for m in get(f"{API}/market/all?isDetails=false") if m["market"].startswith("KRW-")]
    for i, m in enumerate(mk):
        p = os.path.join(OUT, f"days_{m[4:]}.json")
        if os.path.exists(p): continue
        rows = days(m)
        json.dump(rows, open(p, "w"))
        if i % 25 == 0: print(i, len(mk), m, len(rows), flush=True)
    print("gata", len(mk))
