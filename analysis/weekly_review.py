"""Raport săptămânal de trader pe jurnalul forward test (P1a A7).

Oglindește structura lui separation_test.py: aceleași date (jurnalul
Netlify Blobs, citit cu SIGNALS_URL + ALERTS_KEY, header x-ci-key) sau
--input <fisier.json> local, aceeași deduplicare pe id (păstrează primul),
aceleași bucket-uri pe scoreAdj ([60,75) / [75,85) / [85,∞)).

Ce arată (descriptiv, fără inferență — testul de separare face inferența):
R pe bucket-uri de scor, pe simbol (doar n≥5, top/bottom 10 după R mediu),
pe sesiune și pe direcție; cost drag (costR mediu per bucket + R net
total); suprimări; nerezolvate pe vechime.

Sesiunea se derivă din ora UTC a barTs cu aceeași definiție ca
is_good_session_at din scanner.py: bună 08–22 UTC (Londra + New York),
slabă în rest. E o derivare din barTs, nu un câmp logat separat.

Limite v1, declarate explicit în raport: funding-ul nu e înregistrat în
jurnalul v1 (R-ul e net de fee+slippage, fără funding); suprimările
(blackout/cost/dedupe) nu sunt înregistrate în jurnal — trăiesc doar în
logurile GitHub Actions. Scriptul acceptă opțional --suppressions
<fisier.json> cu numărători per motiv (dict {motiv: număr} sau listă de
{"reason"/"motiv": ..., "count"/"n": ...}), dacă un astfel de fișier e
produs din loguri.

Ieșire: Markdown (--out <fisier> sau stdout). Niciun rând brut din jurnal
nu părăsește Actions — raportul conține doar agregate.

Doar stdlib + requests (requirements rămâne neschimbat).
"""

import argparse
import json
import math
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

BUCKETS = ["60-74", "75-84", "85+"]
AGE_BUCKETS = ["<1d", "1-7d", "7-30d", ">30d"]
DAY_MS = 86_400_000


# ─────────────────────────────────────────────
# ÎNCĂRCARE + PREGĂTIRE
# ─────────────────────────────────────────────
def bucket_of(score_adj):
    if score_adj < 75:
        return "60-74"
    if score_adj < 85:
        return "75-84"
    return "85+"


def session_of(bar_ts):
    """Sesiune derivată din ora UTC a barTs — aceeași definiție ca
    is_good_session_at din scanner.py: bună 08–22 UTC, slabă în rest."""
    h = datetime.fromtimestamp(bar_ts / 1000, tz=timezone.utc).hour
    return "bună (08–22 UTC)" if 8 <= h < 22 else "slabă (22–08 UTC)"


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
    """Deduplică pe id, păstrează primul rând (livrare at-least-once)."""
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


def load_suppressions(path):
    """Numărători de suprimări per motiv, dintr-un JSON opțional.

    Forme acceptate: {"blackout": 3, "cost": 5} sau
    [{"reason": "blackout", "count": 3}, ...] (cheile "motiv"/"n" merg
    la fel). Întoarce dict {motiv: număr} sau None dacă nu e dat fișier.
    """
    if not path:
        return None
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    out = {}
    if isinstance(data, dict):
        for k, v in data.items():
            try:
                out[str(k)] = int(v)
            except (TypeError, ValueError):
                continue
    elif isinstance(data, list):
        for item in data:
            if not isinstance(item, dict):
                continue
            reason = item.get("reason", item.get("motiv"))
            count = item.get("count", item.get("n"))
            if reason is None or count is None:
                continue
            try:
                out[str(reason)] = out.get(str(reason), 0) + int(count)
            except (TypeError, ValueError):
                continue
    return out


def prepare(rows, now_ms=None):
    """Filtrează stratul conf; rezolvat = rMultiple prezent, scoreAdj ≥ 60."""
    now_ms = int(now_ms if now_ms is not None else datetime.now(timezone.utc).timestamp() * 1000)
    rows, duplicates_removed = dedupe_rows_by_id(rows)
    conf = [r for r in rows if r.get("strat") == "conf"]
    resolved, unresolved = [], []
    for r in conf:
        try:
            bar_ts = int(r["barTs"])
        except (KeyError, TypeError, ValueError):
            continue
        if r.get("rMultiple") is None or r.get("scoreAdj") is None:
            unresolved.append({"barTs": bar_ts, "sym": r.get("sym", "?")})
            continue
        sa = float(r["scoreAdj"])
        if sa < 60:
            continue
        resolved.append({
            "sym": r.get("sym", "?"),
            "barTs": bar_ts,
            "bucket": bucket_of(sa),
            "scoreAdj": sa,
            "r": float(r["rMultiple"]),
            "costR": float(r["costR"]) if r.get("costR") is not None else None,
            "dir": int(r["dir"]) if r.get("dir") in (1, -1) else 0,
            "session": session_of(bar_ts),
        })
    return {"n_rows": len(rows) + duplicates_removed, "n_conf": len(conf),
            "resolved": resolved, "unresolved": unresolved,
            "duplicates_removed": duplicates_removed, "now_ms": now_ms}


