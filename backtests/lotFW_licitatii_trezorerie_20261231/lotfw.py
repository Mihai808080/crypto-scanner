"""Lot FW (2026-12-31, idee proprie, sursa noua): cererea la licitatiile Trezoreriei SUA (bid-to-cover) -> BTC/ETH.
Reguli: preinregistrare-lotFW.md. Date: fiscaldata.treasury.gov, auctions_query (Note si Bond nominale, fara TIPS si FRN).
Pentru fiecare licitatie: procentila bid-to-cover fata de ultimele 12 licitatii cu acelasi termen original (redeschiderile incluse, min. 8). Ziua D = data licitatiei
(rezultatele apar la 13:00 ET). H1: procentila minima a zilei <= 0,2 (licitatie slaba, aversiune la risc) -> SHORT;
H2: procentila maxima a zilei >= 0,8 (licitatie puternica) -> LONG. Intrare D+1 01:00 UTC, BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv,
racire 2 zile. Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile fara licitatie (scor 0,5) si licitatii
cu procentila in [0,4; 0,6], potrivite pe randamentul zilei."""
import bisect, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFW"); START = S.ms("2020-06-01")


def auctions():
    out = []
    for r in json.load(open(os.path.join(CD, "auctions.json")))["data"]:
        if r["inflation_index_security"] == "Yes" or r["floating_rate"] == "Yes": continue
        if r["bid_to_cover_ratio"] in (None, "null", ""): continue
        m = re.match(r"(\d+)-Year(?: (\d+)-Month)?", r["security_term"])
        if not m: continue
        fam = round(int(m.group(1)) + int(m.group(2) or 0) / 12)  # redeschiderile (9 ani 11 luni) intra la termenul original (10 ani)
        out.append((r["auction_date"], f"{fam}Y", float(r["bid_to_cover_ratio"])))
    return sorted(out)


def score(kind):
    hist = {}; day = {}
    for d, term, b in auctions():
        h = hist.setdefault(term, [])
        if len(h) >= 8:
            prev = sorted(h[-12:]); p = bisect.bisect_left(prev, b) / len(prev); D = S.ms(d)
            day.setdefault(D, []).append(p)
        h.append(b)
    sc = {D: 0.5 for D in range(S.ms("2019-06-01"), S.ms("2026-12-31"), S.DAY)}
    for D, ps in day.items(): sc[D] = min(ps) if kind == "H1" else max(ps)
    return sc


def build(hk):
    sc = score(hk); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v <= 0.2) if hk == "H1" else (lambda v: v >= 0.8)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, -1 if hk == "H1" else 1, 1, f"FW-{hk}", START, cool_days=2, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_FW.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFW.json"))
