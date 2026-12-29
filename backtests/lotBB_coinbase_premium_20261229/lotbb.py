"""Lot BB (2026-12-29): indicele "Coinbase premium" pe BTC si ETH (orar). Reguli: preinregistrare-lotBB.md.
P(h) = log(inchidere Coinbase XXX-USD in ora h / inchidere Binance SPOT XXXUSDT in ora h).
z(h) = (P(h) - media P pe 720 de ore anterioare) / abaterea lor (>= 500 de ore valide).
H1: z >= ZT -> LONG perpetua; H2: z <= -ZT -> SHORT. Intrare la open-ul barei perp de dupa h; iesire 24h (primar),
8h si 72h (descriptiv); pauza 24h pe acelasi activ si sens. Bani: % din notional, net (evkit).
Null B: ore aleatorii din acelasi activ si an, aceeasi parte a EMA200 1h, acelasi sens. Null C: ore cu |z|<1 si
randament perp pe 24h anterioare apropiat (scoate momentum-ul)."""
import csv, gzip, io, json, math, os, random, sys, time, urllib.request, zipfile
from datetime import datetime, timezone, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H, DAY = K.H, K.DAY
ASSETS = ["BTC", "ETH"]
HZ = {"8": 8 * H, "24": 24 * H, "72": 72 * H}
ZT = float(os.environ.get("BB_ZT", "2.5")); WIN = 720; MINW = 500; COOL = 24 * H; NNULL = 200; NCTL = 30; M_CUM = 166
START = int(datetime(2020, 3, 1, tzinfo=timezone.utc).timestamp() * 1000); LAST = K.END_MS - 4 * DAY
CDIR = os.path.join(K.data.CACHE, "lotBB"); os.makedirs(CDIR, exist_ok=True)
YEAR = lambda t: datetime.fromtimestamp(t / 1000, timezone.utc).year


def _get(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 * (k + 1))
        except Exception:
            time.sleep(2 * (k + 1))
    raise RuntimeError(url)


