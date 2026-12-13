"""Testul de separare pe jurnalul forward test — întrebarea pentru care a
fost construit tot sistemul: scorul de confluență separă câștigătorii de
perdanți?

Comparația PRIMARĂ (pre-înregistrată): R mediu 75+ vs 60–74, pe scorul
ajustat la cost (scoreAdj), cu eroare standard grupată pe bară 4h
(cluster-robust, cluster = barTs). Semnalele aceleiași bare sunt corelate
(același regim de piață), deci N-ul brut supraestimează puterea — de aceea
MDE-ul se calculează pe varianța grupată și pe numărul de bare, nu de
semnale. Secundar: 85+ vs 60–74 și trendul pe bucket-uri (60–74 / 75–84 /
85+). Regula Trading-Lab: |t| > 4 = bug până la proba contrarie — raportul
semnalează explicit.

Date: jurnalul Netlify Blobs, citit cu SIGNALS_URL + ALERTS_KEY (header
x-ci-key) — secretele trăiesc doar în GitHub Actions. Local se poate rula
cu --input <fisier.json> (lista brută de rânduri din jurnal).

Ieșiri: raport Markdown + CSV cu agregate per bară×bucket (barTs, bucket,
n, sumR, sumR2, wins). Agregatele ajung pentru re-analiză locală completă
(inclusiv varianța grupată) — niciun rând brut din jurnal nu părăsește
Actions.

Doar stdlib + requests (requirements rămâne neschimbat).
"""

import argparse
import csv
import json
import math
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

BUCKETS = ["60-74", "75-84", "85+"]
BUCKET_IDX = {b: i for i, b in enumerate(BUCKETS)}


