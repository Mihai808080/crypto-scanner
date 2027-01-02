"""Lot GJ (2026-12-31, video Algovibes "ETH momentum" trimis de Mihai): momentum time-series pe 30 de zile, mereu in piata, 1x.
Reguli: preinregistrare-lotGJ.md. Ruda directa: T5 (registru, lotul 1) = acelasi semnal cu stop 3xATR, 12 monede, OOS 2024-07..2026-12.

Pozitia pentru ziua urmatoare = semnul lui P(D) / P(D-30) - 1, P(D) = pretul la 00:00 UTC al zilei D+1 (inchiderea zilei D).
Executie la open-ul barei 1h de la 01:00 UTC (o ora dupa inchidere). Flip = inchidere + deschidere (2 picioare taker). Fara stop,
fara tinta, 1x. Costuri: 0,05% + slippage pe benzi (evkit) pe fiecare picior, funding real Binance pe perpetua.
Unitatea de test: tranzactia (de la un flip la urmatorul), randament net in % din capital (1x = bani pe tot capitalul alocat).
H1: BTCUSDT. H2: ETHUSDT. Istoric complet al perpetuei (BTC din sept. 2019, ETH din nov. 2019) pana la 30 nov. 2026."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa
H = 3600000; LB = 30
T5_START = 1701388800000        # 2023-12-01: inceputul ferestrei de 36 de luni a lui T5; inainte = istoric nevazut de T5
NRAND = 1000


def series(sym):
    c = Coin(sym); R = c.rows
    days = sorted({r[0] // DAY * DAY for r in R})
    P = {D: c.open_at(D + DAY) for D in days}                    # inchiderea zilei D
    X = {D: c.open_at(D + DAY + H) for D in days}                # pretul de executie pentru pozitia din ziua D+1
    D_ok = [D for D in days if P.get(D) and X.get(D) and P.get(D - LB * DAY)]
    return c, D_ok, P, X


def positions(D_ok, P):
    return {D: (1 if P[D] > P[D - LB * DAY] else -1) for D in D_ok}


def backtest(c, D_ok, X, pos):
    """pos: {D: +-1} = pozitia tinuta de la X[D] la X[D+1]. Intoarce tranzactiile si echitatea zilnica."""
    trades, eq, cur, ent, t_ent, e = [], [], None, None, None, 1.0
    days = [D for D in D_ok if (D + DAY) in X and X.get(D + DAY)]
    prev_px = None
    for D in days:
        d = pos[D]; px = X[D]; liq = c.liq(D) or MIN_LIQ; leg = FEE + slip_for(liq)
        if cur is not None and prev_px is not None:
            e *= 1 + cur * (px / prev_px - 1) + cur * c.fund_long(prev_t, D + DAY + H)
        if d != cur:
            if cur is not None:
                e *= 1 - leg
                trades.append({"t": t_ent, "dir": cur, "ret": tr_val * (1 + cur * (px / ent - 1) + cur * c.fund_long(t_ent, D + DAY + H)) * (1 - leg) - 1,
                               "days": (D - t_ent) // DAY})
            e *= 1 - leg; cur, ent, t_ent = d, px, D + DAY + H; tr_val = 1 - leg
        prev_px, prev_t = px, D + DAY + H
        eq.append((D, e))
    return trades, eq


def maxdd(eq):
    pk, dd = 0, 0
    for _, v in eq:
        pk = max(pk, v); dd = min(dd, v / pk - 1)
    return dd


def random_same_flips(c, D_ok, X, nflips, seed):
    rng = random.Random(seed); days = D_ok
    cut = sorted(rng.sample(range(1, len(days)), nflips)); d = rng.choice((1, -1)); pos = {}; k = 0
    for i, D in enumerate(days):
        while k < len(cut) and cut[k] == i: d = -d; k += 1
        pos[D] = d
    return backtest(c, D_ok, X, pos)[1][-1][1]
