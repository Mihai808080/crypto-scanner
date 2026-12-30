"""Lot DO (2026-12-31): expirarea lunara Deribit (ultima vineri a lunii, 08:00 UTC) pe BTC si ETH (perpetue Binance).
Reguli: preinregistrare-lotDO.md. H1: SHORT de miercuri 08:00 pana vineri 08:00 (48h) inaintea expirarii.
H2: LONG de vineri 08:00 pana sambata 08:00 (24h) dupa expirare. Null B: aceeasi fereastra in vinerile fara expirare lunara
(aceeasi moneda, acelasi an; 100 de extrageri). Null C: aceeasi fereastra exact cu o saptamana inainte (aceeasi moneda)."""
import json, math, os, random, sys
import statistics as st
from datetime import datetime, timezone, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY
NNULL, M_LOT, M_CUM = 100, 2, 320
SYMS = ["BTCUSDT", "ETHUSDT"]
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year
HYPS = {"H1": (-48 * H, -1, {"48": 48 * H}, "48"), "H2": (0, 1, {"24": 24 * H}, "24")}


def fridays():
    d = datetime(2020, 1, 3, 8, tzinfo=timezone.utc); out = []
    while d.timestamp() * 1000 < K.END_MS - 3 * DAY:
        out.append(d); d += timedelta(days=7)
    last = {}
    for f in out: last[(f.year, f.month)] = f
    exp = {int(f.timestamp() * 1000) for f in last.values()}
    return [int(f.timestamp() * 1000) for f in out], exp


def events():
    fr, exp = fridays(); ev = []
    for sym in SYMS:
        c = K.Coin(sym)
        for hyp, (off, d, hz, nm) in HYPS.items():
            base = {}
            for F in fr:
                e = c.event(F, F + off, d, hz)
                if e: base[F] = e
            for F in sorted(exp):
                if F not in base: continue
                e = dict(base[F]); e["hyp"] = hyp; e["exp"] = F; rng = random.Random(f"DO-{hyp}-{sym}-{F}")
                pool = [t for t in base if t not in exp and YEAR(t) == YEAR(F)]
                e["nullB"] = {nm: [base[t]["r" + nm] - base[t]["cost"] for t in [pool[rng.randrange(len(pool))] for _ in range(NNULL)]] if pool else []}
                p = F - 7 * DAY; e["nullC"] = {nm: [base[p]["r" + nm] - base[p]["cost"]] if p in base else []}
                ev.append(e)
    return ev


ck = lambda e: e["exp"]


def stage_mde():
    ev = events(); out = {}; z = st.NormalDist().inv_cdf
    for hyp, (_, _, _, nm) in HYPS.items():
        s = [e for e in ev if e["hyp"] == hyp]; o = K.mde(s, [nm], ckey=ck, m_lot=M_LOT, m_cum=M_CUM)
        g = {}
        for e in s: g.setdefault(e["exp"], []).append(e["u" + nm] + e["f" + nm])
        mu = [sum(v) / len(v) for v in g.values()]; G = len(mu); sdc = math.sqrt(sum(x * x for x in mu) / G)
        o["mde_clustere"] = (z(1 - 0.05 / (2 * M_LOT)) + z(0.8)) * sdc / math.sqrt(G); o["G_expirari"] = G
        out[hyp] = o; print(hyp, nm, "n", o["n_events"], "G", G, "sigma %.4f MDE deff3 %.4f clustere %.4f" % (o["sigma_" + nm], o[f"mde_{nm}_deff3_lot"], o["mde_clustere"]))
    json.dump(out, open(os.path.join(HERE, "mde_DO.json"), "w"), indent=1)


RUN = ["H1", "H2"]


def stage_run():
    ev = events(); out = {}; ps = {}
    for hyp in RUN:
        nm = HYPS[hyp][3]; s = [e for e in ev if e["hyp"] == hyp]
        net = [e["r" + nm] - e["cost"] for e in s]; keys = [ck(e) for e in s]; prim = K.cl(net, keys); mB = []
        for r in range(NNULL):
            v = [e["nullB"][nm][r] for e in s if len(e["nullB"][nm]) > r]
            if v: mB.append(sum(v) / len(v))
        pB = [(a - K.mean(e["nullB"][nm]), ck(e)) for e, a in zip(s, net) if e["nullB"][nm]]
        pC = [(a - e["nullC"][nm][0], ck(e)) for e, a in zip(s, net) if e["nullC"][nm]]
        yrs = {}
        for e, v in zip(s, net): yrs.setdefault(YEAR(e["t"]), []).append(v)
        yok = [K.mean(v) for v in yrs.values() if len(v) >= 10]; srt = sorted(net)
        o = {"primary": prim, "gross": K.mean([e["r" + nm] for e in s]), "cost": K.mean([e["cost"] for e in s]),
             "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB),
             "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]), "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]),
             "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())}, "years_pos_share_n10": sum(1 for v in yok if v > 0) / len(yok),
             "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2], "win": sum(1 for v in net if v > 0) / len(net),
             "by_coin": {sym: K.mean([a for e, a in zip(s, net) if e["symbol"] == sym]) for sym in SYMS},
             "quarterly": K.mean([a for e, a in zip(s, net) if datetime.fromtimestamp(e["exp"] / 1000, timezone.utc).month in (3, 6, 9, 12)])}
        out[hyp] = o; ps[hyp] = prim["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for hyp in RUN:
        v = out[hyp]; p = v["primary"]; b = v["minus_nullB"]; q = v["minus_nullC"]
        c = {"holm_lot": bool(hl[hyp]) and p["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": b["mean"] > 0 and b["p"] < 0.05, "dif_nullC_p05": q["mean"] > 0 and q["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n10"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[hyp]) and p["mean"] > 0; v["verdict"] = c
        print(hyp, "n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g brut %.4f cost %.4f | nullB %.4f pct %.2f -nullB %.4f p=%.3g | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
            p["mean"], *p["ci"], p["p"], v["gross"], v["cost"], v["nullB_mean"], v["nullB_pct"], b["mean"], b["p"], q["mean"], q["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
        print("    ani", {y: (a, round(m, 4)) for y, (a, m) in v["years"].items()}, "monede", {k: round(x, 4) for k, x in v["by_coin"].items()}, "trimestriale %.4f" % v["quarterly"])
        print(hyp, "VERDICT", c)
    json.dump(out, open(os.path.join(HERE, "results_lotDO.json"), "w"), indent=1)


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
