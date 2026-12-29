"""Lot BC, DESCRIPTIV post-hoc: efectul unui stop de siguranta pe short-ul de 72h (atins daca maximul unei bare 1h
>= intrare x (1+s); iesire la intrare x (1+s), plus 0,5% slippage suplimentar la stop). Funding: proportional cu timpul
pana la iesire. NU schimba verdictul."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotbc as B  # noqa
K = B.K; H = K.H
if __name__ == "__main__":
    ev, _ = B.events(); coins = {}; out = {}
    for s in (None, 0.15, 0.25, 0.40):
        net = []; hits = 0
        for e in ev:
            c = coins.get(e["symbol"]) or coins.setdefault(e["symbol"], K.Coin(e["symbol"]))
            o0 = c.open_at(e["e0"]); i0 = c.idx[e["e0"]]; stopped = None
            if s is not None:
                for k in range(i0, i0 + 72):
                    if c.rows[k][2] >= o0 * (1 + s): stopped = k - i0 + 1; break
            if stopped is None: net.append(e["r72"] - e["cost"]); continue
            hits += 1; f = c.fund_long(e["e0"], e["e0"] + stopped * H)
            net.append(-(s + f) - e["cost"] - 0.005)
        srt = sorted(net); q = K.cl(net, [K.day_key(e) for e in ev])
        out["fara_stop" if s is None else f"stop_{int(s*100)}%"] = {"medie": round(q["mean"], 4), "p": round(q["p"], 4),
            "stopuri_atinse": hits, "cea_mai_rea": round(srt[0], 3), "fara_top5": round(K.mean(srt[:int(len(srt) * .95)]), 4)}
    json.dump(out, open(os.path.join(HERE, "stop_bc.json"), "w"), indent=1); print(json.dumps(out, indent=1))
