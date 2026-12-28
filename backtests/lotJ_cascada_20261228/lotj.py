"""Lot J: lichidare in cascada + revenire (idee de la Mihai). Fara arhiva publica de lichidari, cascada se vede ca
miscare mare de pret IMPREUNA cu scadere brusca a open interest (pozitii inchise fortat).
Eveniment pe bara 1h i: |randament| >= K x mediana |randament 1h| din ultimele 168 de bare SI open interest (contracte)
scade cu >= Y in aceeasi ora (instantanee Binance la ora fixa). Directie CONTRARA miscarii (long dupa cascada de
vanzare, short dupa short squeeze). Intrare la open-ul barei i+2 (o ora de siguranta pentru momentul publicarii OI).
J1: iesire dupa 24h; J2: dupa 4h. O pozitie pe moneda (24h). Reguli: preinregistrare-lotJ.md."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa
import metrics  # noqa

K = float(os.environ.get("J_K", "4")); Y = float(os.environ.get("J_Y", "0.03"))
HZ = {"24": 24 * H, "4": 4 * H}


def events(sym):
    m = metrics.metrics(sym, fetch=False)
    if not m: return []
    oi = {r[0]: r[1] for r in m if r[1]}
    c = Coin(sym); rows = c.rows
    if len(rows) < 24 * 40: return []
    absr = [abs(r[4] / r[1] - 1) if r[1] > 0 else 0.0 for r in rows]
    out = []; busy = 0
    for i in range(168, len(rows)):
        r = rows[i]
        if r[0] < busy: continue
        o0, o1 = oi.get(r[0]), oi.get(r[0] + H)
        if not o0 or not o1 or o1 / o0 - 1 > -Y: continue
        ret = r[4] / r[1] - 1; sig = sorted(absr[i - 168:i])[84]
        if sig <= 0 or abs(ret) < K * sig: continue
        e0 = r[0] + 2 * H
        ev = c.event(r[0], e0, 1 if ret < 0 else -1, HZ, ret=ret, doi=o1 / o0 - 1)
        if ev: out.append(ev); busy = e0 + 24 * H
    return out
