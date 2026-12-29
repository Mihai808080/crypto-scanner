"""Lot AO (2026-12-29): M1 fata de null-ul de REGIM (null B), pe jumatatea A si pe seiful B.
Intrebarea: avantajul M1 (+0,189R pe A, lot A; +0,176R pe seif, lot Z) vine din setup (ruperea structurii + retragerea
Fibonacci) sau doar din faptul ca intra in directia trendului EMA200 intr-un univers care deriva?
Null B: pentru fiecare tranzactie M1 reala — aceeasi directie, acelasi stop si aceeasi tinta IN % fata de intrare,
intrare la piata (open-ul barei urmatoare) pe o bara 8h ALEATORIE din aceeasi moneda si acelasi an, aleasa doar
dintre barele in care inchiderea e de aceeasi parte a EMA200 ca la M1. Iesiri = regulile M1 (stop intai; tinta nu in
bara de intrare; stop pe gap la open; iesire de timp dupa 100 de bare). Costuri = exact functia costs() din lotul A.
Motorul M1 si costurile reale: neschimbate (backtests/lotA_m1_20261228/lota.py). Reguli: preinregistrare-lotAO.md."""
import bisect, json, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotA_m1_20261228"))
import lota  # noqa
from lota import m1, load, run, liq_at, slip_for, FEE, MIN_LIQ, END_MS  # noqa

NNULL = 200
YEAR = lambda ts: datetime.fromtimestamp(ts / 1000, timezone.utc).year


def sim_bracket(bars, j, d, sp, tp):
    """intrare la open-ul barei j+1; stop/tinta la sp/tp (fractii fata de intrare). (e, iesire, motiv, idx_iesire) sau None."""
    n = len(bars); i0 = j + 1
    if i0 >= n: return None
    e = bars[i0][1]; stop = e * (1 + sp); target = e * (1 + tp)
    for i in range(i0, min(n, i0 + 101)):
        ts, o, h, l, c = bars[i]
        if i > i0 and ((d == 1 and o <= stop) or (d == -1 and o >= stop)): return e, o, "stop_gap", i
        if (d == 1 and l <= stop) or (d == -1 and h >= stop): return e, stop, "stop", i
        if i != i0 and ((d == 1 and h >= target) or (d == -1 and l <= target)):
            x = max(o, target) if d == 1 and o > target else (min(o, target) if d == -1 and o < target else target)
            return e, x, "target", i
        if i >= i0 + 100: return e, c, "time", i
    return None


def cost_R(D, d, e, x, reason, t_entry, t_exit, stop):
    risk = abs(e - stop)
    gross = d * (x - e) / risk
    fee = FEE * (e + x) / risk
    liq = liq_at(D, t_entry)
    slip = slip_for(liq) * x / risk if reason in ("stop", "stop_gap", "time") else 0.0
    ft, rr = D["fund_ts"], D["fund_r"]
    a = bisect.bisect_right(ft, t_entry); b = bisect.bisect_right(ft, t_exit)
    fr = (-d) * sum(rr[a:b]) * e / risk
    return gross - fee - slip + fr, liq


def coin(sym, seed="AO"):
    try:
        D = load(sym)
    except Exception:
        return None
    bars = D["bars"]
    if len(bars) < 300: return None
    real = run(sym, D)
    if not real: return {"real": [], "sum": [0.0] * NNULL, "cnt": [0] * NNULL, "sumL": [0.0] * NNULL, "cntL": [0] * NNULL}
    ema = m1.ema_series([b[4] for b in bars]); n = len(bars)
    yrs = [YEAR(b[0]) for b in bars]
    pools = {}
    rng = random.Random(f"{seed}-{sym}")
    S = [0.0] * NNULL; C = [0] * NNULL; SL = [0.0] * NNULL; CL = [0] * NNULL
    for t in real:
        t["null_sum"] = 0.0; t["null_cnt"] = 0
        d = t["dir"]; avg = t["avg_entry"]; sp = t["stop"] / avg - 1; tp = t["target"] / avg - 1
        y = YEAR(t["signal_ts"]); key = (d, y)
        if key not in pools:
            pools[key] = [i for i in range(200, n - 2) if ema[i] is not None and yrs[i] == y and
                          ((d == 1 and bars[i][4] > ema[i]) or (d == -1 and bars[i][4] < ema[i]))]
        pool = pools[key]
        if not pool: continue
        for r in range(NNULL):
            for _ in range(5):
                j = pool[rng.randrange(len(pool))]
                s = sim_bracket(bars, j, d, sp, tp)
                if s is None: continue
                e, x, reason, ix = s
                if bars[ix][0] >= END_MS: continue
                net, liq = cost_R(D, d, e, x, reason, bars[j + 1][0], bars[ix][0], e * (1 + sp))
                if liq < MIN_LIQ: continue
                S[r] += net; C[r] += 1; t["null_sum"] += net; t["null_cnt"] += 1
                if d == 1: SL[r] += net; CL[r] += 1
                break
    keep = [{"dir": t["dir"], "net": t["net"], "known_ts": t["known_ts"], "symbol": sym,
             "null_mean": t["null_sum"] / t["null_cnt"] if t["null_cnt"] else None} for t in real]
    return {"real": keep, "sum": S, "cnt": C, "sumL": SL, "cntL": CL}


def universe(half):
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]
