"""Lot L: basis spot-perp (idee de la Mihai). Premium index Binance pe 1h = (pret perp - index spot) / index.
Eveniment pe bara 1h: premiumul la inchiderea barei >= +P (perp mult peste spot: long-uri cu levier platesc scump)
-> SHORT; <= -P (perp mult sub spot: vanzare fortata / short-uri inghesuite) -> LONG.
Intrare la open-ul barei urmatoare. L1: iesire dupa 24h; L2: dupa 4h. Funding real inclus.
O pozitie pe moneda (24h). Lichiditate >= $10 mil. Reguli: preinregistrare-lotL.md. Date: perpetue jumatatea A.
Legatura cu lotul F (funding extrem la decontare): aici semnalul e premiumul orar, nu decontarea, si tinem 4h/24h."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa
import premium  # noqa

P = float(os.environ.get("L_P", "0.003"))
HZ = {"24": 24 * H, "4": 4 * H}


def events(sym):
    pr = premium.premium(sym, fetch=False)
    if not pr: return []
    c = Coin(sym)
    if len(c.rows) < 24 * 40: return []
    out = []; busy = 0
    for t, o, h, l, p in pr:
        if t >= END_MS or t < busy or abs(p) < P: continue
        e0 = t + H
        ev = c.event(t, e0, -1 if p > 0 else 1, HZ, prem=p)
        if ev: out.append(ev); busy = e0 + 24 * H
    return out
