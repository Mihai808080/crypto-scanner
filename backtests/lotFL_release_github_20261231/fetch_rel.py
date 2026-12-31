"""Lot FL (2026-12-31): release-urile GitHub ale repo-urilor din harta lotului FI (CoinGecko -> GitHub).
Date: `gh api repos/{r}/releases` (local, GitHub API). Cache: backtests/perp_univ/.cache/lotFL/rel.json.
Fara date personale in cereri."""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
C = os.path.join(REPO, "backtests", "perp_univ", ".cache"); CD = os.path.join(C, "lotFL"); os.makedirs(CD, exist_ok=True)
OUT = os.path.join(CD, "rel.json")
M = json.load(open(os.path.join(C, "lotFI", "map.json")))
repos = sorted({v["repo"] for v in M.values() if isinstance(v, dict) and v.get("repo")})
rel = json.load(open(OUT)) if os.path.exists(OUT) else {}
print("repo-uri", len(repos), "deja", len(rel), flush=True)
for i, r in enumerate(repos):
    if r in rel: continue
    for k in range(4):
        p = subprocess.run(["gh", "api", "--paginate", f"repos/{r}/releases?per_page=100", "-q",
                            ".[] | [.tag_name, .published_at, .prerelease, .draft]"], capture_output=True, text=True, encoding="utf-8")
        if p.returncode == 0:
            rows = [json.loads(x) for x in p.stdout.splitlines() if x.strip()]
            rel[r] = rows; break
        if "Not Found" in p.stderr: rel[r] = []; break
        time.sleep(30)
    if i % 20 == 0:
        json.dump(rel, open(OUT, "w")); print("rel", i, r, len(rel.get(r, [])), flush=True)
json.dump(rel, open(OUT, "w")); print("gata", len(rel), sum(len(v) for v in rel.values()), flush=True)