# ─────────────────────────────────────────────
# DISTRIBUȚIA t (fără scipy: beta incompletă regularizată, fracție continuă)
# ─────────────────────────────────────────────
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def _betainc_reg(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_p_two_sided(t, df):
    """p bilateral pentru statistica t cu df grade de libertate."""
    if df <= 0 or math.isnan(t):
        return float("nan")
    x = df / (df + t * t)
    return _betainc_reg(df / 2.0, 0.5, x)


def t_quantile(p, df):
    """Cuantila t (0<p<1) prin bisecție pe CDF-ul derivat din p bilateral."""
    if df <= 0:
        return float("nan")
    if p == 0.5:
        return 0.0
    sign = 1.0 if p > 0.5 else -1.0
    target = 2.0 * (1.0 - p) if p > 0.5 else 2.0 * p  # p bilateral
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if t_p_two_sided(mid, df) > target:
            lo = mid
        else:
            hi = mid
    return sign * (lo + hi) / 2.0


# ─────────────────────────────────────────────
# ÎNCĂRCARE + PREGĂTIRE
# ─────────────────────────────────────────────
def bucket_of(score_adj):
    if score_adj < 75:
        return "60-74"
    if score_adj < 85:
        return "75-84"
    return "85+"


def load_rows(input_path=None):
    if input_path:
        with open(input_path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    import requests

    url = os.environ.get("SIGNALS_URL", "")
    key = os.environ.get("ALERTS_KEY", "")
    if not url or not key:
        raise SystemExit("Lipsesc SIGNALS_URL / ALERTS_KEY (sau folosește --input).")
    r = requests.get(url, headers={"x-ci-key": key}, timeout=60)
    r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else []


def dedupe_rows_by_id(rows):
    """Deduplică pe id, păstrează primul rând. Protecție la livrarea
    at-least-once a jurnalului (POST reușit cu răspuns pierdut → rândul
    poate ajunge de două ori). Rândurile fără id se păstrează toate."""
    seen, out, dups = set(), [], 0
    for r in rows:
        rid = r.get("id") if isinstance(r, dict) else None
        if rid is not None:
            if rid in seen:
                dups += 1
                continue
            seen.add(rid)
        out.append(r)
    return out, dups


def prepare(rows):
    """Filtrează stratul conf; rezolvat = rMultiple prezent.
    Deduplică întâi pe id (păstrează primul) — vezi dedupe_rows_by_id."""
    rows, duplicates_removed = dedupe_rows_by_id(rows)
    conf = [r for r in rows if r.get("strat") == "conf"]
    resolved, unresolved, below60 = [], 0, 0
    for r in conf:
        if r.get("rMultiple") is None:
            unresolved += 1
            continue
        sa = r.get("scoreAdj")
        if sa is None:
            unresolved += 1
            continue
        if sa < 60:
            below60 += 1
            continue
        resolved.append({
            "barTs": int(r["barTs"]),
            "bucket": bucket_of(float(sa)),
            "scoreAdj": float(sa),
            "r": float(r["rMultiple"]),
        })
    return {"n_rows": len(rows) + duplicates_removed, "n_conf": len(conf), "resolved": resolved,
            "unresolved": unresolved, "below60": below60,
            "duplicates_removed": duplicates_removed}


# ─────────────────────────────────────────────
# STATISTICI
# ─────────────────────────────────────────────
def bucket_stats(data):
    out = {}
    for b in BUCKETS:
        rs = [d["r"] for d in data if d["bucket"] == b]
        if not rs:
            out[b] = {"n": 0}
            continue
        wins = [r for r in rs if r > 0]
        losses = [r for r in rs if r < 0]
        srt = sorted(rs)
        n = len(rs)
        median = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
        out[b] = {
            "n": n,
            "wr": len(wins) / n,
            "mean_r": sum(rs) / n,
            "pf": (sum(wins) / abs(sum(losses))) if losses else float("inf"),
            "median_r": median,
            "sum_r": sum(rs),
        }
    return out


def _ols_cluster(data, x_of):
    """OLS y=R pe [1, x] cu varianță cluster-robust pe barTs (CR1).

    Întoarce (beta1, se_cluster, se_naive, G, n). x_of(d) -> valoarea
    regresorului (0/1 pentru comparații, ordinal pentru trend).
    """
    n = len(data)
    xs = [x_of(d) for d in data]
    ys = [d["r"] for d in data]
    sx = sum(xs)
    sxx = sum(x * x for x in xs)
    sy = sum(ys)
    sxy = sum(x * y for x, y in zip(xs, ys))
    det = n * sxx - sx * sx
    if det == 0 or n < 3:
        return None
    # (X'X)^-1 pentru [[n, sx], [sx, sxx]]
    inv = [[sxx / det, -sx / det], [-sx / det, n / det]]
    b0 = inv[0][0] * sy + inv[0][1] * sxy
    b1 = inv[1][0] * sy + inv[1][1] * sxy
    resid = [y - b0 - b1 * x for x, y in zip(xs, ys)]
    # SE naiv (OLS clasic)
    s2 = sum(e * e for e in resid) / (n - 2)
    se_naive = math.sqrt(s2 * inv[1][1])
    # Meat grupat pe bară: sum_g (X_g' e_g)(X_g' e_g)'
    clusters = defaultdict(lambda: [0.0, 0.0])
    for d, x, e in zip(data, xs, resid):
        c = clusters[d["barTs"]]
        c[0] += e
        c[1] += x * e
    G = len(clusters)
    if G < 2:
        return {"beta": b1, "se_cluster": float("nan"), "se_naive": se_naive, "G": G, "n": n}
    m00 = sum(c[0] * c[0] for c in clusters.values())
    m01 = sum(c[0] * c[1] for c in clusters.values())
    m11 = sum(c[1] * c[1] for c in clusters.values())
    # Var = inv * M * inv, elementul (1,1)
    var11 = (inv[1][0] * inv[1][0] * m00 + 2 * inv[1][0] * inv[1][1] * m01
             + inv[1][1] * inv[1][1] * m11)
    # Corecție CR1: G/(G-1) * (N-1)/(N-k)
    var11 *= (G / (G - 1)) * ((n - 1) / (n - 2))
    return {"beta": b1, "se_cluster": math.sqrt(max(var11, 0.0)),
            "se_naive": se_naive, "G": G, "n": n}


def _finish(res):
    if res is None:
        return None
    se, df = res["se_cluster"], res["G"] - 1
    t = res["beta"] / se if se and not math.isnan(se) and se > 0 else float("nan")
    p = t_p_two_sided(t, df) if not math.isnan(t) else float("nan")
    mde = (t_quantile(0.975, df) + t_quantile(0.80, df)) * se if se and not math.isnan(se) else float("nan")
    return {**res, "t": t, "p": p, "mde": mde, "df": df,
            "bug_flag": (not math.isnan(t)) and abs(t) > 4}


def compare(data, high_buckets, low_buckets=("60-74",)):
    sub = [d for d in data if d["bucket"] in high_buckets or d["bucket"] in low_buckets]
    if not any(d["bucket"] in high_buckets for d in sub) or not any(d["bucket"] in low_buckets for d in sub):
        return None
    res = _finish(_ols_cluster(sub, lambda d: 1.0 if d["bucket"] in high_buckets else 0.0))
    if res:
        res["n_high"] = sum(1 for d in sub if d["bucket"] in high_buckets)
        res["n_low"] = sum(1 for d in sub if d["bucket"] in low_buckets)
    return res


def trend(data):
    return _finish(_ols_cluster(data, lambda d: float(BUCKET_IDX[d["bucket"]])))


def monthly_breakdown(data):
    months = defaultdict(list)
    for d in data:
        m = datetime.fromtimestamp(d["barTs"] / 1000, tz=timezone.utc).strftime("%Y-%m")
        months[m].append(d)
    out = {}
    for m in sorted(months):
        ds = months[m]
        out[m] = {
            "n": len(ds),
            "mean_r": sum(d["r"] for d in ds) / len(ds),
            "per_bucket": {b: sum(1 for d in ds if d["bucket"] == b) for b in BUCKETS},
        }
    return out


def score_distribution(data):
    scores = sorted(d["scoreAdj"] for d in data)
    if not scores:
        return {}
    n = len(scores)
    hist = {}
    for lo in range(60, 100, 5):
        hist[f"{lo}-{lo + 5}"] = sum(1 for s in scores if lo <= s < lo + 5)
    hist["100+"] = sum(1 for s in scores if s >= 100)
    return {"min": scores[0], "max": scores[-1],
            "median": scores[n // 2] if n % 2 else (scores[n // 2 - 1] + scores[n // 2]) / 2,
            "hist": hist}


def bar_bucket_aggregates(data):
    agg = {}
    for d in data:
        key = (d["barTs"], d["bucket"])
        a = agg.setdefault(key, {"barTs": d["barTs"], "bucket": d["bucket"],
                                 "n": 0, "sumR": 0.0, "sumR2": 0.0, "wins": 0})
        a["n"] += 1
        a["sumR"] += d["r"]
        a["sumR2"] += d["r"] * d["r"]
        a["wins"] += 1 if d["r"] > 0 else 0
    return [agg[k] for k in sorted(agg)]


# ─────────────────────────────────────────────
# RAPORT
# ─────────────────────────────────────────────
def _fmt(x, nd=3):
    if x is None or (isinstance(x, float) and (math.isnan(x))):
        return "—"
    if isinstance(x, float) and math.isinf(x):
        return "∞"
    return f"{x:.{nd}f}"


def _cmp_lines(title, res, note=""):
    if res is None:
        return [f"**{title}:** date insuficiente (grup gol).", ""]
    lines = [
        f"**{title}:** diferență R mediu = **{_fmt(res['beta'])}R** "
        f"(SE grupat {_fmt(res['se_cluster'])}, SE naiv {_fmt(res['se_naive'])}; "
        f"t = {_fmt(res['t'], 2)}, df = {res['df']}, p bilateral = {_fmt(res['p'], 4)}; "
        f"n = {res['n']}, bare G = {res['G']}).",
        f"MDE (putere 80%, α = 0,05 bilateral, pe varianța grupată): **{_fmt(res['mde'])}R**. {note}",
    ]
    if res.get("bug_flag"):
        lines.append("⚠️ **|t| > 4 — de verificat ca bug** (regula Trading-Lab: un t atât de mare e suspect până la proba contrarie; verifică scurgeri de look-ahead / rânduri duplicate înainte de orice concluzie).")
    lines.append("")
    return lines


def render_report(prep, era_cutoff=None, generated_at=None):
    data = prep["resolved"]
    generated_at = generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    L = [f"# Test de separare — jurnal forward test", "",
         f"Generat: {generated_at}", "",
         "## Eșantion", "",
         f"- Rânduri în jurnal: {prep['n_rows']} (strat conf: {prep['n_conf']})",
         f"- Duplicate pe id eliminate (păstrat primul): {prep.get('duplicates_removed', 0)}",
         f"- Rezolvate (rMultiple prezent, scoreAdj ≥ 60): **{len(data)}**",
         f"- Nerezolvate / fără scor: {prep['unresolved']}",
         f"- Rezolvate cu scoreAdj < 60 (excluse, nu ar trebui să existe): {prep['below60']}",
         f"- Bare 4h distincte (clustere): {len({d['barTs'] for d in data})}",
         ""]
    dist = score_distribution(data)
    if dist:
        L += [f"Distribuția scoreAdj (rezolvate): min {_fmt(dist['min'], 1)}, "
              f"mediană {_fmt(dist['median'], 1)}, max {_fmt(dist['max'], 1)}.", "",
              "| Interval scor | n |", "|---|---|"]
        L += [f"| {k} | {v} |" for k, v in dist["hist"].items() if v]
        L.append("")
    stats = bucket_stats(data)
    L += ["## Pe bucket-uri (scoreAdj)", "",
          "| Bucket | n | WR | R mediu | PF | R median | ΣR |",
          "|---|---|---|---|---|---|---|"]
    for b in BUCKETS:
        s = stats[b]
        if s["n"] == 0:
            L.append(f"| {b} | 0 | — | — | — | — | — |")
        else:
            L.append(f"| {b} | {s['n']} | {_fmt(s['wr'] * 100, 1)}% | {_fmt(s['mean_r'])} | "
                     f"{_fmt(s['pf'], 2)} | {_fmt(s['median_r'])} | {_fmt(s['sum_r'], 2)} |")
    L.append("")
    L += ["## Comparații (SE grupat pe bară 4h)", ""]
    L += _cmp_lines("Primar (pre-înregistrat): 75+ vs 60–74",
                    compare(data, ("75-84", "85+")),
                    "Dacă diferența e sub MDE, testul nu are putere să o distingă de zero — concluzia corectă e „nedecis\", nu „nu separă\".")
    L += _cmp_lines("Secundar: 85+ vs 60–74", compare(data, ("85+",)))
    tr = trend(data)
    if tr is None:
        L += ["**Trend pe bucket-uri:** date insuficiente.", ""]
    else:
        L += [f"**Trend pe bucket-uri** (pantă R per treaptă 60–74 → 75–84 → 85+): "
              f"**{_fmt(tr['beta'])}R/treaptă** (SE grupat {_fmt(tr['se_cluster'])}; "
              f"t = {_fmt(tr['t'], 2)}, p = {_fmt(tr['p'], 4)}).", ""]
        if tr.get("bug_flag"):
            L += ["⚠️ **|t| > 4 la trend — de verificat ca bug** (regula Trading-Lab).", ""]
    if era_cutoff:
        pre = [d for d in data if d["barTs"] < era_cutoff]
        post = [d for d in data if d["barTs"] >= era_cutoff]
        cut_s = datetime.fromtimestamp(era_cutoff / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        L += [f"## Robustete pe ere (cutoff {cut_s})", "",
              "Primarul rămâne eșantionul întreg (instrumentul jurnalului e neschimbat de P0); "
              "împărțirea pre/post e doar verificare de robustete.", ""]
        L += _cmp_lines(f"Pre-P0 (n = {len(pre)}): 75+ vs 60–74", compare(pre, ("75-84", "85+")))
        L += _cmp_lines(f"Post-P0 (n = {len(post)}): 75+ vs 60–74", compare(post, ("75-84", "85+")))
    mb = monthly_breakdown(data)
    L += ["## Breakdown lunar (UTC, după barTs)", "",
          "| Lună | n | R mediu | 60–74 | 75–84 | 85+ |", "|---|---|---|---|---|---|"]
    for m, s in mb.items():
        pb = s["per_bucket"]
        L.append(f"| {m} | {s['n']} | {_fmt(s['mean_r'])} | {pb['60-74']} | {pb['75-84']} | {pb['85+']} |")
    L += ["", "## Metodă și limite", "",
          "- Bucket-uri pe scoreAdj (scor ajustat la cost): [60,75), [75,85), [85,∞). Pragurile 60/75 au fost alese înainte de rezultate.",
          "- Diferența de R mediu e coeficientul unei regresii OLS pe dummy de grup; SE e cluster-robust (CR1) cu cluster = bară 4h (barTs), df = G−1.",
          "- MDE = (t₀,₉₇₅ + t₀,₈₀) × SE grupat — depinde de numărul de bare și de corelația intra-bară, nu de N-ul brut de semnale.",
          "- WR = fracția cu R > 0; PF = ΣR⁺ / |ΣR⁻|; R e net de fee+slippage, din resolver (50% la TP1 1,5R, restul TP2 3R / SL / time-stop 6 bare, worst-case).",
          "- Limite cunoscute ale instrumentului (din analiza 2026-12-13): entry = close-ul barei de semnal (optimist față de execuția după alertă), funding absent din R, simbolurile MEXC fără CVD real. Ele afectează nivelul absolut al R-ului; comparația între bucket-uri rămâne validă în măsura în care afectează bucket-urile similar.",
          "- CSV-ul alăturat (agregate per bară×bucket) permite re-analiza completă fără rândurile brute.",
          ""]
    return "\n".join(L)


def write_outputs(prep, out_dir, era_cutoff=None):
    os.makedirs(out_dir, exist_ok=True)
    date_s = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    report_path = os.path.join(out_dir, f"separation-test-{date_s}.md")
    csv_path = os.path.join(out_dir, f"separation-test-{date_s}-bar-bucket.csv")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(render_report(prep, era_cutoff=era_cutoff))
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["barTs", "bucket", "n", "sumR", "sumR2", "wins"])
        for a in bar_bucket_aggregates(prep["resolved"]):
            w.writerow([a["barTs"], a["bucket"], a["n"],
                        f"{a['sumR']:.6f}", f"{a['sumR2']:.6f}", a["wins"]])
    return report_path, csv_path


def parse_era_cutoff(s):
    if not s:
        return None
    try:
        return int(float(s))
    except ValueError:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp() * 1000)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Test de separare pe jurnalul forward test")
    ap.add_argument("--input", help="fișier JSON local cu rândurile jurnalului (altfel SIGNALS_URL/ALERTS_KEY)")
    ap.add_argument("--out-dir", default="analysis/output")
    ap.add_argument("--era-cutoff", default="", help="timestamp ms sau ISO (momentul merge-ului P0), opțional")
    args = ap.parse_args(argv)
    prep = prepare(load_rows(args.input))
    report_path, csv_path = write_outputs(prep, args.out_dir, era_cutoff=parse_era_cutoff(args.era_cutoff))
    print(f"Rezolvate: {len(prep['resolved'])} | raport: {report_path} | CSV: {csv_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
