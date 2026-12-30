"""Lot DW (2026-12-31): gap-ul CME de weekend la BTC (regula lotului O din 28 dec., niciodata rulata cu semn). Reguli: preinregistrare-lotDW.md.
Pretul de referinta = perpetua Binance BTCUSDT (bare 1h). Inchiderea CME = vineri 16:00 Chicago, redeschiderea = duminica 17:00 Chicago.
gap = P(redeschidere) / P(inchidere vineri) - 1; eveniment |gap| >= 1%; directia d = -semn(gap) (contra gap-ului), intrare la redeschidere.
H1: iesire fixa dupa 24h (primar; 72h descriptiv). H2: tinta = pretul de vineri (umplerea gap-ului, atins pe high/low 1h), altfel iesire la 72h.
Null B: 100 de ore aleatoare din acelasi an (> 14 zile), aceeasi parte a EMA200, acelasi sens (H2: tinta la aceeasi distanta relativa).
Null C: weekenduri fara gap comparabil (|gap| < 0,25%) din acelasi an, aceeasi ora de intrare, acelasi sens (H2: tinta la aceeasi distanta)."""
import json, os, random, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sig2 as S  # noqa
K = S.K; H, DAY = S.H, S.DAY
CHI = ZoneInfo("America/Chicago")
M_LOT, M_CUM = 2, 320
THR, CALM = 0.01, 0.0025
START = S.ms("2019-10-01")
HZ1 = {"24": 24 * H, "72": 72 * H}


def weekends():
    c, em = S.coin("BTCUSDT"); out = []
    d = datetime(2019, 9, 13).date()
    while True:
        fri = datetime(d.year, d.month, d.day, 16, tzinfo=CHI); sun = fri + timedelta(days=2, hours=1)
        tf, ts = int(fri.timestamp() * 1000), int(sun.timestamp() * 1000)
        if ts > S.LAST: break
        a, b = c.open_at(tf), c.open_at(ts)
        if a and b and tf >= START and ts in c.idx and em[c.idx[ts] - 1] is not None:
            out.append({"tf": tf, "ts": ts, "pf": a, "ps": b, "gap": b / a - 1, "above": c.rows[c.idx[ts] - 1][4] > em[c.idx[ts] - 1]})
        d += timedelta(days=7)
    return out


def tp_trade(c, e0, d, dist, maxh=72):
    """Intrare la open(e0) in sensul d, tinta la distanta relativa dist (umplerea), altfel iesire la open(e0 + maxh)."""
    i0 = c.idx.get(e0); o0 = c.open_at(e0); liq = c.liq(e0)
    if i0 is None or o0 is None or liq is None or liq < K.MIN_LIQ or c.open_at(e0 + maxh * H) is None: return None
    tgt = o0 * (1 + d * dist); px, tx = c.open_at(e0 + maxh * H), e0 + maxh * H
    for k in range(i0, i0 + maxh):
        r = c.rows[k]
        if (d > 0 and r[2] >= tgt) or (d < 0 and r[3] <= tgt): px, tx = tgt, r[0] + H; break
    u = px / o0 - 1; f = c.fund_long(e0, tx)
    return {"utp": u, "ftp": f, "rtp": d * (u + f), "cost": 2 * K.FEE + 2 * K.slip_for(liq), "filled": px == tgt, "hold_h": (tx - e0) / H}


