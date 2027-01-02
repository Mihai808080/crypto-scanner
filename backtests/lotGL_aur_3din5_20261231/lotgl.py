"""Lot GL (2026-12-31, video Algovibes, aur daily, piata originala): sistem cu vot 3 din 5 semnale. Instrument: GLD (ETF pe aur,
Yahoo, zilnic, nov. 2004 - dec. 2026, volum real). Parametrii nu sunt dati in video; alesi standard INAINTE de date:
  1. Stiva EMA: EMA20 > EMA50 > EMA200 -> +1; EMA20 < EMA50 < EMA200 -> -1; altfel 0.
  2. Stochastic RSI (RSI 14, stochastic 14, %K netezit 3, %D 3): %K > %D -> +1; %K < %D -> -1.
  3. Flux de volum: Chaikin Money Flow 20 > 0 -> +1; < 0 -> -1.
  4. ATR trailing: directia Supertrend (ATR 10, multiplicator 3): sus -> +1; jos -> -1.
  5. Suport/rezistenta: close peste mijlocul canalului Donchian al celor 20 de zile ANTERIOARE -> +1; sub -> -1.
Semnal long proaspat: numarul de +1 ajunge >= 3 azi (era < 3 ieri). Semnal short proaspat: numarul de -1 ajunge >= 3.
Intrare la open-ul zilei urmatoare. Stop initial 2xATR14 (Wilder); trailing tip chandelier: max(stop, cel mai mare high de la intrare
- 2xATR14 curent), activ din ziua urmatoare. Tinta 1R (R = intrare - stop initial). Pe o zi care atinge si stopul si tinta se ia
STOPUL; deschidere dincolo de stop/tinta -> iesire la open. Semnal opus proaspat -> iesire la open-ul urmator si intrare inversa (flip).
Dupa stop/tinta: plat pana la urmatorul semnal proaspat. Costuri: 2 bp pe picior (spread + slippage + comision), imprumut 0,5%/an
pe short. Rezultat in R pe riscul planificat. H1 = strategia intreaga (long + short). Reguli: preinregistrare-lotGL.md."""
import os, json, random, math
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "..", "perp_univ", ".cache", "lotGL", "GLD.json")
COST_LEG = 0.0002; BORROW = 0.005; NNULL = 200


def load():
    r = json.load(open(CACHE))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; ts = r["timestamp"]
    return [(ts[i], q["open"][i], q["high"][i], q["low"][i], q["close"][i], q["volume"][i]) for i in range(len(ts))]


def ema(x, n):
    k = 2 / (n + 1); o = [None] * len(x); e = None
    for i, v in enumerate(x):
        e = v if e is None else e + k * (v - e); o[i] = e if i >= n - 1 else None
    return o


def rsi(c, n=14):
    o = [None] * len(c); ag = al = None; g = []; l = []
    for i in range(1, len(c)):
        d = c[i] - c[i - 1]; up, dn = max(d, 0), max(-d, 0)
        if ag is None:
            g.append(up); l.append(dn)
            if len(g) == n: ag, al = sum(g) / n, sum(l) / n
        else: ag = (ag * (n - 1) + up) / n; al = (al * (n - 1) + dn) / n
        if ag is not None: o[i] = 100 if al == 0 else 100 - 100 / (1 + ag / al)
    return o


def sma(x, n):
    o = [None] * len(x)
    for i in range(len(x)):
        w = x[i - n + 1:i + 1]
        if i >= n - 1 and None not in w: o[i] = sum(w) / n
    return o


def atr_w(B, n):
    o = [None] * len(B); a = None; t = []
    for i in range(1, len(B)):
        tr = max(B[i][2] - B[i][3], abs(B[i][2] - B[i - 1][4]), abs(B[i][3] - B[i - 1][4]))
        if a is None:
            t.append(tr)
            if len(t) == n: a = sum(t) / n
        else: a = (a * (n - 1) + tr) / n
        o[i] = a
    return o


