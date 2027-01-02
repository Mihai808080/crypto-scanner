"""AdrActCnt zilnic din Coin Metrics Community API (public, fara cheie) pentru lista fixa a lotului BV."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotBV"); os.makedirs(OUT, exist_ok=True)
ASSETS = ("1inch aave ada algo alpha ant avaxc bal bat bch bnb comp crv dash dgb doge dot eos etc flow_native ftt icp knc "
          "ldo link lpt lrc_eth ltc mana matic_eth mkr neo omg perp pol_eth qnt ren snx srm sushi trx uma uni xem xlm xrp "
          "xtz yfi zec zrx shib_eth").split()
rows = []
for i in range(0, len(ASSETS), 10):
    url = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=" + ",".join(ASSETS[i:i + 10]) +
           "&metrics=AdrActCnt&frequency=1d&start_time=2019-06-01&end_time=2026-11-30&page_size=10000")
    while url:
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=90))
        rows += d["data"]; url = d.get("next_page_url")
json.dump(rows, open(os.path.join(OUT, "adr.json"), "w"))
cnt = {}
for r in rows: cnt[r["asset"]] = cnt.get(r["asset"], 0) + 1
print(len(rows), cnt)
