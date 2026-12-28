"""Lot N: lead-lag BTC -> altcoin pe 1h (idee de la Mihai). Informatia ajunge intai in BTC (cea mai lichida piata);
altcoin-urile mai putin lichide ar ajusta cu intarziere.
Eveniment: bara 1h BTCUSDT (perpetuu) cu |close/open - 1| >= T (2%). Pe fiecare altcoin din jumatatea A, intrare la
open-ul barei urmatoare IN DIRECTIA miscarii BTC. N1: iesire dupa 1h; N2: dupa 4h. O pozitie pe moneda (4h).
Lichiditate >= $10 mil. Reguli: preinregistrare-lotN.md."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa

T = float(os.environ.get("N_T", "0.02"))
HZ = {"1": H, "4": 4 * H}
_btc = None


def btc_events():
    global _btc
    if _btc is None:
        _btc = [(r[0], 1 if r[4] > r[1] else -1, r[4] / r[1] - 1)
                for r in data.klines("BTCUSDT") if r[0] < END_MS and r[1] > 0 and abs(r[4] / r[1] - 1) >= T]
    return _btc


def events(sym):
    c = Coin(sym)
    if len(c.rows) < 24 * 40: return []
    out = []; busy = 0
    for t, d, br in btc_events():
        if t < busy: continue
        ev = c.event(t, t + H, d, HZ, btc=br)
        if ev: out.append(ev); busy = t + H + 4 * H
    return out
