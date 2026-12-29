"""Lot BJ: istoricul de funding Hyperliquid (API public /info, fara cheie) pentru monedele cu perpetua Binance vie.
Potrivire: nume HL N -> NUSDT; 'kX' -> 1000XUSDT (pretul HL 'k' e deja pe 1000 de unitati). Validare prin pret: inchiderea zilnica HL din 30 nov. 2026 (sau ultima
zi HL, pentru monedele scoase) in +-10% din inchiderea Binance din aceeasi zi (dupa scala 1000).
Iesire: .cache/hl/match.json si fund_<N>.json [[t_ms, rate], ...] (rata pe interval, crescator)."""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
OUT = os.path.join(K.data.CACHE, "hl"); os.makedirs(OUT, exist_ok=True)
DAY = 86400000; T_END = 1796256000000   # 2026-12-03


def post(body, tries=8):
    for k in range(tries):
        try:
            req = urllib.request.Request("https://api.hyperliquid.xyz/info", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())
        except Exception:
            time.sleep(15 * (k + 1))   # refuz de limita: asteptare lunga
    raise RuntimeError(str(body)[:120])


def binance_close(sym, day):
    for r in K.data.klines(sym):
        if r[0] == day + DAY - 3600000: return r[4]
    return None


def match():
    uni = set(K.universe("A") + K.universe("B"))
    meta = post({"type": "meta"})["universe"]; ok, bad = [], []
    for u in meta:
        n = u["name"]
        sym, sc = (("1000" + n[1:] + "USDT", 1.0) if n.startswith("k") and n[1:].isupper() else (n + "USDT", 1.0))
        if sym not in uni: continue
        c = post({"type": "candleSnapshot", "req": {"coin": n, "interval": "1d", "startTime": T_END - 60 * DAY, "endTime": T_END}})
        c = [x for x in c if x["t"] <= 1795996800000]   # ultima zi completa in cache-ul Binance: 30 nov. 2026
        if not c: bad.append([n, sym, "fara lumanari"]); continue
        day = c[-1]["t"]; hl = float(c[-1]["c"]) * sc; bn = binance_close(sym, day)
        if bn and abs(hl / bn - 1) <= 0.10: ok.append({"hl": n, "binance": sym, "check_day": day})
        else: bad.append([n, sym, hl, bn])
        time.sleep(1.5)
    json.dump({"ok": ok, "bad": bad}, open(os.path.join(OUT, "match.json"), "w"), indent=0)
    print("potrivite", len(ok), "respinse", len(bad), bad[:10], flush=True)
    return ok


def one(m):
    n = m["hl"]; p = os.path.join(OUT, f"fund_{n}.json")
    if os.path.exists(p): return n, -1
    out, st = [], 1640995200000   # 2022-01-01
    while True:
        d = post({"type": "fundingHistory", "coin": n, "startTime": st})
        if not d: break
        out += [[x["time"], float(x["fundingRate"])] for x in d]
        if len(d) < 500: break
        st = d[-1]["time"] + 1; time.sleep(2.5)   # ritm fix sub limita API (~45 greutate/cerere, 1200/min)
    json.dump(out, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
    return n, len(out)


if __name__ == "__main__":
    ok = match()
    with ThreadPoolExecutor(1) as ex:
        for i, (n, k) in enumerate(ex.map(one, ok)):
            if i % 20 == 0: print(i, len(ok), n, k, flush=True)
    print("gata")
