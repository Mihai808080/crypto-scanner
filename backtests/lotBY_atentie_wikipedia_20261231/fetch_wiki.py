"""Descarca vizualizarile zilnice (utilizatori, toate accesele) ale articolelor en.wikipedia Bitcoin si Ethereum,
din Wikimedia REST API (public, fara cheie)."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotBY"); os.makedirs(OUT, exist_ok=True)
BASE = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{a}/daily/20190601/20261130"
res = {}
for a in ("Bitcoin", "Ethereum"):
    d = json.load(urllib.request.urlopen(urllib.request.Request(BASE.format(a=a), headers={"User-Agent": "research-client/1.0"}), timeout=60))
    res[a] = [[it["timestamp"][:8], it["views"]] for it in d["items"]]
    print(a, len(res[a]), res[a][0], res[a][-1])
json.dump(res, open(os.path.join(OUT, "wiki.json"), "w"))
