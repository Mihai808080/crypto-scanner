"""Descarca din API-ul gratuit CoinMetrics (community) CapMrktCurUSD si PriceUSD zilnic pentru activele din catalogul CapMrktCurUSD
care au perpetua in universul CS (A + B; majorele sunt deja excluse acolo). Potrivirea pe simbol e in .cache/lotES/map.json
(aceeasi regula ca EJ); validarea pe pret se face in lotes.py. Iesire: .cache/lotES/cap.json = {activ: {zi_ms: [cap, pret]}}."""
import json, os, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
C = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotES")
g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=90))
mp = json.load(open(os.path.join(C, "map.json"))); out = {}
for a in sorted(mp):
    url = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?" + urllib.parse.urlencode(
        {"assets": a, "metrics": "CapMrktCurUSD,PriceUSD", "frequency": "1d", "start_time": "2019-06-01",
         "end_time": "2026-11-30", "page_size": 10000, "pretty": "false", "ignore_unsupported_errors": "true"})
    rows = []
    while url:
        d = None
        for k in range(5):
            try: d = g(url); break
            except urllib.error.HTTPError as e:
                if e.code != 429 and 400 <= e.code < 500: print(a, "HTTP", e.code, flush=True); break
                time.sleep(10 * (k + 1))
            except Exception: time.sleep(10 * (k + 1))
        if not d: break
        rows += d.get("data", []); url = d.get("next_page_url"); time.sleep(1.2)
    ser = {}
    for r in rows:
        if r.get("CapMrktCurUSD") and r.get("PriceUSD"):
            t = int(datetime.strptime(r["time"][:10], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
            ser[t] = [float(r["CapMrktCurUSD"]), float(r["PriceUSD"])]
    out[a] = ser; print(a, mp[a], len(ser), flush=True)
json.dump(out, open(os.path.join(C, "cap.json"), "w"))
print("active cu date", sum(1 for v in out.values() if len(v) > 100))
