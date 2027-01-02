"""Oferta zilnica USDT si USDC din DeFiLlama Stablecoins API (public)."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotBW"); os.makedirs(OUT, exist_ok=True)
res = {}
for name, sid in (("usdt", 1), ("usdc", 2)):
    d = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://stablecoins.llama.fi/stablecoincharts/all?stablecoin={sid}", headers={"User-Agent": "research-client"}), timeout=90))
    res[name] = {int(r["date"]) * 1000: r["totalCirculating"]["peggedUSD"] for r in d if r.get("totalCirculating", {}).get("peggedUSD")}
    print(name, len(res[name]), min(res[name]), max(res[name]))
json.dump(res, open(os.path.join(OUT, "stable.json"), "w"))
