"""Lot HP (2027-01-01): salt de open interest pe 4h cu pretul aproape nemiscat (BTC, ETH, SOL, perpetue Binance).
Reguli: preinregistrare-lotHP.md. OI = sum_open_interest_value (arhiva metrics Binance, ultima valoare din ora, cache lotCQ)
impartit la inchiderea barei -> OI in monede. La sfarsitul fiecarei bare t: dOI = OI(t)/OI(t-4h) - 1; m = |close(t)/close(t-4h) - 1|.
pO, pM = percentilele fata de cele 720 de ore anterioare (>= 500). Eveniment: pO >= 0,90 si pM <= 0,30.
Sensul pozitionarii = semnul (suma taker_buy_quote / suma quote_vol - 0,5) pe cele 4 bare ale ferestrei.
H1 'breakout': tranzactie in sensul pozitionarii, 24h; H2 'fade': invers, 24h. Pauza 24h pe moneda. Intrare la open-ul barei urmatoare.
Null C: ore cu 0,3 <= pO <= 0,7 (OI normal) si aceeasi miscare a ferestrei (banda din motorul orar)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotHO_*"))[0])
import sigh  # noqa
S = sigh.S; H = S.H
M_LOT, M_CUM = 2, 500
S.HZ = {"4": 4 * H, "24": 24 * H}; S.PRIMS = {"H1": "24", "H2": "24"}; S.PRIM = "24"
START = S.ms("2022-01-01"); SYMS = ("BTCUSDT", "ETHUSDT", "SOLUSDT"); _P = {}
OI = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCQ", "oi")


def prep(sym):
    if sym not in _P:
        c, _ = S.coin(sym); R, idx = c.rows, c.idx
        oi = {int(k): v for k, v in json.load(open(os.path.join(OI, sym + ".json")))["oi"].items() if v}
        coins = {t: oi[t] / R[idx[t]][4] for t in oi if t in idx and R[idx[t]][4] > 0}
        dO, mv, tk = {}, {}, {}
        for t in coins:
            if t - 4 * H not in coins or t - 4 * H not in idx: continue
            js = [idx.get(t - k * H) for k in range(4)]
            if None in js: continue
            dO[t] = coins[t] / coins[t - 4 * H] - 1; mv[t] = abs(R[idx[t]][4] / R[idx[t - 4 * H]][4] - 1)
            qv = sum(R[j][5] for j in js); tk[t] = (sum(R[j][6] for j in js) / qv - 0.5) if qv > 0 else 0.0
        pO, pM = sigh.pct_prior_h(dO, 720, 500), sigh.pct_prior_h(mv, 720, 500)
        sc = {t: (pO[t], pM[t]) for t in pO if t in pM}
        _P[sym] = (sc, tk)
    return _P[sym]


def mk(tag, sgn):
    def one(sym):
        sc, tk = prep(sym)
        d = lambda t: sgn * (1 if tk.get(t, 0) > 0 else -1 if tk.get(t, 0) < 0 else 0)
        return sigh.events_h(sc, lambda v: v[0] >= 0.90 and v[1] <= 0.30, lambda v: 0.3 <= v[0] <= 0.7, d, "HP-" + tag, START, 24, sym, w=4)
    return sigh.pooled(SYMS, one)


HYPS = {"H1": mk("H1", +1), "H2": mk("H2", -1)}

if __name__ == "__main__":
    if sys.argv[1] == "mde":
        S.NNULL = 0; S.NCTL = 0  # puterea nu foloseste null-urile
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HP.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHP.json"))
