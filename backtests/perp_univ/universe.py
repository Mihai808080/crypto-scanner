"""Universul perpetuelor crypto USDT-M Binance, fara survivorship (include delistate), minus monedele deja vazute.
Regulile sunt fixate in docs/briefs/plan-cercetare-2026-12-28.md si in pre-inregistrarea lotului A."""
import hashlib, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import data

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)

# Vazute pentru M1 sau DCA/MSS: 12 core M1/DCA, grila MSS din 23 dec. (20), universul DCA1HX (38, din care 32 in N1).
LAB_GRID = {"BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "ADA", "LINK", "AVAX", "SUI", "LTC", "DOT", "NEAR", "APT",
            "ARB", "OP", "INJ", "TIA", "WIF", "PEPE"}
NON_CRYPTO_BASES = {"USDC", "USDE", "USDP", "TUSD", "FDUSD", "BUSD", "DAI", "USD1", "RLUSD", "FRAX", "USDEX", "PAXG",
                    "XAUT", "XAU", "XAG", "BTCDOM", "DEFI", "ALL", "FOOTBALL", "BLUEBIRD", "USDBRL"}
END_MONTH = "2026-11"
TRADFI_CUTOFF = "2025-06"  # delistate fara exchangeInfo: crypto doar daca prima luna <= 2025-06 (inainte de perpetuele TradFi)
MIN_MONTHS = 6


def norm_base(b):
    return re.sub(r"^(1000000|100000|10000|1000|1M)(?=[A-Z])", "", b)


def seen_bases():
    import playbooks
    s = set(LAB_GRID)
    s |= {x[:-4] for x in playbooks.DCA1HX_SYMBOLS}
    s |= {"BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "ADA", "LINK", "AVAX", "SUI", "LTC", "DOT", "NEAR", "ARB"}
    return {norm_base(x) for x in s}


def half(base):
    return "A" if hashlib.sha256(base.encode()).digest()[0] % 2 == 0 else "B"


def months_cache():
    p = os.path.join(data.CACHE, "months.json")
    return (json.load(open(p)) if os.path.exists(p) else {}), p


def build():
    ex = json.load(open(os.path.join(HERE, "exchangeinfo_2026-12-28.json"), encoding="utf-8"))["symbols"]
    exi = {s["symbol"]: s for s in ex}
    syms = [s for s in data.all_symbols() if s.endswith("USDT") and "_" not in s and "SETTLED" not in s]
    mc, mp = months_cache()
    todo = [s for s in syms if s not in mc]
    with ThreadPoolExecutor(8) as pool:
        for s, ks in zip(todo, pool.map(lambda s: data._monthly(s, "k"), todo)):
            mc[s] = [k[-11:-4] for k in ks]
    json.dump(mc, open(mp, "w"))
    seen = seen_bases(); rows = []; drop = {}
    for s in syms:
        m = [x for x in mc.get(s, []) if x <= END_MONTH]
        info = exi.get(s); base = norm_base(info["baseAsset"] if info else s[:-4])
        if info is not None:
            if not (info["underlyingType"] == "COIN" and info["contractType"] == "PERPETUAL"):
                drop[s] = "non-crypto/" + str(info["underlyingType"]); continue
        elif not m or m[0] > TRADFI_CUTOFF:
            drop[s] = "delistat-dupa-2025-06"; continue
        if base in NON_CRYPTO_BASES: drop[s] = "stable/indice/marfa"; continue
        if base in seen: drop[s] = "vazut"; continue
        if len(m) < MIN_MONTHS: drop[s] = "istoric<6luni"; continue
        rows.append({"symbol": s, "base": base, "first": m[0], "last": m[-1], "months": len(m),
                     "listed_now": info is not None, "half": half(base)})
    # dedupe pe baza normalizata: pastreaza simbolul cu cele mai multe luni
    best = {}
    for r in rows:
        if r["base"] not in best or r["months"] > best[r["base"]]["months"]: best[r["base"]] = r
    for r in rows:
        if best[r["base"]] is not r: drop[r["symbol"]] = "duplicat-baza"
    uni = sorted(best.values(), key=lambda r: r["symbol"])
    out = {"end_month": END_MONTH, "n": len(uni), "A": [r for r in uni if r["half"] == "A"],
           "B_seif": [r["symbol"] for r in uni if r["half"] == "B"], "dropped": drop}
    json.dump(out, open(os.path.join(HERE, "universe.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return out


if __name__ == "__main__":
    u = build()
    import collections
    print(u["n"], "A:", len(u["A"]), "seif B:", len(u["B_seif"]), collections.Counter(u["dropped"].values()))
    print("A delistate:", sum(1 for r in u["A"] if not r["listed_now"]), "A prima luna <=2021:", sum(1 for r in u["A"] if r["first"] <= "2021-12"))
