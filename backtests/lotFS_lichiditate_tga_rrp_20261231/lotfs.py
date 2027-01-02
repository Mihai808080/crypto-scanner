"""Lot FS (2026-12-31): lichiditatea din TGA + RRP (componentele zilnice ale "lichiditatii nete a Fed") -> BTC/ETH. Reguli: preinregistrare-lotFS.md.
Date: Daily Treasury Statement (api.fiscaldata.treasury.gov, sold TGA la inchidere, mil. USD) si NY Fed (reverse repo acceptat, USD).
L(D) = TGA(D) + RRP(D) pe zilele lucratoare din DTS (RRP lipsa = 0). X(D) = L(D) - L(cu 5 zile lucratoare inainte).
Procentila lui X fata de cele 252 de zile anterioare (min. 120). H1: X <= p20 (lichiditate injectata) -> LONG; H2: X >= p80 (drenata) -> SHORT.
Intrare D+2 00:00 UTC (DTS pentru D apare in D+1 la 16:00 ET). BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, racire 5 zile.
Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile cu p in [0,4; 0,6], potrivite pe randamentul zilei."""
import bisect, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFS"); START = S.ms("2020-06-01")


def score():
    tga = {}
    for r in json.load(open(os.path.join(CD, "tga.json"))):
        at, d = r["account_type"], r["record_date"]
        if at in ("Federal Reserve Account", "Treasury General Account (TGA)") and r["close_today_bal"] not in (None, "null"):
            tga[S.ms(d)] = float(r["close_today_bal"])
        elif at == "Treasury General Account (TGA) Closing Balance" and r["open_today_bal"] not in (None, "null"):
            tga[S.ms(d)] = float(r["open_today_bal"])
    rrp = {}
    for o in json.load(open(os.path.join(CD, "rrp.json"))):
        D = S.ms(o["operationDate"]); rrp[D] = rrp.get(D, 0.0) + float(o.get("totalAmtAccepted") or 0) / 1e6
    ks = sorted(tga); L = [tga[k] + rrp.get(k, 0.0) for k in ks]
    x = {ks[i]: L[i] - L[i - 5] for i in range(5, len(ks))}; kk = sorted(x); sc = {}
    for i, D in enumerate(kk):
        prev = sorted(x[k] for k in kk[max(0, i - 252):i])
        if len(prev) >= 120: sc[D] = bisect.bisect_left(prev, x[D]) / len(prev)
    return sc


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v <= 0.2) if hk == "H1" else (lambda v: v >= 0.8)
        e, _ = S.events(sc, f, lambda v: 0.4 <= v <= 0.6, 1 if hk == "H1" else -1, 24, f"FS-{hk}", START, cool_days=5, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_FS.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFS.json"))
