"""Lot V: miscari impinse de levier vs. de spot (idee noua, rationament economic). O miscare mare de pret facuta mai ales
pe perpetue (levier, fara cerere reala de moneda) e mai probabil presiune temporara care se descarca; una purtata de spot
(cumparatori / vanzatori reali de moneda) e mai probabil informatie, care continua.
Eveniment pe bara 1h a perpetuului: |close/open - 1| >= K x mediana |randament 1h| din ultimele 168 de bare.
Compozitia volumului: q = volum perp in $ / volum spot in $ in aceeasi ora; rel = q / mediana lui q pe ultimele 168 de ore.
V1 (impinsa de levier): rel >= RH -> CONTRA miscarii. V2 (purtata de spot): rel <= RL -> IN DIRECTIA miscarii.
Intrare la open-ul barei urmatoare; iesire dupa 24h. O pozitie pe moneda si pe varianta (24h). Lichiditate >= $10 mil.
Spotul arhivat merge pana la 31 oct. 2026. Reguli: preinregistrare-lotV.md."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa
import fetch_spot  # noqa

K = float(os.environ.get("V_K", "3")); RH = float(os.environ.get("V_RH", "1.5")); RL = float(os.environ.get("V_RL", "0.67"))
HZ = {"24": 24 * H}


def events(sym):
    sp = fetch_spot.fetch(sym, fetch=False)
    if not sp: return []
    sv = {r[0]: r[5] for r in sp if r[5] > 0}
    c = Coin(sym); rows = c.rows
    if len(rows) < 24 * 40: return []
    absr = [abs(r[4] / r[1] - 1) if r[1] > 0 else 0.0 for r in rows]
    q = [rows[i][5] / sv[rows[i][0]] if rows[i][0] in sv and rows[i][5] > 0 else None for i in range(len(rows))]
    out = []; busy = {"V1": 0, "V2": 0}
    for i in range(168, len(rows)):
        r = rows[i]
        if q[i] is None or rows[i - 168][0] != r[0] - 168 * H: continue
        ret = r[4] / r[1] - 1; sig = sorted(absr[i - 168:i])[84]
        if sig <= 0 or abs(ret) < K * sig: continue
        hist = sorted(x for x in q[i - 168:i] if x is not None)
        if len(hist) < 120: continue
        rel = q[i] / hist[len(hist) // 2]
        if rel >= RH: v, d = "V1", (1 if ret < 0 else -1)
        elif rel <= RL: v, d = "V2", (1 if ret > 0 else -1)
        else: continue
        if r[0] < busy[v]: continue
        e0 = r[0] + H
        ev = c.event(r[0], e0, d, HZ, variant=v, ret=ret, rel=rel)
        if ev: out.append(ev); busy[v] = e0 + 24 * H
    return out
