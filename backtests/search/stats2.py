"""Statistici de multiplicitate pentru SEARCH: cuantila/CDF Student-t exactă (beta incompletă), p-valori din CI-ul
cluster-robust pe zi (backtests.pb2.stats.cluster_ci) și corecția Holm–Bonferroni. Doar stdlib."""

import math


def _betacf(a, b, x, maxit=300, eps=3e-14):
    """Fracție continuă pentru beta incompletă (Numerical Recipes, Lentz)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = d if abs(d) > tiny else tiny
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = d if abs(d) > tiny else tiny
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    """Beta incompletă regularizată I_x(a,b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t, df):
    """P(|T| >= |t|) pentru Student-t cu df grade de libertate."""
    if df <= 0:
        return 1.0
    x = df / (df + t * t)
    return betainc(df / 2.0, 0.5, x)


def t_ppf(p, df):
    """Cuantila Student-t (bisecție pe CDF exactă), 0.5 < p < 1."""
    target = 2.0 * (1.0 - p)  # p-valoare bilaterală
    lo, hi = 0.0, 1.0
    while t_two_sided_p(hi, df) > target:
        hi *= 2.0
        if hi > 1e6:
            break
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if t_two_sided_p(mid, df) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def p_from_ci(ci):
    """p-valoare bilaterală pentru H0: media = 0, din rezultatul `cluster_ci` (SE cluster-robust, df = G−1).
    1.0 dacă SE lipsește."""
    if ci.get("se") in (None, 0) or ci.get("mean") is None or ci["clusters"] < 2:
        return 1.0
    return t_two_sided_p(ci["mean"] / ci["se"], ci["clusters"] - 1)


def ci_lower(ci, alpha_two_sided):
    """Limita de jos a CI-ului cluster-robust de nivel 1−alpha (bilateral)."""
    if ci.get("se") is None:
        return None
    return ci["mean"] - t_ppf(1.0 - alpha_two_sided / 2.0, ci["clusters"] - 1) * ci["se"]


def holm(pvals, alpha=0.05, m=None):
    """Holm–Bonferroni pe familia de dimensiune m (implicit len(pvals)); ipotezele netestate au p=1 și nu apar în dict.

    Întoarce {id: respins?}. Pas descendent: sortat crescător, respins p_(k) <= alpha/(m−k+1) cât timp condiția ține."""
    m = m or len(pvals)
    out = {k: False for k in pvals}
    for rank, (k, p) in enumerate(sorted(pvals.items(), key=lambda kv: kv[1]), start=1):
        if p <= alpha / (m - rank + 1):
            out[k] = True
        else:
            break
    return out