# ─────────────────────────────────────────────
# STATISTICI (descriptive)
# ─────────────────────────────────────────────
def stats_for(rs):
    if not rs:
        return {"n": 0}
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r < 0]
    return {
        "n": len(rs),
        "wr": len(wins) / len(rs),
        "mean_r": sum(rs) / len(rs),
        "pf": (sum(wins) / abs(sum(losses))) if losses else float("inf"),
        "sum_r": sum(rs),
    }


def group_stats(data, key_fn):
    groups = defaultdict(list)
    for d in data:
        groups[key_fn(d)].append(d["r"])
    return {k: stats_for(v) for k, v in groups.items()}


def symbol_ranking(data, min_n=5, top_n=10):
    """Simboluri cu n≥min_n, ordonate după R mediu: (top, bottom)."""
    by_sym = group_stats(data, lambda d: d["sym"])
    eligible = [(sym, s) for sym, s in by_sym.items() if s["n"] >= min_n]
    eligible.sort(key=lambda kv: kv[1]["mean_r"], reverse=True)
    return eligible[:top_n], list(reversed(eligible[-top_n:])) if eligible else []


def cost_drag(data):
    """costR mediu per bucket + R net total (R e deja net de fee+slippage)."""
    out = {}
    for b in BUCKETS:
        costs = [d["costR"] for d in data if d["bucket"] == b and d["costR"] is not None]
        out[b] = {"n_cost": len(costs),
                  "mean_cost_r": (sum(costs) / len(costs)) if costs else None}
    return {"per_bucket": out, "net_r_total": sum(d["r"] for d in data)}


def unresolved_by_age(unresolved, now_ms):
    out = {b: 0 for b in AGE_BUCKETS}
    for u in unresolved:
        age_days = (now_ms - u["barTs"]) / DAY_MS
        if age_days < 1:
            out["<1d"] += 1
        elif age_days < 7:
            out["1-7d"] += 1
        elif age_days < 30:
            out["7-30d"] += 1
        else:
            out[">30d"] += 1
    return out


# ─────────────────────────────────────────────
# RAPORT
# ─────────────────────────────────────────────
def _fmt(x, nd=3):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    if isinstance(x, float) and math.isinf(x):
        return "∞"
    return f"{x:.{nd}f}"


def _stats_table(rows):
    """rows: [(etichetă, stats)] → linii de tabel Markdown."""
    L = ["| Grup | n | WR | R mediu | PF | ΣR |", "|---|---|---|---|---|---|"]
    for label, s in rows:
        if s["n"] == 0:
            L.append(f"| {label} | 0 | — | — | — | — |")
        else:
            L.append(f"| {label} | {s['n']} | {_fmt(s['wr'] * 100, 1)}% | "
                     f"{_fmt(s['mean_r'])} | {_fmt(s['pf'], 2)} | {_fmt(s['sum_r'], 2)} |")
    return L


