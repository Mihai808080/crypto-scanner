"""Lot FI: harta moneda -> repo GitHub oficial (CoinGecko links.repos_url.github, regula mecanica) + istoricul saptamanal de commit-uri.
(CoinPaprika incercat si abandonat inainte de orice date: limita 60 de cereri/ora. CoinGecko: o cerere la 13 s, sub limita publica.)
Regula de mapare (fixata inainte de orice randament):
- simbol de baza = perpetua fara USDT si fara multiplicator (1000, 1000000, 1M);
- id CoinGecko: daca simbolul are un singur id, acela; altfel id-ul cu cel mai bun rang de capitalizare din primele 1.500 (coins/markets);
  daca niciunul nu e in primele 1.500, moneda e nemapata;
- repo: primul link GitHub din links.repos_url.github; daca linkul e o organizatie/utilizator, repo-ul ne-fork cu cele mai multe stele;
- istoric: /repos/{o}/{r}/stats/contributors (saptamanal, top 100 contributori) -> commit-uri si contributori activi pe saptamana.
Cache: perp_univ/.cache/lotFI/{map.json, gh.json}. Fara date personale in cereri; GitHub prin `gh api` (local)."""
import json, os, re, subprocess, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
CD = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotFI"); os.makedirs(CD, exist_ok=True)
UA = {"User-Agent": "research-client/1.0", "Accept": "application/json"}
CG = "https://api.coingecko.com/api/v3/"
MULT = re.compile(r"^(1000000|1000|1M)(?=[A-Z]{2})")


def cg(path, tries=12):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(CG + path, headers=UA), timeout=60) as r:
                time.sleep(13); return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            print("  cg", e.code, path[:40], "incercarea", i, flush=True)
            time.sleep(90 if e.code == 429 else 15)
        except Exception:
            time.sleep(10)
    return None


def gh(path, tries=8):
    for i in range(tries):
        p = subprocess.run(["gh", "api", "-i", path], capture_output=True, text=True, encoding="utf-8")
        head, _, body = p.stdout.partition("\r\n\r\n")
        if not body: head, _, body = p.stdout.partition("\n\n")
        st = head.split(" ")[1] if head.startswith("HTTP") else ""
        if st == "200": return json.loads(body) if body.strip() else None
        if st in ("404", "451", "403") and "rate limit" not in body.lower(): return None
        time.sleep(4 if st == "202" else 30)
    return None


def base(sym):
    s = sym[:-4] if sym.endswith("USDT") else sym
    return MULT.sub("", s)


def main():
    syms = sorted({(x["symbol"] if isinstance(x, dict) else x) for h in ("A", "B_seif") for x in K.universe(h)})
    mp = os.path.join(CD, "map.json"); M = json.load(open(mp)) if os.path.exists(mp) else {}
    if "_ids" not in M:
        lst = cg("coins/list"); by = {}
        for c in lst: by.setdefault(c["symbol"].upper(), []).append(c["id"])
        rank = {}
        for pg in range(1, 7):
            for i, c in enumerate(cg(f"coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page={pg}") or []):
                rank.setdefault(c["id"], (pg - 1) * 250 + i)
        ids = {}
        for s in syms:
            cand = by.get(base(s), [])
            if len(cand) == 1: ids[s] = cand[0]
            elif cand:
                r = sorted((rank[c], c) for c in cand if c in rank)
                if r: ids[s] = r[0][1]
        M["_ids"] = ids; json.dump(M, open(mp, "w"))
    ids = M["_ids"]; print("mapate CoinGecko:", len(ids), "din", len(syms), flush=True)
    for k, (s, cid) in enumerate(sorted(ids.items())):
        if s in M: continue
        j = cg(f"coins/{cid}?localization=false&tickers=false&market_data=false&community_data=false&developer_data=false&sparkline=false")
        if j is None: print("esec (nu se inregistreaza)", s, flush=True); continue
        links = [u for u in ((j or {}).get("links", {}).get("repos_url", {}).get("github") or []) if u and "github.com" in u]
        repo = None
        if links:
            parts = [p for p in re.sub(r"^https?://(www\.)?github\.com/", "", links[0].strip()).split("/") if p]
            if len(parts) >= 2: repo = parts[0] + "/" + parts[1].removesuffix(".git")
            elif len(parts) == 1:
                rs = gh(f"users/{parts[0]}/repos?per_page=100&type=owner") or []
                rs = [r for r in rs if not r.get("fork")]
                if rs: repo = max(rs, key=lambda r: r.get("stargazers_count", 0))["full_name"]
        M[s] = {"id": cid, "link": links[0] if links else None, "repo": repo}
        if k % 5 == 0: json.dump(M, open(mp, "w")); print(k, s, repo, flush=True)
    json.dump(M, open(mp, "w"))
    gp = os.path.join(CD, "gh.json"); G = json.load(open(gp)) if os.path.exists(gp) else {}
    repos = sorted({v["repo"] for s, v in M.items() if s != "_ids" and v.get("repo")})
    print("repo-uri:", len(repos), flush=True)
    for k, rp in enumerate(repos):
        if rp in G: continue
        st = gh(f"repos/{rp}/stats/contributors"); wk = {}
        for c in st or []:
            for w in c.get("weeks", []):
                if w.get("c", 0) > 0:
                    a = wk.setdefault(str(w["w"]), [0, 0]); a[0] += w["c"]; a[1] += 1
        G[rp] = wk
        if k % 20 == 0: json.dump(G, open(gp, "w")); print("gh", k, rp, len(wk), flush=True)
    json.dump(G, open(gp, "w")); print("gata", len(G), flush=True)


if __name__ == "__main__":
    main()
