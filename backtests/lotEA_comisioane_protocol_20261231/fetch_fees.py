"""Descarca comisioanele zilnice DeFiLlama (summary/fees/<slug>?dataType=dailyFees, API public fara cheie) pentru protocoalele
potrivite pe tokenuri Binance in lotul BG (.cache/lotBG/protocols.json). Iesire: .cache/lotEA/fees_<slug>.json = [[ms, usd], ...]."""
import json, os, time, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, "..", "perp_univ", ".cache")
P = json.load(open(os.path.join(C, "lotBG", "protocols.json")))["ok"]; OUT = os.path.join(C, "lotEA"); n_ok = n_no = 0
for p in P:
    f = os.path.join(OUT, f"fees_{p['slug']}.json")
    if os.path.exists(f): continue
    url = f"https://api.llama.fi/summary/fees/{p['slug']}?dataType=dailyFees"
    for k in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=90)); break
        except urllib.error.HTTPError as e:
            d = None
            if e.code in (400, 404): break
            time.sleep(10 * (k + 1))
        except Exception:
            d = None; time.sleep(10 * (k + 1))
    ch = (d or {}).get("totalDataChart") or []
    json.dump([[int(t) * 1000, v] for t, v in ch], open(f, "w")); n_ok += bool(ch); n_no += not ch
    time.sleep(1.2)
print("gata", n_ok, "cu date,", n_no, "fara", flush=True)