def votes(B):
    n = len(B); C = [b[4] for b in B]; H = [b[2] for b in B]; L = [b[3] for b in B]; V = [b[5] for b in B]
    e20, e50, e200 = ema(C, 20), ema(C, 50), ema(C, 200)
    r = rsi(C); st = [None] * n
    for i in range(n):
        w = r[i - 13:i + 1] if i >= 13 else []
        if w and None not in w:
            hi, lo = max(w), min(w); st[i] = 50.0 if hi == lo else 100 * (r[i] - lo) / (hi - lo)
    K = sma(st, 3); D = sma(K, 3)
    mfv = [((C[i] - L[i]) - (H[i] - C[i])) / (H[i] - L[i]) * V[i] if H[i] > L[i] else 0.0 for i in range(n)]
    cmf = [None] * n
    for i in range(19, n):
        vs = sum(V[i - 19:i + 1]); cmf[i] = sum(mfv[i - 19:i + 1]) / vs if vs else 0
    a10 = atr_w(B, 10); stdir = [None] * n; ub = lb = None; d = 1
    for i in range(n):
        if a10[i] is None: continue
        m = (H[i] + L[i]) / 2; bu, bl = m + 3 * a10[i], m - 3 * a10[i]
        if ub is None: ub, lb = bu, bl
        else:
            ub = bu if (bu < ub or C[i - 1] > ub) else ub
            lb = bl if (bl > lb or C[i - 1] < lb) else lb
        if d == 1 and C[i] < lb: d = -1
        elif d == -1 and C[i] > ub: d = 1
        stdir[i] = d
    out = []
    for i in range(n):
        s = []
        if None not in (e20[i], e50[i], e200[i]):
            s.append(1 if e20[i] > e50[i] > e200[i] else -1 if e20[i] < e50[i] < e200[i] else 0)
        if K[i] is not None and D[i] is not None: s.append(1 if K[i] > D[i] else -1 if K[i] < D[i] else 0)
        if cmf[i] is not None: s.append(1 if cmf[i] > 0 else -1 if cmf[i] < 0 else 0)
        if stdir[i] is not None: s.append(stdir[i])
        if i >= 20:
            mid = (max(H[i - 20:i]) + min(L[i - 20:i])) / 2; s.append(1 if C[i] > mid else -1 if C[i] < mid else 0)
        out.append((sum(1 for v in s if v == 1), sum(1 for v in s if v == -1)) if len(s) == 5 else None)
    return out


def trade(B, a14, j, d, opp_exit=None, cap=None):
    """intrare la open-ul zilei j, sens d; iesire la stop/tinta, sau la open-ul zilei opp_exit (flip), sau dupa cap zile (null)."""
    e = B[j][1]; stop = e - d * 2 * a14[j - 1]; risk = d * (e - stop); tgt = e + d * risk; ext = None; px = None; k = j
    last = len(B) - 1 if cap is None else min(len(B) - 1, j + cap)
    for k in range(j, last + 1):
        if opp_exit is not None and k == opp_exit: px = B[k][1]; why = "flip"; break
        o, h, l = B[k][1], B[k][2], B[k][3]
        if k > j and ((o <= stop) if d == 1 else (o >= stop)): px, why = o, "stop"; break
        if (l <= stop) if d == 1 else (h >= stop): px, why = stop, "stop"; break
        if k > j and ((o >= tgt) if d == 1 else (o <= tgt)): px, why = o, "tinta"; break
        if (h >= tgt) if d == 1 else (l <= tgt): px, why = tgt, "tinta"; break
        ext = (h if ext is None or h > ext else ext) if d == 1 else (l if ext is None or l < ext else ext)
        if a14[k] is not None:
            t = ext - d * 2 * a14[k]; stop = max(stop, t) if d == 1 else min(stop, t)
    if px is None: px, why = B[last][4], "final"
    rp = risk / e; days = (B[k][0] - B[j][0]) / 86400
    fin = (BORROW * days / 365) if d == -1 else 0.0
    gross = d * (px - e) / risk; cost = (2 * COST_LEG + fin) / rp
    return {"gross": gross, "net": gross - cost, "cost_r": cost, "risk_pct": rp, "exit": why, "k": k, "net_pct": (gross - cost) * rp}


def run_strategy(B):
    a14 = atr_w(B, 14); V = votes(B); out = []; i = 1; n = len(B)
    fresh = lambda t, d: V[t] is not None and V[t - 1] is not None and (V[t][0 if d == 1 else 1] >= 3 > V[t - 1][0 if d == 1 else 1])
    years = {}
    for t in range(n): years.setdefault(_yr(B[t][0]), []).append(t)
    t = 1
    while t < n - 1:
        d = 1 if fresh(t, 1) else -1 if fresh(t, -1) else 0
        if d == 0 or a14[t] is None: t += 1; continue
        j = t + 1; opp = None
        for s in range(j, n - 1):
            if fresh(s, -d): opp = s + 1; break
        r = trade(B, a14, j, d, opp)
        if r["exit"] == "final": break
        rng = random.Random(f"GL-{t}"); pool = [x for x in years[_yr(B[j][0])] if x > 1 and a14[x - 1] is not None and x < n - 2]; nul = []
        for _ in range(NNULL):
            jj = pool[rng.randrange(len(pool))]; y = trade(B, a14, jj, d, None, cap=max(1, r["k"] - j))
            nul.append(y["net"])
        r.update({"t": B[j][0], "dir": d, "null": nul, "year": _yr(B[j][0])}); out.append(r)
        t = (opp - 1) if r["exit"] == "flip" else r["k"]
    return out


def _yr(ts):
    import datetime as dt
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).year
