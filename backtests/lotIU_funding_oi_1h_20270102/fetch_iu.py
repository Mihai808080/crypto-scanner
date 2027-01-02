"""Lot IU: funding-ul ORAR Hyperliquid (API public /info, fara cheie) pentru cele 12 monede mari cu OI orar Binance (cache lotCQ).
Iesire: .cache/lotIU/fund_<N>.json [[t_ms, rata_pe_ora], ...]. Ritm fix sub limita API (ca in BJ). Reluabil."""
import json, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotIU"); os.makedirs(OUT, exist_ok=True)
COINS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "ADA", "AVAX", "LINK", "LTC", "DOT", "BCH"]
T_END = 1796083200000  # 2026-12-01


def post(body, tries=8):
    for k in range(tries):
        try:
            req = urllib.request.Request("https://api.hyperliquid.xyz/info", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "User-Agent": "research-client/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())
        except Exception as ex:
            print("retry", k, str(ex)[:80], flush=True); time.sleep(15 * (k + 1))
    raise RuntimeError(str(body)[:120])


for n in COINS:
    p = os.path.join(OUT, f"fund_{n}.json")
    if os.path.exists(p): continue
    out, st = [], 1672531200000   # 2023-01-01 (HL incepe in 2023)
    while st < T_END:
        d = post({"type": "fundingHistory", "coin": n, "startTime": st, "endTime": T_END})
        if not d: break
        out += [[x["time"], float(x["fundingRate"])] for x in d]
        if len(d) < 500: break
        st = d[-1]["time"] + 1; time.sleep(2.5)
    json.dump(out, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
    print(n, len(out), out[0][0] if out else None, out[-1][0] if out else None, flush=True)
print("GATA", flush=True)
