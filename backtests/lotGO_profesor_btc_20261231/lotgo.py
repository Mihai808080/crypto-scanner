"""Lot GO (corectat 31 dec. 2026): trend-following BTC din lucrarea Zarattini, Pagani, Barbon (2025), "Catching Crypto Trends;
A Tactical Approach for Bitcoin and Altcoins" (Swiss Finance Institute RP 25-80, SSRN 5209907; PDF citit local). Reguli EXACTE din
lucrare (sectiunile 4.1-4.3, 5.1):
  - 9 modele Donchian pe close, n = 5, 10, 20, 30, 60, 90, 150, 250, 360 zile; Up(n,t) = max close pe ultimele n zile INCLUSIV azi,
    Down = min, Mid = (Up+Down)/2.
  - Intrare long cand Close(t) = Up(n,t). Stop initial = Mid la intrare; TS(t+1) = max(TS(t), Mid(t)) (doar urca).
    Iesire la prima inchidere Close(t) <= TS(t). Doar long.
  - Marime: w_n(t) = min(25% / sigma(t), 200%) x Pos_n(t), sigma = volatilitatea anualizata a randamentelor zilnice pe 90 de zile
    (sqrt(365)). Combo = media egala a celor 9 greutati. Randament r(t) = W(t-1) x ret(t) (executie la inchiderea zilei semnalului).
  - Costuri 10 bp pe notional tranzactionat (cazul de baza din lucrare), prag de rebalansare 20% pentru ajustarile din volatilitate;
    intrarile/iesirile se executa imediat.
Date: BTC/USD Bitstamp zilnic (API public), aug. 2011 - dec. 2026. Lucrarea a folosit CoinMarketCap 1 ian. 2015 - 19 mar. 2025;
perioadele 2012-2014 si 20 mar. 2025 - dec. 2026 sunt NEVAZUTE de lucrare. Reguli: preinregistrare-lotGO.md."""
import os, json, math, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "..", "perp_univ", ".cache", "lotGO", "btc_bitstamp.json")
NS = (5, 10, 20, 30, 60, 90, 150, 250, 360); VT = 0.25; CAP = 2.0; THR = 0.20; NSHIFT = 1000
PAPER_START, PAPER_END = dt.date(2015, 1, 1), dt.date(2025, 3, 19)


def load():
    R = json.load(open(CACHE)); out = [(dt.datetime.utcfromtimestamp(r[0]).date(), r[4]) for r in R]
    return out[:-1] if out[-1][0] >= dt.date(2026, 12, 31) else out


def weights(C):
    n = len(C); ret = [0.0] + [C[i] / C[i - 1] - 1 for i in range(1, n)]
    sig = [None] * n
    for i in range(90, n):
        w = ret[i - 89:i + 1]; m = sum(w) / 90; sig[i] = math.sqrt(sum((x - m) ** 2 for x in w) / 89) * math.sqrt(365)
    pos = {k: [0] * n for k in NS}
    for k in NS:
        p = 0; ts = None
        for i in range(k - 1, n):
            win = C[i - k + 1:i + 1]; up, dn = max(win), min(win); mid = (up + dn) / 2
            if p == 0 and C[i] >= up: p = 1; ts = mid
            elif p == 1:
                if C[i] <= ts: p = 0; ts = None
                else: ts = max(ts, mid)
            pos[k][i] = p
    W = [None] * n; ev = [None] * n
    for i in range(n):
        if i >= max(NS) - 1 and sig[i]:
            lev = min(VT / sig[i], CAP); W[i] = sum(lev * pos[k][i] for k in NS) / len(NS)
            ev[i] = tuple(pos[k][i] for k in NS)
    return ret, W, ev


def held(W, ev, thr=THR):
    """Greutatea efectiv detinuta: se tranzactioneaza imediat la intrari/iesiri, altfel doar daca abaterea relativa > prag."""
    H = [None] * len(W); h = 0.0
    for i, w in enumerate(W):
        if w is None: continue
        if i > 0 and ev[i - 1] is not None and ev[i] != ev[i - 1]: h = w
        elif h == 0.0 and w > 0: h = w
        elif w == 0.0: h = 0.0
        elif h > 0 and abs(w - h) / h > thr: h = w
        H[i] = h
    return H


def daily(D, cost=0.001, lag=0):
    C = [c for _, c in D]; ret, W, ev = weights(C); H = held(W, ev); out = []
    first = next(i for i, h in enumerate(H) if h is not None)
    for i in range(first + 1 + lag, len(C)):
        hp = H[i - 1 - lag]; hpp = H[i - 2 - lag] if H[i - 2 - lag] is not None else 0.0
        out.append({"d": D[i][0], "gross": hp * ret[i], "net": hp * ret[i] - cost * abs(hp - hpp), "w": hp, "turn": abs(hp - hpp), "ret": ret[i]})
    return out


def nw_se(x, L=5):
    n = len(x); m = sum(x) / n; e = [v - m for v in x]; s = sum(v * v for v in e) / n
    for l in range(1, L + 1):
        s += 2 * (1 - l / (L + 1)) * sum(e[t] * e[t - l] for t in range(l, n)) / n
    return math.sqrt(s / n)


def summary(rows, key="net"):
    x = [r[key] for r in rows]; n = len(x); eq = 1.0; pk = 1.0; dd = 0.0
    for v in x: eq *= 1 + v; pk = max(pk, eq); dd = min(dd, eq / pk - 1)
    yrs = (rows[-1]["d"] - rows[0]["d"]).days / 365.25; m = sum(x) / n; sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
    return {"zile": n, "cagr": eq ** (1 / yrs) - 1, "vol": sd * math.sqrt(365), "sharpe": m / sd * math.sqrt(365), "maxdd": dd,
            "in_piata": sum(1 for r in rows if r["w"] > 0) / n, "mean_pct_zi": m * 100}
