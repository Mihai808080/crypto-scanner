"""Lot DS (2026-12-31): Order Block (ICT/SMC) pe 4h. Reguli: preinregistrare-lotDS.md. Motorul de executie, costurile si
null-ul B sunt cele din lotul AU (FVG), neschimbate. Deplasare bullish la bara i: lumanare verde cu corp >= 1 x ATR14 si
close[i] > maximul barelor i-10..i-1 (ruperea structurii), close[i] > EMA200. Order block = ultima lumanare rosie dintre
i-3..i-1; ordin limita la high-ul ei, activ barele i+1..i+12, anulat daca tinta e atinsa inainte de umplere; stop la low-ul ei;
tinta 2R. Short simetric. Null B: aceeasi directie, acelasi stop/tinta in %, intrare la piata dupa o bara 4h aleatorie
din aceeasi moneda si an, de aceeasi parte a EMA200."""
import bisect, json, math, os, random, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa

H4 = 4 * K.H; NNULL = 200; VALID = 12; TMAX = 30; RR = 2.0; BODY = 1.0; LOOK = 10; M_CUM = 320
YEAR = lambda ts: datetime.fromtimestamp(ts / 1000, timezone.utc).year


def to4h(rows):
    out, cur = [], None
    for r in rows:
        k = r[0] // H4 * H4
        if cur is None or cur[0] != k:
            if cur is not None and cur[5] == 4: out.append(cur[:5])
            cur = [k, r[1], r[2], r[3], r[4], 1]
        else:
            cur[2] = max(cur[2], r[2]); cur[3] = min(cur[3], r[3]); cur[4] = r[4]; cur[5] += 1
    if cur is not None and cur[5] == 4: out.append(cur[:5])
    return out


def ema(xs, n=200):
    out = [None] * len(xs)
    if len(xs) < n: return out
    e = sum(xs[:n]) / n; out[n - 1] = e; a = 2 / (n + 1)
    for i in range(n, len(xs)): e = a * xs[i] + (1 - a) * e; out[i] = e
    return out


def atr(b, n=14):
    out = [None] * len(b); tr = []
    for i in range(len(b)):
        h, l = b[i][2], b[i][3]; pc = b[i - 1][4] if i else b[i][4]
        tr.append(max(h - l, abs(h - pc), abs(l - pc)))
        if i == n: a = sum(tr[1:n + 1]) / n; out[i] = a
        elif i > n: a = (a * (n - 1) + tr[i]) / n; out[i] = a
    return out


def exits(b, i0, d, e, stop, tgt, fill_bar_target_ok=False):
    """de la bara i0 (bara intrarii/umplerii): (iesire, motiv, idx) sau None"""
    n = len(b)
    for i in range(i0, min(n, i0 + TMAX + 1)):
        ts, o, h, l, c = b[i]
        if i > i0 and ((d == 1 and o <= stop) or (d == -1 and o >= stop)): return o, "stop_gap", i
        if (d == 1 and l <= stop) or (d == -1 and h >= stop): return stop, "stop", i
        if (i > i0 or fill_bar_target_ok) and ((d == 1 and h >= tgt) or (d == -1 and l <= tgt)):
            x = o if ((d == 1 and o > tgt) or (d == -1 and o < tgt)) and i > i0 else tgt
            return x, "target", i
        if i >= i0 + TMAX: return c, "time", i
    return None


def cost_R(c, d, e, x, reason, t_in, t_out, stop):
    risk = abs(e - stop); liq = c.liq(t_in)
    if liq is None or liq < K.MIN_LIQ: return None
    gross = d * (x - e) / risk; fee = K.FEE * (e + x) / risk
    slip = K.slip_for(liq) * x / risk if reason in ("stop", "stop_gap", "time") else 0.0
    fr = d * c.fund_long(t_in, t_out) * e / risk
    return {"gross": gross, "net": gross - fee - slip + fr, "fee": fee, "slip": slip, "fund": fr, "liq": liq}


