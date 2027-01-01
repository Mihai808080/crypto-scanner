"""Lot HV (2027-01-02, idee Mihai): prima Coinbase orara pe BTC, z pe 90 de zile, 72h. Reguli: preinregistrare-lotHV.md.
P(h) = log(inchidere Coinbase BTC-USD / inchidere Binance SPOT BTCUSDT in ora h) (cache-ul lotului BB).
z(h) pe cele 2160 de ore anterioare (>= 1500 valide). |z| >= 2. H1 z>=2 long, H2 z>=2 short, H3 z<=-2 short, H4 z<=-2 long; 72h.
Pauza pe sens = orizontul. Intrare la open-ul barei perp de dupa h. Bani: % din notional (= risc alocat), net (evkit).
POARTA DE PUTERE (fixata inainte de MDE): 72h MDE deff3 lot <= 2.00%."""
import bisect, json, math, os, random, sys
from collections import deque
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
ZT = 2.0; WIN = 2160; MINW = 1500; NNULL = 200; NCTL = 30; M_CUM = 500; M_LOT = 4
GATE = {"72": 0.0200}
HYP = {"H1": (1, 1, "72"), "H2": (1, -1, "72"), "H3": (-1, -1, "72"), "H4": (-1, 1, "72")}  # (coada, sens, orizont)
START = int(datetime(2020, 1, 15, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 4 * DAY
CDIR = os.path.join(K.data.CACHE, "lotBB")
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def build():
    c = K.Coin("BTCUSDT"); R = c.rows
    cb = {int(k): v for k, v in json.load(open(os.path.join(CDIR, "cb_BTC.json"))).items()}
    bs = {int(k): v for k, v in json.load(open(os.path.join(CDIR, "bs_BTC.json"))).items()}
    P = {t: math.log(cb[t] / bs[t]) for t in cb if t in bs and cb[t] > 0 and bs[t] > 0}
    ts = sorted(P); z = {}; q = deque(); s1 = s2 = 0.0
    for t in ts:
        while q and q[0][0] < t - WIN * H:
            _, v = q.popleft(); s1 -= v; s2 -= v * v
        if len(q) >= MINW:
            n = len(q); m = s1 / n; var = (s2 - n * m * m) / (n - 1)
            if var > 0: z[t] = (P[t] - m) / math.sqrt(var)
        q.append((t, P[t])); s1 += P[t]; s2 += P[t] * P[t]
    em = ema([r[4] for r in R]); past = {}
    for t in z:
        x, y = c.open_at(t + H - 24 * H), c.open_at(t + H)
        if x and y: past[t] = y / x - 1
    cand = [t for t in sorted(z) if START <= t <= LAST and t in past and (t + H) in c.idx]
    side = {}
    for t in cand:
        i0 = c.idx[t + H]
        side[t] = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
    pools = {}
    for t in cand: pools.setdefault((YEAR(t), side[t]), []).append(t)
    calm = sorted((past[t], t) for t in cand if abs(z[t]) < 1)
    return c, P, z, past, cand, side, pools, calm


def events(state, tail, d, nm):
    c, P, z, past, cand, side, pools, calm = state
    hz = {nm: int(nm) * H}; cool = int(nm) * H; last = -10 ** 15; ev = []
    cpast = [x for x, _ in calm]
    for t in cand:
        if not ((tail == 1 and z[t] >= ZT) or (tail == -1 and z[t] <= -ZT)) or t - last < cool: continue
        e = c.event(t, t + H, d, hz)
        if e is None: continue
        last = t; e.update({"z": z[t], "P": P[t], "past24": past[t]})
        rng = random.Random(f"HV-{tail}-{d}-{nm}-{t}")
        pool = pools.get((YEAR(t), side[t]), []); e["nullB"] = []; tries = 0
        while pool and len(e["nullB"]) < NNULL and tries < NNULL * 5:
            tries += 1; u = pool[rng.randrange(len(pool))]
            if abs(u - t) <= 7 * DAY: continue
            y = c.event(u, u + H, d, hz)
            if y: e["nullB"].append(y["r" + nm] - y["cost"])
        band = max(0.005, 0.25 * abs(past[t]))
        lo, hi = bisect.bisect_left(cpast, past[t] - band), bisect.bisect_right(cpast, past[t] + band)
        cp = [u for _, u in calm[lo:hi] if abs(u - t) > 7 * DAY]; rng.shuffle(cp); e["nullC"] = []
        for u in cp[:NCTL * 2]:
            y = c.event(u, u + H, d, hz)
            if y: e["nullC"].append(y["r" + nm] - y["cost"])
            if len(e["nullC"]) >= NCTL: break
        ev.append(e)
    return ev


def stage_mde():
    st = build(); out = {"info": {"hours_P": len(st[1]), "hours_z": len(st[2]), "cand": len(st[4])}, "gate": GATE}
    for tag, (tail, d, nm) in HYP.items():
        s = events(st, tail, d, nm)
        m = K.mde(s, [nm], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM)
        m["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
        m["passes_gate"] = m[f"mde_{nm}_deff3_lot"] <= GATE[nm]; out[tag] = m
        print(tag, "n", m["n_events"], "G", m["clusters_G"], "sigma %.4f" % m["sigma_" + nm],
              "MDE deff3 lot %.4f" % m[f"mde_{nm}_deff3_lot"], "poarta", GATE[nm], "TRECE" if m["passes_gate"] else "SARIT", flush=True)
    json.dump(out, open(os.path.join(HERE, "mde_HV.json"), "w"), indent=1)


def stage_run():
    mde = json.load(open(os.path.join(HERE, "mde_HV.json")))
    run = [tag for tag in HYP if mde[tag]["passes_gate"]]
    st = build(); out = {"run": run}; ps = {}
    for tag in run:
        tail, d, nm = HYP[tag]; s = events(st, tail, d, nm)
        net = [e["r" + nm] - e["cost"] for e in s]; keys = [K.day_key(e) for e in s]
        prim = K.cl(net, keys); mB = []
        for r in range(NNULL):
            v = [e["nullB"][r] for e in s if len(e["nullB"]) > r]
            if v: mB.append(sum(v) / len(v))
        pB = [(x - K.mean(e["nullB"]), K.day_key(e)) for e, x in zip(s, net) if e["nullB"]]
        pC = [(x - K.mean(e["nullC"]), K.day_key(e)) for e, x in zip(s, net) if e["nullC"]]
        yrs = {}
        for e, v in zip(s, net): yrs.setdefault(YEAR(e["t"]), []).append(v)
        yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
        o = {"primary": prim, "gross": K.mean([e["r" + nm] for e in s]), "cost": K.mean([e["cost"] for e in s]),
             "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB),
             "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
             "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None,
             "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
             "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
             "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
             "win": sum(1 for v in net if v > 0) / len(net)}
        ps[tag] = prim["p"]; out[tag] = o
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in run:
        v = out[tag]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); v["verdict"] = c
        p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
        print(tag, HYP[tag], "n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
              "brut %.4f cost %.4f" % (v["gross"], v["cost"]),
              "| -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g" % (b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"]),
              "| med %.4f castig %.0f%% fara top5 %.4f" % (v["median"], 100 * v["win"], v["mean_without_top5pct"]))
        print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print("   ", tag, "VERDICT", c, flush=True)
    json.dump(out, open(os.path.join(HERE, "results_lotHV.json"), "w"), indent=1)


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
