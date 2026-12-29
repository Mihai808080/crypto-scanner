"""Lot AW (2026-12-29): dezechilibrul zilnic al ordinelor taker (Chordia & Subrahmanyam 2004). Reguli: preinregistrare-lotAW.md.
OIB zi = taker_buy_quote / quote_vol pe ziua UTC (24 de bare 1h). z = (OIB - medie) / dev. std. pe cele 60 de zile anterioare
(>= 40 valide). Eveniment: z >= +1,5 -> LONG, z <= -1,5 -> SHORT (continuare), intrare la open-ul zilei urmatoare,
iesire la open dupa 24h (H1) / 72h (H2). Racire 3 zile pe moneda.
Control (null C, randament potrivit): zile din aceeasi moneda si acelasi an cu |z| < 1, acelasi semn al randamentului zilei
si |r| in [0,75; 1,33] x |r| eveniment (largit la [0,5; 2] daca < 5 zile); acelasi sens d, aceleasi costuri."""
import json, math, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

DAY = K.DAY; HZ = {"24": DAY, "72": 3 * DAY}; ZT = 1.5; WIN = 60; MINV = 40; COOL = 3; M_CUM = 159
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def coin_events(sym):
    try:
        c = K.Coin(sym)
    except Exception:
        return []
    days = {}
    for r in c.rows:
        days.setdefault(r[0] // DAY, []).append(r)
    keys = sorted(k for k, v in days.items() if len(v) == 24)
    st = {}
    for k in keys:
        v = days[k]; qv = sum(r[5] for r in v); tb = sum(r[6] for r in v)
        if qv <= 0: continue
        st[k] = {"oib": tb / qv, "ret": v[-1][4] / v[0][1] - 1}
    ks = sorted(st)
    for idx, k in enumerate(ks):
        prev = [st[j]["oib"] for j in ks[max(0, idx - WIN):idx] if j >= k - WIN]
        if len(prev) < MINV: st[k]["z"] = None; continue
        m = sum(prev) / len(prev); sd = math.sqrt(sum((x - m) ** 2 for x in prev) / (len(prev) - 1))
        st[k]["z"] = (st[k]["oib"] - m) / sd if sd > 0 else None
    # rezultatele pentru d=+1 la toate zilele valide (pentru evenimente si controale)
    base = {}
    for k in ks:
        if st[k].get("z") is None: continue
        e = c.event((k + 1) * DAY, (k + 1) * DAY, 1, HZ)
        if e is None: continue
        base[k] = {"g24": e["u24"] + e["f24"], "g72": e["u72"] + e["f72"], "cost": e["cost"], "liq": e["liq"]}
    out = []; last = -10 ** 9
    for k in ks:
        z = st[k].get("z")
        if z is None or k not in base or abs(z) < ZT or k - last < COOL: continue
        d = 1 if z > 0 else -1; last = k
        b = base[k]; r0 = st[k]["ret"]; yr = YEAR(k * DAY)
        ev = {"symbol": sym, "t": (k + 1) * DAY, "e0": (k + 1) * DAY, "dir": d, "liq": b["liq"], "cost": b["cost"],
              "z": z, "oib": st[k]["oib"], "ret_day": r0, "aligned": (r0 > 0) == (d == 1)}
        for nm in HZ:
            g = b["g" + nm]; ev["u" + nm] = g; ev["f" + nm] = 0.0; ev["r" + nm] = d * g
        ctrl = []
        for lo, hi in ((0.75, 4 / 3), (0.5, 2.0)):
            ctrl = [j for j in base if j != k and YEAR(j * DAY) == yr and st[j].get("z") is not None and abs(st[j]["z"]) < 1
                    and (st[j]["ret"] > 0) == (r0 > 0) and lo * abs(r0) <= abs(st[j]["ret"]) <= hi * abs(r0)]
            if len(ctrl) >= 5: break
        ev["nctrl"] = len(ctrl)
        for nm in HZ:
            ev["ctrl" + nm] = (sum(d * base[j]["g" + nm] - base[j]["cost"] for j in ctrl) / len(ctrl)) if len(ctrl) >= 3 else None
        out.append(ev)
    return out


def load(half):
    p = os.path.join(K.data.CACHE, f"lotAW_events_{half}.json")
    if os.path.exists(p): return json.load(open(p))
    ev = K.collect(coin_events, half); json.dump(ev, open(p, "w")); return ev


def stage_mde(half="A"):
    ev = load(half)
    m = K.mde(ev, list(HZ), ckey=K.day_key, m_lot=2, m_cum=M_CUM)
    m["share_with_controls"] = sum(1 for e in ev if e["ctrl24"] is not None) / len(ev)
    m["median_nctrl"] = sorted(e["nctrl"] for e in ev)[len(ev) // 2]
    m["share_aligned"] = sum(e["aligned"] for e in ev) / len(ev)
    json.dump(m, open(os.path.join(HERE, f"mde_{half}.json"), "w"), indent=1); print(json.dumps(m, indent=1))


def stage_run(half="A"):
    ev = load(half)
    out = K.analyze(ev, list(HZ), K.day_key, "AW", M_CUM)
    for nm in HZ:
        pe = [e for e in ev if e["ctrl" + nm] is not None]
        out[nm]["paired_minus_matched_return"] = K.cl([e["r" + nm] - e["cost"] - e["ctrl" + nm] for e in pe], [K.month_key(e) for e in pe])
        out[nm]["matched_control_mean"] = K.mean([e["ctrl" + nm] for e in pe])
        for tag, flt in (("aliniat", True), ("divergent", False)):
            s = [e for e in ev if e["aligned"] == flt]
            out[nm]["sub_" + tag] = K.cl([e["r" + nm] - e["cost"] for e in s], [K.day_key(e) for e in s]) if len(s) > 30 else None
        v = out[nm]["verdict"]; pm = out[nm]["paired_minus_matched_return"]
        v["bate_control_randament"] = pm["mean"] > 0 and pm["p"] < 0.05
        v["CASTIGATOR"] = v["CASTIGATOR"] and v["bate_control_randament"]
    json.dump(out, open(os.path.join(HERE, f"results_lotAW_{half}.json"), "w"), indent=1)
    for nm in HZ:
        v = out[nm]; p = v["primary"]; pm = v["paired_minus_matched_return"]
        print(nm + "h", "n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]), "brut %.4f" % v["gross"]["mean"],
              "| nullA pct %.2f" % v["null"]["real_percentile"], "| control potrivit %.4f, dif %.4f p=%.3g" % (v["matched_control_mean"], pm["mean"], pm["p"]),
              "| fara top5 %.4f" % v["mean_without_top5pct"])
        print("  ani", {y: (a[0], round(a[1], 4)) for y, a in v["years"].items()})
        print("  laturi", {k: (s["n"], round(s["mean"], 4)) for k, s in v["sides"].items()},
              "aliniat", round(v["sub_aliniat"]["mean"], 4), "divergent", round(v["sub_divergent"]["mean"], 4))
        print("  VERDICT", v["verdict"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else "A")