def setups(b, at, em):
    """lista de (i_semnal, d, intrare limita, stop, tinta)"""
    out = []
    for i in range(202, len(b)):
        if em[i] is None or at[i - 1] is None: continue
        o, c = b[i][1], b[i][4]; hh = max(x[2] for x in b[i - LOOK:i]); ll = min(x[3] for x in b[i - LOOK:i])
        if c - o >= BODY * at[i - 1] and c > hh and c > em[i]:
            ob = next((b[k] for k in (i - 1, i - 2, i - 3) if b[k][4] < b[k][1]), None)
            if ob:
                e, st = ob[2], ob[3]
                if e > st: out.append((i, 1, e, st, e + RR * (e - st)))
        elif o - c >= BODY * at[i - 1] and c < ll and c < em[i]:
            ob = next((b[k] for k in (i - 1, i - 2, i - 3) if b[k][4] > b[k][1]), None)
            if ob:
                e, st = ob[3], ob[2]
                if st > e: out.append((i, -1, e, st, e - RR * (st - e)))
    return out


def coin(sym, seed="DS"):
    try:
        c = K.Coin(sym)
    except Exception:
        return None
    b = to4h(c.rows)
    if len(b) < 400: return None
    at = atr(b); em = ema([x[4] for x in b]); yrs = [YEAR(x[0]) for x in b]
    real = []; busy_until = -1
    for i, d, ce, st, tg in setups(b, at, em):
        if i <= busy_until: continue
        fill = None
        for j in range(i + 1, min(len(b), i + 1 + VALID)):
            o, h, l = b[j][1], b[j][2], b[j][3]
            if (d == 1 and h >= tg) or (d == -1 and l <= tg):
                if not ((d == 1 and l <= ce) or (d == -1 and h >= ce)): break     # tinta inainte de umplere: anulat
            if (d == 1 and l <= ce) or (d == -1 and h >= ce):
                fill = (j, min(o, ce) if d == 1 else max(o, ce)); break
        if fill is None: continue
        j, e = fill
        if (d == 1 and e <= st) or (d == -1 and e >= st): continue
        ex = exits(b, j, d, e, st, tg)
        if ex is None: continue
        x, why, k = ex
        if b[k][0] + H4 > K.END_MS: continue
        cr = cost_R(c, d, e, x, why, b[j][0], b[k][0], st)
        busy_until = k
        if cr is None: continue
        real.append({"symbol": sym, "t": b[i][0], "dir": d, "e": e, "sp": st / e - 1, "tp": tg / e - 1, "why": why,
                     "hold": k - j, **cr})
    # null B
    rng = random.Random(f"{seed}-{sym}"); pools = {}
    S = [0.0] * NNULL; C = [0] * NNULL
    for t in real:
        d = t["dir"]; key = (d, YEAR(t["t"]))
        if key not in pools:
            pools[key] = [i for i in range(202, len(b) - 2) if em[i] is not None and yrs[i] == key[1] and
                          ((d == 1 and b[i][4] > em[i]) or (d == -1 and b[i][4] < em[i]))]
        pool = pools[key]; t["null_sum"] = 0.0; t["null_n"] = 0; t["null_first"] = None
        if not pool: continue
        for r in range(NNULL):
            for _ in range(5):
                i = pool[rng.randrange(len(pool))]; j = i + 1; e = b[j][1]
                st = e * (1 + t["sp"]); tg = e * (1 + t["tp"])
                ex = exits(b, j, d, e, st, tg)
                if ex is None: continue
                x, why, k = ex
                if b[k][0] + H4 > K.END_MS: continue
                cr = cost_R(c, d, e, x, why, b[j][0], b[k][0], st)
                if cr is None: continue
                S[r] += cr["net"]; C[r] += 1; t["null_sum"] += cr["net"]; t["null_n"] += 1
                if t["null_first"] is None: t["null_first"] = cr["net"]
                break
    return {"real": real, "S": S, "C": C}


def collect(half):
    from multiprocessing import Pool
    with Pool(4) as p: res = p.map(coin, K.universe(half), chunksize=2)
    res = [r for r in res if r]
    real = [t for r in res for t in r["real"]]
    S = [sum(r["S"][k] for r in res) for k in range(NNULL)]; C = [sum(r["C"][k] for r in res) for k in range(NNULL)]
    return real, [s / c for s, c in zip(S, C) if c]


