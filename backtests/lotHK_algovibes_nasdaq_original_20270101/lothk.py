"""Lot HK (1 ian. 2027): trei strategii Algovibes pe piata originala (indicele Nasdaq 100, HistData NSXUSD 1m, ora New York),
cu regulile din videoclipuri/lucrari. Reguli: preinregistrare-lotHK.md. Unitate: randament net % pe tranzactie (notional fix 1x),
cost 1,5 bp pe picior (ca GK/GP).
H1 banda de zgomot ORIGINALA (Zarattini-Aziz-Barbon 2024; video 'The Only Day Trading Strategy I Couldn't Break'), ambele sensuri.
H2 ORB pe prima bara de 5m (Zarattini-Aziz 2023; video 'I Hate That I Couldn't Break...'), stop la capatul opus, tinta 10R.
H3 fade dupa raportul de locuri de munca (video 'The Market Lies at 8:30 AM'): contra miscarii 08:30-08:35, pana la 09:30."""
import glob, json, math, os, random, statistics as st, sys, zipfile, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lotGK_nasdaq_algovibes_20261231"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from nqdata import sessions, NB  # noqa
from backtests.search import stats2  # noqa
CL = 0.00015; NPERM = 1000; M_LOT = 3; M_CUM = 500
CHK = [t for t in range(NB) if (30 + 5 * (t + 1)) % 30 == 0 and 5 <= t <= 71]   # bare care se inchid la 10:00, 10:30 ... 15:30
CD = os.path.join(HERE, "..", "perp_univ", ".cache")
D = lambda s: dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def h1_band(S=None):
    """sigma(t) = media pe ultimele 14 sesiuni a |close(t)/open - 1|; banda sus = max(open, close ieri)*(1+sigma), jos = min(...)*(1-sigma).
    La fiecare verificare (inchiderea barei de 10:00, 10:30, ..., 15:30): plat si close > sus -> long; plat si close < jos -> short;
    long si close <= sus -> iese (si intra short daca close < jos); simetric la short. Executie la open-ul barei urmatoare; flat la 16:00.
    VWAP-ul din regula originala lipseste (fara volum) -> iesirea e doar la reintrarea in banda."""
    S = S or sessions(); out = []
    moves = [[abs(b[t][3] / b[0][0] - 1) for t in range(NB)] for _, b in S]
    for k in range(14, len(S)):
        d0, B = S[k]; pd, PB = S[k - 1]
        if (D(d0) - D(pd)).days > 4: continue
        o, pc = B[0][0], PB[-1][3]; sig = [sum(moves[k - q][t] for q in range(1, 15)) / 14 for t in range(NB)]
        pos, ent, ed = 0, None, None
        for t in CHK:
            c = B[t][3]; up, dn = max(o, pc) * (1 + sig[t]), min(o, pc) * (1 - sig[t]); px = B[t + 1][0]
            want = 1 if c > up else (-1 if c < dn else 0)
            if pos == 1 and c > up: continue
            if pos == -1 and c < dn: continue
            if pos != 0:
                g = pos * (px / ent - 1); out.append({"d": D(d0), "dir": pos, "gross": g, "net": g - 2 * CL}); pos = 0
            if want != 0: pos, ent = want, px
        if pos != 0:
            g = pos * (B[-1][3] / ent - 1); out.append({"d": D(d0), "dir": pos, "gross": g, "net": g - 2 * CL})
    return out


def h2_orb(S=None):
    """prima bara 09:30-09:35: verde -> long la open-ul barei 2, rosie -> short, doji -> nimic. Stop la minimul (maximul) primei bare,
    tinta 10R, altfel iesire la 16:00. Pe o bara care atinge si stopul si tinta se ia stopul; gap peste stop/tinta -> open-ul barei."""
    S = S or sessions(); out = []
    for d0, B in S:
        f = B[0]
        if f[3] == f[0]: continue
        d = 1 if f[3] > f[0] else -1; e = B[1][0]; stop = f[2] if d == 1 else f[1]; risk = d * (e - stop)
        if risk <= 0: continue
        tgt = e + d * 10 * risk; px = None
        for m in range(1, NB):
            bo, bh, bl = B[m][0], B[m][1], B[m][2]
            if m > 1 and ((bo <= stop) if d == 1 else (bo >= stop)): px = bo; break
            if (bl <= stop) if d == 1 else (bh >= stop): px = stop; break
            if m > 1 and ((bo >= tgt) if d == 1 else (bo <= tgt)): px = bo; break
            if (bh >= tgt) if d == 1 else (bl <= tgt): px = tgt; break
        if px is None: px = B[-1][3]
        g = d * (px / e - 1); out.append({"d": D(d0), "dir": d, "gross": g, "net": g - 2 * CL, "R": d * (px - e) / risk})
    return out


