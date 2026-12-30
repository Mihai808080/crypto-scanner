"""Lot FF: potrivire mecanica perpetua -> articol en.wikipedia prin Wikidata (orice element cu cod de criptomoneda P5810 si
articol pe en.wikipedia), apoi vizualizari zilnice (utilizatori) din Wikimedia REST API.
Tickerele cu mai multe articole se scot (ambigue). Fara cheie, public."""
import json, os, re, sys, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotFF"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "research-client/1.0"}
Q = """SELECT ?item ?tick ?art WHERE {
  ?item wdt:P5810 ?tick .
  ?art schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }"""
MULT = re.compile(r"^(1000000|1000|1M)(?=[A-Z]{2})")
def get(url):
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(5 * (k + 1))
        except Exception: time.sleep(5 * (k + 1))
    return None
if sys.argv[1] == "map":
    d = get("https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(Q))
    rows = [(b["item"]["value"].rsplit("/", 1)[1], b["tick"]["value"].strip().upper(), urllib.parse.unquote(b["art"]["value"].rsplit("/wiki/", 1)[1]))
            for b in d["results"]["bindings"]]
    by = {}
    for it, tk, art in rows: by.setdefault(tk, set()).add((it, art))
    syms = json.load(open(os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCS", "jobs.json"))).keys()
    mp, amb = {}, {}
    for s in syms:
        b = MULT.sub("", s[:-4]) if s.endswith("USDT") else None
        if not b or b not in by: continue
        if len({a for _, a in by[b]}) > 1: amb[s] = sorted(a for _, a in by[b]); continue
        mp[s] = sorted(by[b])[0][1]
    json.dump({"map": mp, "ambiguous": amb, "wikidata_rows": len(rows)}, open(os.path.join(OUT, "map.json"), "w"), indent=1, ensure_ascii=False)
    print(len(rows), "randuri Wikidata;", len(mp), "potrivite;", len(amb), "ambigue"); print(mp); print(amb)
else:
    mp = json.load(open(os.path.join(OUT, "map.json"), encoding="utf-8"))["map"]; res = {}
    for s, art in mp.items():
        u = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
             + urllib.parse.quote(art.replace(" ", "_"), safe="") + "/daily/20190101/20261229")
        d = get(u); res[s] = [[it["timestamp"][:8], it["views"]] for it in d["items"]] if d else []
        print(s, art.encode("ascii", "replace").decode(), len(res[s]), flush=True); time.sleep(0.2)
    json.dump(res, open(os.path.join(OUT, "wiki.json"), "w"))
