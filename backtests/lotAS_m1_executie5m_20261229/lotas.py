"""Lot AS (2026-12-29): M1 cu intrare "taker intarziat" pe 5 minute. Reguli: preinregistrare-lotAS.md.
Etape:  python lotas.py trades   -> tranzactiile M1 (motor + costuri lot A neschimbate) cu umplerile lor
        python lotas.py fetch    -> arhive lunare 5m (date publice data.binance.vision) doar pt lunile cu umpleri;
                                    se pastreaza doar ferestrele barelor de umplere
        python lotas.py eval     -> E1 / E1b / D si criteriul pre-fixat"""
import bisect, csv, gzip, io, json, math, os, random, statistics, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotA_m1_20261228"))
import lota  # noqa
from lota import m1, load, liq_at, slip_for, costs, FEE, MIN_LIQ, END_MS, CFG, H8  # noqa
import data  # noqa  (perp_univ, pus pe sys.path de lota)

M5 = 300000
WORK = os.path.join(data.CACHE, "lotAS"); os.makedirs(WORK, exist_ok=True)


def universe(half):
    u = json.load(open(os.path.join(REPO, "backtests", "perp_univ", "universe.json"), encoding="utf-8"))
    return [r["symbol"] if isinstance(r, dict) else r for r in u["A" if half == "A" else "B_seif"]]


# ---------- etapa 1: tranzactii M1 cu umpleri ----------
def coin_trades(sym):
    try:
        D = load(sym)
    except Exception:
        return []
    bars = D["bars"]
    if len(bars) < 300: return []
    out = []
    for t in m1.run_symbol(sym, bars, CFG):   # close_trade e inlocuit de lota -> t["fills"] = [(w, pret, ts_bara)]
        if t["exit_ts"] >= END_MS: continue
        fills = t["fills"]; c = costs(t, D)
        if c["liq"] < MIN_LIQ: continue
        out.append({"symbol": sym, "dir": t["dir"], "signal_ts": t["signal_ts"], "avg_entry": t["avg_entry"],
                    "stop": t["stop"], "exit": t["exit"], "exit_ts": t["exit_ts"], "exit_reason": t["exit_reason"],
                    "filled_weight": t["filled_weight"], "fills": fills, "net": c["net"], "liq": c["liq"]})
    return out


def stage_trades():
    for half in ("A", "B"):
        syms = universe(half)
        with Pool(4) as p: res = p.map(coin_trades, syms, chunksize=4)
        tr = [t for r in res for t in r]
        json.dump(tr, open(os.path.join(WORK, f"trades_{half}.json"), "w"))
        print(half, "tranzactii", len(tr), "monede cu tranzactii", sum(1 for r in res if r), flush=True)


# ---------- etapa 2: 5m doar in ferestrele barelor de umplere ----------
def month_of(ts): return datetime.fromtimestamp(ts / 1000, timezone.utc).strftime("%Y-%m")


def need():
    """{sym: {luna: [(start, end)]}} ferestre [ts_bara8h, ts_bara8h + 8h + 30 min]"""
    N = {}
    for half in ("A", "B"):
        for t in json.load(open(os.path.join(WORK, f"trades_{half}.json"))):
            for w, p, ts in t["fills"]:
                a, b = ts, ts + H8 + 6 * M5
                for m in {month_of(a), month_of(b)}:
                    N.setdefault(t["symbol"], {}).setdefault(m, []).append((a, b))
    return N


def fetch_sym(item):
    sym, months = item
    pth = os.path.join(WORK, f"k5w_{sym}.json.gz")
    if os.path.exists(pth): return sym, "cache"
    rows = {}; missing = []
    for m, wins in sorted(months.items()):
        key = f"data/futures/um/monthly/klines/{sym}/5m/{sym}-5m-{m}.zip"
        b = data._get(data.DL + data.Q(key))
        if b is None: missing.append(m); continue
        wins = sorted(wins)
        for r in csv.reader(io.StringIO(data._read_zip(b))):
            if not r or not r[0].isdigit(): continue
            ts = int(r[0])
            k = bisect.bisect_right(wins, (ts, float("inf"))) - 1
            if any(a <= ts < bb for a, bb in wins[max(0, k - 3):k + 1]):
                rows[ts] = [ts, float(r[1]), float(r[2]), float(r[3]), float(r[4])]
    with gzip.open(pth + ".tmp", "wt") as f: json.dump({"rows": [rows[k] for k in sorted(rows)], "missing": missing}, f)
    os.replace(pth + ".tmp", pth)
    return sym, f"{len(rows)} bare, luni lipsa {len(missing)}"


def stage_fetch():
    N = need(); items = sorted(N.items())
    print("monede", len(items), "luni", sum(len(v) for v in N.values()), flush=True)
    done = 0
    with ThreadPoolExecutor(12) as ex:
        for sym, msg in ex.map(fetch_sym, items):
            done += 1
            if done % 25 == 0: print(done, sym, msg, flush=True)
    print("gata fetch", done, flush=True)


# ---------- etapa 3: evaluare ----------
def k5(sym):
    p = os.path.join(WORK, f"k5w_{sym}.json.gz")
    if not os.path.exists(p): return None
    with gzip.open(p, "rt") as f: x = json.load(f)
    return x["rows"]


def entry_taker(rows, ts_idx, d, lvl, bar_ts, delay):
    """(pret intrare taker sau None daca nu exista atingere pe 5m, motiv)"""
    a = bisect.bisect_left(ts_idx, bar_ts); b = bisect.bisect_left(ts_idx, bar_ts + H8)
    if b - a < 90: return None, "lipsa5m"
    for j in range(a, b):
        _, o, h, l, c = rows[j]
        if (d == 1 and l <= lvl) or (d == -1 and h >= lvl):
            k = j + delay
            if k >= len(rows) or rows[k][0] != rows[j][0] + delay * M5: return None, "lipsa5m"
            return rows[k][1], "ok"
    return None, "fara_atingere"


