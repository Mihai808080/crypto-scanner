"""Lot GT (idee Mihai #1, 31 dec. 2026): coada validatorilor Ethereum -> ETH 72h. Design fixat INAINTE de MDE (preinregistrare-lotGT.md).
Date: validatorqueue.com (istoric incorporat in pagina, `historical_data`): saptamanal pana la 6 mai 2025, zilnic dupa; ETH/USD Bitstamp zilnic.
Eveniment: observatia (data D) cu exit_queue (H1) / entry_queue (H2) >= percentila 90 a ultimelor 90 de observatii anterioare (min. 30), dupa Merge
(15 sep. 2022). Pozitie de la open-ul zilei D+1 (UTC) 72h: H1 SHORT ETH, H2 LONG ETH. Cost 0,14%. Poarta: MDE <= 2% (deff 3, Holm m = 2, putere 80%)."""
import os, json, math, datetime as dt, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, "..", "perp_univ", ".cache")
Q = json.load(open(os.path.join(C, "lotGT", "validatorqueue_history.json")))
P = {dt.datetime.fromtimestamp(r[0], dt.timezone.utc).date(): r[1] for r in json.load(open(os.path.join(C, "lotGS", "eth_bitstamp.json")))}
Z = st.NormalDist().inv_cdf


def events(key):
    out = []; obs = [(dt.date.fromisoformat(r["date"][:10]), float(r[key] or 0)) for r in Q]
    for k, (d, v) in enumerate(obs):
        if d < dt.date(2022, 9, 15): continue
        prev = [x for _, x in obs[max(0, k - 90):k]]
        if len(prev) < 30: continue
        thr = sorted(prev)[int(0.9 * len(prev))]
        if v >= thr and v > 0:
            a, b = d + dt.timedelta(days=1), d + dt.timedelta(days=4)
            if a in P and b in P: out.append({"d": str(d), "r": P[b] / P[a] - 1})
    return out


if __name__ == "__main__":
    o = {}
    for h, key in (("H1_exit_short", "exit_queue"), ("H2_entry_long", "entry_queue")):
        e = events(key); n = len(e); rms = math.sqrt(sum(x["r"] ** 2 for x in e) / n) if n else 0
        mde = (Z(1 - 0.05 / 4) + Z(0.8)) * rms * math.sqrt(3 / n) if n else None
        o[h] = {"n": n, "rms_pct": rms * 100, "mde_pct": mde * 100 if mde else None, "trece": bool(mde and mde <= 0.02),
                "zilnice": sum(1 for x in e if x["d"] >= "2025-05-07")}
    print(json.dumps(o, indent=1)); json.dump(o, open(os.path.join(HERE, "mde_GT.json"), "w"), indent=1)
