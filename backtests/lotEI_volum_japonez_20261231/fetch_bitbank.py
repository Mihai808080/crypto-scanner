"""Descarca lumanarile zilnice bitbank (perechi JPY active azi) din API-ul public public.bitbank.cc/<pair>/candlestick/1day/<an>.
Ziua bitbank e ziua UTC (verificat doar pe preturi: ETH/BTC bitbank la eticheta + 24h = Binance, eroare mediana 0,04%).
bitbank nu are USDT/JPY: cursul JPY/USD zilnic = inchiderea btc_jpy / inchiderea Binance BTCUSDT a aceleiasi zile (open-ul barei de 1h de la eticheta + 24h).
Iesire: .cache/bitbank/days_<BASE>.json = [[t_ms, o, h, l, c (JPY), valoare_usd]], acelasi format ca BtcTurk (CE) si Indodax (EG)."""
import json, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ")); import evkit as K  # noqa
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "bitbank"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "research-client"}


def get(url, tries=5):
    for k in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(3 * (k + 1))
        except Exception: time.sleep(3 * (k + 1))


def kl(pair):
    rows = []
    for y in range(2018, 2027):
        d = get(f"https://public.bitbank.cc/{pair}/candlestick/1day/{y}"); time.sleep(0.3)
        if d and d.get("success") == 1:
            rows += [(int(r[5]), float(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in d["data"]["candlestick"][0]["ohlcv"]]
    return sorted(set(rows))


cb = K.Coin("BTCUSDT"); fx = {}
for t, o, h, l, c, v in kl("btc_jpy"):
    p = cb.open_at(t + K.DAY)
    if p: fx[t] = c / p
print("JPY/USD", len(fx), flush=True)
pairs = sorted({x["pair"] for x in get("https://public.bitbank.cc/tickers")["data"] if x["pair"].endswith("_jpy")})
n = 0
for pr in pairs:
    b = pr[:-4].upper()
    if b in ("USDT", "USDC"): continue
    out = [[t, o, h, l, c, v * c / fx[t]] for t, o, h, l, c, v in kl(pr) if t in fx and c > 0]
    if out: json.dump(out, open(os.path.join(OUT, f"days_{b}.json"), "w")); n += 1
print("perechi", len(pairs), "cu date", n, flush=True)