def nfp_days():
    j = json.load(open(os.path.join(CD, "lotHJ", "dates.json")))["nfp"].split(",")
    j += open(os.path.join(CD, "lotHK", "nfp_2010_2018.txt")).read().strip().split(",")
    return sorted({dt.date(int(x[4:]), int(x[:2]), int(x[2:4])) for x in j})


def minutes(days):
    want = {d.strftime("%Y%m%d") for d in days}; out = {}
    for f in sorted(glob.glob(os.path.join(CD, "lotGK", "hd", "NSX_*.zip"))):
        z = zipfile.ZipFile(f); n = [x for x in z.namelist() if x.endswith(".csv")][0]
        for ln in z.read(n).decode().splitlines():
            if ln[:8] not in want: continue
            p = ln.split(";"); t = p[0].split()[1]; m = int(t[:2]) * 60 + int(t[2:4])
            if 8 * 60 + 25 <= m <= 9 * 60 + 30: out.setdefault(ln[:8], {})[m] = (float(p[1]), float(p[4]))   # (open, close)
    return out


def h3_nfp():
    """ref = open-ul minutului 08:30 (pretul dinaintea publicarii); miscarea = close-ul minutului 08:34 - ref. Intrare CONTRA miscarii
    la open-ul minutului 08:35, iesire la open-ul minutului 09:30. Ziua intra doar daca exista minutele 08:30, 08:34, 08:35 si 09:30."""
    days = [d for d in nfp_days() if dt.date(2010, 11, 15) <= d <= dt.date(2026, 11, 13)]; M = minutes(days); out = []; miss = 0
    for d in days:
        x = M.get(d.strftime("%Y%m%d"), {})
        if not all(k in x for k in (510, 514, 515, 570)): miss += 1; continue
        mv = x[514][1] - x[510][0]
        if mv == 0: continue
        dirn = -1 if mv > 0 else 1; e, ex = x[515][0], x[570][0]; g = dirn * (ex / e - 1)
        out.append({"d": d, "dir": dirn, "gross": g, "net": g - 2 * CL})
    return out, {"zile_nfp": len(days), "lipsa_minute": miss}


HYPS = {"H1": lambda: h1_band(), "H2": lambda: h2_orb(), "H3": lambda: h3_nfp()[0]}
ZM = st.NormalDist().inv_cdf(1 - 0.05 / (2 * M_LOT)) + st.NormalDist().inv_cdf(0.8)


def stage_mde():
    out = {}
    for h, f in HYPS.items():
        t = f(); x = [v["net"] for v in t]; n = len(x); rms = math.sqrt(sum(v * v for v in x) / n)
        out[h] = {"n": n, "rms_pct": rms * 100, "mde_pct": ZM * rms / math.sqrt(n) * 100, "ani": dict(sorted({y: sum(1 for v in t if v["d"].year == y) for y in {v["d"].year for v in t}}.items()))}
        if h == "H3": out[h]["info"] = h3_nfp()[1]
        print(h, out[h])
    json.dump(out, open(os.path.join(HERE, "mde_HK.json"), "w"), indent=1)


