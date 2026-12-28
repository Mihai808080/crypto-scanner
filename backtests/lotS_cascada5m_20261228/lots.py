"""Lot S: revenire dupa lichidare fortata pe 5 minute (idee de la Mihai). Varianta fina a lotului J (1h, respins: revenire
bruta +0,10-0,22% sub cost): pe 5m intram mult mai aproape de capatul cascadei, unde revenirea ar trebui sa fie mai mare.
Arhiva aggTrades (fiecare tranzactie) are zeci de GB pe moneda; aceeasi informatie despre o lichidare in cascada se vede
in bare de 5m + open interest la 5 minute (pozitii inchise fortat = OI scade brusc in timpul unei miscari extreme).
Eveniment pe bara 5m i (ts -> ts+5m): |close/open - 1| >= K x mediana |randament 5m| din ultimele 288 de bare (24h)
SI open interest scade cu >= Y intre instantaneele de la ts si ts+5m. Directie CONTRARA miscarii. Intrare la open-ul
barei de la ts+10m (o bara de siguranta pentru publicarea OI). S1: iesire dupa 1h; S2: dupa 4h (la open-ul barei 5m).
O pozitie pe moneda (4h). Lichiditate >= $10 mil (mediana volumului zilnic pe 30 de zile). Reguli: preinregistrare-lotS.md."""
import bisect, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa
import fetch5m  # noqa

K = float(os.environ.get("S_K", "8")); Y = float(os.environ.get("S_Y", "0.015"))
M5 = 300000
HZ = {"1": H, "4": 4 * H}


def events(sym):
    k5, o5 = fetch5m.fetch(sym, fetch=False)
    if not k5 or not o5: return []
    oi = {r[0]: r[1] for r in o5 if r[1]}
    op = {r[0]: r[1] for r in k5}
    c = Coin(sym)
    absr = [abs(r[4] / r[1] - 1) if r[1] > 0 else 0.0 for r in k5]
    out = []; busy = 0
    for i in range(288, len(k5)):
        r = k5[i]; t = r[0]
        if t < busy or t >= END_MS or k5[i - 288][0] != t - 288 * M5: continue
        o0, o1 = oi.get(t), oi.get(t + M5)
        if not o0 or not o1 or o1 / o0 - 1 > -Y: continue
        ret = r[4] / r[1] - 1; sig = sorted(absr[i - 288:i])[144]
        if sig <= 0 or abs(ret) < K * sig: continue
        e0 = t + 2 * M5; p0 = op.get(e0); liq = c.liq(e0)
        if p0 is None or liq is None or liq < MIN_LIQ: continue
        d = 1 if ret < 0 else -1
        ev = {"symbol": sym, "t": t, "e0": e0, "dir": d, "liq": liq, "cost": 2 * FEE + 2 * slip_for(liq), "ret": ret, "doi": o1 / o0 - 1}
        ok = True
        for nm, h in HZ.items():
            p1 = op.get(e0 + h)
            if p1 is None: ok = False; break
            u = p1 / p0 - 1; f = c.fund_long(e0, e0 + h)
            ev["u" + nm], ev["f" + nm], ev["r" + nm] = u, f, d * (u + f)
        if ok: out.append(ev); busy = e0 + 4 * H
    return out
