"""Statistici PB2: CI cluster-robust pe zi, MDE, drawdown, fold-uri purged.

Doar stdlib. Toate formulele sunt scrise în docstring-uri ca să poată fi
verificate independent de coordonator.
"""

import math
from statistics import NormalDist

DAY_MS = 86_400_000
ALPHA, POWER, TARGET_R = 0.05, 0.80, 0.15
# Fallback documentat pentru σ când blocul de antrenare are <30 trade-uri:
# SD-ul politicii v1 (50% la 1,5R, rest 3R/SL), cu mix aproximativ
# 50% SL / 20% TP1+SL / 30% TP1+TP2 => ~1,2R.
SD_FALLBACK = 1.2
MIN_TRAIN_N = 30


def _z(p):
    return NormalDist().inv_cdf(p)


def t_quantile(p, df):
    """Cuantila Student-t (Cornish–Fisher în jurul normalei; df>=3 ok)."""
    z = _z(p)
    if df >= 1e6:
        return z
    g1 = (z ** 3 + z) / 4
    g2 = (5 * z ** 5 + 16 * z ** 3 + 3 * z) / 96
    g3 = (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / 384
    return z + g1 / df + g2 / df ** 2 + g3 / df ** 3


def mean_sd(xs):
    n = len(xs)
    if n == 0:
        return None, None
    m = sum(xs) / n
    if n < 2:
        return m, None
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def cluster_ci(values, cluster_keys, level=0.95):
    """Media + CI cluster-robust (clustere = chei, aici zile UTC).

    SE(media)² = G/(G-1) · Σ_g (Σ_{i∈g}(x_i − x̄))² / n²,  G = nr. clustere;
    CI = x̄ ± t_{G-1} · SE. None pentru limite dacă G < 2.
    """
    n = len(values)
    if n == 0:
        return {"n": 0, "clusters": 0, "mean": None, "se": None, "lo": None, "hi": None}
    m = sum(values) / n
    sums = {}
    for v, k in zip(values, cluster_keys):
        sums[k] = sums.get(k, 0.0) + (v - m)
    g = len(sums)
    if g < 2:
        return {"n": n, "clusters": g, "mean": m, "se": None, "lo": None, "hi": None}
    se = math.sqrt(g / (g - 1) * sum(s * s for s in sums.values())) / n
    tq = t_quantile(0.5 + level / 2, g - 1)
    return {"n": n, "clusters": g, "mean": m, "se": se, "lo": m - tq * se, "hi": m + tq * se}


def mde_n(sd, delta=TARGET_R, alpha=ALPHA, power=POWER):
    """Nr. trade-uri pentru a distinge `delta` R de 0: ((z_{1-α/2}+z_{power})·σ/δ)²."""
    return math.ceil(((_z(1 - alpha / 2) + _z(power)) * sd / delta) ** 2)


def mde_effect(sd, n, alpha=ALPHA, power=POWER):
    """Cel mai mic efect (R) detectabil cu n trade-uri: (z_{1-α/2}+z_{power})·σ/√n."""
    if n <= 0:
        return None
    return (_z(1 - alpha / 2) + _z(power)) * sd / math.sqrt(n)


def profit_factor(rs):
    gain = sum(r for r in rs if r > 0)
    loss = -sum(r for r in rs if r < 0)
    if loss == 0:
        return None if gain == 0 else float("inf")
    return gain / loss


def max_drawdown(rs):
    """Drawdown maxim (R) pe curba cumulată, în ordinea dată (ieșiri cronologice)."""
    peak = cum = dd = 0.0
    for r in rs:
        cum += r
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    return dd


def day_key(ts_ms):
    return ts_ms // DAY_MS


def fold_bounds(start_ms, end_ms, blocks=5):
    """Granițe egale în timp: blocul 0 = antrenare (doar pentru σ), 1..blocks-1 = OOS."""
    w = (end_ms - start_ms) / blocks
    return [int(start_ms + w * i) for i in range(blocks)] + [end_ms]


def assign_folds(trades, bounds, embargo_ms=DAY_MS):
    """Atribuie trade-uri fold-urilor după entry_ts, cu purge + embargo.

    Purge: trade cu entry_ts < B <= exit_ts pentru orice graniță internă B
    (se suprapune peste graniță) → exclus. Embargo: entry_ts în [B, B+1 zi)
    → exclus. Întoarce ({fold: [trade]}, {purged, embargoed}).
    """
    inner = bounds[1:-1]
    folds = {f: [] for f in range(len(bounds) - 1)}
    purged = embargoed = 0
    for t in trades:
        if any(t["entry_ts"] < b <= t["exit_ts"] for b in inner):
            purged += 1
            continue
        if any(b <= t["entry_ts"] < b + embargo_ms for b in inner):
            embargoed += 1
            continue
        for f in range(len(bounds) - 1):
            if bounds[f] <= t["entry_ts"] < bounds[f + 1]:
                folds[f].append(t)
                break
    return folds, {"purged": purged, "embargoed": embargoed}


def summarize(trades):
    """Metrici brute pe o listă de trade-uri (ordonate intern după ieșire)."""
    ts = sorted(trades, key=lambda t: t["exit_ts"])
    rs = [t["r_net"] for t in ts]
    ci = cluster_ci(rs, [day_key(t["entry_ts"]) for t in ts])
    n = len(ts)
    def avg(k):
        return sum(t[k] for t in ts) / n if n else None
    return {"n": n, "mean": ci["mean"], "ci_lo": ci["lo"], "ci_hi": ci["hi"],
            "se": ci["se"], "clusters": ci["clusters"],
            "pf": profit_factor(rs) if n else None,
            "win": sum(1 for r in rs if r > 0) / n if n else None,
            "max_dd": max_drawdown(rs), "sd": mean_sd(rs)[1],
            "fee_r": avg("fee_r"), "slip_r": avg("slip_r"), "funding_r": avg("funding_r"),
            "gross_r": avg("r_gross"),
            "funding_est_n": sum(1 for t in ts if t["funding_est"])}


def decide(oos, sd, n_req):
    """Verdict față de porțile din brief §6 (definite înainte de rezultate).

    sub-powered dacă n_oos < max(100, n_req); altfel: acceptat dacă
    (1) mean>0 și CI95_lo>0 și (2) mean > MDE_R(n_oos) = (z_a+z_b)σ/√n;
    altfel respins. Întoarce {verdict, gates}.
    """
    n = oos["n"]
    mde_r = mde_effect(sd, n) if n else None
    g1 = bool(n and oos["mean"] > 0 and oos["ci_lo"] is not None and oos["ci_lo"] > 0)
    g2 = bool(n and oos["mean"] is not None and mde_r is not None and oos["mean"] > mde_r)
    g3 = n >= 100
    if n < max(100, n_req):
        verdict = "SUB-POWERED"
    elif g1 and g2:
        verdict = "ACCEPTAT"
    else:
        verdict = "RESPINS"
    return {"verdict": verdict, "gate1": g1, "gate2": g2, "gate3": g3,
            "mde_r_at_n": mde_r, "n_req": n_req}