def summarize(t, ymin):
    x = [v["net"] for v in t]; n = len(x); m = sum(x) / n; se = st.stdev(x) / math.sqrt(n); p = 2 * (1 - st.NormalDist().cdf(abs(m / se)))
    sg = [v["dir"] for v in t]; g = [v["gross"] * v["dir"] for v in t]; rng = random.Random("HK" + str(n)); perm = []
    for _ in range(NPERM):
        rng.shuffle(sg); perm.append(sum(s * a - 2 * CL for s, a in zip(sg, g)) / n)
    pct = sum(1 for v in perm if v < m) / len(perm); ys = {}
    for v in t: ys.setdefault(v["d"].year, []).append(v["net"])
    yok = [sum(a) / len(a) for a in ys.values() if len(a) >= ymin]; srt = sorted(x)
    pre = [v["net"] for v in t if v["d"].year < 2019]; post = [v["net"] for v in t if v["d"].year >= 2019]
    p20 = [v["net"] for v in t if v["d"].year < 2020]
    lg = [v["net"] for v in t if v["dir"] == 1]; sh = [v["net"] for v in t if v["dir"] == -1]
    k1 = int(n * 0.99)
    o = {"n": n, "mean_pct": m * 100, "ci": [(m - 1.96 * se) * 100, (m + 1.96 * se) * 100], "p": p, "gross_pct": sum(v["gross"] for v in t) / n * 100,
         "win": sum(1 for v in x if v > 0) / n, "perm_mean_pct": sum(perm) / len(perm) * 100, "perm_pct": pct,
         "long": [len(lg), sum(lg) / len(lg) * 100 if lg else None], "short": [len(sh), sum(sh) / len(sh) * 100 if sh else None],
         "pre2019": sum(pre) / len(pre) * 100, "post2019": sum(post) / len(post) * 100, "inainte_2020_nevazut_de_video": [len(p20), sum(p20) / len(p20) * 100],
         "fara_top1_pct": sum(srt[:k1]) / k1 * 100, "ani_poz": f"{sum(1 for v in yok if v > 0)}/{len(yok)}",
         "years": {y: [len(a), sum(a) / len(a) * 100] for y, a in sorted(ys.items())},
         "cost_sens_net_pct": {str(c): (sum(v["gross"] for v in t) / n - 2 * c) * 100 for c in (0, 0.00015, 0.0003, 0.0005)}}
    if "R" in t[0]: o["R_mediu_brut"] = sum(v["R"] for v in t) / n
    c = {"p_si_medie": m > 0, "bate_permutare_95": pct >= 0.95, "ani_2din3": sum(1 for v in yok if v > 0) / len(yok) >= 2 / 3 if yok else False,
         "fara_top1_pozitiv": o["fara_top1_pct"] > 0, "ambele_jumatati": o["pre2019"] > 0 and o["post2019"] > 0}
    return o, c


def stage_run(run):
    out, ps = {}, {}
    for h in run:
        t = HYPS[h](); o, c = summarize(t, 8 if h == "H3" else 30); out[h] = {"res": o, "crit": c}; ps[h] = o["p"]
    hl = stats2.holm(ps, 0.05, M_LOT); hc = stats2.holm(ps, 0.05, M_CUM)
    for h in run:
        c = out[h]["crit"]; c["p_si_medie"] = bool(hl[h]) and c["p_si_medie"]; c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[h])
        o = out[h]["res"]
        print(f"{h}: n={o['n']} net={o['mean_pct']:+.4f}%/tr CI[{o['ci'][0]:+.4f};{o['ci'][1]:+.4f}] p={o['p']:.4f} brut={o['gross_pct']:+.4f}% castig={o['win']*100:.0f}% "
              f"perm={o['perm_mean_pct']:+.4f}% pct={o['perm_pct']:.2f} long={o['long']} short={o['short']} pre2019={o['pre2019']:+.4f} post2019={o['post2019']:+.4f} "
              f"<2020={o['inainte_2020_nevazut_de_video']} faraTop1={o['fara_top1_pct']:+.4f} ani={o['ani_poz']}" + (f" R={o['R_mediu_brut']:+.3f}" if "R_mediu_brut" in o else ""))
        print("   cost", {k: round(v, 4) for k, v in o["cost_sens_net_pct"].items()}); print("   ani", {y: (a, round(b, 3)) for y, (a, b) in o["years"].items()}); print("   VERDICT", c)
    json.dump(out, open(os.path.join(HERE, "results_lotHK.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    if sys.argv[1] == "mde": stage_mde()
    else: stage_run(tuple(sys.argv[2].split(",")))
