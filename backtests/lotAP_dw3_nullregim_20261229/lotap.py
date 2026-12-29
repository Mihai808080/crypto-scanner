"""Lot AP (2026-12-29): DW3 si DCA-1H (lane-urile lui Mihai) fata de null-ul de REGIM, pe A si pe seiful B.
Motorul si tranzactiile reale = lotul AD, NESCHIMBATE (aceleasi filtre, aceleasi costuri); in memorie se adauga doar
tp_px la rezultatul resolve_ladder (logica neatinsa), ca sa stim geometria.
Null B, pentru fiecare tranzactie reala, NNULL replici: aceeasi directie, acelasi stop si aceeasi tinta IN % fata de
intrarea medie, intrare pe o bara 1h ALEATORIE din aceeasi moneda si acelasi an, aleasa doar dintre barele in care
inchiderea e de aceeasi parte a EMA200 4h (ultima bara 4h INCHISA) ca directia tranzactiei; iesire la TP (nu pe bara de
intrare, TP verificat inaintea stopului, ca motorul), la stop, sau la close-ul barei la care se implineste durata
tranzactiei reale (echivalentul SUPERSEDED). Costuri: intrare ca o limita (maker 0,02%, fara slippage, ca umplerile
reale), TP maker, stop/timp taker 0,05% + banda de slippage dupa lichiditate; funding real (s3.funding_r).
Null B0 (descriptiv): la fel, dar fara filtrul EMA. Reguli: preinregistrare-lotAP.md."""
import bisect, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotAD_dca1h_20261229"))
import numpy as np, pandas as pd
import lotad  # noqa
from lotad import *  # noqa
from lotad import engine, sdata, bars4, VAR
from backtests.pb3 import sim as s3

NNULL = 200
_orig = engine.resolve_ladder


def _rl(d, bars, e, cap, ev, hyp, funding):
    r = _orig(d, bars, e, cap, ev, hyp, funding)
    if r is not None: r["tp_px"] = ev["tp_px"]
    return r
engine.resolve_ladder = _rl

YEAR = lambda ts: datetime.fromtimestamp(ts / 1000, timezone.utc).year


def real_trades(c, b1, b4, fund, var):
    """identic cu lotad.trades (aceleasi filtre), plus geometria."""
    _, tr = engine.process(c.sym, b1, fund, VAR[var], b1[0]["t"], None, ctx_bars=b4)
    out = []
    for t in tr:
        if t["period_end"] or t["exit_ts"] >= END_MS: continue
        liq = c.liq(t["sig_ts"])
        if liq is None or liq < MIN_LIQ: continue
        slip = t["slip_r"] * slip_for(liq) / engine.SLIP
        out.append({"t": t["entry_ts"], "dir": t["dir"], "net": t["r_gross"] + t["funding_r"] - (t["fee_r"] + slip),
                    "entry": t["entry"], "stop": t["stop"], "tp": t["tp_px"], "hold_ms": t["hold_ms"],
                    "exit_reason": t["exit_reason"]})
    return out


def sim(o, h, l, cl_, T, i0, d, sp, tp, nb):
    """intrare la open-ul barei i0; (pret intrare, pret iesire, tip iesire, idx iesire) sau None.
    Pe fiecare bara: TP intai (nu pe bara de intrare), apoi stopul — ordinea motorului."""
    n = len(o)
    if i0 + nb > n - 1: return None  # datele se termina inainte de durata reala
    e = o[i0]; stop = e * (1 + sp); tgt = e * (1 + tp); last = i0 + nb
    hh = h[i0:last + 1]; ll = l[i0:last + 1]
    if d == 1: tph = hh > tgt; sth = ll <= stop
    else: tph = ll < tgt; sth = hh >= stop
    tph[0] = False
    it = int(np.argmax(tph)) if tph.any() else 10 ** 9
    ist = int(np.argmax(sth)) if sth.any() else 10 ** 9
    if it <= ist and it < 10 ** 9: return e, tgt, "maker", i0 + it
    if ist < 10 ** 9: return e, stop, "taker", i0 + ist
    return e, cl_[last], "taker", last


