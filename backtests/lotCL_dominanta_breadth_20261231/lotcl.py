"""Lot CL (2026-12-31): schimbarea dominantei BTC + latimea pietei (top 50 altcoins peste SMA20)
-> randamentul relativ altcoins vs BTC pe 48h (primar) / 120h. Reguli: preinregistrare-lotCL.md.
Tranzactia: 50% long BTC + 50% short cos egal ponderat de altcoins (H1), invers la H2; bani pe capitalul total alocat."""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigcore as S  # noqa
K = S.K; H, DAY = S.H, S.DAY
S.HZ = {"48": 48 * H, "120": 120 * H}; S.PRIM = "48"

M_LOT, M_CUM = 2, 230
RUN_HYPS = ("H1", "H2")
C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCL")
DOM_ASSETS = ["btc", "eth", "usdt", "usdc", "xrp", "ada", "doge", "ltc", "bch", "link", "xlm", "xmr", "etc", "dai",
              "cro", "algo", "busd", "tusd"]  # acoperire completa 2020-2026 in Coin Metrics community
NONCRYPTO = {"XAU", "XAG", "PAXG", "XAUT", "TSLA", "MSTR", "COIN", "HOOD", "NVDA", "AAPL", "AMZN", "GOOGL", "META", "MSFT",
             "SPY", "QQQ", "CRCL", "PLTR", "INTC", "AMD", "COPPER", "WTI", "BRENT", "NATGAS", "EUR", "GBP", "JPY"}
STABLE = {"USDC", "BUSD", "TUSD", "FDUSD", "USDP", "DAI", "USDE", "USD1", "RLUSD", "PYUSD", "USDS"}
TOPN, MINLIQ, MINCOINS = 50, K.MIN_LIQ, 30
START = S.ms("2020-06-01"); LAST = S.LAST


def base(sym):
    b = sym[:-4]
    for p in ("1000000", "10000", "1000", "1M"):
        if b.startswith(p) and len(b) > len(p): return b[len(p):]
    return b


_D = {}
def load():
    if _D: return _D
    raw = json.load(open(os.path.join(C, "compact.json"), encoding="utf-8"))
    cmp = {s: {k: {int(t): v for t, v in d.items()} for k, d in x.items()} for s, x in raw.items()}
    alts = [s for s in cmp if s.endswith("USDT") and not s.startswith("BTC") and base(s) not in STABLE | NONCRYPTO]
    caps = json.load(open(os.path.join(C, "cm_caps.json"), encoding="utf-8"))
    tot, btc = {}, {}
    for a in DOM_ASSETS:
        for d, v in caps[a]:
            t = S.ms(d); tot[t] = tot.get(t, 0.0) + v
            if a == "btc": btc[t] = v
    cnt = {}
    for a in DOM_ASSETS:
        for d, _ in caps[a]: cnt[S.ms(d)] = cnt.get(S.ms(d), 0) + 1
    dom = {t: btc[t] / tot[t] for t in btc if cnt.get(t) == len(DOM_ASSETS)}
    _D.update(cmp=cmp, alts=alts, dom=dom); return _D


