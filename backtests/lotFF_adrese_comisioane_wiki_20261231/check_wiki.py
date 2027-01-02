"""Lot FF: verificare mecanica a listei fixe de articole (candidati_wiki.json): pagina exista, nu e dezambiguizare,
iar descrierea/extrasul REST contine un cuvant crypto. Ce trece intra in map.json; restul se scoate. Fara privire la vizualizari."""
import json, os, re, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotFF"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "research-client/1.0"}
KW = re.compile(r"crypto|blockchain|token|coin|decentrali|ledger|defi|exchange|protocol|memecoin|dao|smart contract", re.I)
cand = json.load(open(os.path.join(HERE, "candidati_wiki.json"), encoding="utf-8")); mp, drop = {}, {}
CS = json.load(open(os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCS", "jobs.json"))).keys()
cand = {s: a for s, a in cand.items() if s in CS}
for s, art in cand.items():
    u = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(art.replace(" ", "_"), safe="")
    d = None; err = ""
    for k in range(8):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)); break
        except urllib.error.HTTPError as e:
            err = str(e.code)
            if e.code == 404: break
            time.sleep(int(e.headers.get("Retry-After") or 0) or 4 * (k + 1))
        except Exception as e: err = type(e).__name__; time.sleep(4 * (k + 1))
    if d is None: drop[s] = [art, "lipseste " + err]; continue
    txt = (d.get("description") or "") + " " + (d.get("extract") or "")
    if d.get("type") != "standard": drop[s] = [art, d.get("type")]
    elif not KW.search(txt): drop[s] = [art, "fara cuvant crypto: " + (d.get("description") or "")]
    else: mp[s] = d["titles"]["canonical"]
    time.sleep(1.0)
json.dump({"map": mp, "scoase": drop}, open(os.path.join(OUT, "map.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"map": mp, "scoase": drop}, open(os.path.join(HERE, "map_wiki.json"), "w"), indent=1, ensure_ascii=False)
print(len(cand), "candidati;", len(mp), "trec;", len(drop), "scoase")
for s, v in drop.items(): print("  scos", s, str(v).encode("ascii", "replace").decode())
