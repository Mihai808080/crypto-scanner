"""Lot BC, DESCRIPTIV post-hoc (dupa rezultat; NU schimba verdictul; confirmarea e lotul BD, preinregistrat inainte).
Orizonturi 24-168h, praguri ZT 2/2,5/3, jumatatile A vs seif, impartire dupa prima de pret si dupa ziua de semnal."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotbc as B  # noqa
K = B.K
B.HZ = {h: int(h) * B.H for h in ("24", "48", "72", "96", "168")}; B.NNULL = 0; B.NCTL = 0


def run(zt):
    B.ZT = zt
    pr = B.pairs()
    P = dict(B.premium((b, s, sc)) for b, (s, sc) in pr.items())
    byday = {}
    for b, p in P.items():
        for t, v in p.items(): byday.setdefault(t, []).append(v)
    med = {t: (sorted(q[0] for q in v)[len(v) // 2], sorted(q[1] for q in v)[len(v) // 2]) for t, v in byday.items() if len(v) >= B.MIN_COINS}
    X = {b: {t: (v[0] - med[t][0], v[1] - med[t][1]) for t, v in p.items() if t in med} for b, p in P.items()}
    ev = []
    for b in X:
        if len(X[b]) > B.MINW + 5: ev += B.job((b, pr[b][0], X[b]))[0]
    return ev


def summ(ev, h):
    if len(ev) < 20: return {"n": len(ev)}
    r = K.cl([e["r" + h] - e["cost"] for e in ev], [K.day_key(e) for e in ev])
    return {"n": r["n"], "mean": round(r["mean"], 4), "ci": [round(x, 4) for x in r["ci"]], "p": round(r["p"], 4)}


if __name__ == "__main__":
    A = set(K.universe("A")); out = {}
    for zt in (2.0, 2.5, 3.0):
        ev = run(zt); o = {"horizons": {h: summ(ev, h) for h in B.HZ}}
        if zt == 2.5:
            o["half_A_72"] = summ([e for e in ev if e["symbol"] in A], "72")
            o["half_seif_72"] = summ([e for e in ev if e["symbol"] not in A], "72")
            o["prem_pos_72"] = summ([e for e in ev if e["prem"] > 0], "72")
            o["prem_nonpos_72"] = summ([e for e in ev if e["prem"] <= 0], "72")
            o["dayret_up_72"] = summ([e for e in ev if e["ret_D"] > 0], "72")
            o["dayret_down_72"] = summ([e for e in ev if e["ret_D"] <= 0], "72")
            o["cost_x2_72"] = summ([dict(e, cost=2 * e["cost"]) for e in ev], "72")
            o["excl_2021_72"] = summ([e for e in ev if B.YEAR(e["t"]) != 2021], "72")
        out[str(zt)] = o; print(zt, json.dumps(o), flush=True)
    json.dump(out, open(os.path.join(HERE, "descriptiv_bc.json"), "w"), indent=1)
