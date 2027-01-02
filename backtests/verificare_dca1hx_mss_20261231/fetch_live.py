"""Descarca 1h klines + funding Binance USDT-M (API public) pentru cele 38 de monede DCA1HX, ~1500 de ore inapoi."""
import json, os, sys, time, urllib.request
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO)
import playbooks  # noqa
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "verifDCAX"); H = {"User-Agent": "research-client/1.0"}
get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30).read())
for s in playbooks.DCA1HX_SYMBOLS:
    try:
        k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1h&limit=1500")
        f = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={s}&limit=1000")
        json.dump({"k": [[r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5]), float(r[9])] for r in k],
                   "f": [{"settleTime": int(x["fundingTime"]), "fundingRate": float(x["fundingRate"])} for x in f]}, open(os.path.join(OUT, f"{s}.json"), "w"))
        print(s, len(k), len(f), flush=True)
    except Exception as e:
        print(s, "EROARE", str(e)[:80], flush=True)
    time.sleep(0.4)
