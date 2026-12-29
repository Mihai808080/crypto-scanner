"""Lot AB: lead-lag BTC -> altcoin pe 5 minute. Varianta fina a lotului N (1h, respins: altcoin-urile se aliniaza in
aceeasi ora). La frecventa mare corelatiile scad (efectul Epps): altcoin-urile mai putin lichide incorporeaza miscarea
BTC cu intarziere de cateva minute, deci dupa o bara 5m mare pe BTC ar continua in aceeasi directie.
Eveniment: bara 5m a perpetuului BTCUSDT cu |close/open - 1| >= T (1%). Pe fiecare altcoin din jumatatea A, intrare la
open-ul barei 5m urmatoare (ts+5m, imediat dupa inchiderea barei BTC) IN DIRECTIA miscarii BTC. AB1: iesire dupa 15
minute; AB2: dupa 1h (la open-ul barei 5m). O pozitie pe moneda (1h). Lichiditate >= $10 mil. Reguli: preinregistrare-lotAB.md."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "perp_univ"))
from evkit import *  # noqa
import fetch5m  # noqa

T = float(os.environ.get("AB_T", "0.01")); DELAY = int(os.environ.get("AB_DELAY", "0"))  # 1 = sensibilitate: intrare o bara mai tarziu (ts+10m)
M5 = 300000
HZ = {"15": 3 * M5, "60": H}
_btc = None


def btc_events():
    global _btc
    if _btc is None:
        k, _ = fetch5m.fetch("BTCUSDT", fetch=False)
        _btc = [(r[0], 1 if r[4] > r[1] else -1, r[4] / r[1] - 1) for r in k if r[0] < END_MS and r[1] > 0 and abs(r[4] / r[1] - 1) >= T]
    return _btc


def events(sym):
    k5, _ = fetch5m.fetch(sym, fetch=False)
    if not k5: return []
    op = {r[0]: r[1] for r in k5}; bar = {r[0]: r for r in k5}
    c = Coin(sym); out = []; busy = 0
    for t, d, br in btc_events():
        if t < busy: continue
        e0 = t + M5 * (1 + DELAY); p0 = op.get(e0)
        if p0 is None: continue
        liq = c.liq(e0)
        if liq is None or liq < MIN_LIQ: continue
        b = bar.get(t)
        ev = {"symbol": sym, "t": t, "e0": e0, "dir": d, "liq": liq, "cost": 2 * FEE + 2 * slip_for(liq), "btc": br,
              "alt_same": (b[4] / b[1] - 1) if b and b[1] > 0 else None}
        ok = True
        for nm, h in HZ.items():
            p1 = op.get(e0 + h)
            if p1 is None: ok = False; break
            u = p1 / p0 - 1; f = c.fund_long(e0, e0 + h)
            ev["u" + nm], ev["f" + nm], ev["r" + nm] = u, f, d * (u + f)
        if ok: out.append(ev); busy = t + M5 + H
    return out
