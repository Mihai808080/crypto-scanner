"""Lot HQ (2027-01-01): reversal / momentum transversal saptamanal pe top 30 perpetue Binance USDT-M lichide.
Reguli: preinregistrare-lotHQ.md. Date: .cache/lotCL/compact.json (open la 06:00 UTC, volum zilnic, funding cumulat la 06:00).
In fiecare luni 06:00 UTC (T): universul = top 30 dupa mediana volumului zilnic pe zilele T-30..T-1 (>= 10 mil. $/zi, >= 20 zile),
fara stablecoin-uri, active non-cripto si indici. Formare: r = o06(T)/o06(T-7z) - 1. Cei 6 cu r cel mai mic / cei 6 cu r cel mai mare.
H1 REVERSAL: long cei 6 slabi, short cei 6 tari; H2 MOMENTUM: invers. Detinere 1 saptamana (pana la luni 06:00 urmatoare;
daca moneda dispare, iesirea la ultimul open disponibil). Bani pe capitalul total: 50% pe fiecare parte, egal ponderat;
cost dus-intors intreg pe fiecare pozitie in fiecare saptamana (2 x comision + 2 x slippage din evkit, prudent), funding real."""
import json, math, os, random, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
DAY = K.DAY; WEEK = 7 * DAY
M_LOT, M_CUM = 2, 500
TOPN, NQ, MINLIQ = 30, 6, K.MIN_LIQ
STABLE = {"USDC", "BUSD", "TUSD", "FDUSD", "USDP", "DAI", "USDE", "USD1", "RLUSD", "PYUSD", "USDS", "EUR", "GBP", "AEUR", "EURI"}
NONCRYPTO = {"XAU", "XAG", "PAXG", "XAUT", "TSLA", "MSTR", "COIN", "HOOD", "NVDA", "AAPL", "AMZN", "GOOGL", "META", "MSFT",
             "SPY", "QQQ", "CRCL", "PLTR", "INTC", "AMD", "COPPER", "WTI", "BRENT", "NATGAS", "JPY"}
INDEX = {"BTCDOM", "DEFI", "FOOTBALL", "BLUEBIRD", "ALTCOIN"}
T0 = int(__import__("datetime").datetime(2020, 1, 6, 6, tzinfo=__import__("datetime").timezone.utc).timestamp() * 1000)  # luni


def base(sym):
    b = sym[:-4]
    for p in ("1000000", "10000", "1000", "1M"):
        if b.startswith(p) and len(b) > len(p): return b[len(p):]
    return b


_D = {}
def load():
    if not _D:
        raw = json.load(open(os.path.join(REPO, "backtests", "perp_univ", ".cache", "lotCL", "compact.json"), encoding="utf-8"))
        for s, x in raw.items():
            if not s.endswith("USDT") or base(s) in STABLE | NONCRYPTO | INDEX: continue
            _D[s] = {k: {int(t): v for t, v in d.items()} for k, d in x.items()}
    return _D