def fetch():
    for a in ASSETS:
        p = os.path.join(CDIR, f"cb_{a}.json")
        if not os.path.exists(p):
            out = {}; end = datetime(2026, 12, 2, tzinfo=timezone.utc); t0 = datetime(2020, 1, 1, tzinfo=timezone.utc)
            while end > t0:
                st = end - timedelta(hours=299)
                rows = json.loads(_get(f"https://api.exchange.coinbase.com/products/{a}-USD/candles?granularity=3600"
                                       f"&start={st:%Y-%m-%dT%H:%M:%SZ}&end={end:%Y-%m-%dT%H:%M:%SZ}"))
                for t, lo, hi, o, c, v in rows: out[t * 1000] = c
                end = st - timedelta(hours=1); time.sleep(0.2)
            json.dump(out, open(p, "w")); print(a, "coinbase", len(out), flush=True)
        p = os.path.join(CDIR, f"bs_{a}.json")
        if not os.path.exists(p):
            out = {}; m = datetime(2020, 1, 1)
            while m < datetime(2026, 12, 1):
                b = _get(f"https://data.binance.vision/data/spot/monthly/klines/{a}USDT/1h/{a}USDT-1h-{m:%Y-%m}.zip")
                if b:
                    z = zipfile.ZipFile(io.BytesIO(b))
                    for r in csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())):
                        if not r or not r[0].isdigit(): continue
                        t = int(r[0]); t = t // 1000 if t > 10 ** 14 else t   # din 2025 arhiva spot e in microsecunde
                        out[t] = float(r[4])
                m = (m.replace(day=28) + timedelta(days=5)).replace(day=1)
            json.dump(out, open(p, "w")); print(a, "binance spot", len(out), flush=True)


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def job(a):
    c = K.Coin(a + "USDT"); R = c.rows
    cb = {int(k): v for k, v in json.load(open(os.path.join(CDIR, f"cb_{a}.json"))).items()}
    bs = {int(k): v for k, v in json.load(open(os.path.join(CDIR, f"bs_{a}.json"))).items()}
    P = {t: math.log(cb[t] / bs[t]) for t in cb if t in bs and cb[t] > 0 and bs[t] > 0}
    ts = sorted(P); z = {}; buf = []; s1 = s2 = 0.0
    from collections import deque
    q = deque()
    for t in ts:
        while q and q[0][0] < t - WIN * H:
            _, v = q.popleft(); s1 -= v; s2 -= v * v
        if len(q) >= MINW:
            n = len(q); m = s1 / n; var = (s2 - n * m * m) / (n - 1)
            if var > 0: z[t] = (P[t] - m) / math.sqrt(var)
        q.append((t, P[t])); s1 += P[t]; s2 += P[t] * P[t]
    em = ema([r[4] for r in R])
    past = {}
    for t in z:   # randamentul perp pe 24h pana la inchiderea orei t (open-ul barei t+1)
        x, y = c.open_at(t + H - 24 * H), c.open_at(t + H)
        if x and y: past[t] = y / x - 1
    ev = []; last = {1: -10 ** 15, -1: -10 ** 15}
    cand = [t for t in sorted(z) if START <= t <= LAST and t in past]
    for t in cand:
        d = 1 if z[t] >= ZT else -1 if z[t] <= -ZT else 0
        if d == 0 or t - last[d] < COOL: continue
        e0 = t + H
        e = c.event(t, e0, d, HZ)
        if e is None or e0 not in c.idx: continue
        last[d] = t; e.update({"asset": a, "z": z[t], "P": P[t], "past24": past[t]})
        i0 = c.idx[e0]; above = em[i0 - 1] is not None and R[i0 - 1][4] > em[i0 - 1]
        rng = random.Random(f"BB-{a}-{t}"); yr = YEAR(t)
        pool = [u for u in cand if YEAR(u) == yr and abs(u - t) > 7 * DAY and (u + H) in c.idx
                and em[c.idx[u + H] - 1] is not None and (R[c.idx[u + H] - 1][4] > em[c.idx[u + H] - 1]) == above]
        e["nullB"] = {nm: [] for nm in HZ}
        for _ in range(NNULL if pool else 0):
            u = pool[rng.randrange(len(pool))]; y = c.event(u, u + H, d, HZ)
            if y:
                for nm in HZ: e["nullB"][nm].append(y["r" + nm] - y["cost"])
        band = max(0.005, 0.25 * abs(past[t]))
        cp = [u for u in cand if abs(z[u]) < 1 and abs(past[u] - past[t]) <= band and abs(u - t) > 7 * DAY]
        rng.shuffle(cp); e["nullC"] = {nm: [] for nm in HZ}
        for u in cp[:NCTL * 2]:
            y = c.event(u, u + H, d, HZ)
            if y:
                for nm in HZ: e["nullC"][nm].append(y["r" + nm] - y["cost"])
            if len(e["nullC"]["24"]) >= NCTL: break
        ev.append(e)
    return ev, {"asset": a, "hours_P": len(P), "hours_z": len(z), "cand": len(cand)}


def events():
    from multiprocessing import Pool
    with Pool(2) as p: res = p.map(job, ASSETS)
    ev = [e for r, _ in res for e in r]
    return ev, {"per_asset": [i for _, i in res], "ZT": ZT, "events": len(ev),
                "H1_long": sum(1 for e in ev if e["dir"] == 1), "H2_short": sum(1 for e in ev if e["dir"] == -1),
                "by_asset": {a: [sum(1 for e in ev if e["asset"] == a and e["dir"] == d) for d in (1, -1)] for a in ASSETS}}


