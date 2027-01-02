"""Lot IN (2027-01-02, idee Mihai #3): latimea pietei pe MA200 (top 50 cu BTC) in extrem -> cos egal ponderat 72h.
Reguli: preinregistrare-lotIN.md. Etapa mde (poarta 2%). Datele si costurile sunt cele din lotCL."""
import glob, json, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotCL_*"))[0])
import lotcl as L  # noqa
S, K = L.S, L.K; H, DAY = S.H, S.DAY
HZ = 72 * H; M_LOT = 4; GATE = 0.02; START = S.ms("2020-06-01"); LAST = S.LAST
HYP = {"H1": (1, 1), "H2": (1, -1), "H3": (-1, -1), "H4": (-1, 1)}


def basket(D):
    cm = L.load()["cmp"]; cand = []
    for s in L.load()["alts"] + ["BTCUSDT"]:
        l = L.liq(cm[s], D)
        if l and l >= L.MINLIQ: cand.append((l, s))
    return [s for _, s in sorted(cand, reverse=True)[:50]]


_B = {}
def series():
    if _B: return _B
    cm = L.load()["cmp"]; days = sorted(cm["BTCUSDT"]["o00"]); B, BK = {}, {}
    for D in days:
        D -= DAY
        if D < START - 400 * DAY or D > LAST: continue
        bk = basket(D); up = n = 0
        for s in bk:
            o = cm[s]["o00"]; cl = [o.get(D - k * DAY + DAY) for k in range(200)]
            if any(v is None for v in cl): continue
            n += 1; up += cl[0] > sum(cl) / 200
        if n >= L.MINCOINS: B[D] = up / n; BK[D] = bk
    p = S.pct_prior(B, 365, 250)
    _B.update(p=p, bk=BK); return _B


def trade(D, d):
    cm = L.load()["cmp"]; e0 = D + DAY + 6 * H; al = []
    for s in _B["bk"][D]:
        v = L.leg(cm[s], e0, HZ, L.liq(cm[s], D))
        if v: al.append(v)
    if len(al) < L.MINCOINS: return None
    u = sum(v[0] for v in al) / len(al)
    return {"t": e0, "dir": d, "symbol": "COS", "u72": u, "f72": 0.0, "r72": d * u, "cost": sum(v[1] for v in al) / len(al)}


def evs(side, d):
    p = series()["p"]; last = -10 ** 15; out = []
    for D in sorted(p):
        if D < START or D > LAST or D - last < 3 * DAY: continue
        if not (p[D] >= 0.90 if side > 0 else p[D] <= 0.10): continue
        e = trade(D, d)
        if e: out.append(e); last = D
    return out


if __name__ == "__main__":
    out = {"gate": GATE}
    for tag, (side, d) in HYP.items():
        s = evs(side, d); m = K.mde(s, ["72"], ckey=K.day_key, m_lot=M_LOT, m_cum=500); m["passes_gate"] = m["mde_72_deff3_lot"] <= GATE
        yrs = {}
        for e in s: y = datetime.fromtimestamp(e["t"] / 1000, timezone.utc).year; yrs[y] = yrs.get(y, 0) + 1
        out[tag] = m; print(tag, "n", m["n_events"], "sigma %.4f" % m["sigma_72"], "MDE deff3 lot %.4f" % m["mde_72_deff3_lot"], "TRECE" if m["passes_gate"] else "SARIT", yrs, flush=True)
    json.dump(out, open(os.path.join(HERE, "mde_IN.json"), "w"), indent=1)
