"""Lot W: furnizare de lichiditate dupa socuri, cu ordin limita (idee noua, din loturile J, L, V pe jumatatea A: dupa
orice ora mare pe altcoin-uri pretul revine ~0,1-0,2% in 24h, dar costul taker ~0,27% il mananca). Ratiune economica:
market-makerii sunt platiti tocmai pentru ca absorb socurile (prima de lichiditate creste dupa miscari mari); intrarea cu
limita e mai ieftina si la un pret mai bun. Testul primar e pe SEIFUL B (monede pe care ideea nu a fost vazuta).
Eveniment pe bara 1h i: |close/open - 1| >= K x mediana |randament 1h| din ultimele 168 de bare. Directie CONTRARA.
Ordin limita L = close_i x (1 - d x F x |randament_i|) (sub close pentru long, peste pentru short), valabil 2 ore
(barele i+1, i+2). Umplere: daca open-ul barei i+1 e deja dincolo de L -> executie imediata la open (taker, comision
0,05% + slippage); altfel maker (comision 0,02%, fara slippage) doar daca pretul TRECE de L cu >= 0,1% (low <= L x 0,999
la long; high >= L x 1,001 la short) - conservator fata de coada de asteptare. Iesire la open-ul barei de la
(bara umplerii + 24h), taker (0,05% + slippage). Funding real pe durata pozitiei. O pozitie pe moneda (24h de la semnal).
Lichiditate >= $10 mil. Reguli: preinregistrare-lotW.md."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa

K = float(os.environ.get("W_K", "4")); F = float(os.environ.get("W_F", "0.25"))
MAKER = 0.0002; THRU = 0.001


def trade(c, i, d, ret, liq):
    """Rezultatul ordinului limita in directia d pentru semnalul de pe bara i; None daca nu se umple."""
    rows = c.rows; ci = rows[i][4]; L = ci * (1 - d * F * abs(ret)); s = slip_for(liq)
    for j in (i + 1, i + 2):
        if j >= len(rows) or rows[j][0] != rows[i][0] + (j - i) * H: return None
        o, hi, lo = rows[j][1], rows[j][2], rows[j][3]
        if j == i + 1 and (o - L) * d <= 0:
            px, fee = o, FEE + s
        elif (d == 1 and lo <= L * (1 - THRU)) or (d == -1 and hi >= L * (1 + THRU)):
            px, fee = L, MAKER
        else:
            continue
        t0 = rows[j][0]; p1 = c.open_at(t0 + 24 * H)
        if p1 is None: return None
        u = p1 / px - 1; f = c.fund_long(t0, t0 + 24 * H)
        return {"u": u, "f": f, "r": d * (u + f), "cost": fee + FEE + s, "maker": fee == MAKER, "fill_ts": t0}
    return None


def events(sym):
    c = Coin(sym); rows = c.rows
    if len(rows) < 24 * 40: return []
    absr = [abs(r[4] / r[1] - 1) if r[1] > 0 else 0.0 for r in rows]
    out = []; busy = 0
    for i in range(168, len(rows) - 30):
        r = rows[i]
        if r[0] < busy or r[0] >= END_MS or rows[i - 168][0] != r[0] - 168 * H: continue
        ret = r[4] / r[1] - 1; sig = sorted(absr[i - 168:i])[84]
        if sig <= 0 or abs(ret) < K * sig: continue
        liq = c.liq(r[0] + H)
        if liq is None or liq < MIN_LIQ: continue
        d = 1 if ret < 0 else -1
        out.append({"symbol": sym, "t": r[0], "dir": d, "ret": ret, "liq": liq,
                    "real": trade(c, i, d, ret, liq), "opp": trade(c, i, -d, ret, liq)})
        busy = r[0] + 24 * H
    return out
