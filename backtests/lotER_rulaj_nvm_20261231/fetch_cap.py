"""Descarca din API-ul gratuit CoinMetrics (community) CapMrktCurUSD si AdrActCnt zilnic pentru cele 37 de active validate
pe pret in lotul EJ (validare_pret.json < 5%). (TxTfrValAdjUSD, necesar pentru NVT, da 403 pe API-ul gratuit.)
Iesire: .cache/lotER/cap.json = {simbol_binance: {zi_ms: [cap_usd, adrese_active]}} (adrese_active poate fi null)."""
import json, os, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
C = os.path.join(REPO, "backtests", "perp_univ", ".cache")
g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=90))
mp = json.load(open(os.path.join(C, "lotEJ", "map.json")))
ok = json.load(open(os.path.join(REPO, "backtests", "lotEJ_mvrv_transversal_20261231", "validare_pret.json")))
out = {}
for a, s in sorted(mp.items()):
    if ok.get(s) is None or ok[s] >= 0.05: continue
    url = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?" + urllib.parse.urlencode(
        {"assets": a, "metrics": "CapMrktCurUSD,AdrActCnt", "frequency": "1d", "start_time": "2019-06-01",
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
        if r.get("CapMrktCurUSD"):
            t = int(datetime.strptime(r["time"][:10], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
            ser[t] = [float(r["CapMrktCurUSD"]), float(r["AdrActCnt"]) if r.get("AdrActCnt") else None]
    out[s] = ser; print(a, s, len(ser), sum(1 for v in ser.values() if v[1]), flush=True)
json.dump(out, open(os.path.join(C, "lotER", "cap.json"), "w"))
print("active cu date", sum(1 for v in out.values() if len(v) > 365))
