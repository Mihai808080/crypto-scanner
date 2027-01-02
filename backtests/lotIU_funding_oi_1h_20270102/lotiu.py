"""Lot IU (2027-01-02): funding orar extrem (Hyperliquid, platit in fiecare ora) confirmat de open interest in crestere (Binance),
revenire vs continuare, pe cele 12 monede mari cu OI orar (cache lotCQ). Reguli: preinregistrare-lotIU.md.
Bara-semnal t = [T-1h, T), T = ora platii funding-ului HL (rotunjita) -> cunoscut la T, intrare la open-ul barei T (perpetua Binance).
pF = percentila ratei orare HL fata de cele 720 de ore anterioare (>= 500). OI in monede = sum_open_interest_value (ultima din ora) /
inchiderea barei; dO = OI(t)/OI(t-24h) - 1; pO = percentila fata de 720 de ore (>= 500). 'OI in crestere' = pO >= 0,70.
H1: pF >= 0,95 si OI in crestere -> SHORT (revenire: longurile noi aglomerate); H2: aceleasi ore -> LONG (continuare).
H3: pF <= 0,05 si OI in crestere -> LONG (revenire: shorturile noi); H4: aceleasi ore -> SHORT (continuare).
24h primar, 4h descriptiv; pauza 24h pe moneda; null C = ore cu 0,3 <= pF <= 0,7 si aceeasi miscare pe 24h (w = 24)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotHO_*"))[0])
import sigh  # noqa
S = sigh.S; H = S.H
M_LOT, M_CUM = 4, 600
S.HZ = {"4": 4 * H, "24": 24 * H}; S.PRIMS = {k: "24" for k in ("H1", "H2", "H3", "H4")}; S.PRIM = "24"
START = S.ms("2023-01-01")
SYMS = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT", "ADAUSDT", "AVAXUSDT", "LINKUSDT", "LTCUSDT", "DOTUSDT", "BCHUSDT")
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache"); OI = os.path.join(CD, "lotCQ", "oi"); _P = {}


def prep(sym):
    if sym not in _P:
        c, _ = S.coin(sym); R, idx = c.rows, c.idx
        fr = {}
        for t, x in json.load(open(os.path.join(CD, "lotIU", f"fund_{sym[:-4]}.json"))):
            T = int(round(t / H)) * H; fr[T - H] = x
        oi = {int(k): v for k, v in json.load(open(os.path.join(OI, sym + ".json")))["oi"].items() if v}
        coins = {t: oi[t] / R[idx[t]][4] for t in oi if t in idx and R[idx[t]][4] > 0}
        dO = {t: coins[t] / coins[t - 24 * H] - 1 for t in coins if t - 24 * H in coins}
        pF, pO = sigh.pct_prior_h(fr, 720, 500), sigh.pct_prior_h(dO, 720, 500)
        _P[sym] = {t: (pF[t], pO[t], fr[t]) for t in pF if t in pO}
    return _P[sym]


# Dupa etapa dup (inainte de MDE, fara rezultate): pe BTC/ETH/SOL suprapunerea cu HP/HR/HO > 50% (dup_IU.json) -> partea aceea sarita;
# mde/run folosesc doar cele 9 monede fara evenimente comune cu loturile vechi.
SYMS9 = tuple(s for s in SYMS if s not in ("BTCUSDT", "ETHUSDT", "SOLUSDT"))


def mk(tag, hi, d, syms=None):
    ev = (lambda v: v[0] >= 0.95 and v[1] >= 0.70) if hi else (lambda v: v[0] <= 0.05 and v[1] >= 0.70)
    return sigh.pooled(syms or SYMS, lambda s: sigh.events_h(prep(s), ev, lambda v: 0.3 <= v[0] <= 0.7, lambda t: d, "IU-" + tag, START, 24, s, w=24))


HYPS = {"H1": mk("H1", True, -1), "H2": mk("H2", True, +1), "H3": mk("H3", False, +1), "H4": mk("H4", False, -1)}
HYPS9 = {"H1": mk("H1", True, -1, SYMS9), "H2": mk("H2", True, +1, SYMS9), "H3": mk("H3", False, +1, SYMS9), "H4": mk("H4", False, -1, SYMS9)}

if __name__ == "__main__":
    st = sys.argv[1]
    if st == "dup":
        S.NNULL = 0; S.NCTL = 0
        old = {}
        for lab, pat, mod in (("HP", "lotHP_*", "lothp"), ("HR", "lotHR_*", "lothr"), ("HO", "lotHO_*", "lotho")):
            sys.path.insert(0, glob.glob(os.path.join(HERE, "..", pat))[0]); m = __import__(mod)
            ts = set()
            for h, fn in m.HYPS.items():
                for e in fn()[0]: ts.add((e["symbol"], e["t"]))
            old[lab] = ts; sys.path.pop(0)
        out = {}
        for h in ("H1", "H3"):
            v = HYPS[h]()[0]; out[h] = {"n": len(v)}
            for lab, ts in old.items():
                cov = {s for s, _ in ts}; vv = [e for e in v if e["symbol"] in cov]
                hit = sum(1 for e in vv if any((e["symbol"], e["t"] + k * H) in ts for k in range(-24, 25)))
                out[h][lab] = {"pe_monedele_lotului": len(vv), "suprapunere_24h": hit / len(vv) if vv else 0.0, "din_tot": hit / len(v) if v else 0.0}
        json.dump(out, open(os.path.join(HERE, "dup_IU.json"), "w"), indent=1); print(json.dumps(out, indent=1))
    elif st == "mde":
        S.NNULL = 0; S.NCTL = 0; S.stage_mde(HYPS9, M_LOT, M_CUM, os.path.join(HERE, "mde_IU.json"))
    else: S.stage_run(HYPS9, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotIU.json"))
