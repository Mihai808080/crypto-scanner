"""Descarca raportul put/call pe actiuni CBOE (fisierele zilnice publice cdn.cboe.com), 2019-10-01 .. 2026-12-30, in .cache/lotHE/pc.json."""
import json, os, sys, time, urllib.request
from datetime import date, timedelta
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ", ".cache", "lotHE", "pc.json")
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
d = date(2019, 10, 1)
while d <= date(2026, 12, 30):
    k = d.isoformat()
    if d.weekday() < 5 and k not in res:
        u = f"https://cdn.cboe.com/data/us/options/market_statistics/daily/{k}_daily_options"
        try:
            j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=30).read())
            r = {x["name"]: x["value"] for x in j.get("ratios", [])}
            res[k] = float(r["EQUITY PUT/CALL RATIO"]) if "EQUITY PUT/CALL RATIO" in r else None
        except urllib.error.HTTPError as e:
            res[k] = None if e.code in (403, 404) else res.get(k)
        except Exception as e:
            print(k, "eroare", e, flush=True); time.sleep(5); continue
        time.sleep(0.6)
        if len(res) % 100 == 0: json.dump(res, open(OUT, "w")); print(k, len(res), flush=True)
    d += timedelta(days=1)
json.dump(res, open(OUT, "w")); print("gata", len(res), sum(v is not None for v in res.values()))
