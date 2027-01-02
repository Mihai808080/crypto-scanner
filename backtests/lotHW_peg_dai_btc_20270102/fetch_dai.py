"""Descarca lumanari 1h DAI-USD de pe Coinbase Exchange API public (fara cheie), 300 de ore pe cerere."""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone
OUT = sys.argv[1]; PROD = sys.argv[2] if len(sys.argv) > 2 else "DAI-USD"
UA = {"User-Agent": "research-client/1.0"}
t0 = int(datetime(2019, 6, 1, tzinfo=timezone.utc).timestamp()); t1 = int(datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp())
rows = {}; t = t0; step = 300 * 3600; empty = 0
while t < t1:
    e = min(t + step, t1)
    url = f"https://api.exchange.coinbase.com/products/{PROD}/candles?granularity=3600&start={datetime.fromtimestamp(t, timezone.utc).isoformat()}&end={datetime.fromtimestamp(e, timezone.utc).isoformat()}"
    for k in range(5):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)); break
        except Exception as x:
            print("retry", k, x, flush=True); time.sleep(3 * (k + 1))
    else: raise SystemExit("esec " + url)
    for r in d: rows[r[0]] = r  # [time, low, high, open, close, volume]
    t = e; time.sleep(0.35)
    if len(rows) and t % (step * 20) < step: print(datetime.fromtimestamp(t, timezone.utc).date(), len(rows), flush=True)
json.dump(sorted(rows.values()), open(OUT, "w"))
print("gata", len(rows), datetime.fromtimestamp(min(rows), timezone.utc), datetime.fromtimestamp(max(rows), timezone.utc))
