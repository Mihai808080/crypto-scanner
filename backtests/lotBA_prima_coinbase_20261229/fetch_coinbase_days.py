"""Lot BA: lumanari zilnice Coinbase Exchange XXX-USD (API public de cotatii, fara cheie), 2020-01 -> azi.
Ziua Coinbase = 00:00-24:00 UTC. Iesire: .cache/coinbase/days_XXX.json [[t_ms, o, h, l, c, volum_USD], ...] crescator.
Bias de supravietuire declarat (doar produse online azi)."""
import json, os, time, urllib.request
from datetime import datetime, timezone, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "coinbase"); os.makedirs(OUT, exist_ok=True)
API = "https://api.exchange.coinbase.com"
T0 = datetime(2020, 1, 1, tzinfo=timezone.utc)


def get(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
            time.sleep(0.2)
            return data
        except Exception:
            time.sleep(2.0 * (k + 1))
    raise RuntimeError("esec la " + url)


def days(pid):
    out = {}; end = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    empty = 0
    while end > T0:
        start = max(T0, end - timedelta(days=299))
        rows = get(f"{API}/products/{pid}/candles?granularity=86400&start={start:%Y-%m-%dT%H:%M:%SZ}&end={end:%Y-%m-%dT%H:%M:%SZ}")
        if not rows:
            empty += 1
            if empty >= 2: break
        for t, lo, hi, o, c, v in rows:
            out[t * 1000] = [t * 1000, o, hi, lo, c, v * c]
        end = start - timedelta(days=1)
    return [out[k] for k in sorted(out)]


if __name__ == "__main__":
    pr = [p["id"] for p in get(f"{API}/products") if p["quote_currency"] == "USD" and p.get("status") == "online"]
    for i, pid in enumerate(sorted(pr)):
        p = os.path.join(OUT, f"days_{pid[:-4]}.json")
        if os.path.exists(p): continue
        rows = days(pid)
        json.dump(rows, open(p, "w"))
        if i % 25 == 0: print(i, len(pr), pid, len(rows), flush=True)
    print("gata", len(pr))
