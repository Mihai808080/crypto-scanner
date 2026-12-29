"""Lot AV (2026-12-29): figuri clasice de grafic (Lo, Mamaysky, Wang 2000) pe 4h. Reguli: preinregistrare-lotAV.md.
Pivoti: maxim/minim strict pe +-3 bare (confirmat dupa 3 bare), zigzag alternant (acelasi tip -> pastreaza extremul).
H1 cap-umeri: 5 pivoti E1..E5 alternanti, E3 extrem, |E1-E5| si |E2-E4| <= 1,5% din medie; linia gatului = min(E2,E4)
   (max la inversat). Short la cap-umeri, long la cap-umeri inversat. Stop = E5; tinta = gat -/+ (E3 - gat).
H2 dublu varf/fund: 3 pivoti E1..E3, |E1-E3| <= 1,5% din medie, >= 10 bare intre E1 si E3, adancime E2 >= 3%;
   gat = E2; stop = extremul dintre E1 si E3; tinta = gat -/+ inaltime.
Declansare: inchidere dincolo de gat in cele 30 de bare de dupa confirmarea ultimului pivot; intrare la open-ul barei
urmatoare. Anulat daca stopul e atins inainte. Iesiri/costuri/null B ca lotul AU (aceeasi geometrie in %, bara aleatorie
din aceeasi moneda si an, de aceeasi parte a EMA200 ca evenimentul)."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotAU_fvg4h_20261229"))
import lotau as U  # noqa
K = U.K
KP = 3; TOL = 0.015; WAIT = 30; DT_SEP = 10; DT_DEPTH = 0.03; NNULL = U.NNULL
TF = os.environ.get("AV_TF", "4h")


def zigzag_events(b):
    """genereaza (c, zz) : starea listei de pivoti dupa fiecare pivot confirmat la bara c = i + KP"""
    zz = []
    for i in range(KP, len(b) - KP):
        h, l = b[i][2], b[i][3]
        isH = all(h > b[j][2] for j in range(i - KP, i)) and all(h >= b[j][2] for j in range(i + 1, i + KP + 1))
        isL = all(l < b[j][3] for j in range(i - KP, i)) and all(l <= b[j][3] for j in range(i + 1, i + KP + 1))
        if isH and isL: continue
        if not (isH or isL): continue
        t, p = (1, h) if isH else (-1, l)
        if zz and zz[-1][1] == t:
            if (t == 1 and p > zz[-1][2]) or (t == -1 and p < zz[-1][2]): zz[-1] = (i, t, p)
            else: continue
        else:
            zz.append((i, t, p))
        yield i + KP, zz


def near(a, b_, tol=TOL):
    return abs(a - b_) / ((a + b_) / 2) <= tol


def patterns(zz):
    out = []
    if len(zz) >= 5:
        E = zz[-5:]; ts = [e[1] for e in E]; p = [e[2] for e in E]
        if ts == [1, -1, 1, -1, 1] and p[2] > p[0] and p[2] > p[4] and near(p[0], p[4]) and near(p[1], p[3]):
            neck = min(p[1], p[3]); out.append(("H1", "HS", -1, neck, p[4], neck - (p[2] - neck)))
        if ts == [-1, 1, -1, 1, -1] and p[2] < p[0] and p[2] < p[4] and near(p[0], p[4]) and near(p[1], p[3]):
            neck = max(p[1], p[3]); out.append(("H1", "IHS", 1, neck, p[4], neck + (neck - p[2])))
    if len(zz) >= 3:
        E = zz[-3:]; ts = [e[1] for e in E]; p = [e[2] for e in E]
        sep = E[2][0] - E[0][0]; avg = (p[0] + p[2]) / 2
        if ts == [1, -1, 1] and near(p[0], p[2]) and sep >= DT_SEP and (avg - p[1]) / avg >= DT_DEPTH:
            top = max(p[0], p[2]); out.append(("H2", "DTOP", -1, p[1], top, p[1] - (top - p[1])))
        if ts == [-1, 1, -1] and near(p[0], p[2]) and sep >= DT_SEP and (p[1] - avg) / avg >= DT_DEPTH:
            bot = min(p[0], p[2]); out.append(("H2", "DBOT", 1, p[1], bot, p[1] + (p[1] - bot)))
    return out


def coin(sym, seed="AV"):
    try:
        c = K.Coin(sym)
    except Exception:
        return None
    b = U.to4h(c.rows) if TF == "4h" else [list(r[:5]) for r in c.rows]
    if len(b) < 400: return None
    em = U.ema([x[4] for x in b]); yrs = [U.YEAR(x[0]) for x in b]
    real = []; busy = {"H1": -1, "H2": -1}; seen = set()
    for cidx, zz in zigzag_events(b):
        if cidx >= len(b) - 2: break
        for hyp, name, d, neck, stop, tgt in patterns(zz):
            key = (hyp, zz[-1][0], zz[-1][2])
            if key in seen or cidx <= busy[hyp]: continue
            seen.add(key)
            cc = b[cidx][4]
            if (d == -1 and cc < neck) or (d == 1 and cc > neck): continue        # deja rupt la confirmare
            trig = None
            for j in range(cidx + 1, min(len(b) - 1, cidx + 1 + WAIT)):
                if (d == -1 and b[j][2] >= stop) or (d == 1 and b[j][3] <= stop): break
                if (d == -1 and b[j][4] < neck) or (d == 1 and b[j][4] > neck): trig = j; break
            if trig is None: continue
            j = trig + 1; e = b[j][1]
            if (d == -1 and not (tgt < e < stop)) or (d == 1 and not (stop < e < tgt)): continue
            if em[trig] is None: continue
            ex = U.exits(b, j, d, e, stop, tgt)
            if ex is None: continue
            x, why, k = ex
            if b[k][0] + U.H4 > K.END_MS: continue
            cr = U.cost_R(c, d, e, x, why, b[j][0], b[k][0], stop)
            busy[hyp] = k
            if cr is None: continue
            real.append({"symbol": sym, "t": b[trig][0], "hyp": hyp, "pat": name, "dir": d, "e": e,
                         "sp": stop / e - 1, "tp": tgt / e - 1, "why": why, "hold": k - j,
                         "above": b[trig][4] > em[trig], **cr})
    rng = random.Random(f"{seed}-{sym}"); pools = {}
    for t in real:
        key = (U.YEAR(t["t"]), t["above"])
        if key not in pools:
            pools[key] = [i for i in range(202, len(b) - 2) if em[i] is not None and yrs[i] == key[0] and (b[i][4] > em[i]) == key[1]]
        pool = pools[key]; t["null"] = []
        if not pool: continue
        d = t["dir"]
        for r in range(NNULL):
            val = None
            for _ in range(5):
                i = pool[rng.randrange(len(pool))]; j = i + 1; e = b[j][1]
                st = e * (1 + t["sp"]); tg = e * (1 + t["tp"])
                ex = U.exits(b, j, d, e, st, tg)
                if ex is None: continue
                x, why, k = ex
                if b[k][0] + U.H4 > K.END_MS: continue
                cr = U.cost_R(c, d, e, x, why, b[j][0], b[k][0], st)
                if cr is None: continue
                val = cr["net"]; break
            t["null"].append(val)
    return real


def collect(half):
    from multiprocessing import Pool
    p = os.path.join(K.data.CACHE, f"lotAV_trades_{TF}_{half}.json")
    if os.path.exists(p): return json.load(open(p))
    with Pool(4) as pl: res = pl.map(coin, K.universe(half), chunksize=2)
    real = [t for r in res if r for t in r]
    json.dump(real, open(p, "w")); return real


def stage_mde(half="A"):
    real = collect(half)
    import statistics as stt
    Z = stt.NormalDist().inv_cdf; out = {}
    for hyp in ("H1", "H2"):
        T = [t for t in real if t["hyp"] == hyp]; n = len(T)
        if not n: out[hyp] = {"n": 0}; continue
        rms = math.sqrt(sum(t["gross"] ** 2 for t in T) / n)   # dispersie fara semn
        G = len({K.month_key(t) for t in T})
        o = {"n": n, "months_G": G, "pats": {p: sum(1 for t in T if t["pat"] == p) for p in sorted({t["pat"] for t in T})},
             "share_long": sum(t["dir"] == 1 for t in T) / n, "rms_R": rms,
             "mean_cost_R": sum(t["fee"] + t["slip"] for t in T) / n,
             "median_risk_pct": sorted(abs(t["sp"]) for t in T)[n // 2],
             "median_tp_R": sorted(abs(t["tp"] / t["sp"]) for t in T)[n // 2]}
        for lab, deff in (("deff3", 3), ("deff16", 16)):
            o[f"mde_{lab}_lot_m2"] = (Z(1 - 0.05 / 4) + Z(0.8)) * rms * math.sqrt(deff / n)
            o[f"mde_{lab}_cum157"] = (Z(1 - 0.05 / 157 / 2) + Z(0.8)) * rms * math.sqrt(deff / n)
        out[hyp] = o
    json.dump(out, open(os.path.join(HERE, f"mde_{TF}_{half}.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def summarize(T, tag):
    net = [t["net"] for t in T]; keys = [K.month_key(t) for t in T]
    prim = K.cl(net, keys)
    nm = []
    for r in range(NNULL):
        v = [t["null"][r] for t in T if t["null"] and t["null"][r] is not None]
        if v: nm.append(sum(v) / len(v))
    pr = [(t["net"] - K.mean([x for x in t["null"] if x is not None]), K.month_key(t)) for t in T
          if t["null"] and any(x is not None for x in t["null"])]
    yrs = {}
    for t in T: yrs.setdefault(U.YEAR(t["t"]), []).append(t["net"])
    yok = [K.mean(v) for v in yrs.values() if len(v) >= 30]
    srt = sorted(net)
    res = {"n": len(T), "primary": prim, "gross": K.mean([t["gross"] for t in T]),
           "components": {k: K.mean([t[k] for t in T]) for k in ("fee", "slip", "fund")},
           "null_B": {"mean": K.mean(nm), "p95": sorted(nm)[int(0.95 * len(nm))], "real_percentile": sum(1 for x in nm if x < prim["mean"]) / len(nm)},
           "paired_real_minus_nullB": K.cl([a for a, _ in pr], [b for _, b in pr]),
           "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
           "years_pos_share": sum(1 for x in yok if x > 0) / len(yok) if yok else 0,
           "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]),
           "by_pattern": {p: K.cl([t["net"] for t in T if t["pat"] == p], [K.month_key(t) for t in T if t["pat"] == p])
                          for p in sorted({t["pat"] for t in T}) if sum(1 for t in T if t["pat"] == p) > 30},
           "why": {w: sum(1 for t in T if t["why"] == w) for w in ("target", "stop", "stop_gap", "time")}}
    return res


def stage_run(half="A"):
    real = collect(half)
    out = {"half": half}
    for hyp in ("H1", "H2"): out[hyp] = summarize([t for t in real if t["hyp"] == hyp], hyp)
    ps = {h: out[h]["primary"]["p"] for h in ("H1", "H2")}
    hl = K.stats2.holm(ps, 0.05, 2); hc = K.stats2.holm(ps, 0.05, 157)
    for h in ("H1", "H2"):
        v = out[h]
        crit = {"holm_lot": bool(hl[h]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["null_B"]["real_percentile"] >= 0.95,
                "ani_2din3": v["years_pos_share"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        crit["CASTIGATOR"] = all(crit.values()); crit["holm_cum157"] = bool(hc[h]); v["verdict"] = crit
    json.dump(out, open(os.path.join(HERE, f"results_lotAV_{TF}_{half}.json"), "w"), indent=1)
    for h in ("H1", "H2"):
        v = out[h]; p = v["primary"]; q = v["paired_real_minus_nullB"]
        print(h, "n", v["n"], "net %.3fR [%.3f;%.3f] p=%.3g" % (p["mean"], *p["ci"], p["p"]), "brut %.3f" % v["gross"],
              "| nullB %.3f pct %.2f" % (v["null_B"]["mean"], v["null_B"]["real_percentile"]),
              "| real-null %.3f p=%.3g" % (q["mean"], q["p"]), "| fara top5 %.3f" % v["mean_without_top5pct"])
        print("  ani", {y: (a[0], round(a[1], 3)) for y, a in v["years"].items()})
        print("  figuri", {k: (s["n"], round(s["mean"], 3), round(s["p"], 3)) for k, s in v["by_pattern"].items()}, v["why"])
        print("  VERDICT", v["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else "A")