def stage_mde(half="A"):
    """Putere fara semnul real: dispersia si clusterele vin dintr-o singura extragere null B pe tranzactie."""
    real, nullm = collect(half)
    import statistics as stt
    Z = stt.NormalDist().inv_cdf; n = len(real); k = Z(0.975) + Z(0.8)
    v = [(t["null_first"], K.month_key(t)) for t in real if t["null_first"] is not None]
    sig = math.sqrt(sum(x * x for x, _ in v) / len(v)); g = {}
    for x, m in v: g.setdefault(m, []).append(x)
    mu = [sum(z) / len(z) for z in g.values()]; G = len(mu); sdc = math.sqrt(sum(z * z for z in mu) / G)
    out = {"n_trades": n, "clusters_day": len({K.day_key(t) for t in real}), "clusters_month": G,
           "share_long": sum(t["dir"] == 1 for t in real) / max(1, n), "mean_cost_R": sum(t["fee"] + t["slip"] for t in real) / max(1, n),
           "median_risk_pct": sorted(abs(t["sp"]) for t in real)[n // 2] if n else None, "sigma_R_nullB": sig,
           "mde_R_deff3_lot": k * sig * math.sqrt(3 / n), "mde_R_clustere_luna": k * sdc / math.sqrt(G),
           "mde_R_deff16": k * sig * math.sqrt(16 / n), "years": {y: sum(1 for t in real if YEAR(t["t"]) == y) for y in sorted({YEAR(t["t"]) for t in real})}}
    json.dump(out, open(os.path.join(HERE, f"mde_DS_{half}.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def stage_run(half="A"):
    real, nullm = collect(half)
    net = [t["net"] for t in real]; keys = [K.month_key(t) for t in real]
    prim = K.cl(net, keys)
    yrs = {}
    for t in real: yrs.setdefault(YEAR(t["t"]), []).append(t["net"])
    yok = [K.mean(v) for v in yrs.values() if len(v) >= 30]
    srt = sorted(net)
    paired = [t["net"] - t["null_sum"] / t["null_n"] for t in real if t["null_n"]]
    pk = [K.month_key(t) for t in real if t["null_n"]]
    side = {s: K.cl([t["net"] for t in real if t["dir"] == s], [K.month_key(t) for t in real if t["dir"] == s]) for s in (1, -1)}
    res = {"half": half, "n": len(real), "primary": prim, "gross": K.mean([t["gross"] for t in real]),
           "components": {k: K.mean([t[k] for t in real]) for k in ("fee", "slip", "fund")},
           "null_B": {"mean": K.mean(nullm), "p95": sorted(nullm)[int(0.95 * len(nullm))], "real_percentile": sum(1 for x in nullm if x < prim["mean"]) / len(nullm)},
           "paired_real_minus_nullB": K.cl(paired, pk),
           "years": {y: [len(v), K.mean(v)] for y, v in sorted(yrs.items())},
           "years_pos_share": sum(1 for x in yok if x > 0) / len(yok) if yok else 0,
           "mean_without_top5pct": K.mean(srt[: int(len(srt) * 0.95)]), "long": side[1], "short": side[-1],
           "why": {w: sum(1 for t in real if t["why"] == w) for w in ("target", "stop", "stop_gap", "time")},
           "holm_cum_threshold": 0.05 / M_CUM, "holm_cum": prim["p"] < 0.05 / M_CUM and prim["mean"] > 0}
    v = {"holm_lot_m1": prim["p"] < 0.05 and prim["mean"] > 0, "bate_nullB_95": res["null_B"]["real_percentile"] >= 0.95,
         "ani_2din3": res["years_pos_share"] >= 2 / 3, "fara_top5_pozitiv": res["mean_without_top5pct"] > 0}
    v["CASTIGATOR"] = all(v.values()); res["verdict"] = v
    json.dump(res, open(os.path.join(HERE, f"results_lotDS_{half}.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("n", "primary", "gross", "components", "null_B", "paired_real_minus_nullB", "years", "mean_without_top5pct", "why", "verdict")}, indent=1))
    print("long", res["long"]["mean"], "short", res["short"]["mean"])


if __name__ == "__main__":
    {"mde": stage_mde, "run": stage_run}[sys.argv[1]](sys.argv[2] if len(sys.argv) > 2 else "A")