def eval_trade(t, rows, ts_idx, D, delay):
    d = t["dir"]; risk = abs(t["avg_entry"] - t["stop"]); tw = t["filled_weight"]; x = t["exit"]
    liq = t["liq"]; sl = slip_for(liq)
    gross = fee = slip = fr = 0.0; status = []
    ft, rr = D["fund_ts"], D["fund_r"]
    for w, p, fts in t["fills"]:
        e, st = entry_taker(rows, ts_idx, d, p, fts, delay)
        if st == "lipsa5m": return None, ["lipsa5m"]
        if st == "fara_atingere":
            e = p; ins = 0.0                                  # pastreaza umplerea limita a motorului
        else:
            e = e * (1 + d * sl); ins = 0.0                   # slippage de intrare in defavoare
            if (d == 1 and e <= t["stop"]) or (d == -1 and e >= t["stop"]):
                status.append("sarita_stop"); continue
        status.append(st)
        u = w / tw
        gross += u * d * (x - e) / risk
        fee += u * FEE * (e + x) / risk
        if t["exit_reason"] in ("stop", "stop_gap", "time"): slip += u * sl * x / risk
        a_ = bisect.bisect_right(ft, fts); b_ = bisect.bisect_right(ft, t["exit_ts"])
        fr += u * (-d) * sum(rr[a_:b_]) * e / risk
    return gross - fee - slip + fr, status


def month_key(ts): return datetime.fromtimestamp(ts / 1000, timezone.utc).strftime("%Y-%m")


def cl(vals, keys):
    """media, CI 95% cu cluster pe luna (eroare standard robusta pe clustere), p bilateral (normal)"""
    n = len(vals); m = sum(vals) / n
    g = {}
    for v, k in zip(vals, keys): g[k] = g.get(k, 0.0) + (v - m)
    G = len(g); var = sum(s * s for s in g.values()) / (n * n) * G / (G - 1)
    se = math.sqrt(var); z = m / se if se > 0 else 0.0
    p = math.erfc(abs(z) / math.sqrt(2))
    return {"n": n, "mean": m, "lo": m - 1.96 * se, "hi": m + 1.96 * se, "se": se, "p": p, "G": G}


def eval_coin(args):
    sym, trades = args
    rows = k5(sym)
    if rows is None: return [{"cov": False, "t": t} for t in trades]
    ts_idx = [r[0] for r in rows]; D = load(sym)
    out = []
    for t in trades:
        r1, s1 = eval_trade(t, rows, ts_idx, D, 1)
        r4, s4 = eval_trade(t, rows, ts_idx, D, 4)
        out.append({"cov": r1 is not None, "t": {k: t[k] for k in ("symbol", "dir", "signal_ts", "net")},
                    "e1": r1, "e1b": r4, "st": s1})
    return out


def summarize(R, tag):
    cov = [r for r in R if r["cov"] and r["e1b"] is not None]
    keys = [month_key(r["t"]["signal_ts"]) for r in cov]
    m1v = [r["t"]["net"] for r in cov]; e1 = [r["e1"] for r in cov]; e1b = [r["e1b"] for r in cov]
    dd = [a - b for a, b in zip(e1, m1v)]
    yrs = {}
    for r in cov:
        y = datetime.fromtimestamp(r["t"]["signal_ts"] / 1000, timezone.utc).year
        yrs.setdefault(y, []).append(r["e1"])
    sts = {}
    for r in cov:
        for s in r["st"]: sts[s] = sts.get(s, 0) + 1
    side = lambda dv: [r["e1"] for r in cov if r["t"]["dir"] == dv]
    return {"tag": tag, "n_total": len(R), "n_covered": len(cov), "M1": cl(m1v, keys), "E1": cl(e1, keys),
            "E1b_15min": cl(e1b, keys), "D_E1_minus_M1": cl(dd, keys),
            "E1_years": {y: sum(v) / len(v) for y, v in sorted(yrs.items())},
            "E1_long": sum(side(1)) / max(1, len(side(1))), "E1_short": sum(side(-1)) / max(1, len(side(-1))),
            "fill_status": sts}


def stage_eval():
    res = {}; allR = []
    for half in ("A", "B"):
        tr = json.load(open(os.path.join(WORK, f"trades_{half}.json")))
        by = {}
        for t in tr: by.setdefault(t["symbol"], []).append(t)
        with Pool(4) as p: out = p.map(eval_coin, sorted(by.items()), chunksize=2)
        R = [r for o in out for r in o]; allR += R
        res[half] = summarize(R, half); print(json.dumps(res[half], indent=1), flush=True)
    res["pooled"] = summarize(allR, "pooled")
    P = res["pooled"]["E1"]
    res["verdict"] = {"pooled_mean_gt0": P["mean"] > 0, "pooled_lo_gt0": P["lo"] > 0, "pooled_p_lt05": P["p"] < 0.05,
                      "A_mean_gt0": res["A"]["E1"]["mean"] > 0, "B_mean_gt0": res["B"]["E1"]["mean"] > 0}
    res["verdict"]["M1_supravietuieste_taker"] = all(res["verdict"].values())
    res["holm_cumulat_m152_prag"] = 0.05 / 152
    json.dump(res, open(os.path.join(HERE, "results_lotAS.json"), "w"), indent=1)
    print(json.dumps(res["pooled"], indent=1)); print(json.dumps(res["verdict"], indent=1))


if __name__ == "__main__":
    {"trades": stage_trades, "fetch": stage_fetch, "eval": stage_eval}[sys.argv[1]]()