class Fund:
    """identic cu s3.funding_r / journal2._funding_r (settle in (entry, exit]), dar cu sume cumulate."""
    def __init__(self, fund):
        self.ts = [f["settleTime"] for f in fund]; self.cum = [0.0]
        for f in fund: self.cum.append(self.cum[-1] + f["fundingRate"])
        rs = sorted(f["fundingRate"] for f in fund); self.med = (rs[len(rs) // 2] if len(rs) % 2 else (rs[len(rs) // 2 - 1] + rs[len(rs) // 2]) / 2) if rs else None
    def r(self, d, a, b, slp):
        if self.ts and a >= self.ts[0]:
            i = bisect.bisect_right(self.ts, a); j = bisect.bisect_right(self.ts, b)
            return -d * (self.cum[j] - self.cum[i]) / slp
        if self.med is None: return 0.0
        return -d * self.med * (b // (8 * H) - a // (8 * H)) / slp


def coin(sym, half_seed="AP"):
    try:
        c = Coin(sym)
    except Exception:
        return None
    rows = c.rows
    if len(rows) < 24 * 60: return None
    b1 = sdata.to_bars([list(r[:7]) for r in rows]); b4 = bars4(rows)
    fund = [{"settleTime": t, "fundingRate": f} for t, f in data.funding(sym)]
    o = np.array([b["o"] for b in b1]); h = np.array([b["h"] for b in b1]); l = np.array([b["l"] for b in b1])
    cc = np.array([b["c"] for b in b1]); T = np.array([b["t"] for b in b1], dtype=np.int64)
    T4 = np.array([b["t"] for b in b4], dtype=np.int64); c4 = pd.Series([b["c"] for b in b4])
    e4 = c4.ewm(span=200, adjust=False).mean().to_numpy(copy=True); e4[:200] = np.nan
    k4 = np.searchsorted(T4, T - 3 * H, side="right") - 1  # ultima bara 4h inchisa la close-ul barei 1h
    ema_at = np.where(k4 >= 0, e4[np.clip(k4, 0, None)], np.nan)
    with np.errstate(invalid="ignore"):
        up = cc > ema_at; dn = cc < ema_at
    valid = np.isfinite(ema_at); valid[-2:] = False
    yrs = np.array([YEAR(int(t)) for t in T])
    FU = Fund(fund); LQ = {}
    def liq(t):
        k = t // DAY
        if k not in LQ: LQ[k] = c.liq(t)
        return LQ[k]
    out = {}
    for var, nm in (("1", "DCA-1H"), ("2", "DW3")):
        real = real_trades(c, b1, b4, fund, var)
        rng = random.Random(f"{half_seed}-{nm}-{sym}")
        pools = {}
        agg = {f"{tag}_{sd}": [[0.0] * NNULL, [0] * NNULL] for tag in ("B", "B0") for sd in ("all", "long", "short")}
        res = []
        for x in real:
            d = x["dir"]; sp = x["stop"] / x["entry"] - 1; tp = x["tp"] / x["entry"] - 1; slp = abs(sp)
            nb = max(1, int(round(x["hold_ms"] / H)))
            y = YEAR(x["t"]); r_ = {"t": x["t"], "dir": d, "net": x["net"], "exit_reason": x["exit_reason"]}
            sd = "long" if d == 1 else "short"
            for tag, filt in (("B", True), ("B0", False)):
                key = (tag, d, y)
                if key not in pools:
                    m = valid & (yrs == y)
                    if filt: m &= (up if d == 1 else dn)
                    pools[key] = np.flatnonzero(m)
                pool = pools[key]; tot = 0.0; cnt = 0
                if len(pool):
                    for r in range(NNULL):
                        for _try in range(5):
                            j = int(pool[rng.randrange(len(pool))]); i0 = j + 1
                            s = sim(o, h, l, cc, T, i0, d, sp, tp, nb)
                            if s is None: continue
                            e, px, kind, mi = s
                            ex_ts = int(T[mi]) + H
                            if ex_ts >= END_MS: continue
                            liq_ = liq(int(T[i0]))
                            if liq_ is None or liq_ < MIN_LIQ: continue
                            fee_out, slip_out = (engine.MAKER_FEE, 0.0) if kind == "maker" else (engine.FEE, slip_for(liq_))
                            gross = d * (px - e) / (e * slp)
                            f_r = FU.r(d, int(T[i0]), ex_ts, slp)
                            v = gross - (engine.MAKER_FEE + fee_out) / slp - slip_out / slp + f_r
                            for k_ in (f"{tag}_all", f"{tag}_{sd}"):
                                agg[k_][0][r] += v; agg[k_][1][r] += 1
                            tot += v; cnt += 1
                            break
                r_["null" + tag] = tot / cnt if cnt else None
            res.append(r_)
        out[nm] = {"trades": res, "agg": agg}
    return out
