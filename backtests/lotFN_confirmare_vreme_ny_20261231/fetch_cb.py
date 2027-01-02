"""Lot FN: lumanari orare spot Coinbase Exchange (API public, fara cheie), BTC-USD si ETH-USD, 2016-05-01 -> 2020-06-15.
Cache: backtests/perp_univ/.cache/lotFN/{BTC,ETH}.json = [[t_ms, open, high, low, close, vol], ...] sortat."""
import json, os, time, urllib.request
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); CD = os.path.join(HERE, "..", "perp_univ", ".cache", "lotFN"); os.makedirs(CD, exist_ok=True)
A = int(datetime(2016, 5, 1, tzinfo=timezone.utc).timestamp()); B = int(datetime(2020, 6, 15, tzinfo=timezone.utc).timestamp())
iso = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
for p in ("BTC", "ETH"):
    rows = {}; t = A
    while t < B:
        u = t + 300 * 3600
        url = f"https://api.exchange.coinbase.com/products/{p}-USD/candles?granularity=3600&start={iso(t)}&end={iso(min(u, B))}"
        for k in range(5):
            try:
                r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client/1.0"}), timeout=30)
                for x in json.load(r): rows[x[0] * 1000] = [x[0] * 1000, x[3], x[2], x[1], x[4], x[5]]
                break
            except Exception as e:
                time.sleep(3 + 5 * k)
        t = u; time.sleep(0.35)
    out = [rows[k] for k in sorted(rows)]
    json.dump(out, open(os.path.join(CD, p + ".json"), "w")); print(p, len(out), out[0][0], out[-1][0], flush=True)