def liq(x, D):  # mediana volumului zilnic pe zilele D-29..D (ca evkit, fereastra de 30 de zile)
    v = sorted(x["dv"][d] for d in range(D - 29 * DAY, D + DAY, DAY) if d in x["dv"])
    return v[len(v) // 2] if len(v) >= 20 else None


def basket(D):
    cm = load()["cmp"]; cand = []
    for s in load()["alts"]:
        l = liq(cm[s], D)
        if l and l >= MINLIQ: cand.append((l, s))
    return [s for _, s in sorted(cand, reverse=True)[:TOPN]]


def breadth(D, bk):
    cm = load()["cmp"]; up = n = 0
    for s in bk:
        o = cm[s]["o00"]; cl = [o.get(D - k * DAY + DAY) for k in range(20)]
        if any(v is None for v in cl): continue
        n += 1; up += cl[0] > sum(cl) / 20
    return up / n if n >= MINCOINS else None


def leg(x, e0, h, l):  # o06/fc06 sunt indexate pe ziua (00:00) a barei de 06:00
    e0 = e0 // DAY * DAY
    a, b = x["o06"].get(e0), x["o06"].get(e0 + h)
    if a is None or b is None: return None
    f = -(x["fc06"].get(e0 + h, 0.0) - x["fc06"].get(e0, 0.0))
    return b / a - 1 + f, 2 * K.FEE + 2 * K.slip_for(l)


def pair(D, bk):
    """Spread 'BTC minus cos' (u = 0,5*BTC - 0,5*medie altcoins), intrare D+1 06:00 UTC; cost pe capitalul total."""
    cm = load()["cmp"]; e0 = D + DAY + 6 * H; out = {}
    bx = cm["BTCUSDT"]; lb = liq(bx, D)
    cost = None
    for nm, h in S.HZ.items():
        b = leg(bx, e0, h, lb)
        al = [leg(cm[s], e0, h, liq(cm[s], D)) for s in bk]; al = [v for v in al if v]
        if b is None or len(al) < MINCOINS: return None
        out["u" + nm] = 0.5 * b[0] - 0.5 * sum(v[0] for v in al) / len(al); out["f" + nm] = 0.0
        cost = 0.5 * b[1] + 0.5 * sum(v[1] for v in al) / len(al)
    out["cost"] = cost; return out


_P = {}
def panel():
    if _P: return _P
    L = load(); dom, cm = L["dom"], L["cmp"]
    d7 = {t: dom[t] - dom[t - 7 * DAY] for t in dom if t - 7 * DAY in dom}
    pd = S.pct_prior(d7, 365, 180)
    o = cm["BTCUSDT"]["o00"]; ks = sorted(o); em = S.ema([o[k] for k in ks]); side = {}
    for k, e in zip(ks, em):
        if e is not None: side[k] = o[k] > e
    rows = {}
    for D in sorted(pd):
        if not (START - 30 * DAY <= D <= LAST): continue
        bk = basket(D); B = breadth(D, bk) if len(bk) >= MINCOINS else None
        if B is None or (D + DAY) not in side: continue
        p = pair(D, bk)
        if p is None: continue
        rel = [cm[s]["o00"].get(D + DAY, 0) / cm[s]["o00"][D] - 1 for s in bk if cm[s]["o00"].get(D) and cm[s]["o00"].get(D + DAY)]
        bt = o.get(D + DAY, 0) / o[D] - 1 if o.get(D) and o.get(D + DAY) else None
        if bt is None or not rel: continue
        rows[D] = {"pd": pd[D], "B": B, "side": side[D + DAY], "rel": sum(rel) / len(rel) - bt, "p": p, "nb": len(bk)}
    _P.update(rows); return _P


def events(cond, d, tag, cool_days=2):
    P = panel(); ev, last = [], -10 ** 15
    norm = lambda r: 0.3 <= r["pd"] <= 0.7
    for D in sorted(P):
        r = P[D]
        if D < START or not cond(r) or D - last < cool_days * DAY: continue
        last = D; p = r["p"]
        e = {"symbol": "PAIR", "t": D + DAY, "e0": D + DAY + 6 * H, "dir": d, "cost": p["cost"], "pd": r["pd"], "B": r["B"]}
        for nm in S.HZ: e["u" + nm] = p["u" + nm]; e["f" + nm] = 0.0; e["r" + nm] = d * p["u" + nm]
        rng = random.Random(f"{tag}-{D}"); yr = S.YEAR(D)
        pool = [t for t in P if S.YEAR(t) == yr and abs(t - D) > 14 * DAY and P[t]["side"] == r["side"]]
        e["nullB"] = {nm: [] for nm in S.HZ}
        for _ in range(S.NNULL if pool else 0):
            q = P[pool[rng.randrange(len(pool))]]["p"]
            for nm in S.HZ: e["nullB"][nm].append(d * q["u" + nm] - q["cost"])
        band = max(0.005, 0.25 * abs(r["rel"]))
        cp = [t for t in P if norm(P[t]) and abs(P[t]["rel"] - r["rel"]) <= band and abs(t - D) > 7 * DAY]
        rng.shuffle(cp); e["nullC"] = {nm: [] for nm in S.HZ}
        for t in cp[:S.NCTL]:
            q = P[t]["p"]
            for nm in S.HZ: e["nullC"][nm].append(d * q["u" + nm] - q["cost"])
        ev.append(e)
    return ev, {"days_panel": len(P), "events": len(ev)}


HYPS = {"H1": lambda: events(lambda r: r["pd"] >= 0.8 and r["B"] <= 0.4, +1, "CL-H1"),
        "H2": lambda: events(lambda r: r["pd"] <= 0.2 and r["B"] >= 0.6, -1, "CL-H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1:] == ["check"]:
        L = load(); D = S.ms("2026-11-01"); print("top50 2026-11-01:", [base(s) for s in basket(D)])
        D = S.ms("2020-07-01"); print("top 2020-07-01:", len(basket(D)), [base(s) for s in basket(D)][:15])
        P = panel(); import statistics as st
        print("zile panel", len(P), "B median", st.median(r["B"] for r in P.values()), "nb median", st.median(r["nb"] for r in P.values()))
    elif sys.argv[1:] == ["mde"]:
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_CL.json"))
    elif sys.argv[1:] == ["run"]:
        S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(here, "results_lotCL.json"))
