"""Potrivire mecanica a protocoalelor-parinte DeFiLlama (lite/protocols2, campul symbol + gecko_id) pe perpetuele din cache-ul CS,
validata prin pret (coins.llama.fi, coingecko:<id>, la 30 nov. 2026 23:00 UTC, in +-10% din inchiderea Binance, ca in lotul BG),
apoi descarca comisioanele zilnice ale parintelui (summary/fees/<slug>). Iesire: .cache/lotEA/parents.json, fees_parent_<slug>.json."""
import json, os, sys, time, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, "..", "perp_univ", ".cache")
sys.path.insert(0, os.path.join(HERE, "..", "perp_univ")); import evkit as K  # noqa
T = 1796079600  # 2026-11-30 23:00 UTC


def get(url):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=90))
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return None
            time.sleep(10 * (k + 1))
        except Exception: time.sleep(10 * (k + 1))


cs = set(json.load(open(os.path.join(C, "lotCS", "jobs.json"))))
pp = json.load(open(os.path.join(C, "lotEA", "lite_protocols2.json")))["parentProtocols"]; cand = []
for p in pp:
    s = (p.get("symbol") or "").upper()
    if not s or s == "-" or not p.get("gecko_id"): continue
    for sym, mult in ((s + "USDT", 1), ("1000" + s + "USDT", 1000)):
        if sym in cs: cand.append({"slug": p["id"].split("#", 1)[1], "name": p["name"], "symbol": s, "binance": sym, "mult": mult, "gecko_id": p["gecko_id"]})
pr = {}
for i in range(0, len(cand), 40):
    ids = ",".join("coingecko:" + c["gecko_id"] for c in cand[i:i + 40])
    pr.update(((get(f"https://coins.llama.fi/prices/historical/{T}/{ids}") or {}).get("coins") or {}))
ok, bad = [], []
for c in cand:
    R = [r for r in K.data.klines(c["binance"]) if r[0] < T * 1000 + 3600000]
    px = (pr.get("coingecko:" + c["gecko_id"]) or {}).get("price"); b = R[-1][4] / c["mult"] if R else None
    (ok if px and b and abs(px / b - 1) <= 0.10 else bad).append({**c, "llama_px": px, "binance_px": b})
json.dump({"ok": ok, "bad": bad}, open(os.path.join(C, "lotEA", "parents.json"), "w"), indent=0)
print("candidati", len(cand), "validati", len(ok), "respinsi", len(bad), flush=True)
n = 0
for c in ok:
    f = os.path.join(C, "lotEA", f"fees_parent_{c['slug']}.json")
    if os.path.exists(f): continue
    d = get(f"https://api.llama.fi/summary/fees/{c['slug']}?dataType=dailyFees")
    ch = (d or {}).get("totalDataChart") or []; json.dump([[int(t) * 1000, v] for t, v in ch], open(f, "w")); n += bool(ch); time.sleep(1.2)
print("gata, parinti cu comisioane:", n, flush=True)
