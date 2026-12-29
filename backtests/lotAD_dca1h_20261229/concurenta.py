"""Lot AD, DESCRIPTIV (fara vot, anuntat dupa seif): cate pozitii DW3 sunt deschise simultan pe tot universul si ce da
un plafon de 10 pozitii (o tranzactie noua se sare daca sunt deja 10 deschise; ordinea = momentul intrarii).
Pozitie deschisa = de la prima umplere (entry_ts) la iesire (exit_ts). R net = r1 - cost (aceleasi costuri ca lotul)."""
import os, sys, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotad  # noqa
from lotad import collect, universe  # noqa


def stats(tr, cap=None):
    tr = sorted(tr, key=lambda x: (x["t"], x["symbol"]))
    ev = sorted([(x["t"], 1) for x in tr] + [(x["exit_ts"], -1) for x in tr], key=lambda e: (e[0], e[1]))
    cur = mx = 0; samples = []
    for _, s in ev:
        cur += s; mx = max(mx, cur); samples.append(cur)
    samples.sort()
    open_ = []; kept = []
    for x in tr:
        open_ = [e for e in open_ if e > x["t"]]
        if cap and len(open_) >= cap: continue
        open_.append(x["exit_ts"]); kept.append(x)
    r = [x["r1"] - x["cost"] for x in kept]
    yrs = {}
    import datetime as dt
    for x, v in zip(kept, r):
        y = dt.datetime.utcfromtimestamp(x["t"] / 1000).year
        yrs.setdefault(y, [0, 0.0]); yrs[y][0] += 1; yrs[y][1] += v
    return {"n": len(kept), "mean_R": sum(r) / len(r), "sum_R": sum(r), "max_open": mx,
            "median_open_at_events": samples[len(samples) // 2], "p95_open_at_events": samples[int(len(samples) * .95)],
            "years_sumR": {k: [v[0], round(v[1], 1)] for k, v in sorted(yrs.items())}}


if __name__ == "__main__":
    out = {}
    for half in "AB":
        pk = os.path.join(HERE, f"_trades_DW3_{half}.pkl")
        if os.path.exists(pk): tr = pickle.load(open(pk, "rb"))
        else:
            tr = collect(lotad.trades2, half)
            pickle.dump(tr, open(pk, "wb"))
        out[half] = {"fara_plafon": stats(tr), "plafon_10": stats(tr, 10), "plafon_5": stats(tr, 5)}
        print(half, json.dumps(out[half]), flush=True)
    json.dump(out, open(os.path.join(HERE, "concurenta_DW3.json"), "w"), indent=1)