def stage_mde():
    ev, info = events(); out = {"info": info}
    for tag, d in (("H1", 1), ("H2", -1)):
        s = [e for e in ev if e["dir"] == d]
        if len(s) > 20:
            out[tag] = K.mde(s, list(HZ), ckey=K.day_key, m_lot=2, m_cum=M_CUM)
            out[tag]["years"] = {y: sum(1 for e in s if YEAR(e["t"]) == y) for y in sorted({YEAR(e["t"]) for e in s})}
    json.dump(out, open(os.path.join(HERE, f"mde_BB_ZT{ZT:g}.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run():
    ev, info = events(); out = {"info": info}; ps = {}
    for tag, d in (("H1", 1), ("H2", -1)):
        s = [e for e in ev if e["dir"] == d]; o = {}
        for nm in HZ:
            net = [e["r" + nm] - e["cost"] for e in s]; keys = [K.day_key(e) for e in s]
            prim = K.cl(net, keys); mB = []
            for r in range(NNULL):
                v = [e["nullB"][nm][r] for e in s if len(e["nullB"][nm]) > r]
                if v: mB.append(sum(v) / len(v))
            pB = [(e["r" + nm] - e["cost"] - K.mean(e["nullB"][nm]), K.day_key(e)) for e in s if e["nullB"][nm]]
            pC = [(e["r" + nm] - e["cost"] - K.mean(e["nullC"][nm]), K.day_key(e)) for e in s if e["nullC"][nm]]
            yrs = {}
            for e, v in zip(s, net): yrs.setdefault(YEAR(e["t"]), []).append(v)
            yok = [K.mean(v) for v in yrs.values() if len(v) >= 20]; srt = sorted(net)
            o[nm] = {"primary": prim, "gross": K.mean([e["r" + nm] for e in s]), "cost": K.mean([e["cost"] for e in s]),
                     "nullB_mean": K.mean(mB), "nullB_pct": sum(1 for v in mB if v < prim["mean"]) / len(mB),
                     "minus_nullB": K.cl([a for a, _ in pB], [b for _, b in pB]),
                     "minus_nullC": K.cl([a for a, _ in pC], [b for _, b in pC]) if len(pC) > 20 else None,
                     "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
                     "years_pos_share_n20": sum(1 for v in yok if v > 0) / len(yok) if yok else 0,
                     "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "median": srt[len(srt) // 2],
                     "win": sum(1 for v in net if v > 0) / len(net),
                     "by_asset": {a: K.mean([v for e, v in zip(s, net) if e["asset"] == a]) for a in ASSETS}}
        ps[tag] = o["24"]["primary"]["p"]; out[tag] = o
    hl = K.stats2.holm(ps, 0.05, 2); hc = K.stats2.holm(ps, 0.05, M_CUM)
    for tag in ("H1", "H2"):
        v = out[tag]["24"]
        c = {"holm_lot": bool(hl[tag]) and v["primary"]["mean"] > 0, "bate_nullB_95": v["nullB_pct"] >= 0.95,
             "dif_nullB_p05": v["minus_nullB"]["mean"] > 0 and v["minus_nullB"]["p"] < 0.05,
             "dif_nullC_p05": bool(v["minus_nullC"]) and v["minus_nullC"]["mean"] > 0 and v["minus_nullC"]["p"] < 0.05,
             "ani_2din3": v["years_pos_share_n20"] >= 2 / 3, "fara_top5_pozitiv": v["mean_without_top5pct"] > 0}
        c["CASTIGATOR"] = all(c.values()); c["holm_cum"] = bool(hc[tag]); out[tag]["verdict"] = c
    json.dump(out, open(os.path.join(HERE, f"results_lotBB_ZT{ZT:g}.json"), "w"), indent=1)
    print(json.dumps(info))
    for tag in ("H1", "H2"):
        for nm in HZ:
            v = out[tag][nm]; p = v["primary"]; b = v["minus_nullB"]; cc = v["minus_nullC"] or {"mean": float("nan"), "p": float("nan")}
            print(tag, nm + "h n", p["n"], "G", p["G"], "net %.4f [%.4f;%.4f] p=%.3g" % (p["mean"], *p["ci"], p["p"]),
                  "brut %.4f cost %.4f" % (v["gross"], v["cost"]),
                  "| -nullB %.4f p=%.3g pct %.2f | -nullC %.4f p=%.3g" % (b["mean"], b["p"], v["nullB_pct"], cc["mean"], cc["p"]),
                  "| med %.4f castig %.0f%% fara top5 %.4f" % (v["median"], 100 * v["win"], v["mean_without_top5pct"]),
                  "| active", {a: round(x, 4) for a, x in v["by_asset"].items() if x is not None})
            print("    ani", {y: (q[0], round(q[1], 4)) for y, q in v["years"].items()})
        print(tag, "VERDICT", out[tag]["verdict"])


if __name__ == "__main__":
    {"fetch": fetch, "mde": stage_mde, "run": stage_run}[sys.argv[1]]()
