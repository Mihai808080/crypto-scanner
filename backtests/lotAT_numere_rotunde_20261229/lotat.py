"""Lot AT (2026-12-29): numere rotunde pe perpetue (Osler 2003, 2005). Reguli: preinregistrare-lotAT.md.
Nivel ROTUND = pret cu 2 cifre semnificative (multiplu de S = 10^(floor(log10 p) - 1)), ex. 0,43 / 1,4 / 7,3 / 48.000.
Nivel PLACEBO = aceeasi grila deplasata cu 0,3*S si 0,7*S (ex. 0,433 / 0,437): aceeasi distanta, fara rotunjime.
Eveniment = PRIMA atingere a unui nivel in 24h (bara 1h). Inchiderea barei imparte evenimentele in:
  R1 respingere (inchide inapoi de partea de unde a venit) -> pozitie CONTRA atingerii (Osler 2003, take-profit la rotund)
  R2 trecere    (inchide dincolo de nivel)                  -> pozitie IN directia trecerii (Osler 2005, stopuri dupa rotund)
Intrare la open-ul barei urmatoare, iesire la open dupa h ore; costuri si funding din evkit."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

HZ = {"1": K.H, "4": 4 * K.H, "8": 8 * K.H, "24": 24 * K.H}
PRIMARY = "8"
OFFSETS = {"round": (0.0,), "placebo": (0.3, 0.7)}
LOOK = 24; COOL = 8


def levels_up(lo, hi, S, off):
    """niveluri (k+off)*S cu lo < L <= hi"""
    k0 = math.floor(lo / S - off) + 1; k1 = math.floor(hi / S - off)
    return [(k + off) * S for k in range(k0, k1 + 1)]


def levels_dn(lo, hi, S, off):
    """niveluri cu lo <= L < hi"""
    k0 = math.ceil(lo / S - off); k1 = math.ceil(hi / S - off) - 1
    return [(k + off) * S for k in range(k0, k1 + 1)]


def coin_events(sym):
    try:
        c = K.Coin(sym)
    except Exception:
        return []
    R = c.rows; n = len(R); out = []
    last = {}
    for i in range(LOOK + 1, n - 25):
        pc = R[i - 1][4]
        if pc <= 0: continue
        S = 10 ** (math.floor(math.log10(pc)) - 1)
        hh = max(r[2] for r in R[i - LOOK:i]); ll = min(r[3] for r in R[i - LOOK:i])
        ts, o, h, l, cl = R[i][0], R[i][1], R[i][2], R[i][3], R[i][4]
        for kind, offs in OFFSETS.items():
            up = [L for off in offs for L in levels_up(hh, h, S, off)] if h > hh else []
            dn = [L for off in offs for L in levels_dn(l, ll, S, off)] if l < ll else []
            if up and dn: continue
            if not up and not dn: continue
            if up:
                L = max(up); rej = cl < L; d = -1 if rej else 1; side = "sus"
            else:
                L = min(dn); rej = cl > L; d = 1 if rej else -1; side = "jos"
            hyp = "R1" if rej else "R2"; key = (kind, hyp)
            if key in last and i - last[key] < COOL: continue
            e = c.event(ts, ts + K.H, d, HZ, kind=kind, hyp=hyp, side=side,
                        tier5=(kind == "round" and abs(L / (5 * S) - round(L / (5 * S))) < 1e-9))
            if e is None: continue
            last[key] = i; out.append(e)
    return out


def load_events(half):
    p = os.path.join(K.data.CACHE, f"lotAT_events_{half}.json")
    if os.path.exists(p): return json.load(open(p))
    ev = K.collect(coin_events, half)
    json.dump(ev, open(p, "w")); return ev


def stage_mde(half="A"):
    ev = load_events(half)
    res = {}
    for kind in ("round", "placebo"):
        for hyp in ("R1", "R2"):
            sub = [e for e in ev if e["kind"] == kind and e["hyp"] == hyp]
            res[f"{kind}_{hyp}"] = K.mde(sub, [PRIMARY], m_lot=2, m_cum=154)
    json.dump(res, open(os.path.join(HERE, f"mde_{half}.json"), "w"), indent=1)
    for k, v in res.items():
        print(k, v["n_events"], "G", v["clusters_G"], "cost %.4f" % v["mean_cost"], "sigma8 %.4f" % v["sigma_8"],
              "MDE lot deff3 %.4f icc %.4f" % (v["mde_8_deff3_lot"], v["mde_8_icc0.2_lot"]))


def diff_test(rnd, plc, nm):
    """diferenta zilnica (rotund - placebo) a mediilor nete, testata pe zile cu cluster pe luna"""
    by = {}
    for tag, ev in (("r", rnd), ("p", plc)):
        for e in ev:
            by.setdefault(K.day_key(e), {"r": [], "p": []})[tag].append(e["r" + nm] - e["cost"])
    vals, keys = [], []
    for dk, v in sorted(by.items()):
        if v["r"] and v["p"]:
            vals.append(K.mean(v["r"]) - K.mean(v["p"]))
            keys.append(dk * K.DAY // (30 * K.DAY))   # ~luna
    return K.cl(vals, keys)


def stage_run(half="A"):
    ev = load_events(half)
    out = {"half": half}
    for hyp in ("R1", "R2"):
        rnd = [e for e in ev if e["kind"] == "round" and e["hyp"] == hyp]
        plc = [e for e in ev if e["kind"] == "placebo" and e["hyp"] == hyp]
        a = K.analyze(rnd, list(HZ), K.day_key, f"AT-{hyp}", m_cum=154)
        b = K.analyze(plc, list(HZ), K.day_key, f"ATp-{hyp}", m_cum=154)
        out[hyp] = {"round": a, "placebo": {nm: {"primary": b[nm]["primary"], "gross": b[nm]["gross"]} for nm in HZ},
                    "diff_round_minus_placebo": {nm: diff_test(rnd, plc, nm) for nm in HZ},
                    "tier5_round": K.cl([e["r8"] - e["cost"] for e in rnd if e["tier5"]], [K.day_key(e) for e in rnd if e["tier5"]])
                    if any(e["tier5"] for e in rnd) else None}
    # Holm in lot pe ipotezele primare (R1, R2 la 8h), m = 2
    ps = {h: out[h]["round"][PRIMARY]["primary"]["p"] for h in ("R1", "R2")}
    hl = K.stats2.holm(ps, 0.05, 2)
    for h in ("R1", "R2"):
        v = out[h]["round"][PRIMARY]; dfr = out[h]["diff_round_minus_placebo"][PRIMARY]
        crit = dict(v["verdict"]); crit["holm_lot"] = bool(hl[h]) and v["primary"]["mean"] > 0
        crit["bate_placebo"] = dfr["mean"] > 0 and dfr["p"] < 0.05
        crit["CASTIGATOR"] = all(crit[k] for k in ("holm_lot", "beats_null_95", "years_2of3", "no_top5_pos", "bate_placebo"))
        out[h]["verdict"] = crit
    json.dump(out, open(os.path.join(HERE, f"results_lotAT_{half}.json"), "w"), indent=1)
    for h in ("R1", "R2"):
        for nm in HZ:
            v = out[h]["round"][nm]; p = out[h]["placebo"][nm]["primary"]; dd = out[h]["diff_round_minus_placebo"][nm]
            print(h, nm + "h", "n", v["primary"]["n"], "net %.4f p=%.3g" % (v["primary"]["mean"], v["primary"]["p"]),
                  "brut %.4f" % v["gross"]["mean"], "| placebo net %.4f" % p["mean"],
                  "| dif %.4f p=%.3g" % (dd["mean"], dd["p"]), "| null pct %.2f" % v["null"]["real_percentile"])
        print(h, "VERDICT", out[h]["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else "A")
