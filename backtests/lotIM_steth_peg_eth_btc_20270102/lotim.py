"""Lot IM (2027-01-02, idee Mihai #2): abaterea stETH/ETH extrema (z pe 90 de zile) -> perechea 0,5 ETH - 0,5 BTC 24h.
Reguli: preinregistrare-lotIM.md. Motorul perechii si null-urile sunt copiate din lotHX (doar seria, pragurile si orizontul difera)."""
import json, math, os, sys, glob, random, bisect
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY; M_LOT = 4; GATE = 0.02; NM = "24"
START = int(datetime(2021, 1, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 8 * DAY
HYP = {"H1": (1, 1), "H2": (1, -1), "H3": (-1, -1), "H4": (-1, 1)}  # (parte z, directia perechii)


def zser():
    raw = json.load(open(os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotIM", "steth_eth.json")))
    x = {int(k) * 1000 - DAY: v[0] - 1 for k, v in raw.items()}; ds = sorted(x); z = {}
    for i, D in enumerate(ds):
        w = [x[u] for u in ds[max(0, i - 200):i] if D - 90 * DAY <= u < D]
        if len(w) >= 50:
            m = sum(w) / len(w); s = math.sqrt(sum((v - m) ** 2 for v in w) / (len(w) - 1))
            if s > 0: z[D] = (x[D] - m) / s
    return z


def isev(zv, side): return zv >= 2 if side > 0 else zv <= -2


def pair_events(z, side, d, ce, cb):
    hz = {NM: 24 * H}; last = -10 ** 15; ev = []
    for D in sorted(z):
        if D < START or D > LAST or not isev(z[D], side) or D - last < 24 * H: continue
        t = D + DAY + H
        a = ce.event(t - H, t, d, hz); b = cb.event(t - H, t, -d, hz)
        if a is None or b is None: continue
        last = D
        u = 0.5 * (a["u" + NM] + a["f" + NM]) - 0.5 * (b["u" + NM] + b["f" + NM])
        ev.append({"t": t, "dir": d, "symbol": "ETH-BTC", "u" + NM: u, "f" + NM: 0.0, "r" + NM: d * u, "cost": 0.5 * a["cost"] + 0.5 * b["cost"]})
    return ev


def stage_mde():
    z = zser(); ce, cb = K.Coin("ETHUSDT"), K.Coin("BTCUSDT"); out = {"zile_z": len(z), "gate": GATE}
    for tag, (side, d) in HYP.items():
        s = pair_events(z, side, d, ce, cb); m = K.mde(s, [NM], ckey=K.day_key, m_lot=M_LOT, m_cum=500)
        m["passes_gate"] = m[f"mde_{NM}_deff3_lot"] <= GATE; out[tag] = m
        yrs = {}
        for e in s: yrs[datetime.fromtimestamp(e["t"] / 1000, timezone.utc).year] = yrs.get(datetime.fromtimestamp(e["t"] / 1000, timezone.utc).year, 0) + 1
        print(tag, "n", m["n_events"], "sigma %.4f" % m["sigma_" + NM], "MDE deff3 lot %.4f" % m[f"mde_{NM}_deff3_lot"], "TRECE" if m["passes_gate"] else "SARIT", yrs, flush=True)
    json.dump(out, open(os.path.join(HERE, "mde_IM.json"), "w"), indent=1)


def one(D, d, ce, cb):
    t = D + DAY + H; hz = {NM: 24 * H}
    a = ce.event(t - H, t, d, hz); b = cb.event(t - H, t, -d, hz)
    if a is None or b is None: return None
    return d * (0.5 * (a["u" + NM] + a["f" + NM]) - 0.5 * (b["u" + NM] + b["f" + NM])) - (0.5 * a["cost"] + 0.5 * b["cost"])


def past(D, ce, cb):
    t = D + DAY + H; x0, x1, y0, y1 = ce.open_at(t - 24 * H), ce.open_at(t), cb.open_at(t - 24 * H), cb.open_at(t)
    return 0.5 * (x1 / x0 - 1) - 0.5 * (y1 / y0 - 1) if all((x0, x1, y0, y1)) else None


def stage_run():
    mde = json.load(open(os.path.join(HERE, "mde_IM.json"))); run = [t for t in HYP if mde[t]["passes_gate"]]
    z = zser(); ce, cb = K.Coin("ETHUSDT"), K.Coin("BTCUSDT"); YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
    days = [D for D in sorted(z) if START <= D <= LAST]; calm = sorted((past(D, ce, cb), D) for D in days if abs(z[D]) < 1 and past(D, ce, cb) is not None)
    cp = [x for x, _ in calm]; out = {"run": run}; ps = {}
    for tag in run:
        side, d = HYP[tag]; s = pair_events(z, side, d, ce, cb); net, keys, mB, pB, pC, yrs = [], [], {}, [], [], {}
        for e in s:
            D = (e["t"] - H) // DAY * DAY - DAY; v = e["r" + NM] - e["cost"]; net.append(v); keys.append(K.day_key(e))
            yrs.setdefault(YEAR(e["t"]), []).append(v); rng = random.Random(f"IM-{tag}-{D}")
            pool = [u for u in days if YEAR(u) == YEAR(D) and abs(u - D) > 14 * DAY]; nb = []
            for _ in range(300):
                if len(nb) >= 100 or not pool: break
                y = one(pool[rng.randrange(len(pool))], d, ce, cb)
                if y is not None: nb.append(y)
            for i, y in enumerate(nb): mB.setdefault(i, []).append(y)
            if nb: pB.append((v - K.mean(nb), K.day_key(e)))
            pr = past(D, ce, cb)
            if pr is not None:
                band = max(0.005, 0.25 * abs(pr)); lo, hi = bisect.bisect_left(cp, pr - band), bisect.bisect_right(cp, pr + band)
                cc = [u for _, u in calm[lo:hi] if abs(u - D) > 7 * DAY]; rng.shuffle(cc); nc = []
                for u in cc[:40]:
                    y = one(u, d, ce, cb)
                    if y is not None: nc.append(y)
                    if len(nc) >= 20: break
                if nc: pC.append((v - K.mean(nc), K.day_key(e)))
        prim = K.cl(net, keys); mBm = [K.mean(v) for v in mB.values() if len(v) >= 10]; srt = sorted(net)
        yok = [K.mean(v) for v in yrs.values() if len(v) >= 5]
        o = {"primary": prim, "gross": K.mean([e["r" + NM] for e in s]), "cost": K.mean([e["cost"] for e in s]),
             "nullB_pct": sum(1 for v in mBm if v < prim["mean"]) / len(mBm), "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
             "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None,
             "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())}, "years_pos_share": sum(1 for v in yok if v > 0) / len(yok),
             "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2]}
        ps[tag] = prim["p"]; out[tag] = o
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, 500)
    for tag in run:
        v = out[tag]; b = v["minus_nullB"]; c = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
        crit = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
                "dif_nullB_p05": b["mean"] > 0 and b["p"] < 0.05, "dif_nullC_p05": bool(v["minus_nullC"]) and c["mean"] > 0 and c["p"] < 0.05,
                "ani_2din3": v["years_pos_share"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        crit["CASTIGATOR"] = all(crit.values()); crit["holm_cum"] = bool(hc[tag]); v["verdict"] = crit; p = v["primary"]
        print(tag, HYP[tag], "n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]), "brut %.4f cost %.4f" % (v["gross"], v["cost"]),
              "| -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f fara top5 %.4f" % (b["mean"], b["p"], v["nullB_pct"], c["mean"], c["p"], v["median"], v["mean_without_top5pct"]))
        print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()}); print("   ", tag, "VERDICT", crit, flush=True)
    json.dump(out, open(os.path.join(HERE, "results_lotIM.json"), "w"), indent=1)


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
