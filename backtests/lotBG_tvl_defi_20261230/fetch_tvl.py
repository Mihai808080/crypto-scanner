"""Lot BG: TVL zilnic DeFiLlama (API public, fara cheie) pentru protocoalele al caror token are perpetua Binance.
Potrivire: simbol in universul A + seif, categorie != CEX/Chain, gecko_id existent; validare prin pret: pretul curent
DeFiLlama (coins.llama.fi) trebuie sa fie in +-10% din ultima inchidere Binance (dupa scala 1000/1e6).
Iesire: .cache/lotBG/protocols.json (potrivirile) si tvl_<slug>.json ([[t_ms, tvl_usd], ...])."""
import json, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
OUT = os.path.join(K.data.CACHE, "lotBG"); os.makedirs(OUT, exist_ok=True)


def get(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=90) as r: return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (k + 1))
    raise RuntimeError(url)


def universe():
    u = json.load(open(os.path.join(K.HERE, "universe.json"), encoding="utf-8")); out = {}
    for r in u["A"] + u["B_seif"]:
        s = r["symbol"] if isinstance(r, dict) else r
        sc = 1e6 if s.startswith("1000000") else 1e3 if s.startswith("1000") else 1.0
        out.setdefault(s[:-4][{1e6: 7, 1e3: 4, 1.0: 0}[sc]:], (s, sc))
    return out


if __name__ == "__main__":
    uni = universe()
    P = get("https://api.llama.fi/protocols")
    m = [p for p in P if (p.get("symbol") or "-") in uni and p.get("category") not in ("CEX", "Chain")]
    ids = sorted({p["gecko_id"] for p in m if p.get("gecko_id")}); TS = 1796079600   # 2026-11-30 23:00 UTC = ultima bara Binance
    prices = {}
    for i in range(0, len(ids), 50):
        r = get(f"https://coins.llama.fi/prices/historical/{TS}/" + ",".join("coingecko:" + g for g in ids[i:i + 50]))
        for k, v in r.get("coins", {}).items(): prices[k.split(":", 1)[1]] = v.get("price")
    valid = {}   # gecko_id validat -> simbol
    for g in ids:
        syms = {p["symbol"] for p in m if p.get("gecko_id") == g}
        for sy in syms:
            sym, sc = uni[sy]; rows = K.data.klines(sym); last = rows[-1][4] / sc if rows else None
            if last and prices.get(g) and abs(prices[g] / last - 1) <= 0.10: valid[g] = sy
    vparents = {(p["symbol"], p.get("parentProtocol")) for p in m if p.get("gecko_id") in valid and p.get("parentProtocol")}
    ok, bad = [], []
    for p in m:
        g = p.get("gecko_id")
        good = (g in valid and valid[g] == p["symbol"]) or (not g and (p["symbol"], p.get("parentProtocol")) in vparents)
        (ok if good else bad).append({"slug": p["slug"], "name": p["name"], "symbol": p["symbol"], "binance": uni[p["symbol"]][0],
                                      "gecko_id": g, "category": p.get("category"), "parent": p.get("parentProtocol")})
    print("potrivite", len(m), "gecko validati", len(valid), "protocoale ok", len(ok), "tokenuri", len({x["symbol"] for x in ok}), flush=True)
    json.dump({"ok": ok, "bad": bad}, open(os.path.join(OUT, "protocols.json"), "w"), indent=0)
    for i, p in enumerate(ok):
        f = os.path.join(OUT, f"tvl_{p['slug']}.json")
        if os.path.exists(f): continue
        d = get(f"https://api.llama.fi/protocol/{p['slug']}")
        json.dump([[int(x["date"]) * 1000, x["totalLiquidityUSD"]] for x in d.get("tvl", [])], open(f, "w"))
        time.sleep(0.3)
        if i % 25 == 0: print(i, len(ok), p["slug"], flush=True)
    print("gata")