def build(hyp):
    c, em = S.coin("BTCUSDT"); W = weekends(); R = c.rows
    hours = [r[0] for r in R if r[0] >= START and r[0] + 80 * H <= S.LAST and em[c.idx[r[0]] - 1] is not None]
    ev = []
    for w in W:
        if abs(w["gap"]) < THR: continue
        d = -1 if w["gap"] > 0 else 1; dist = abs(w["gap"]) * w["pf"] / w["ps"]  # distanta pana la pretul de vineri, relativ la intrare
        if hyp == "H1":
            e = c.event(w["ts"], w["ts"], d, HZ1)
        else:
            e = tp_trade(c, w["ts"], d, dist)
            if e: e.update({"t": w["ts"], "dir": d})
        if e is None: continue
        e.update({"gap": w["gap"]}); yr = S.YEAR(w["ts"]); rng = random.Random(f"DW-{hyp}-{w['ts']}")
        names = list(HZ1) if hyp == "H1" else ["tp"]
        run = (lambda t: c.event(t, t, d, HZ1)) if hyp == "H1" else (lambda t: tp_trade(c, t, d, dist))
        pool = [t for t in hours if S.YEAR(t) == yr and abs(t - w["ts"]) > 14 * DAY and (R[c.idx[t] - 1][4] > em[c.idx[t] - 1]) == w["above"]]
        e["nullB"] = {nm: [] for nm in names}
        for _ in range(S.NNULL if pool else 0):
            y = run(pool[rng.randrange(len(pool))])
            if y:
                for nm in names: e["nullB"][nm].append(y["r" + nm] - y["cost"])
        cp = [x for x in W if S.YEAR(x["ts"]) == yr and abs(x["gap"]) < CALM and abs(x["ts"] - w["ts"]) > 7 * DAY]
        rng.shuffle(cp); e["nullC"] = {nm: [] for nm in names}
        for x in cp[:S.NCTL]:
            y = run(x["ts"])
            if y:
                for nm in names: e["nullC"][nm].append(y["r" + nm] - y["cost"])
        ev.append(e)
    info = {"weekends": len(W), "events": len(ev), "gap_up": sum(1 for e in ev if e["gap"] > 0), "calm_weekends": sum(1 for x in W if abs(x["gap"]) < CALM)}
    if hyp == "H2": info.update({"fill_rate": sum(e["filled"] for e in ev) / len(ev), "hold_h_mean": sum(e["hold_h"] for e in ev) / len(ev)})
    return ev, info


NAMES = {"H1": list(HZ1), "H2": ["tp"]}; PRIMS = {"H1": "24", "H2": "tp"}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == "mde":
        out = {}
        for h in ("H1", "H2"):
            s, info = build(h); m = K.mde(s, NAMES[h], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM); P = PRIMS[h]
            out[h] = {"info": info, **m, "years": {y: sum(1 for e in s if S.YEAR(e["t"]) == y) for y in sorted({S.YEAR(e["t"]) for e in s})}}
            print(h, info, "sig%s %.4f MDE%s deff3 %.4f" % (P, m["sigma_" + P], P, m["mde_" + P + "_deff3_lot"]), out[h]["years"])
        json.dump(out, open(os.path.join(here, "mde_DW.json"), "w"), indent=1)
    else:
        out, ps = {}, {}
        for h in ("H1", "H2"):
            s, info = build(h); out[h] = {"info": info, "prim": PRIMS[h], **{nm: S.summarize(s, nm) for nm in NAMES[h]}}
            ps[h] = out[h][PRIMS[h]]["primary"]["p"]
        hl = K.stats2.holm(ps, 0.05, M_LOT); hc = K.stats2.holm(ps, 0.05, M_CUM)
        for h in ("H1", "H2"):
            v = out[h][PRIMS[h]]
            cc = {"holm_lot": bool(hl[h]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
                  "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
                  "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
                  "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
            cc["CASTIGATOR"] = all(cc.values()); cc["holm_cum"] = bool(hc[h]); out[h]["verdict"] = cc
            print(h, out[h]["info"])
            for nm in NAMES[h]:
                v = out[h][nm]; p = v["primary"]; b = v["minus_nullB"]; q = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
                print(h, nm, "n", p["n"], "net %.4f [%.4f;%.4f] p=%.3g brut %.4f cost %.4f | -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g | med %.4f castig %.0f%% fara top5 %.4f" % (
                    p["mean"], *p["ci"], p["p"], v["gross"], v["cost"], b["mean"], b["p"], v["nullB_pct"], q["mean"], q["p"], v["median"], 100 * v["win"], v["mean_without_top5pct"]))
                print("    ani", {y: (z[0], round(z[1], 4)) for y, z in v["years"].items()})
            print(h, "VERDICT", cc)
        json.dump(out, open(os.path.join(here, "results_lotDW.json"), "w"), indent=1)
