"""Lot BE (2026-12-29): CONFIRMAREA BC H2 pe cele 42 de monede scoase din univers ca "vazute" (nevazute pentru BC).
Reguli: preinregistrare-lotBE.md. Refoloseste NESCHIMBAT lotbc.premium si lotbc.job (ZT 2,5, 72h, null B, null C);
mediana zilnica (referinta) se calculeaza pe universul BC (A + seif) si se aplica monedelor noi."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotBC_volum_coreean_20261229"))
import evkit as K  # noqa
import lotbc as B  # noqa
M_CUM = 167


def new_pairs():
    u = json.load(open(os.path.join(K.HERE, "universe.json"), encoding="utf-8"))
    out = {}
    for sym, why in u["dropped"].items():
        if why != "vazut": continue
        scale = 1e6 if sym.startswith("1000000") else 1e3 if sym.startswith("1000") else 1.0
        base = sym[:-4][{1e6: 7, 1e3: 4, 1.0: 0}[scale]:]
        if os.path.exists(os.path.join(B.UPDIR, f"days_{base}.json")): out[base] = (sym, scale)
    return out


def fetch():
    syms = [s for s, _ in new_pairs().values()]
    def one(s):
        K.data.klines(s); K.data.funding(s); return s
    with ThreadPoolExecutor(3) as ex:
        for s in ex.map(one, syms): print("ok", s, flush=True)


def events():
    from multiprocessing import Pool
    ref, new = B.pairs(), new_pairs()
    assert not set(ref) & set(new)
    with Pool(4) as pool:
        PR = dict(pool.map(B.premium, [(b, s, sc) for b, (s, sc) in ref.items()]))
        PN = dict(pool.map(B.premium, [(b, s, sc) for b, (s, sc) in new.items()]))
    byday = {}
    for b, p in PR.items():
        for t, v in p.items(): byday.setdefault(t, []).append(v)
    med = {t: (sorted(q[0] for q in v)[len(v) // 2], sorted(q[1] for q in v)[len(v) // 2])
           for t, v in byday.items() if len(v) >= B.MIN_COINS}
    X = {b: {t: (v[0] - med[t][0], v[1] - med[t][1]) for t, v in p.items() if t in med} for b, p in PN.items()}
    args = [(b, new[b][0], X[b]) for b in X if len(X[b]) > B.MINW + 5]
    with Pool(4) as pool: res = pool.map(B.job, args)
    ev = [e for r, _ in res for e in r]
    return ev, {"new_pairs": len(new), "coins_with_x": len(args), "coin_days_with_z": sum(n for _, n in res),
                "events": len(ev), "coins_with_events": len({e["base"] for e in ev})}


def stage_mde():
    ev, info = events(); out = {"info": info}
    out["SHORT"] = K.mde(ev, ["72"], ckey=K.day_key, m_lot=2, m_cum=M_CUM)
    out["SHORT"]["years"] = {y: sum(1 for e in ev if B.YEAR(e["t"]) == y) for y in sorted({B.YEAR(e["t"]) for e in ev})}
    json.dump(out, open(os.path.join(HERE, "mde_BE.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run():
    ev, info = events(); nm = "72"
    net = [e["r72"] - e["cost"] for e in ev]; keys = [K.day_key(e) for e in ev]
    prim = K.cl(net, keys); mB = []
    for r in range(B.NNULL):
        v = [e["nullB"][nm][r] for e in ev if len(e["nullB"][nm]) > r]
        if v: mB.append(sum(v) / len(v))
    pB = [(e["r72"] - e["cost"] - K.mean(e["nullB"][nm]), K.day_key(e)) for e in ev if e["nullB"][nm]]
    pC = [(e["r72"] - e["cost"] - K.mean(e["nullC"][nm]), K.day_key(e)) for e in ev if e["nullC"][nm]]
    yrs = {}
    for e, v in zip(ev, net): yrs.setdefault(B.YEAR(e["t"]), []).append(v)
    yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
    o = {"info": info, "primary": prim, "gross": K.mean([e["r72"] for e in ev]), "cost": K.mean([e["cost"] for e in ev]),
         "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB),
         "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
         "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None,
         "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
         "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
         "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
         "win": sum(1 for v in net if v > 0) / len(net),
         "by_coin": {b: [sum(1 for e in ev if e["base"] == b), K.mean([v for e, v in zip(ev, net) if e["base"] == b])]
                     for b in sorted({e["base"] for e in ev})},
         "r24_descriptiv": K.cl([e["r24"] - e["cost"] for e in ev], keys)}
    c = {"medie_p05": prim["mean"] > 0 and prim["p"] < 0.05,
         "dif_nullB_p05": o["minus_nullB"]["mean"] > 0 and o["minus_nullB"]["p"] < 0.05,
         "dif_nullC_p05": bool(o["minus_nullC"]) and o["minus_nullC"]["mean"] > 0 and o["minus_nullC"]["p"] < 0.05,
         "ani_2din3": o["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": o["mean_without_top5pct"] > 0}
    c["CONFIRMAT"] = all(c.values()); o["verdict_C1"] = c
    json.dump(o, open(os.path.join(HERE, "results_lotBE.json"), "w"), indent=1)
    b, cc = o["minus_nullB"], o["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
    print(json.dumps(info))
    print("72h n", prim["n"], "G", prim["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (prim["mean"], *prim["ci"], prim["p"]),
          "brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
              o["gross"], o["cost"], b["mean"], b["p"], o["nullB_pct"], cc["mean"], cc["p"], o["median"], 100 * o["win"], o["mean_without_top5pct"]))
    print("ani", {y: (q[0], round(q[1], 4)) for y, q in o["years"].items()})
    print("24h descriptiv", {k: round(v, 4) if isinstance(v, float) else v for k, v in o["r24_descriptiv"].items() if k != "ci"})
    print("VERDICT C1", c)


if __name__ == "__main__":
    {"fetch": fetch, "mde": stage_mde, "run": stage_run}[sys.argv[1]]()
