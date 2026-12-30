"""Descarca din API-ul gratuit CoinMetrics AdrBalCnt (numarul de adrese cu sold > 0) zilnic, pentru activele din lotul EJ
(potrivirea pe simbol si validarea pe pret de acolo: .cache/lotEJ/map.json + lotEJ/validare_pret.json < 5%).
Iesire: .cache/lotEM/holders.json = {simbol_binance: {zi_ms: adrese}}."""
import json, os, sys, time, urllib.error, urllib.request, urllib.parse
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
C = os.path.join(REPO, "backtests", "perp_univ", ".cache")
mp = json.load(open(os.path.join(C, "lotEJ", "map.json")))
ok = {s for s, v in json.load(open(os.path.join(REPO, "backtests", "lotEJ_mvrv_transversal_20261231", "validare_pret.json"))).items() if v is not None and v < 0.05}
g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=90))
out = {}
for a, s in sorted(mp.items()):
    if s not in ok: continue
    url = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?" + urllib.parse.urlencode(
        {"assets": a, "metrics": "AdrBalCnt", "frequency": "1d", "start_time": "2019-06-01", "end_time": "2026-11-30", "page_size": 10000, "pretty": "false"})
    rows = []
    while url:
        d = None
        for k in range(5):
            try: d = g(url); break
            except urllib.error.HTTPError as e:
                if e.code != 429 and 400 <= e.code < 500: break
                time.sleep(10 * (k + 1))
            except Exception: time.sleep(10 * (k + 1))
        if not d: break
        rows += d.get("data", []); url = d.get("next_page_url"); time.sleep(1.2)
    ser = {int(datetime.strptime(r["time"][:10], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000): float(r["AdrBalCnt"]) for r in rows if r.get("AdrBalCnt")}
    if ser and len(ser) > len(out.get(s, {})): out[s] = ser
    print(a, s, len(ser), flush=True)
json.dump(out, open(os.path.join(C, "lotEM", "holders.json"), "w")); print("TOT GATA", len(out), flush=True)
