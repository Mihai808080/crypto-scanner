"""Descarca FlowInExNtv, FlowOutExNtv, SplyExNtv zilnic pentru btc si eth din Coin Metrics Community API (public, fara cheie)."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotBX"); os.makedirs(OUT, exist_ok=True)
URL = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc,eth"
       "&metrics=FlowInExNtv,FlowOutExNtv,SplyExNtv&frequency=1d&start_time=2019-06-01&end_time=2026-11-30&page_size=10000")
rows, url = [], URL
while url:
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60))
    rows += d["data"]; url = d.get("next_page_url")
json.dump(rows, open(os.path.join(OUT, "flows.json"), "w"))
for a in ("btc", "eth"):
    s = [r for r in rows if r["asset"] == a]
    print(a, len(s), s[0]["time"][:10], s[-1]["time"][:10],
          sum(1 for r in s if r.get("FlowInExNtv") and r.get("FlowOutExNtv") and r.get("SplyExNtv")))
