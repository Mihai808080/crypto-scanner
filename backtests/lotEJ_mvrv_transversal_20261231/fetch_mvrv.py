"""Descarca din API-ul gratuit CoinMetrics (community-api.coinmetrics.io) CapMVRVCur si PriceUSD zilnic pentru activele care au
perpetua in universul CS (A + B). Iesire: .cache/lotEJ/mvrv.json = {simbol_binance: {zi_ms: [mvrv, pret_usd]}} si map.json.
Potrivirea activ -> simbol se valideaza pe pret in lotej.py (mediana |ln(pret CM / pret Binance)| < 5%)."""
import json, os, sys, time, urllib.error, urllib.request, urllib.parse
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
C = os.path.join(REPO, "backtests", "perp_univ", ".cache"); OUT = os.path.join(C, "lotEJ"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "research-client"}
g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90))
cat = g("https://community-api.coinmetrics.io/v4/catalog-all/asset-metrics?metrics=CapMVRVCur&pretty=false")["data"][0]["frequencies"]
assets = [f for f in cat if f["frequency"] == "1d"][0]["assets"]
jobs = json.load(open(os.path.join(C, "lotCS", "jobs.json"))); base = {}
for s in jobs:
    b = s[:-4]
    for p in ("1000000", "1000"):
        if b.startswith(p): b = b[len(p):]
    base[b.lower()] = s
skip = ("usd", "dai", "eur", "weth", "steth", "x_eth", "btc_")
mp = {a: base[a.split("_")[0]] for a in assets if a.split("_")[0] in base and not any(k in a for k in skip)}
json.dump(mp, open(os.path.join(OUT, "map.json"), "w"), indent=1); print("active", len(mp), flush=True)
out = {}
for a, s in sorted(mp.items()):
    url = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?" + urllib.parse.urlencode(
        {"assets": a, "metrics": "CapMVRVCur,PriceUSD", "frequency": "1d", "start_time": "2019-06-01", "end_time": "2026-11-30",
         "page_size": 10000, "pretty": "false"}))
    rows = []
    while url:
        d = None
        for k in range(5):
            try: d = g(url); break
            except urllib.error.HTTPError as e:
                if e.code != 429 and 400 <= e.code < 500: break      # activ indisponibil gratuit: fara reincercari
                time.sleep(10 * (k + 1))
            except Exception: time.sleep(10 * (k + 1))
        if not d: break
        rows += d.get("data", []); url = d.get("next_page_url"); time.sleep(1.2)
    ser = {}
    for r in rows:
        if r.get("CapMVRVCur") and r.get("PriceUSD"):
            t = int(datetime.strptime(r["time"][:10], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
            ser[t] = [float(r["CapMVRVCur"]), float(r["PriceUSD"])]
    if ser and len(ser) > len(out.get(s, {})): out[s] = ser
    print(a, s, len(ser), flush=True)
json.dump(out, open(os.path.join(OUT, "mvrv.json"), "w")); print("TOT GATA", len(out), flush=True)
