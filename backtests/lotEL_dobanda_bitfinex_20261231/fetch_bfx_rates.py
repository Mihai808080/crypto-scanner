"""Descarca din API-ul public Bitfinex lumanarile zilnice ale ratei de imprumut agregate (perioade 2-30 de zile) pentru fUSD si fBTC:
candles/trade:1D:f<X>:a30:p2:p30/hist (limit 10000, crescator). Iesire: .cache/lotEL/<x>.json = [[mts, open, close, high, low, volum]]."""
import json, os, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotEL")
for x in ("USD", "BTC"):
    u = f"https://api-pub.bitfinex.com/v2/candles/trade:1D:f{x}:a30:p2:p30/hist?limit=10000&sort=1"
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=60))
    json.dump(d, open(os.path.join(OUT, x.lower() + ".json"), "w")); print(x, len(d), d[0][0], d[-1][0]); time.sleep(5)
