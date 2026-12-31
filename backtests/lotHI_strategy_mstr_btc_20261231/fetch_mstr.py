"""Lot HI: descarca 8-K-urile Strategy/MicroStrategy (CIK 1050446) din SEC EDGAR (public), din 2020-08-01.
User-Agent generic, ~1 cerere/s (limita SEC = 10/s). Salveaza lista + documentele brute in cache (nu se comit)."""
import json, os, sys, time, urllib.request
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CD = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotHI"); os.makedirs(os.path.join(CD, "docs"), exist_ok=True)
UA = {"User-Agent": "research-client/1.0"}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
rows = []
for fn in ("sub.json", "sub001.json"):
    p = os.path.join(CD, fn)
    if not os.path.exists(p):
        open(p, "wb").write(get("https://data.sec.gov/submissions/CIK0001050446.json" if fn == "sub.json" else
                                "https://data.sec.gov/submissions/CIK0001050446-submissions-001.json")); time.sleep(1)
    d = json.load(open(p)); r = d["filings"]["recent"] if "filings" in d else d
    for i in range(len(r["form"])):
        if r["form"][i] == "8-K" and r["filingDate"][i] >= "2020-08-01":
            rows.append({k: r[k][i] for k in ("accessionNumber", "filingDate", "acceptanceDateTime", "items", "primaryDocument")})
rows = sorted({x["accessionNumber"]: x for x in rows}.values(), key=lambda x: x["acceptanceDateTime"])
print("8-K", len(rows), rows[0]["filingDate"], rows[-1]["filingDate"]); sys.stdout.flush()
for n, x in enumerate(rows):
    p = os.path.join(CD, "docs", x["accessionNumber"] + ".htm")
    if os.path.exists(p): continue
    u = "https://www.sec.gov/Archives/edgar/data/1050446/%s/%s" % (x["accessionNumber"].replace("-", ""), x["primaryDocument"])
    try: open(p, "wb").write(get(u))
    except Exception as e: print("err", x["accessionNumber"], e)
    time.sleep(1.1)
    if n % 25 == 0: print(n); sys.stdout.flush()
json.dump(rows, open(os.path.join(CD, "list.json"), "w"), indent=0); print("gata", len(rows))
