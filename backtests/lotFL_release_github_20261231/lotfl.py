"""Lot FL (2026-12-31, idee proprie, sursa noua): release-urile GitHub ale repo-ului oficial -> LONG. Reguli: preinregistrare-lotFL.md.
Harta moneda -> repo = cea din lotul FI (CoinGecko -> GitHub, fixata inainte de orice randament); un singur simbol per repo
(primul alfabetic). Release = ne-draft, ne-prerelease, data published_at (UTC) = ziua D. Intrare D+1 00:00 UTC, LONG.
H1: release care deschide o linie noua X.Y (major sau minor peste maximul anterior al repo-ului; primul release nu conteaza).
H2: orice release stabil. Racire 3 zile per moneda. Orizont primar 72h (24h descriptiv).
Null B: zile aleatoare ale aceleiasi monede (acelasi an, > 14 zile, aceeasi parte a EMA200).
Null C: zile fara release, potrivite pe randamentul monedei in ziua D."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
from datetime import datetime, timezone

M_LOT, M_CUM = 2, 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache")
START = S.ms("2020-06-01"); DAY = S.DAY
VER = re.compile(r"(\d+)\.(\d+)")
day = lambda iso: int(datetime.strptime(iso[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)


def releases():
    M = json.load(open(os.path.join(C, "lotFI", "map.json"))); R = json.load(open(os.path.join(C, "lotFL", "rel.json")))
    by_repo = {}
    for s in sorted(k for k in M if k != "_ids"):
        rp = (M[s] or {}).get("repo")
        if rp and rp in R and rp not in by_repo: by_repo[rp] = s
    out = {}
    for rp, s in by_repo.items():
        rows = sorted((r for r in R[rp] if r[1] and not r[2] and not r[3]), key=lambda r: r[1])
        mx, d = None, {}
        for tag, pub, _, _ in rows:
            D = day(pub); m = VER.search(tag or ""); new = False
            if m:
                v = (int(m.group(1)), int(m.group(2)))
                new = mx is not None and v > mx; mx = v if mx is None or v > mx else mx
            a, b = d.get(D, (0, 0)); d[D] = (max(a, int(new)), 1)
        if d: out[s] = d
    return out


def build(hk):
    rel = releases(); ev = []; info = {"coins": 0, "events": 0}
    for s, d in sorted(rel.items()):
        try:
            c, _ = S.coin(s)
        except Exception:
            continue
        days = sorted({r[0] // DAY * DAY for r in c.rows})
        sc = {D: d.get(D, (0, 0)) for D in days}
        is_ev = (lambda v: v[0] == 1) if hk == "H1" else (lambda v: v[1] == 1)
        e, _ = S.events(sc, is_ev, lambda v: v == (0, 0), 1, 0, f"FL-{hk}", START, cool_days=3, sym=s)
        for x in e: x["sym"] = s
        if e: info["coins"] += 1
        ev += e; S._C.pop(s, None)
    info["events"] = len(ev)
    return ev, info


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, M_LOT, M_CUM, os.path.join(here, "mde_FL.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFL.json"))
