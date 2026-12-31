"""Lot GX (2026-12-31, idee Mihai): gap-ul de deschidere SPY -> BTC in primele 4h ale sesiunii US. Reguli: preinregistrare-lotGX.md.
gap(D) = open(D)*f(D) / (close(D-1)*f(D-1)) - 1, f = adjclose/close (Yahoo, ajustat la dividende).
Intrare la open-ul barei BTC perp 5m de la 9:35 NY, iesire 13:35 NY. H1: semnul gap-ului, toate zilele. H2: |gap| >= p80 (252 zile).
Null A: permutarea directiilor intre zile. Null C: semnul lui BTC de la 16:00 NY (ziua precedenta) la 9:30 NY.
POARTA (fixata inainte de MDE): MDE deff3 lot <= 0.40% pe 4h."""
import csv, gzip, io, json, os, random, sys, time, urllib.request, urllib.error, zipfile
from datetime import datetime, timezone, timedelta, date
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
NY = ZoneInfo("America/New_York"); H, DAY, M5 = K.H, K.DAY, 300000
CD = os.path.join(K.data.CACHE, "lotGX"); os.makedirs(CD, exist_ok=True)
GATE = 0.0040; M_LOT = 2; M_CUM = 500; NPERM = 200
START = date(2019, 10, 1); END = date(2026, 11, 27)
HZ = {"4": 4 * H, "1": 1 * H, "cl": 6 * H + 20 * 60000, "24": 24 * H}


def _get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(3 * (k + 1))
        except Exception:
            time.sleep(3 * (k + 1))
    raise RuntimeError(url)


def fetch():
    for tk in ("SPY", "QQQ"):
        p = os.path.join(CD, tk + ".json")
        if not os.path.exists(p):
            b = _get(f"https://query1.finance.yahoo.com/v8/finance/chart/{tk}?period1=1527811200&period2=1798761600&interval=1d&events=div")
            open(p, "wb").write(b); print(tk, len(b), flush=True); time.sleep(1)
    p = os.path.join(CD, "btc5m_old.json")
    if not os.path.exists(p):
        out = {}; m = datetime(2019, 9, 1)
        while m < datetime(2021, 12, 1):
            b = _get(f"https://data.binance.vision/data/futures/um/monthly/klines/BTCUSDT/5m/BTCUSDT-5m-{m:%Y-%m}.zip")
            if b:
                z = zipfile.ZipFile(io.BytesIO(b))
                for r in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
                    if r and r[0].isdigit(): out[int(r[0])] = float(r[1])
            m = (m.replace(day=28) + timedelta(days=5)).replace(day=1); time.sleep(0.3)
        json.dump(out, open(p, "w")); print("btc5m_old", len(out), flush=True)


def equity(tk):
    j = json.load(open(os.path.join(CD, tk + ".json"), encoding="utf-8"))["chart"]["result"][0]
    q = j["indicators"]["quote"][0]; adj = j["indicators"]["adjclose"][0]["adjclose"]; out = []
    for t, o, c, a in zip(j["timestamp"], q["open"], q["close"], adj):
        if None in (o, c, a) or o <= 0 or c <= 0: continue
        out.append((datetime.fromtimestamp(t, NY).date(), o, c, a / c))
    return out


def btc_open():
    px = {int(k): v for k, v in json.load(open(os.path.join(CD, "btc5m_old.json"))).items()}
    for r in json.load(gzip.open(os.path.join(K.data.CACHE, "k5_BTCUSDT.json.gz"))): px[r[0]] = r[1]
    return px


def ny_ms(d, hh, mm):
    return int(datetime(d.year, d.month, d.day, hh, mm, tzinfo=NY).timestamp() * 1000)


def build(tk="SPY"):
    eq = equity(tk); px = btc_open(); c = K.Coin("BTCUSDT"); ev = []; ag = []
    for i in range(1, len(eq)):
        d, o, _, f = eq[i]; dp, _, cp, fp = eq[i - 1]
        g = o * f / (cp * fp) - 1; ag.append(abs(g))
        prior = ag[max(0, len(ag) - 1 - 252):len(ag) - 1]
        if not (START <= d <= END) or g == 0: continue
        t0 = ny_ms(d, 9, 30); e0 = t0 + 5 * 60000; pc = ny_ms(dp, 16, 0)
        o0 = px.get(e0); b_open = px.get(t0); b_pc = px.get(pc); liq = c.liq(e0)
        if None in (o0, b_open, b_pc, liq): continue
        dr = 1 if g > 0 else -1
        e = {"t": t0, "d": str(d), "gap": g, "dir": dr, "pct": (sum(1 for x in prior if x < abs(g)) / len(prior)) if len(prior) >= 200 else None,
             "dirC": 1 if b_pc and b_open > b_pc else -1, "cost": 2 * K.FEE + 2 * K.slip_for(liq)}
        ok = True
        for nm, hz in HZ.items():
            x = px.get(e0 + hz)
            if x is None: ok = False; break
            e["u" + nm] = x / o0 - 1; e["f" + nm] = c.fund_long(e0, e0 + hz); e["r" + nm] = dr * (e["u" + nm] + e["f" + nm])
        if ok: ev.append(e)
    return ev


