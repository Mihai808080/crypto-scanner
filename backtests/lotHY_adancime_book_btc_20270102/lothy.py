"""Lot HY (2027-01-02): prabusirea adancimii bookDepth BTCUSDT (+-1%, z <= -2 pe 90 de zile) -> continuare / revenire
fata de sensul zilei D. Reguli: preinregistrare-lotHY.md. mde: MDE deff3 lot (m = 4), poarta 2,00%; run: nulls + criterii."""
import bisect, json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY; M_LOT = 4; GATE = 0.02
LAST = K.END_MS - 4 * DAY
HYP = {"H1": (1, "24"), "H2": (-1, "24"), "H3": (1, "72"), "H4": (-1, "72")}  # (1 continuare / -1 revenire, orizont)
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
MS = lambda s: int(datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)


def zser():
    d = json.load(open(os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotHY", "BTCUSDT_depth.json")))
    x = {MS(k): math.log(v[0]) for k, v in d.items() if v[2] >= 1440 and v[0] > 0}; ds = sorted(x); z = {}
    for i, D in enumerate(ds):
        w = [x[u] for u in ds[max(0, i - 120):i] if D - 90 * DAY <= u < D]
        if len(w) >= 60:
            m = sum(w) / len(w); s = math.sqrt(sum((v - m) ** 2 for v in w) / (len(w) - 1))
            if s > 0: z[D] = (x[D] - m) / s
    return z


def dayret(c, D):
    a, b = c.open_at(D), c.open_at(D + DAY)
    return b / a - 1 if a and b else None


def trade(c, D, mode, nm):
    r = dayret(c, D)
    if r is None or r == 0: return None
    d = mode * (1 if r > 0 else -1); t = D + DAY + H
    return c.event(t - H, t, d, {nm: int(nm) * H})


def events(z, c, mode, nm):
    cool = int(nm) * H; last = -10 ** 15; ev = []
    for D in sorted(z):
        if D > LAST or z[D] > -2 or D - last < cool: continue
        e = trade(c, D, mode, nm)
        if e is None: continue
        last = D; e["D"] = D; ev.append(e)
    return ev


def stage_mde():
    z = zser(); c = K.Coin("BTCUSDT"); out = {"zile_z": len(z), "gate": GATE}
    for tag, (mode, nm) in HYP.items():
        s = events(z, c, mode, nm); m = K.mde(s, [nm], ckey=K.day_key, m_lot=M_LOT, m_cum=500)
        m["years"] = {y: sum(1 for e in s if YEAR(e["D"]) == y) for y in sorted({YEAR(e["D"]) for e in s})}
        m["passes_gate"] = m[f"mde_{nm}_deff3_lot"] <= GATE; out[tag] = m
        print(tag, "n", m["n_events"], "sigma %.4f" % m["sigma_" + nm], "MDE deff3 lot %.4f" % m[f"mde_{nm}_deff3_lot"], m["years"],
              "TRECE" if m["passes_gate"] else "SARIT", flush=True)
    json.dump(out, open(os.path.join(HERE, "mde_HY.json"), "w"), indent=1)


def stage_run():
    mde = json.load(open(os.path.join(HERE, "mde_HY.json"))); run = [t for t in HYP if mde[t]["passes_gate"]]
    z = zser(); c = K.Coin("BTCUSDT"); days = [D for D in sorted(z) if D <= LAST]
    calm = sorted((dayret(c, D), D) for D in days if abs(z[D]) < 1 and dayret(c, D) is not None); cp = [x for x, _ in calm]
    out = {"run": run}; ps = {}
    for tag in run:
        mode, nm = HYP[tag]; s = events(z, c, mode, nm); net, keys, mB, pB, pC, yrs = [], [], {}, [], [], {}
        for e in s:
            D = e["D"]; v = e["r" + nm] - e["cost"]; net.append(v); keys.append(K.day_key(e)); yrs.setdefault(YEAR(D), []).append(v)
            rng = random.Random(f"HY-{tag}-{D}"); pool = [u for u in days if YEAR(u) == YEAR(D) and abs(u - D) > 14 * DAY]; nb = []
            for _ in range(300):
                if len(nb) >= 100 or not pool: break
                y = trade(c, pool[rng.randrange(len(pool))], mode, nm)
                if y: nb.append(y["r" + nm] - y["cost"])
            for i, y in enumerate(nb): mB.setdefault(i, []).append(y)
            if nb: pB.append((v - K.mean(nb), K.day_key(e)))
            pr = dayret(c, D); band = max(0.01, 0.25 * abs(pr))
            lo, hi = bisect.bisect_left(cp, pr - band), bisect.bisect_right(cp, pr + band)
            cc = [u for _, u in calm[lo:hi] if abs(u - D) > 7 * DAY]; rng.shuffle(cc); nc = []
            for u in cc[:40]:
                y = trade(c, u, mode, nm)
                if y: nc.append(y["r" + nm] - y["cost"])
                if len(nc) >= 20: break
            if nc: pC.append((v - K.mean(nc), K.day_key(e)))
        prim = K.cl(net, keys); mBm = [K.mean(v) for v in mB.values() if len(v) >= 10]; srt = sorted(net)
        yok = [K.mean(v) for v in yrs.values() if len(v) >= 5]
        o = {"primary": prim, "gross": K.mean([e["r" + nm] for e in s]), "cost": K.mean([e["cost"] for e in s]),
             "nullB_pct": sum(1 for v in mBm if v < prim["mean"]) / len(mBm), "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
             "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None,
             "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())}, "years_pos_share": sum(1 for v in yok if v > 0) / len(yok),
             "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2]}
        ps[tag] = prim["p"]; out[tag] = o
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, 500)
    for tag in run:
        v = out[tag]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
        crit = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
                "dif_nullB_p05": b["mean"] > 0 and b["p"] < 0.05, "dif_nullC_p05": bool(v["minus_nullC"]) and cc["mean"] > 0 and cc["p"] < 0.05,
                "ani_2din3": v["years_pos_share"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        crit["CASTIGATOR"] = all(crit.values()); crit["holm_cum"] = bool(hc[tag]); v["verdict"] = crit; p = v["primary"]
        print(tag, HYP[tag], "n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]), "brut %.4f cost %.4f" % (v["gross"], v["cost"]),
              "| -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f fara top5 %.4f" % (b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"], v["median"], v["mean_without_top5pct"]))
        print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()}); print("   ", tag, "VERDICT", crit, flush=True)
    json.dump(out, open(os.path.join(HERE, "results_lotHY.json"), "w"), indent=1)


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
