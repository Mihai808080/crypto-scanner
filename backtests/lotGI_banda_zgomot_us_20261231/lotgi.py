"""Lot GI (2026-12-31, video Algovibes trimis de Mihai, Nasdaq intraday adaptat la crypto): banda de zgomot de la deschiderea US
(Zarattini, Aziz & Barbon 2024, "Beat the Market") + breakout de 8 lumanari + trend SMA16 + efficiency ratio, pe bare de 5 minute.
Reguli: preinregistrare-lotGI.md.

Sesiunea US: 09:30-16:00 ET (DST SUA), luni-vineri, 78 de bare de 5m. o0 = open-ul primei bare a sesiunii.
Banda de zgomot: sigma(tau) = media pe ultimele 14 sesiuni complete a |close(tau)/o0 - 1|, tau = indexul barei in sesiune.
LONG la inchiderea barei i (tau 0..76) daca TOATE: close > o0*(1+sigma(tau)); close > max(high) al celor 8 bare anterioare;
close > SMA16(close) si SMA16 creste fata de bara anterioara; ER20 = |c_i - c_{i-20}| / sum|dc| > 0,40.
Intrare la open-ul barei i+1 (taker). Stop initial = intrare - 2*ATR14 (Wilder, 5m, la bara de semnal). Trailing: dupa fiecare
bara, stop = max(stop, cel mai mare high de la intrare - 3,5*ATR14 curent), activ de la bara urmatoare. Pe o bara care deschide
sub stop -> iesire la open; atinge stopul -> iesire la stop. Flat la inchiderea sesiunii (close-ul barei 16:00-5m).
O pozitie deschisa per instrument; reintrare permisa la un semnal nou dupa iesire. Risc minim 0,15% din pret (altfel fara tranzactie).
Costuri: taker 0,05% + slippage pe benzi la intrare si la iesire, funding real. Rezultat in R pe riscul planificat (intrare-stop
initial) = bani pe riscul total alocat (intrarea e intotdeauna completa, taker).
H1: LONG, BTCUSDT + ETHUSDT.  H2: LONG, cosul larg (universul A, fara BTC/ETH).
Descriptiv (fara vot): oglinda SHORT pe ambele (close < o0*(1-sigma), sub minimul a 8 bare, sub SMA16 descrescatoare, ER20 > 0,40).
Null: pentru fiecare tranzactie, intrare la o bara aleatoare din sesiunile aceleiasi monede in acelasi an, aceeasi directie,
aceleasi reguli de stop/trailing/inchidere (fara conditiile de semnal)."""
import gzip, json, math, os, random, sys
from datetime import datetime, timezone, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa

M5 = 300000
NB = 78           # bare de 5m in sesiunea US
LOOK = 14         # sesiuni pentru banda de zgomot
MIN_RISK = 0.0015
NNULL = 50
BIG = {"BTCUSDT", "ETHUSDT"}


def _nth_sunday(y, m, k):
    d = datetime(y, m, 1, tzinfo=timezone.utc); d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=k - 1)


def us_dst(d):
    a = _nth_sunday(d.year, 3, 2) + timedelta(hours=7); b = _nth_sunday(d.year, 11, 1) + timedelta(hours=6)
    return a <= d < b


def session_open(day_ms):
    d = datetime.fromtimestamp(day_ms / 1000, timezone.utc)
    if d.weekday() >= 5: return None
    o = d.replace(hour=13, minute=30) if us_dst(d.replace(hour=13)) else d.replace(hour=14, minute=30)
    return int(o.timestamp() * 1000)


def load5(sym):
    p = os.path.join(data.CACHE, f"k5_{sym}.json.gz")
    if not os.path.exists(p): return None
    with gzip.open(p, "rt") as f: return json.load(f)


def indicators(k5):
    n = len(k5); C = [r[4] for r in k5]; H = [r[2] for r in k5]; L = [r[3] for r in k5]
    atr = [None] * n; a = None; trs = []
    for i in range(1, n):
        tr = max(H[i] - L[i], abs(H[i] - C[i - 1]), abs(L[i] - C[i - 1]))
        if a is None:
            trs.append(tr)
            if len(trs) == 14: a = sum(trs) / 14
        else:
            a = (a * 13 + tr) / 14
        atr[i] = a
    sma = [None] * n; s = 0.0
    for i in range(n):
        s += C[i]
        if i >= 16: s -= C[i - 16]
        if i >= 15: sma[i] = s / 16
    er = [None] * n; ad = [0.0] * n
    for i in range(1, n): ad[i] = abs(C[i] - C[i - 1])
    run = 0.0
    for i in range(1, n):
        run += ad[i]
        if i > 20: run -= ad[i - 20]
        if i >= 20 and run > 0: er[i] = abs(C[i] - C[i - 20]) / run
    return atr, sma, er


