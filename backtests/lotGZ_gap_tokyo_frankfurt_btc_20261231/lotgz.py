"""Lot GZ (2026-12-31, idee proprie): gap-ul de deschidere Nikkei (H1) si DAX (H2) -> BTC FADE 4h. Reguli: preinregistrare-lotGZ.md.
Intrare la open-ul barei BTC perp 5m de la deschidere + 5 min, iesire +4h. gap > 0 -> SHORT, < 0 -> LONG.
Null A: permutarea directiilor. Null C: semnul BTC de la inchiderea bursei (ziua precedenta) la deschidere.
POARTA (fixata inainte): MDE deff3 lot (m = 2) <= 0,40% pe 4h."""
import json, os, random, sys, time
from datetime import datetime, date
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotGX_gap_deschidere_sua_btc_20261231"))
import lotgx as G  # noqa
K = G.K; H = K.H
CD = os.path.join(K.data.CACHE, "lotGZ"); os.makedirs(CD, exist_ok=True)
MK = {"H1": ("^N225", "Asia/Tokyo", (9, 0), (15, 0)), "H2": ("^GDAXI", "Europe/Berlin", (9, 0), (17, 30))}
GATE = 0.0040; M_LOT = 2; M_CUM = 500; NPERM = 200; START = date(2020, 1, 2); END = date(2026, 11, 27)
HZ = {"4": 4 * H, "1": 1 * H, "24": 24 * H}


def fetch():
    for tag, (tk, *_r) in MK.items():
        p = os.path.join(CD, tk.strip("^") + ".json")
        if not os.path.exists(p):
            b = G._get(f"https://query1.finance.yahoo.com/v8/finance/chart/{tk.replace('^', '%5E')}?period1=1546300800&period2=1798761600&interval=1d")
            open(p, "wb").write(b); print(tk, len(b), flush=True); time.sleep(1)


def loc_ms(d, tz, hm):
    return int(datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=ZoneInfo(tz)).timestamp() * 1000)


def build(tag, px, c):
    tk, tz, op, cl = MK[tag]
    j = json.load(open(os.path.join(CD, tk.strip("^") + ".json"), encoding="utf-8"))["chart"]["result"][0]
    q = j["indicators"]["quote"][0]; eq = []
    for t, o, cc in zip(j["timestamp"], q["open"], q["close"]):
        if None in (o, cc) or o <= 0 or cc <= 0: continue
        eq.append((datetime.fromtimestamp(t, ZoneInfo(tz)).date(), o, cc))
    ev = []; stale = 0
    for i in range(1, len(eq)):
        d, o, _ = eq[i]; dp, _, cp = eq[i - 1]
        if not (START <= d <= END): continue
        if o == cp: stale += 1; continue
        g = o / cp - 1; t0 = loc_ms(d, tz, op); e0 = t0 + 5 * 60000; pc = loc_ms(dp, tz, cl)
        o0, b_open, b_pc, liq = px.get(e0), px.get(t0), px.get(pc), c.liq(e0)
        if None in (o0, b_open, b_pc, liq): continue
        dr = -1 if g > 0 else 1
        e = {"t": t0, "d": str(d), "gap": g, "dir": dr, "dirC": -1 if b_open > b_pc else 1, "cost": 2 * K.FEE + 2 * K.slip_for(liq)}
        ok = True
        for nm, hz in HZ.items():
            x = px.get(e0 + hz)
            if x is None: ok = False; break
            e["u" + nm] = x / o0 - 1; e["f" + nm] = c.fund_long(e0, e0 + hz); e["r" + nm] = dr * (e["u" + nm] + e["f" + nm])
        if ok: ev.append(e)
    return ev, stale


def all_events():
    px = G.btc_open(); c = K.Coin("BTCUSDT"); return {tag: build(tag, px, c) for tag in MK}


def stage_mde():
    out = {"gate": GATE}
    for tag, (s, stale) in all_events().items():
        m = K.mde(s, ["4"], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM); m["passes_gate"] = m["mde_4_deff3_lot"] <= GATE; m["stale_open_days"] = stale
        out[tag] = m
        print(tag, MK[tag][0], "n", m["n_events"], "fara open", stale, "sigma %.4f" % m["sigma_4"], "MDE %.4f" % m["mde_4_deff3_lot"],
              "TRECE" if m["passes_gate"] else "SARIT", "long %.2f" % m["share_long"], flush=True)
    json.dump(out, open(os.path.join(HERE, "mde_GZ.json"), "w"), indent=1)


def stage_run():
    mde = json.load(open(os.path.join(HERE, "mde_GZ.json"))); E = all_events(); run = [t for t in MK if mde[t]["passes_gate"]]
    out = {"run": run}; ps = {}
    for tag in run:
        s = E[tag][0]; out[tag] = {nm: G.evaluate(s, nm, f"GZ-{tag}-{nm}") for nm in HZ}; ps[tag] = out[tag]["4"]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in run:
        v = out[tag]["4"]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_perm_95": v["perm_pct"] >= 0.95,
             "dif_nullC_p05": v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
        for nm in HZ:
            w = out[tag][nm]; p = w["primary"]; b = w["minus_nullC"]
            print(tag, MK[tag][0], nm, "n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g brut %.4f" % (p["mean"], *p["ci"], p["p"], w["gross"]),
                  "| perm %.2f | -nullC %.4f p=%.3g | fara top5 %.4f" % (w["perm_pct"], b["mean"], b["p"], w["mean_without_top5pct"]))
        print("    ani 4h", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print("   ", tag, "VERDICT", c, flush=True)
    json.dump(out, open(os.path.join(HERE, "results_lotGZ.json"), "w"), indent=1)


if __name__ == "__main__":
    {"fetch": fetch, "mde": stage_mde, "run": stage_run}[sys.argv[1]]()
