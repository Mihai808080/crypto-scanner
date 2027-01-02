"""Lot HA (2026-12-31): confirmarea lui GK-K1 (banda de zgomot long, reguli neschimbate) pe DAX (HistData GRXEUR 1m).
Sesiunea Xetra 09:00-17:30 Berlin = 102 bare de 5m. Reguli: preinregistrare-lotHA.md. Uz: python lotha.py tz | build | mde | run"""
import os, sys, json, math, glob, gzip, zipfile, statistics as st
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); GKD = os.path.join(HERE, "..", "lotGK_nasdaq_algovibes_20261231")
sys.path.insert(0, GKD); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import lotgk as L  # noqa
import run_lot as RL  # noqa
HD = os.path.join(HERE, "..", "perp_univ", ".cache", "lotHA", "hd"); CACHE = os.path.join(HERE, "..", "perp_univ", ".cache", "lotHA", "sesiuni.json.gz")
NB = 102; NEED = 97; GATE = 0.15; BER = ZoneInfo("Europe/Berlin"); NY = ZoneInfo("America/New_York"); EST = timezone(timedelta(hours=-5))
L.NB = NB


def rows(src_tz):
    for f in sorted(glob.glob(os.path.join(HD, "GRX_*.zip"))):
        z = zipfile.ZipFile(f); n = [x for x in z.namelist() if x.endswith(".csv")][0]
        for ln in z.read(n).decode().splitlines():
            p = ln.split(";")
            if len(p) < 5: continue
            dt = datetime.strptime(p[0], "%Y%m%d %H%M%S").replace(tzinfo=src_tz).astimezone(BER)
            yield dt, float(p[1]), float(p[2]), float(p[3]), float(p[4])


def tz_check():
    """media |r 1m| pe minut Berlin, iarna vs vara, pentru doua ipoteze de fus: NY cu DST si EST fix. Varful trebuie sa fie la 09:00."""
    for lab, tz in (("NY_DST", NY), ("EST_fix", EST)):
        acc = {}; prev = None
        for dt, o, h, l, c in rows(tz):
            if dt.year not in (2019, 2024): prev = None; continue
            if prev and (dt - prev[0]).seconds == 60:
                k = ("vara" if dt.dst() else "iarna", dt.hour * 60 + dt.minute); a = acc.setdefault(k, [0.0, 0]); a[0] += abs(c / prev[1] - 1); a[1] += 1
            prev = (dt, c)
        for sez in ("iarna", "vara"):
            top = sorted(((v[0] / v[1], m) for (s, m), v in acc.items() if s == sez and v[1] > 50), reverse=True)[:4]
            print(lab, sez, "minutele cu cea mai mare volatilitate (Berlin):", [f"{m // 60:02d}:{m % 60:02d} {x * 1e4:.1f}bp" for x, m in top])


def build(src_tz):
    mins = {}
    for dt, o, h, l, c in rows(src_tz):
        m = dt.hour * 60 + dt.minute - 540
        if 0 <= m < 510: mins.setdefault(dt.date().isoformat(), {})[m] = (o, h, l, c)
    out = []
    for d in sorted(mins):
        M = mins[d]
        if 0 not in M: continue
        bars = []; have = 0; pc = M[0][0]
        for b in range(NB):
            xs = [M[m] for m in range(5 * b, 5 * b + 5) if m in M]
            if xs: have += 1; bars.append([xs[0][0], max(x[1] for x in xs), min(x[2] for x in xs), xs[-1][3]]); pc = xs[-1][3]
            else: bars.append([pc, pc, pc, pc])
        if have >= NEED: out.append([d, bars])
    with gzip.open(CACHE, "wt") as f: json.dump(out, f)
    ys = {}
    for d, _ in out: ys[d[:4]] = ys.get(d[:4], 0) + 1
    print("sesiuni", len(out), ys)


def sessions():
    with gzip.open(CACHE, "rt") as f: return json.load(f)


def stage_mde():
    S = sessions(); e = L.noise_band(S, 1); Z = st.NormalDist().inv_cdf
    n = len(e); G = len({x["day"] for x in e}); rms = math.sqrt(sum(x["gross"] ** 2 for x in e) / n); deff = 1 + (n / G - 1) * 0.2
    m = (Z(0.975) + Z(0.8)) * rms * math.sqrt(deff / n)
    out = {"n": n, "zile": G, "rms_R": rms, "cost_mediu_R": sum(x["cost_r"] for x in e) / n, "risc_median_pct": sorted(x["risk_pct"] for x in e)[n // 2] * 100,
           "mde_m1": m, "gate": GATE, "passes_gate": m <= GATE, "sesiuni": len(S), "an_median": sorted(d[:4] for d, _ in S)[len(S) // 2]}
    print(out); json.dump(out, open(os.path.join(HERE, "mde_HA.json"), "w"), indent=1)


def stage_run():
    mde = json.load(open(os.path.join(HERE, "mde_HA.json")))
    if not mde["passes_gate"]: print("SARIT fara putere"); return
    RL.PRE = mde["an_median"]; S = sessions(); e = L.noise_band(S, 1); o = RL.an(e); p_ = o["primary"]
    c = {"p05_medie_pozitiva": p_["mean"] > 0 and p_["p"] < 0.05, "bate_null_95": o["null_pct"] >= 0.95, "ani_2din3": o["years_pos"] >= 2 / 3,
         "fara_top1_pozitiv": o["fara_top1"] > 0, "ambele_jumatati_pozitive": o["pre2019"] > 0 and o["post2019"] > 0}
    c["CONFIRMAT"] = all(c.values()); o["criterii"] = c
    print(f"K1 DAX: n={p_['n']} net={p_['mean']:+.3f}R CI[{p_['ci'][0]:+.3f};{p_['ci'][1]:+.3f}] p={p_['p']:.2g} brut={o['gross']:+.3f}R cost={o['cost_R']:.3f}R "
          f"net(cost x2)={o['net_hi_cost']:+.3f}R net%={o['net_pct']*100:+.4f}% castig={o['win']*100:.0f}% null={o['null_mean']:+.3f}R pct={o['null_pct']:.2f} "
          f"ani={o['years_pos']:.2f} fara_top1={o['fara_top1']:+.3f} inainte de {RL.PRE}={o['pre2019']:+.3f} dupa={o['post2019']:+.3f}")
    print("   ani", {y: (a, round(b, 3)) for y, (a, b) in o["years"].items()}); print("   CRITERII", c)
    json.dump(o, open(os.path.join(HERE, "results_lotHA.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "tz": tz_check()
    elif a == "build": build(NY if (len(sys.argv) < 3 or sys.argv[2] == "NY_DST") else EST)
    elif a == "mde": stage_mde()
    elif a == "run": stage_run()
