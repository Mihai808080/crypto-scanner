"""Lot GH (2026-12-31): valuri de listari spot pe Binance -> BTC/ETH. Idee sarita pe 30 dec. doar pentru date incomplete (cache-ul perp
nu avea monedele delistate); acum sursa e completa: Binance CMS, catalogul 48 (2.326 de anunturi, iul. 2017 - dec. 2026).
Numar zilnic de tokeni anuntati pentru listare spot: titluri "Binance Will List ..." / "Binance Lists ..." (tickerele din paranteze, min. 1;
fara Futures/Margin/Earn/Convert/Pre-Market/Alpha). L(D) = suma pe ultimele 30 de zile (D inclus). p(D) = procentila lui L fata de cele
365 de zile anterioare (min. 300). H1: p >= 0,9 (val de listari, euforie si dilutie a atentiei) -> SHORT BTC/ETH. H2: p <= 0,1 -> LONG.
Ziua D = ziua UTC; intrare D+1 01:00 UTC, BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 3 zile.
Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: p in [0,4; 0,6]. Reguli: preinregistrare-lotGH.md."""
import os, sys, json, glob, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotGF"); START = S.ms("2020-06-01")
EXCL = re.compile(r"Futures|Margin|Earn|Convert|Pre-Market|Alpha|Options|Loan|Launchpool|Megadrop|HODLer|Copy Trading", re.I)


def counts():
    A = {}
    for f in glob.glob(os.path.join(CD, "p*.json")):
        c = json.load(open(f, encoding="utf8"))["data"]["catalogs"]
        if c:
            for a in c[0]["articles"]: A[a["code"]] = a
    n = {}
    for a in A.values():
        t = a["title"]
        if not re.match(r"^Binance (Will List|Lists) ", t) or EXCL.search(t): continue
        k = max(1, len(re.findall(r"\(([A-Z0-9]{2,12})\)", t))); D = a["releaseDate"] // S.DAY * S.DAY
        n[D] = n.get(D, 0) + k
    return n


def score():
    n = counts(); lo = min(n); hi = S.K.END_MS // S.DAY * S.DAY; L = {}; D = lo + 29 * S.DAY
    while D <= hi:
        L[D] = sum(n.get(D - i * S.DAY, 0) for i in range(30)); D += S.DAY
    return S.pct_prior(L, 365, 300)


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= 0.9) if hk == "H1" else (lambda v: v <= 0.1)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, -1 if hk == "H1" else 1, 1, f"GH-{hk}", START, cool_days=3, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_GH.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotGH.json"))
