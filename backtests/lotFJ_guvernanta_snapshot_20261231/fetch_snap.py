"""Lot FJ: activitatea de guvernanta DAO pe Snapshot (hub.snapshot.org/graphql, public, fara cheie).
Pas 1: toate spatiile (paginat) -> pastreaza cele cu campul `coingecko` completat si >= 1 propunere.
Pas 2: toate propunerile acestor spatii (created, end, votes). Maparea pe monede se face in lotfj.py prin id-ul CoinGecko
(acelasi id ca in harta lotului FI: perp -> id CoinGecko). Cache: perp_univ/.cache/lotFJ/{spaces.json, props.json}."""
import json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
CD = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotFJ"); os.makedirs(CD, exist_ok=True)
URL = "https://hub.snapshot.org/graphql"


def q(query, tries=10):
    body = json.dumps({"query": query}).encode()
    for i in range(tries):
        try:
            req = urllib.request.Request(URL, data=body, headers={"User-Agent": "research-client/1.0", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                j = json.loads(r.read().decode()); time.sleep(1.2)
                if "errors" in j: raise RuntimeError(str(j["errors"])[:200])
                return j["data"]
        except Exception as e:
            print("  reincercare", i, type(e).__name__, str(e)[:120], flush=True); time.sleep(30)
    raise SystemExit("Snapshot indisponibil")


def main():
    sp = os.path.join(CD, "spaces.json")
    if not os.path.exists(sp):
        keep, sk = {}, 0
        while True:
            s = q("{ spaces(first: 1000, skip: %d) { id coingecko proposalsCount } }" % sk)["spaces"]
            if not s: break
            for x in s:
                if x.get("coingecko") and (x.get("proposalsCount") or 0) > 0: keep[x["id"]] = x["coingecko"].strip().lower()
            sk += 1000
            if sk % 10000 == 0: print("spatii", sk, len(keep), flush=True)
        json.dump(keep, open(sp, "w")); print("spatii pastrate", len(keep), flush=True)
    keep = json.load(open(sp)); pp = os.path.join(CD, "props.json")
    P = json.load(open(pp)) if os.path.exists(pp) else {}
    ids = sorted(keep); todo = [i for i in ids if i not in P]
    for b in range(0, len(todo), 25):
        batch = todo[b:b + 25]; got = {i: [] for i in batch}; last = 0
        while True:
            qs = json.dumps(batch)
            r = q('{ proposals(first: 1000, where: {space_in: %s, created_gt: %d}, orderBy: "created", orderDirection: asc) '
                  '{ created end votes space { id } } }' % (qs, last))["proposals"]
            for x in r: got.setdefault(x["space"]["id"], []).append([x["created"], x["end"], x["votes"]])
            if len(r) < 1000: break
            last = r[-1]["created"]
        P.update(got); json.dump(P, open(pp, "w"))
        print("propuneri", b + len(batch), "/", len(todo), sum(len(v) for v in P.values()), flush=True)
    print("gata", len(P), flush=True)


if __name__ == "__main__":
    main()
