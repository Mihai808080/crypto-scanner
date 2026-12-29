"""Lot AX (2026-12-29): M1 ca PORTOFOLIU cu plafon de pozitii simultane. Reguli: preinregistrare-lotAX.md.
Intrare: tranzactiile M1 reproduse exact in lotul AS (.cache/lotAS/trades_A.json + trades_B.json; 11.546 + 9.682),
universul combinat A + seif (613 contracte). O pozitie se deschide la PRIMA umplere si ocupa un loc pana la iesire.
Plafon C: o tranzactie noua e luata doar daca pozitiile deschise < C. La aceeasi bara, prioritate dupa lichiditate
(mediana volumului zilnic pe 30 de zile, descrescator). Iesirile de la acelasi moment elibereaza locul inainte.
Unitati: R = R net pe partea umpluta (ca in lotul A); Rw = R x ponderea umpluta = P&L in unitati de risc PLANIFICAT
(o pozitie complet umpluta risca 1 unitate). Capital: risc fix pe tranzactie din capitalul initial (fara compunere)."""
import json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
from backtests.search import stats2  # noqa
CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotAS")
CAPS = [5, 10, 20, 40, 10 ** 9]; PRIMARY = 20; NSEED = 100
MON = lambda ts: datetime.fromtimestamp(ts / 1000, timezone.utc).strftime("%Y-%m")
YR = lambda ts: datetime.fromtimestamp(ts / 1000, timezone.utc).year
mean = lambda xs: sum(xs) / len(xs) if xs else None


def load():
    T = []
    for h in ("A", "B"):
        lv = {(x["symbol"], x["signal_ts"]): x["ratio"] for x in
              json.load(open(os.path.join(CACHE, "..", "lotAX", f"levels_{h}.json")))}
        for t in json.load(open(os.path.join(CACHE, f"trades_{h}.json"))):
            T.append({"half": h, "symbol": t["symbol"], "dir": t["dir"], "open": t["fills"][0][2], "exit": t["exit_ts"],
                      "net": t["net"], "tw": t["filled_weight"], "liq": t["liq"], "why": t["exit_reason"]})
            T[-1]["rp"] = t["net"] * t["filled_weight"] * lv[(t["symbol"], t["signal_ts"])]
    return T


def simulate(T, cap, rng=None):
    """FCFS pe momentul primei umpleri; la egalitate, lichiditate descrescator (sau aleator cu rng)."""
    key = (lambda t: (t["open"], rng.random())) if rng else (lambda t: (t["open"], -t["liq"]))
    order = sorted(T, key=key); opened = []; taken = []
    import heapq
    for t in order:
        while opened and opened[0] <= t["open"]: heapq.heappop(opened)
        if len(opened) < cap:
            heapq.heappush(opened, t["exit"]); taken.append(t)
    return taken


def cl(vals, keys):
    g = {}
    for v, k in zip(vals, keys): g.setdefault(k, []).append(v)
    n = len(vals); m = sum(vals) / n; G = len(g)
    se = math.sqrt(G / (G - 1) * sum((sum(v) - m * len(v)) ** 2 for v in g.values())) / n
    tq = stats2.t_ppf(0.975, G - 1)
    return {"n": n, "mean": m, "ci": [m - tq * se, m + tq * se], "G": G, "p": stats2.t_two_sided_p(m / se, G - 1)}


def profile(taken, u="rw"):
    U = (lambda t: t["rp"]) if u == "rp" else (lambda t: t["net"] * t["tw"])
    ev = sorted((t["exit"], U(t)) for t in taken)
    eq = peak = dd = 0.0; dd_start = dd_end = None; pk_t = ev[0][0] if ev else None
    for ts, x in ev:
        eq += x
        if eq > peak: peak = eq; pk_t = ts
        if peak - eq > dd: dd = peak - eq; dd_start, dd_end = pk_t, ts
    bym = {}
    for t in taken: bym[MON(t["exit"])] = bym.get(MON(t["exit"]), 0.0) + U(t)
    first = min(t["open"] for t in taken); last = max(t["exit"] for t in taken); yrs = (last - first) / (365.25 * 86400000)
    # cele mai lungi serii de pierderi (pe tranzactii, ordonate dupa iesire)
    streak = cur = 0
    for _, x in ev:
        cur = cur + 1 if x < 0 else 0; streak = max(streak, cur)
    return {"n": len(taken), "years_span": yrs, "total_Rw": eq, "Rw_per_year": eq / yrs, "maxDD_Rw": dd,
            "dd_from": MON(dd_start) if dd_start else None, "dd_to": MON(dd_end) if dd_end else None,
            "months": len(bym), "neg_months": sum(1 for v in bym.values() if v < 0), "worst_month_Rw": min(bym.values()),
            "best_month_Rw": max(bym.values()), "ret_over_dd": eq / dd if dd else None, "max_loss_streak": streak}