def subsets(ev):
    return {"H1": ev, "H2": [e for e in ev if e["pct"] is not None and e["pct"] >= 0.8]}


def stage_mde():
    ev = build(); out = {"gate": GATE, "days": len(ev)}
    for tag, s in subsets(ev).items():
        m = K.mde(s, ["4"], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM); m["passes_gate"] = m["mde_4_deff3_lot"] <= GATE
        m["years"] = {y: sum(1 for e in s if K.year_key(e) == y) for y in sorted({K.year_key(e) for e in s})}; out[tag] = m
        print(tag, "n", m["n_events"], "sigma %.4f" % m["sigma_4"], "MDE deff3 lot %.4f" % m["mde_4_deff3_lot"],
              "poarta", GATE, "TRECE" if m["passes_gate"] else "SARIT", "long %.2f" % m["share_long"], flush=True)
    json.dump(out, open(os.path.join(HERE, "mde_GX.json"), "w"), indent=1)


def evaluate(s, nm, seed):
    net = [e["r" + nm] - e["cost"] for e in s]; keys = [K.day_key(e) for e in s]; prim = K.cl(net, keys)
    rng = random.Random(seed); dirs = [e["dir"] for e in s]; perm = []
    for _ in range(NPERM):
        rng.shuffle(dirs); perm.append(K.mean([dd * (e["u" + nm] + e["f" + nm]) - e["cost"] for dd, e in zip(dirs, s)]))
    nc = [x - (e["dirC"] * (e["u" + nm] + e["f" + nm]) - e["cost"]) for x, e in zip(net, s)]
    yrs = {}
    for e, v in zip(s, net): yrs.setdefault(K.year_key(e), []).append(v)
    yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
    return {"primary": prim, "gross": K.mean([e["r" + nm] for e in s]), "cost": K.mean([e["cost"] for e in s]),
            "perm_p95": sorted(perm)[int(0.95 * NPERM)], "perm_pct": sum(1 for v in perm if v < prim["mean"]) / NPERM,
            "minus_nullC": K.cl(nc, keys), "agree_C": sum(1 for e in s if e["dir"] == e["dirC"]) / len(s),
            "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
            "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
            "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "win": sum(1 for v in net if v > 0) / len(net)}


def stage_run():
    mde = json.load(open(os.path.join(HERE, "mde_GX.json"))); ev = build(); sub = subsets(ev)
    run = [t for t in ("H1", "H2") if mde[t]["passes_gate"]]; out = {"run": run}; ps = {}
    for tag in run:
        o = {nm: evaluate(sub[tag], nm, f"GX-{tag}-{nm}") for nm in HZ}; out[tag] = o; ps[tag] = o["4"]["primary"]["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in run:
        v = out[tag]["4"]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_perm_95": v["perm_pct"] >= 0.95,
             "dif_nullC_p05": v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
        for nm in HZ:
            w = out[tag][nm]; p = w["primary"]; b = w["minus_nullC"]
            print(tag, nm, "n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]), "brut %.4f cost %.4f" % (w["gross"], w["cost"]),
                  "| perm pct %.2f | -nullC %.4f p=%.3g (acord %.2f) | castig %.0f%% fara top5 %.4f" % (w["perm_pct"], b["mean"], b["p"], w["agree_C"], 100 * w["win"], w["mean_without_top5pct"]))
        print("    ani 4h", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print("   ", tag, "VERDICT", c, flush=True)
    q = subsets(build("QQQ"))["H1"]; out["QQQ_H1_descriptiv"] = {nm: evaluate(q, nm, f"GX-QQQ-{nm}") for nm in ("4",)}
    w = out["QQQ_H1_descriptiv"]["4"]; print("QQQ H1 4h descriptiv n", w["primary"]["n"], "net %.4f p=%.3g brut %.4f" % (w["primary"]["mean"], w["primary"]["p"], w["gross"]))
    json.dump(out, open(os.path.join(HERE, "results_lotGX.json"), "w"), indent=1)


if __name__ == "__main__":
    {"fetch": fetch, "mde": stage_mde, "run": stage_run}[sys.argv[1]]()
