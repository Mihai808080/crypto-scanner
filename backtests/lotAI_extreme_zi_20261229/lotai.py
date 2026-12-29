"""Lot AI: inversare dupa o zi extrema pe altcoin-uri (perpetue Binance, jumatatea A; seiful B doar la confirmare).
Ziua UTC D: r = close(ultima bara 1h din D) / close(ultima bara 1h din D-1) - 1 (24 de bare complete in ambele zile).
AI1 FADE LA POMPA: r >= +10% -> SHORT. AI2 REVENIRE DUPA PRABUSIRE: r <= -10% -> LONG (prag initial 20%, relaxat la 10%
doar dupa numarul de evenimente, inainte de orice randament; vezi preinregistrarea).
Intrare la open-ul primei bare 1h din ziua D+1 (00:00 UTC), iesire fixa dupa 72h (open-ul barei de la +72h), fara stop.
Pauza: aceeasi moneda si directie nu mai da semnal pana la iesire (72h). Fara BTC si ETH.
Costuri/funding: evkit (comision 0,05%/parte + slippage pe benzi dupa lichiditate, funding real), lichiditate >= $10 mil.
Reguli: preinregistrare-lotAI.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa
EXCL = {"BTCUSDT", "ETHUSDT"}
THR = float(os.environ.get("AI_THR", "0.10")); HOLD = 72 * H   # prag relaxat 20% -> 10% DOAR dupa numar (preinregistrare)
_BTC = []


def daily_closes(rows):
    byd = {}
    for r in rows: byd.setdefault(r[0] // DAY, []).append(r)
    return {d: b[-1][4] for d, b in byd.items() if len(b) == 24}


def btc_ret(e0):
    """descriptiv: randamentul BTC pe aceeasi fereastra (pentru diferenta fata de piata)."""
    if not _BTC: _BTC.append(Coin("BTCUSDT"))
    b = _BTC[0]; o0, o1 = b.open_at(e0), b.open_at(e0 + HOLD)
    return o1 / o0 - 1 if o0 and o1 else None


def events(sym):
    if sym in EXCL: return []
    c = Coin(sym)
    if len(c.rows) < 24 * 40: return []
    dc = daily_closes(c.rows); out = []; nxt = {1: 0, -1: 0}
    for d in sorted(dc):
        if d - 1 not in dc: continue
        r = dc[d] / dc[d - 1] - 1
        if r >= THR: dr = -1
        elif r <= -THR: dr = 1
        else: continue
        e0 = (d + 1) * DAY
        if e0 < nxt[dr]: continue
        e = c.event(d * DAY, e0, dr, {"1": HOLD}, kind="AI1" if dr == -1 else "AI2", day_ret=r, u_btc=btc_ret(e0))
        if e: out.append(e); nxt[dr] = e0 + HOLD
    return out


if __name__ == "__main__":
    for s in universe("A")[:4]:
        ev = events(s); print(s, sum(e["kind"] == "AI1" for e in ev), sum(e["kind"] == "AI2" for e in ev))
