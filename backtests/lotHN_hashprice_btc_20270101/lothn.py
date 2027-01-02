"""Lot HN (2027-01-01): hashprice BTC (venitul minerilor pe unitatea de hash) pe 7 zile -> BTC. Reguli: preinregistrare-lotHN.md.
HP(D) = (144 * subventia(D) + comisioane(D)) * pret(D) / dificultate(D)   [proportional cu $/TH/zi]
subventia: 12,5 pana la 2020-05-11, 6,25 pana la 2024-04-20, apoi 3,125. Comisioane = FeeTotNtv Coin Metrics (cache lotBT),
dificultatea = blockchain.info (cache lotCM), pretul = inchiderea BTCUSDT perp la 23:00 UTC.
x(D) = HP(D)/HP(D-7) - 1; p = percentila fata de 365 de zile anterioare (>= 250).
H1 p<=0,10 -> LONG 72h (capitulare miner); H2 p>=0,90 -> SHORT 72h (pauza 3 zile); H3/H4 aceleasi pe 24h (pauza 1 zi)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "72", "H2": "72", "H3": "24", "H4": "24"}
START = S.ms("2020-12-01")
C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache")


def subsidy(t):
    return 12.5 if t < S.ms("2020-05-11") else 6.25 if t < S.ms("2024-04-20") else 3.125


def hp():
    fee = {S.ms(x["time"][:10]): float(x["FeeTotNtv"]) for x in json.load(open(os.path.join(C, "lotBT", "cm.json"))) if x.get("asset") == "btc" and x.get("FeeTotNtv")}
    dj = json.load(open(os.path.join(C, "lotCM", "difficulty.json")))["values"]
    dd = sorted((int(p["x"]) * 1000 // S.DAY * S.DAY, float(p["y"])) for p in dj)
    diff, j = {}, 0
    c = S.K.Coin("BTCUSDT")
    px = {r[0] - 23 * S.H: r[4] for r in c.rows if (r[0] // S.H) % 24 == 23}
    for D in sorted(px):
        while j + 1 < len(dd) and dd[j + 1][0] <= D: j += 1
        if dd[j][0] <= D: diff[D] = dd[j][1]  # ultima valoare publicata <= D (fara privire in viitor)
    return {D: (144 * subsidy(D) + fee[D]) * px[D] / diff[D] for D in px if D in fee and D in diff and diff[D] > 0}


def score():
    h = hp(); x = {D: h[D] / h[D - 7 * S.DAY] - 1 for D in h if D - 7 * S.DAY in h}
    return S.pct_prior(x, 365, 250)


def mk(tag, is_ev, sgn, cool):
    def f():
        return S.events(score(), is_ev, lambda q: 0.3 <= q <= 0.7, sgn, 1, "HN-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", lambda q: q <= 0.10, +1, 3), "H2": mk("H2", lambda q: q >= 0.90, -1, 3),
        "H3": mk("H3", lambda q: q <= 0.10, +1, 1), "H4": mk("H4", lambda q: q >= 0.90, -1, 1)}


def dup():  # suprapunerea cu extremele randamentului BTC pe 7 zile (descriptiv) si cu CM-H1 (hashrate)
    p = score(); c = S.K.Coin("BTCUSDT")
    px = {r[0] - 23 * S.H: r[4] for r in c.rows if (r[0] // S.H) % 24 == 23}
    r7 = S.pct_prior({D: px[D] / px[D - 7 * S.DAY] - 1 for D in px if D - 7 * S.DAY in px}, 365, 250)
    out = {}
    for h, f in (("jos", lambda q: q <= 0.1), ("sus", lambda q: q >= 0.9)):
        a = {t for t, v in p.items() if f(v) and START <= t <= S.LAST}; b = {t for t, v in r7.items() if f(v) and START <= t <= S.LAST}
        out[h] = {"zile": len(a), "btc_r7": len(b), "comune": len(a & b), "jaccard": round(len(a & b) / max(1, len(a | b)), 3)}
    json.dump(out, open(os.path.join(HERE, "dup_HN.json"), "w"), indent=1); print(out)


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HN.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHN.json"))
