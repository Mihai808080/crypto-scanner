"""Lot EY: lichidarile zilnice long/short (USD) Coinalyze pentru toate perpetuele BTC si ETH de pe Binance (A), Bybit (6), OKX (3)
si Hyperliquid (H), insumate pe moneda. Cheia: variabila de utilizator COINALYZE_API_KEY (locala).
Iesire: .cache/lotEY/major.json = {"BTC": {zi_ms: [long, short]}, "ETH": ...} si lista simbolurilor folosite."""
import json, os, time, urllib.error, urllib.request, winreg
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotEY"); os.makedirs(OUT, exist_ok=True)
KEY = winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment"), "COINALYZE_API_KEY")[0]
def g(p):
    for k in range(8):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.coinalyze.net/v1/" + p, headers={"api_key": KEY, "User-Agent": "research-client"}), timeout=120))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(float(e.headers.get("Retry-After") or 30) + 2)
M = g("future-markets"); res = {}; used = {}
for coin in ("BTC", "ETH"):
    syms = [x["symbol"] for x in M if x.get("is_perpetual") and x["base_asset"] == coin and x["exchange"] in ("A", "6", "3", "H")]
    used[coin] = syms; agg = {}
    for i in range(0, len(syms), 5):
        for x in g("liquidation-history?symbols=" + ",".join(syms[i:i + 5]) + "&interval=daily&from=1546300800&to=1796083200&convert_to_usd=true"):
            for h in x["history"]:
                a = agg.setdefault(h["t"] * 1000, [0.0, 0.0]); a[0] += h["l"]; a[1] += h["s"]
        time.sleep(2.2)
    res[coin] = agg; print(coin, len(syms), len(agg), min(agg), flush=True)
json.dump(res, open(os.path.join(OUT, "major.json"), "w")); json.dump(used, open(os.path.join(OUT, "simboluri.json"), "w"), indent=1)
