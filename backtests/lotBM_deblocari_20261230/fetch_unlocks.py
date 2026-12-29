"""Lot BM: deblocarile de tokeni (DeFiLlama, setul public defillama-datasets.llama.fi/emissions, fara cheie).
Pastreaza compact: gecko_id, evenimentele cliff (timp, tokeni, categorie) si oferta deblocata zilnica totala.
Potrivire cu perpetua Binance: simbolul DeFiLlama (coins.llama.fi) in universul A + seif si pretul din 30 nov. 2026
in +-10% din inchiderea Binance (scala 1000/1e6). Iesire: .cache/lotBM/unlocks.json."""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
OUT = os.path.join(K.data.CACHE, "lotBM"); os.makedirs(OUT, exist_ok=True)
BASE = "https://defillama-datasets.llama.fi/"; TS = 1796079600


def get(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=120) as r: return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (k + 1))
    return None


def one(name):
    d = get(BASE + "emissions/" + name)
    if not d or not d.get("gecko_id"): return None
    tot = {}
    for sec in (d.get("documentedData") or {}).get("data", []):
        for x in sec.get("data", []):
            tot[x["timestamp"]] = tot.get(x["timestamp"], 0.0) + (x.get("unlocked") or 0.0)
    ev = [{"t": e["timestamp"], "n": sum(e.get("noOfTokens") or [0]) if e.get("unlockType") == "cliff" else 0,
           "cat": e.get("category"), "type": e.get("unlockType")}
          for e in (d.get("metadata") or {}).get("events", []) if e.get("unlockType") == "cliff"]
    return {"name": name, "gecko_id": d["gecko_id"], "events": ev, "unlocked": sorted(tot.items())}


def universe():
    u = json.load(open(os.path.join(K.HERE, "universe.json"), encoding="utf-8")); out = {}
    for r in u["A"] + u["B_seif"]:
        s = r["symbol"] if isinstance(r, dict) else r
        sc = 1e6 if s.startswith("1000000") else 1e3 if s.startswith("1000") else 1.0
        out.setdefault(s[:-4][{1e6: 7, 1e3: 4, 1.0: 0}[sc]:], (s, sc))
    return out


if __name__ == "__main__":
    names = get(BASE + "emissionsProtocolsList")
    with ThreadPoolExecutor(4) as ex: res = [r for r in ex.map(one, names) if r]
    print("protocoale", len(names), "cu gecko_id", len(res), flush=True)
    ids = sorted({r["gecko_id"] for r in res}); info = {}
    for i in range(0, len(ids), 50):
        r = get(f"https://coins.llama.fi/prices/historical/{TS}/" + ",".join("coingecko:" + g for g in ids[i:i + 50])) or {}
        for k, v in r.get("coins", {}).items(): info[k.split(":", 1)[1]] = (v.get("symbol", "").upper(), v.get("price"))
    uni = universe(); ok = []
    for r in res:
        sy, pr = info.get(r["gecko_id"], ("", None))
        if sy not in uni or not pr: continue
        sym, sc = uni[sy]; rows = K.data.klines(sym); last = rows[-1][4] / sc if rows else None
        if last and abs(pr / last - 1) <= 0.10: r["binance"] = sym; ok.append(r)
    json.dump(ok, open(os.path.join(OUT, "unlocks.json"), "w"))
    print("potrivite cu perpetua", len(ok), "evenimente cliff", sum(len(r["events"]) for r in ok))