def render_report(prep, suppressions=None, generated_at=None):
    data = prep["resolved"]
    now_ms = prep["now_ms"]
    generated_at = generated_at or datetime.fromtimestamp(
        now_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    L = ["# Raport săptămânal — jurnal forward test", "",
         f"Generat: {generated_at}", "",
         "## Eșantion", "",
         f"- Rânduri în jurnal: {prep['n_rows']} (strat conf: {prep['n_conf']})",
         f"- Duplicate pe id eliminate (păstrat primul): {prep.get('duplicates_removed', 0)}",
         f"- Rezolvate (rMultiple prezent, scoreAdj ≥ 60): **{len(data)}**",
         f"- Nerezolvate: {len(prep['unresolved'])}",
         ""]
    by_bucket = group_stats(data, lambda d: d["bucket"])
    L += ["## R pe bucket-uri de scor", "",
          "Bucket-uri pe scoreAdj (scor ajustat la cost): [60,75) / [75,85) / [85,∞).", ""]
    L += _stats_table([(b, by_bucket.get(b, {"n": 0})) for b in BUCKETS])
    L.append("")
    top, bottom = symbol_ranking(data)
    L += ["## R pe simbol (doar n ≥ 5)", ""]
    if top:
        L += ["### Top 10 după R mediu", ""]
        L += _stats_table(top)
        L += ["", "### Bottom 10 după R mediu", ""]
        L += _stats_table(bottom)
    else:
        L.append("Niciun simbol cu n ≥ 5 semnale rezolvate.")
    L.append("")
    by_session = group_stats(data, lambda d: d["session"])
    L += ["## R pe sesiune", "",
          "Sesiunea e derivată din ora UTC a barTs, cu aceeași definiție ca "
          "`is_good_session_at` din scanner: bună 08–22 UTC (Londra + New York), slabă în rest.", ""]
    L += _stats_table([(s, by_session.get(s, {"n": 0}))
                       for s in ("bună (08–22 UTC)", "slabă (22–08 UTC)")])
    L.append("")
    by_dir = group_stats(data, lambda d: d["dir"])
    L += ["## R pe direcție", ""]
    L += _stats_table([("LONG", by_dir.get(1, {"n": 0})),
                       ("SHORT", by_dir.get(-1, {"n": 0}))])
    L.append("")
    cd = cost_drag(data)
    L += ["## Cost drag", "",
          "| Bucket | n cu costR | costR mediu |", "|---|---|---|"]
    for b in BUCKETS:
        c = cd["per_bucket"][b]
        L.append(f"| {b} | {c['n_cost']} | {_fmt(c['mean_cost_r'], 4)} |")
    L += ["",
          f"R net total (rezolvate): **{_fmt(cd['net_r_total'], 2)}R** "
          "(R e net de fee+slippage, din resolver).",
          "",
          "**funding: neînregistrat în v1** — jurnalul v1 nu loghează funding-ul, "
          "deci drag-ul de funding nu poate fi calculat din datele existente "
          "(vine cu instrumentul v2).",
          ""]
    L += ["## Suprimări", ""]
    if suppressions is None:
        L += ["Jurnalul v1 nu înregistrează suprimările (blackout de știri, cost "
              "peste prag, dedupe) — ele trăiesc doar în logurile GitHub Actions. "
              "Dacă numărătorile sunt extrase din loguri, rulează cu "
              "`--suppressions <fisier.json>`.", ""]
    elif suppressions:
        L += ["| Motiv | Număr |", "|---|---|"]
        L += [f"| {k} | {v} |" for k, v in sorted(suppressions.items())]
        L.append("")
    else:
        L += ["Fișierul de suprimări e gol — nicio suprimare înregistrată.", ""]
    ages = unresolved_by_age(prep["unresolved"], now_ms)
    L += ["## Nerezolvate pe vechime", "",
          "Vechime = acum − barTs.", "",
          "| Vechime | n |", "|---|---|"]
    L += [f"| {b} | {ages[b]} |" for b in AGE_BUCKETS]
    L += ["", "## Metodă și limite", "",
          "- Descriptiv, fără inferență: comparația între bucket-uri cu SE grupat "
          "pe bară și MDE e treaba testului de separare (separation_test.py). "
          "Cifrele pe simbol/sesiune/direcție sunt pentru orientare de trader, "
          "nu pentru concluzii — n mic = zgomot.",
          "- WR = fracția cu R > 0; PF = ΣR⁺ / |ΣR⁻|; R net de fee+slippage "
          "(50% la TP1 1,5R, restul TP2 3R / SL / time-stop 6 bare, worst-case).",
          "- Sesiunea e derivată din barTs (ora UTC de deschidere a barei), nu "
          "logată separat — aceeași convenție ca multiplicatorul de sesiune din scor.",
          "- Limite v1 cunoscute: entry = close-ul barei de semnal (optimist), "
          "funding absent din R, suprimări neînregistrate în jurnal.",
          ""]
    return "\n".join(L)


def parse_now(s):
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
    ap = argparse.ArgumentParser(description="Raport săptămânal de trader pe jurnalul forward test")
    ap.add_argument("--input", help="fișier JSON local cu rândurile jurnalului (altfel SIGNALS_URL/ALERTS_KEY)")
    ap.add_argument("--out", help="fișierul Markdown de ieșire (implicit: stdout)")
    ap.add_argument("--suppressions", help="JSON opțional cu numărători de suprimări per motiv")
    ap.add_argument("--now", default="", help="momentul de referință (ms sau ISO), pentru vechimea nerezolvatelor")
    args = ap.parse_args(argv)
    prep = prepare(load_rows(args.input), now_ms=parse_now(args.now))
    report = render_report(prep, suppressions=load_suppressions(args.suppressions))
    if args.out:
        parent = os.path.dirname(os.path.abspath(args.out))
        os.makedirs(parent, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Rezolvate: {len(prep['resolved'])} | raport: {args.out}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