def sim(k5, atr, c, j, last, d, liq, atr0):
    """intrare la open-ul barei j, directia d; dict sau None."""
    e = k5[j][1]; stop = e - d * 2 * atr0; risk = d * (e - stop)
    if risk <= 0 or risk / e < MIN_RISK: return None
    ext = None; px = None; mx = last
    for m in range(j, last + 1):
        o, h, l = k5[m][1], k5[m][2], k5[m][3]
        if m > j and ((o <= stop) if d == 1 else (o >= stop)): px, mx = o, m; break
        if (l <= stop) if d == 1 else (h >= stop): px, mx = stop, m; break
        ext = (h if ext is None or h > ext else ext) if d == 1 else (l if ext is None or l < ext else ext)
        if atr[m] is not None:
            tr = ext - d * 3.5 * atr[m]
            stop = max(stop, tr) if d == 1 else min(stop, tr)
    kind = "stop" if px is not None else "inchidere"
    if px is None: px = k5[last][4]
    rp = risk / e; sl = slip_for(liq); cost = 2 * (FEE + sl)
    gross = d * (px - e) / risk; fund = d * c.fund_long(k5[j][0], k5[mx][0] + M5) / rp
    net = gross - cost / rp + fund
    return {"gross": gross, "net": net, "cost_r": cost / rp, "fund_r": fund, "risk_pct": rp, "exit": kind, "net_pct": net * rp,
            "mx": mx}


def coin_events(sym):
    k5 = load5(sym)
    if not k5: return {}
    idx = {r[0]: n for n, r in enumerate(k5)}; atr, sma, er = indicators(k5); c = Coin(sym)
    sess = []
    for dk in sorted({r[0] // DAY for r in k5}):
        t0 = session_open(dk * DAY)
        if t0 is None or t0 + NB * M5 > END_MS: continue
        i0 = idx.get(t0); il = idx.get(t0 + (NB - 1) * M5)
        if i0 is None or il is None or il - i0 != NB - 1: continue
        sess.append((t0, i0))
    out = {"L": [], "S": []}; rng_pool = {}
    for s_i, (t0, i0) in enumerate(sess):
        rng_pool.setdefault(datetime.fromtimestamp(t0 / 1000, timezone.utc).year, []).append(i0)
    moves = [[abs(k5[i0 + t][4] / k5[i0][1] - 1) for t in range(NB)] for _, i0 in sess]
    for s_i in range(LOOK, len(sess)):
        t0, i0 = sess[s_i]; last = i0 + NB - 1
        liq = c.liq(t0)
        if liq is None or liq < MIN_LIQ: continue
        sig = [sum(moves[s_i - q][t] for q in range(1, LOOK + 1)) / LOOK for t in range(NB)]
        o0 = k5[i0][1]
        for d, key in ((1, "L"), (-1, "S")):
            busy = -1
            for t in range(NB - 1):
                i = i0 + t
                if i <= busy or i < 21 or atr[i] is None or sma[i] is None or sma[i - 1] is None or er[i] is None: continue
                cl_ = k5[i][4]
                if d == 1:
                    ok = cl_ > o0 * (1 + sig[t]) and cl_ > max(k5[x][2] for x in range(i - 8, i)) and cl_ > sma[i] > sma[i - 1]
                else:
                    ok = cl_ < o0 * (1 - sig[t]) and cl_ < min(k5[x][3] for x in range(i - 8, i)) and cl_ < sma[i] < sma[i - 1]
                if not ok or er[i] <= 0.40: continue
                r = sim(k5, atr, c, i + 1, last, d, liq, atr[i])
                if r is None: continue
                busy = r["mx"]
                yr = datetime.fromtimestamp(t0 / 1000, timezone.utc).year; pool = rng_pool[yr]
                rng = random.Random(f"GI-{sym}-{key}-{i}"); nul = []
                for _ in range(NNULL):
                    for _try in range(10):
                        j0 = pool[rng.randrange(len(pool))]; tt = rng.randrange(1, NB - 1); jj = j0 + tt
                        if atr[jj - 1] is None: continue
                        lq = c.liq(k5[j0][0])
                        if lq is None or lq < MIN_LIQ: continue
                        y = sim(k5, atr, c, jj, j0 + NB - 1, d, lq, atr[jj - 1])
                        if y: nul.append(y["net"]); break
                r.pop("mx"); r.update({"symbol": sym, "t": k5[i][0], "dir": d, "liq": liq, "null": nul})
                out[key].append(r)
    return out


def syms_all():
    return ["BTCUSDT", "ETHUSDT"] + [s for s in universe("A") if s not in BIG]


def pool_all():
    from multiprocessing import Pool
    with Pool(4) as p: res = p.map(coin_events, syms_all(), chunksize=2)
    ev = {"H1": [], "H2": [], "D_SHORT_BIG": [], "D_SHORT_ALTS": []}
    for r in res:
        for key, v in r.items():
            for x in v:
                big = x["symbol"] in BIG
                nm = ("H1" if big else "H2") if key == "L" else ("D_SHORT_BIG" if big else "D_SHORT_ALTS")
                ev[nm].append(x)
    return ev