def liq(x, d0):
    v = sorted(x["dv"][d] for d in range(d0 - 30 * DAY, d0, DAY) if d in x["dv"])
    return v[len(v) // 2] if len(v) >= 20 else None


def weeks():
    """lista de saptamani: (T, [(sym, r_formare, u_detinere, f_long, cost)]) pentru top 30."""
    D = load(); out = []; T = T0
    while T + WEEK <= K.END_MS - DAY:
        d0 = T - 6 * 3600000  # ziua lui T (cheia o06 e ziua la 00:00)
        cand = []
        for s, x in D.items():
            o = x["o06"]
            if d0 not in o or d0 - WEEK not in o: continue
            l = liq(x, d0)
            if l is None or l < MINLIQ: continue
            cand.append((l, s))
        top = [s for _, s in sorted(cand, reverse=True)[:TOPN]]
        if len(top) == TOPN:
            rows = []
            for s in top:
                x = D[s]; o, fc = x["o06"], x["fc06"]
                e = next((d for d in range(d0 + WEEK, d0, -DAY) if d in o), None)
                if e is None or e == d0: continue
                l = liq(x, d0)
                rows.append((s, o[d0] / o[d0 - WEEK] - 1, o[e] / o[d0] - 1, -(fc.get(e, 0) - fc.get(d0, 0)) if (e in fc and d0 in fc) else 0.0,
                             2 * K.FEE + 2 * K.slip_for(l)))
            if len(rows) >= TOPN - 2: out.append((T, rows))
        T += WEEK
    return out


def port(rows, d, pick=None):
    """randamentul saptamanii; d=+1 reversal (long slabi), d=-1 momentum. pick = (long_idx, short_idx) pentru null."""
    srt = sorted(rows, key=lambda z: z[1])
    lo, hi = (srt[:NQ], srt[-NQ:]) if pick is None else pick
    L, Sh = (lo, hi) if d == 1 else (hi, lo)
    g = 0.5 * st.mean(u + f for _, _, u, f, _ in L) + 0.5 * st.mean(-(u + f) for _, _, u, f, _ in Sh)
    c = 0.5 * st.mean(z[4] for z in L) + 0.5 * st.mean(z[4] for z in Sh)
    return g, c


def mde():
    W = weeks(); Z = st.NormalDist().inv_cdf
    x = [port(r, 1)[0] for _, r in W]; sd = math.sqrt(sum(v * v for v in x) / len(x))
    m = (Z(1 - 0.05 / (2 * M_LOT)) + Z(0.8)) * sd / math.sqrt(len(x))
    import datetime as dt
    yrs = {}
    for T, _ in W: y = dt.datetime.fromtimestamp(T / 1000, dt.timezone.utc).year; yrs[y] = yrs.get(y, 0) + 1
    res = {"saptamani": len(x), "prima": dt.datetime.fromtimestamp(W[0][0] / 1000, dt.timezone.utc).isoformat(), "sigma_sapt_nesemnat": sd,
           "MDE_sapt_m2": m, "cost_mediu_sapt": st.mean(port(r, 1)[1] for _, r in W), "ani": yrs}
    json.dump(res, open(os.path.join(HERE, "mde_HQ.json"), "w"), indent=1); print(res)


def run():
    import datetime as dt
    W = weeks(); yr = lambda T: dt.datetime.fromtimestamp(T / 1000, dt.timezone.utc).year
    out, ps = {}, {}
    for h, d in (("H1", 1), ("H2", -1)):
        net = [port(r, d)[0] - port(r, d)[1] for _, r in W]; gross = [port(r, d)[0] for _, r in W]
        p = K.cl(net, list(range(len(net))))
        rng = random.Random("HQ-" + h); nm = []
        for _ in range(1000):
            v = []
            for _, r in W:
                k = rng.sample(range(len(r)), 2 * NQ); lo, hi = [r[i] for i in k[:NQ]], [r[i] for i in k[NQ:]]
                g, c = port(r, d, (lo, hi)); v.append(g - c)
            nm.append(st.mean(v))
        ys = {}
        for (T, _), v in zip(W, net): ys.setdefault(yr(T), []).append(v)
        half1 = [v for (T, _), v in zip(W, net) if yr(T) <= 2022]; half2 = [v for (T, _), v in zip(W, net) if yr(T) >= 2023]
        srt = sorted(net)
        out[h] = {"n": len(net), "net": p, "brut": st.mean(gross), "cost": st.mean(port(r, d)[1] for _, r in W),
                  "perm_pct": sum(1 for v in nm if v < p["mean"]) / len(nm), "perm_mean": st.mean(nm),
                  "ani": {y: [len(v), st.mean(v)] for y, v in sorted(ys.items())}, "2020_2022": st.mean(half1), "2023_2026": st.mean(half2),
                  "fara_top5": st.mean(srt[: int(len(srt) * 0.95)]), "mediana": srt[len(srt) // 2], "castig": sum(1 for v in net if v > 0) / len(net)}
        ps[h] = p["p"]
    hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for h, v in out.items():
        yok = [m for n, m in v["ani"].values() if n >= 20]
        c = {"holm_lot": bool(hl[h]) and v["net"]["mean"] > 0, "perm_95": v["perm_pct"] >= 0.95, "ani_2din3": sum(1 for m in yok if m > 0) / len(yok) >= 2 / 3,
             "fara_top5_pozitiv": v["fara_top5"] > 0, "ambele_jumatati": v["2020_2022"] > 0 and v["2023_2026"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[h]); v["verdict"] = c
        print(h, "n", v["n"], "net/sapt %.4f [%.4f;%.4f] p=%.3g brut %.4f cost %.4f | perm pct %.2f (medie %.4f) | 2020-22 %.4f 2023-26 %.4f | fara top5 %.4f med %.4f castig %.0f%%" % (
            v["net"]["mean"], *v["net"]["ci"], v["net"]["p"], v["brut"], v["cost"], v["perm_pct"], v["perm_mean"], v["2020_2022"], v["2023_2026"], v["fara_top5"], v["mediana"], 100 * v["castig"]))
        print("   ani", {y: (n, round(m, 4)) for y, (n, m) in v["ani"].items()}); print(h, "VERDICT", c)
    json.dump(out, open(os.path.join(HERE, "results_lotHQ.json"), "w"), indent=1)


if __name__ == "__main__":
    mde() if sys.argv[1] == "mde" else run()