def stage_mde():
    T = load(); out = {"n_all": len(T)}
    import statistics as st
    Z = st.NormalDist().inv_cdf
    for cap in CAPS:
        tk = simulate(T, cap); n = len(tk); G = len({MON(t["open"]) for t in tk})
        rms = math.sqrt(sum(t["net"] ** 2 for t in tk) / n)          # dispersie fara semn
        out[str(cap)] = {"n": n, "share": n / len(T), "months_G": G, "rms_R": rms,
                         "share_B": sum(1 for t in tk if t["half"] == "B") / n,
                         "mde_deff3": (Z(0.975) + Z(0.8)) * rms * math.sqrt(3 / n),
                         "mde_deff16": (Z(0.975) + Z(0.8)) * rms * math.sqrt(16 / n)}
    json.dump(out, open(os.path.join(HERE, "mde.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run():
    T = load(); out = {}
    for cap in CAPS:
        tk = simulate(T, cap)
        prim = cl([t["net"] for t in tk], [MON(t["open"]) for t in tk])
        primw = cl([t["net"] * t["tw"] for t in tk], [MON(t["open"]) for t in tk])
        yrs = {}
        for t in tk: yrs.setdefault(YR(t["open"]), []).append(t["net"])
        srt = sorted(t["net"] for t in tk)
        pr = profile(tk, "rp"); prw = profile(tk, "rw")
        primp = cl([t["rp"] for t in tk], [MON(t["open"]) for t in tk])
        risk = {}
        for r in (0.0025, 0.005, 0.01):
            risk[str(r)] = {"ret_per_year_pct": 100 * r * pr["Rw_per_year"], "maxDD_pct": 100 * r * pr["maxDD_Rw"],
                            "worst_month_pct": 100 * r * pr["worst_month_Rw"]}
        rstar = 0.20 / pr["maxDD_Rw"] if pr["maxDD_Rw"] > 0 else None
        out[str(cap)] = {"R": prim, "Rw": primw, "Rp": primp, "profile_Rw": prw, "years": {y: [len(v), mean(v)] for y, v in sorted(yrs.items())},
                         "years_pos_share": sum(1 for v in yrs.values() if len(v) >= 30 and mean(v) > 0) / max(1, sum(1 for v in yrs.values() if len(v) >= 30)),
                         "mean_without_top5pct": mean(srt[: int(len(srt) * 0.95)]), "profile": pr, "by_risk": risk,
                         "risk_for_DD20_pct": 100 * rstar if rstar else None,
                         "ret_per_year_at_DD20_pct": 100 * rstar * pr["Rw_per_year"] if rstar else None,
                         "by_half": {h: mean([t["net"] for t in tk if t["half"] == h]) for h in ("A", "B")},
                         "short_long": {s: mean([t["net"] for t in tk if t["dir"] == s]) for s in (-1, 1)}}
        if cap != 10 ** 9:
            ms = []
            for s in range(NSEED):
                tr = simulate(T, cap, random.Random(f"AX-{cap}-{s}")); ms.append(mean([t["net"] for t in tr]))
            ms.sort(); out[str(cap)]["random_tiebreak_mean_R"] = {"min": ms[0], "p5": ms[int(0.05 * NSEED)], "median": ms[NSEED // 2], "max": ms[-1]}
    v = out[str(PRIMARY)]
    crit = {"R_pozitiv_p05": v["R"]["mean"] > 0 and v["R"]["p"] < 0.05, "ani_2din3": v["years_pos_share"] >= 2 / 3,
            "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
    crit["PASTRAT"] = all(crit.values()); crit["holm_cum160"] = v["R"]["p"] < 0.05 / 160; out["verdict_primar"] = crit
    json.dump(out, open(os.path.join(HERE, "results_lotAX.json"), "w"), indent=1)
    for cap in CAPS:
        v = out[str(cap)]; p = v["profile"]
        print("cap", cap if cap < 10 ** 9 else "inf", "n", v["R"]["n"], "R %.3f p=%.3g" % (v["R"]["mean"], v["R"]["p"]), "Rw %.3f" % v["Rw"]["mean"],
              "Rp %.3f p=%.3g" % (v["Rp"]["mean"], v["Rp"]["p"]), "| Rp/an %.1f DD %.1f (%s..%s) luna min %.1f neg %d/%d ret/DD %.1f serie %d" % (p["Rw_per_year"], p["maxDD_Rw"], p["dd_from"], p["dd_to"],
              p["worst_month_Rw"], p["neg_months"], p["months"], p["ret_over_dd"] or 0, p["max_loss_streak"]),
              "| risc pt DD20 %.2f%% -> %.0f%%/an" % (v["risk_for_DD20_pct"], v["ret_per_year_at_DD20_pct"]),
              "| A %.3f B %.3f" % (v["by_half"]["A"], v["by_half"]["B"]), "| fara top5 %.3f" % v["mean_without_top5pct"],
              "| aleator", {k: round(x, 3) for k, x in v.get("random_tiebreak_mean_R", {}).items()})
        print("   ani", {y: (a[0], round(a[1], 3)) for y, a in v["years"].items()})
    print("VERDICT cap", PRIMARY, out["verdict_primar"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]]()
