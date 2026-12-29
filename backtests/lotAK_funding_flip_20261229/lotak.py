"""Lot AK: intoarcerea funding-ului (perpetue Binance, jumatatea A; seiful B doar la confirmare). Fara BTC si ETH.
AK1 SQUEEZE: prima decontare cu funding < 0 dupa >= 9 decontari consecutive cu funding >= 0 -> LONG (shortii noi sunt
    aglomerati si platesc; asteptam strangerea lor).
AK2 OGLINDA: prima decontare cu funding > 0 dupa >= 9 decontari consecutive cu funding <= 0 -> SHORT.
Intrare la open-ul barei 1h de la ora decontarii + 1h (decontarea e cunoscuta), iesire fixa dupa 72h.
PRIMAR = DOAR PRETUL (u, fara funding): funding-ul incasat/platit ar fi carry (P5, exclus din cercetare); se raporteaza
separat. Pauza: aceeasi moneda si directie nu mai da semnal pana la iesire. Costuri: evkit. Reguli: preinregistrare-lotAK.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa
EXCL = {"BTCUSDT", "ETHUSDT"}
RUN = 9; HOLD = 72 * H


def events(sym):
    if sym in EXCL: return []
    c = Coin(sym)
    if len(c.rows) < 24 * 40: return []
    out = []; nxt = {1: 0, -1: 0}; pos = neg = 0
    for t, f in zip(c.fts, c.frs):
        if t >= END_MS: break
        dr = None
        if f < 0 and pos >= RUN: dr = 1
        elif f > 0 and neg >= RUN: dr = -1
        pos = pos + 1 if f >= 0 else 0
        neg = neg + 1 if f <= 0 else 0
        if dr is None: continue
        e0 = (t // H) * H + H
        if e0 < nxt[dr]: continue
        e = c.event(t, e0, dr, {"1": HOLD}, kind="AK1" if dr == 1 else "AK2", fr=f)
        if e is None: continue
        # primar doar pret: r1 = dir*u (funding pastrat separat in f1)
        e["r1"] = dr * e["u1"]; e["f1_sep"] = e["f1"]; e["f1"] = 0.0
        out.append(e); nxt[dr] = e0 + HOLD
    return out


if __name__ == "__main__":
    for s in universe("A")[:4]:
        ev = events(s); print(s, sum(e["kind"] == "AK1" for e in ev), sum(e["kind"] == "AK2" for e in ev))
