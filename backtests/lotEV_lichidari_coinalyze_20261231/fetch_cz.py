"""Loturile EV / EW: istoric zilnic Coinalyze pentru perpetuele Binance USDT din universul CS (cache lotCS/jobs.json).
Argument: liq (liquidation-history -> [long_usd, short_usd]) sau oi (open-interest-history, USD -> [o, h, l, c]).
Cheia: variabila de utilizator COINALYZE_API_KEY (citita local, nescrisa nicaieri). 5 simboluri pe apel, <= 30 apeluri/min.
Iesire reluabila: .cache/lotEV/<arg>.jsonl, un rand pe simbol {"s": simbol, "h": {zi_ms: valori}}."""
import json, os, sys, time, urllib.error, urllib.request, winreg
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
C = os.path.join(REPO, "backtests", "perp_univ", ".cache")
KEY = os.environ.get("COINALYZE_API_KEY") or winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment"), "COINALYZE_API_KEY")[0]
def g(p):
    for k in range(8):
        try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.coinalyze.net/v1/" + p, headers={"api_key": KEY, "User-Agent": "research-client"}), timeout=120))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            ra = e.headers.get("Retry-After"); print("429, astept", ra, flush=True); time.sleep(float(ra) + 2 if ra else 30)
    raise RuntimeError("429 persistent")
what = sys.argv[1]; OUT = os.path.join(C, "lotEV", what + ".jsonl")
EP = {"liq": "liquidation-history?symbols={q}&interval=daily&from=1546300800&to=1796083200&convert_to_usd=true",
      "oi6": "open-interest-history?symbols={q}&interval=daily&from=1546300800&to=1796083200&convert_to_usd=true",
      "oiH": "open-interest-history?symbols={q}&interval=daily&from=1546300800&to=1796083200&convert_to_usd=true",
      "vA": "ohlcv-history?symbols={q}&interval=daily&from=1546300800&to=1796083200",
      "vH": "ohlcv-history?symbols={q}&interval=daily&from=1546300800&to=1796083200",
      "oi": "open-interest-history?symbols={q}&interval=daily&from=1546300800&to=1796083200&convert_to_usd=true"}[what]
done = set()
if os.path.exists(OUT):
    for ln in open(OUT, encoding="utf-8"): done.add(json.loads(ln)["s"])
M = g("future-markets")
if what in ("oi6", "oiH", "vH"):
    # OI pe Bybit (USDT perp) / Hyperliquid (perp USD), potrivit pe activul de baza al perpetuei Binance din universul CS
    bn = {x["symbol_on_exchange"]: x["base_asset"] for x in M if x.get("exchange") == "A" and x.get("is_perpetual") and x.get("quote_asset") == "USDT"}
    code = what[-1]; other = {x["base_asset"]: x["symbol"] for x in M if x.get("exchange") == code and x.get("is_perpetual") and (code == "H" or x.get("quote_asset") == "USDT")}
    mk = {s: other[bn[s]] for s in bn if bn[s] in other}
else:
    mk = {x["symbol_on_exchange"]: x["symbol"] for x in M if x.get("exchange") == "A" and x.get("is_perpetual") and x.get("quote_asset") == "USDT"}
HL = {json.loads(l)["s"] for l in open(os.path.join(C, "lotEV", "oiH.jsonl"))}
syms = [s for s in json.load(open(os.path.join(C, "lotCS", "jobs.json"))) if (s in HL or not what.startswith("v")) and s in mk and s not in done and s.isascii() and mk[s].isascii()]
print(what, "de luat", len(syms), flush=True); f = open(OUT, "a", encoding="utf-8")
for i in range(0, len(syms), 5):
    b = syms[i:i + 5]; inv = {mk[s]: s for s in b}; r = None
    for k in range(6):
        try: r = g(EP.format(q=",".join(inv))); break
        except urllib.error.HTTPError as e:
            ra = e.headers.get("Retry-After"); print("HTTP", e.code, "retry", ra, flush=True); time.sleep(float(ra) + 1 if ra else 20 * (k + 1))
        except Exception as e: print("err", type(e).__name__, flush=True); time.sleep(20 * (k + 1))
    if r is None: print("esec", b, flush=True); continue
    for x in r:
        h = {x2["t"] * 1000: ([x2["l"], x2["s"]] if what == "liq" else [x2["v"], x2.get("bv")] if what.startswith("v") else [x2["o"], x2["h"], x2["l"], x2["c"]]) for x2 in x["history"]}
        f.write(json.dumps({"s": inv[x["symbol"]], "h": h}) + "\n")
    f.flush(); time.sleep(2.2)
    if i % 50 == 0: print(i, flush=True)
print("GATA", flush=True)
