"""Lumanari orare spot USDT de la Binance, Bybit, OKX pentru lista fixa a lotului BU. Scrie {ts: [close, quote_vol]}."""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotBU"); os.makedirs(OUT, exist_ok=True)
COINS = ("BTC ETH XRP SOL DOGE ADA TRX LINK AVAX DOT LTC BCH XLM UNI ATOM ETC FIL NEAR APT ARB OP SUI AAVE ICP HBAR VET "
         "ALGO SAND MANA AXS XTZ THETA CHZ CRV SUSHI GRT 1INCH COMP SNX INJ").split()
H = 3600_000; T0 = 1608768000000; T1 = 1796083200000  # 24 dec 2020 .. 1 dec 2026


def get(url, tries=6):
    for k in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=30))
        except Exception as ex:
            if k == tries - 1: print("FAIL", url, ex, flush=True); return None
            time.sleep(3 * (k + 1))


def binance(c):
    out, st = {}, T0
    while st < T1:
        d = get(f"https://api.binance.com/api/v3/klines?symbol={c}USDT&interval=1h&startTime={st}&limit=1000")
        if not d: break
        for r in d: out[r[0]] = [float(r[4]), float(r[7])]
        if len(d) < 1000: break
        st = d[-1][0] + H; time.sleep(0.15)
    return out


def bybit(c):
    out, st = {}, T0
    while st < T1:
        url = f"https://api.bybit.com/v5/market/kline?category=spot&symbol={c}USDT&interval=60&start={st}&end={st + 1000 * H - 1}&limit=1000"
        for k in range(8):                       # cod de eroare (ex. limita de cereri) -> asteptare si reincercare
            d = get(url)
            if d and d.get("retCode") == 0: break
            print("bybit retry", c, st, (d or {}).get("retCode"), (d or {}).get("retMsg"), flush=True); time.sleep(5 * (k + 1))
        if not d or d.get("retCode") != 0: break
        for r in d["result"]["list"]: out[int(r[0])] = [float(r[4]), float(r[6])]
        st += 1000 * H; time.sleep(0.12)
    return out


def okx(c):
    out, after = {}, T1
    while after > T0:
        d = get(f"https://www.okx.com/api/v5/market/history-candles?instId={c}-USDT&bar=1H&after={after}&limit=100")
        if not d or d.get("code") != "0" or not d["data"]: break
        for r in d["data"]: out[int(r[0])] = [float(r[4]), float(r[7])]
        after = min(int(r[0]) for r in d["data"]); time.sleep(0.12)
    return out


def run(venue):
    fn = {"binance": binance, "bybit": bybit, "okx": okx}[venue]
    for c in COINS:
        p = os.path.join(OUT, f"{venue}_{c}.json")
        if os.path.exists(p): continue
        try:
            d = fn(c)
        except Exception as ex:
            print("ERR", venue, c, ex, flush=True); d = {}
        d = {k: v for k, v in d.items() if T0 <= k < T1}
        json.dump(d, open(p, "w")); print(venue, c, len(d), flush=True)


with ThreadPoolExecutor(3) as ex: list(ex.map(run, ("binance", "bybit", "okx")))
print("GATA", flush=True)
