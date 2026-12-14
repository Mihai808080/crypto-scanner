"""Raport SEARCH lot 1: registru (markdown) + raport MDE/OOS cu corecție de multiplicitate (Holm–Bonferroni)."""

from statistics import NormalDist, median

from backtests.pb2 import stats

from . import strategies as S


def _f(x, nd=3, pct=False):
    if x is None:
        return "—"
    if x == float("inf"):
        return "∞"
    return f"{x * 100:.1f}%" if pct else f"{x:.{nd}f}"


def _ci(s):
    return "—" if s["ci_lo"] is None else f"[{s['ci_lo']:.3f}; {s['ci_hi']:.3f}]"


def registry_md(reg):
    L = ["# Registru de ipoteze SEARCH — lot 1 (minare GitHub)", "",
         f"Pre-înregistrat la {reg['date']}, ÎNAINTE de orice rulare pe datele noastre (OOS sau MDE). "
         f"Contor cumulativ de variante: **{reg['counter_before']} → {reg['counter_after']}** (N_lot = {reg['n_lot']}). "
         f"Amprenta specificațiilor: `{reg['spec_sha256']}` (etapele `mde`/`oos` refuză dacă codul diverge).", "",
         "Univers: " + ", ".join(reg["universe"]) + f"; {reg['months']} de luni; model de costuri standard (fee 0,05%/leg + slippage 0,02%/leg + funding).", "",
         "## Reguli de decizie (scrise înainte de rezultate)", ""]
    for k, v in reg["decision_rules"].items():
        L.append(f"- **{k}** — {v}")
    L += ["", "## Ipoteze", ""]
    for h in reg["hypotheses"]:
        src = "; ".join(f"{s['repo']} ({s['stars']}★, {s['license']})" for s in h["sources"])
        L += [f"### {h['id']} — {h['name']} ({h['tf']}, {h['family']})", "",
              f"- **Surse:** {src}",
              f"- **Mecanism economic:** {h['mechanism']}",
              f"- **Reguli înghețate:** {h['rules']}",
              f"- **Ieșire/stop:** {h['exit']}",
              f"- **Parametri structurali:** `{h['params']}`; stop_k={h['stop_k']}; max_hold={h.get('max_hold')}; ora-limită={h.get('exit_hour')}; max/zi={h.get('max_per_day')}",
              f"- **Entry:** open-ul barei următoare; o poziție per simbol; costuri standard.",
              f"- **Deduplicare:** {h['dedup']}", ""]
    L += ["## Respinse / blocate la minare (nu intră în contor, motiv scris)", "",
          "| repo | ★ | motiv | stare |", "|---|---|---|---|"]
    for r in reg["rejected_or_blocked"]:
        L.append(f"| {r['repo']} | {r['stars']} | {r['reason']} | {r['status']} |")
    L += ["", "## Note", ""] + [f"- {n}" for n in reg["not_run_notes"]]
    return "\n".join(L) + "\n"


def _holm(pvals, alpha):
    """pvals: {id: p}; întoarce {id: (rank, prag Holm, respinge H0?)} cu oprire la primul eșec."""
    order = sorted(pvals, key=lambda k: pvals[k])
    m = len(order)
    out, stop = {}, False
    for rank, k in enumerate(order, 1):
        thr = alpha / (m - rank + 1)
        rej = (not stop) and pvals[k] <= thr
        if not rej:
            stop = True
        out[k] = (rank, thr, rej)
    return out


def build(res, mde, bounds, dataset, access_log, iso, n_before, alpha, synthetic=False):
    nd = NormalDist()
    n_lot = len(S.SPECS)
    rows = {}
    for spec in S.SPECS:
        hid = spec["id"]
        m = mde["hypotheses"][hid]
        r = {"spec": spec, "mde": m, "opened": m["open_oos"]}
        if m["open_oos"]:
            folds, pe = stats.assign_folds(res[hid]["trades"], bounds)
            oos = [t for f in range(1, len(bounds) - 1) for t in folds[f]]
            agg = stats.summarize(oos)
            dec = stats.decide(agg, m["sd"], m["n_req"])
            z = agg["mean"] / agg["se"] if agg["se"] else 0.0
            p = 2 * (1 - nd.cdf(abs(z)))
            bon = stats.cluster_ci([t["r_net"] for t in oos], [stats.day_key(t["entry_ts"]) for t in oos], level=1 - alpha / n_lot) if oos else {"lo": None, "hi": None}
            ts = sorted(oos, key=lambda t: -t["r_net"])
            tot = sum(t["r_net"] for t in oos)
            top5 = sum(t["r_net"] for t in ts[:5])
            r.update({"agg": agg, "dec": dec, "p": p, "z": z, "bon_lo": bon["lo"], "bon_hi": bon["hi"], "oos": oos, "pe": pe,
                      "folds": {f: stats.summarize(folds[f]) for f in range(1, len(bounds) - 1)},
                      "top5": top5, "tot": tot,
                      "best": [t["r_net"] for t in ts[:3]], "worst": [t["r_net"] for t in ts[-3:]],
                      "hold_med_h": median([t["hold_ms"] for t in oos]) / 3_600_000 if oos else None,
                      "supp": _supp(res[hid]["log"], bounds[1])})
        rows[hid] = r
    pvals = {h: (rows[h]["p"] if rows[h]["opened"] and rows[h]["agg"]["mean"] is not None and rows[h]["agg"]["mean"] > 0 else 1.0) for h in rows}
    holm = _holm(pvals, alpha)
    for h, r in rows.items():
        r["holm"] = holm[h]
        if not r["opened"]:
            r["verdict"] = "SUB-POWERED ANTICIPAT (OOS neconsumat)"
            continue
        std = r["dec"]["verdict"]
        if std == "SUB-POWERED":
            r["verdict"] = "SUB-POWERED"
        elif std == "ACCEPTAT" and holm[h][2]:
            r["verdict"] = "CÂȘTIGĂTOR (porți standard + Holm)"
        elif std == "ACCEPTAT":
            r["verdict"] = "TRECE porțile standard, PIERDE la Holm"
        else:
            r["verdict"] = "RESPINS"
    return _render(rows, mde, bounds, dataset, access_log, iso, n_before, alpha, n_lot, synthetic), _logrows(res, rows, bounds)


def _supp(log, oos_start):
    c = {}
    n = 0
    for x in log:
        if x["t"] < oos_start:
            continue
        n += 1
        for r in x["reasons"]:
            c[r] = c.get(r, 0) + 1
    return {"signals": n, "reasons": c, "traded": sum(1 for x in log if x["t"] >= oos_start and x["traded"])}


def _logrows(res, rows, bounds):
    out = []
    for hid, r in res.items():
        withheld_after = None if rows[hid]["opened"] else bounds[1]
        for x in sorted(r["log"], key=lambda x: (x["t"], x["sym"])):
            w = withheld_after is not None and x["t"] >= withheld_after
            out.append([hid, x["sym"], _iso(x["t"]), x["dir"], x["side"], x["close"], _r(x["atr"]), _r(x["entry"]), _r(x["stop"]),
                        _r(x["sl_pct"], 5), _r(x["cost_r"], 4), x["traded"], "|".join(x["reasons"]),
                        "" if w else (x["exit_reason"] or ""), "" if (w or x["r_net"] is None) else round(x["r_net"], 4), int(w)])
    return out


def _r(v, nd=6):
    return "" if v is None else round(v, nd)


def _iso(ms):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def _render(rows, mde, bounds, dataset, access_log, iso, n_before, alpha, n_lot, synthetic):
    opened = [h for h, r in rows.items() if r["opened"]]
    winners = [h for h, r in rows.items() if r["verdict"].startswith("CÂȘTIGĂTOR")]
    L = ["# SEARCH lot 1 (minare GitHub) — raport de testare", ""]
    if synthetic:
        L += ["> **RULARE USCATĂ pe date sintetice — cifrele NU sunt piață.**", ""]
    L += ["## Rezumat", "",
          f"- Contor cumulativ de variante: **{n_before} → {n_before + n_lot}** (lot 1 = {n_lot} ipoteze minate, toate declarate înainte de test).",
          f"- Au trecut screening-ul MDE (OOS deschis): **{len(opened)} din {n_lot}**; sub-powered anticipat (OOS neconsumat): **{n_lot - len(opened)}**.",
          f"- Câștigători (porți standard + Holm–Bonferroni pe N_lot={n_lot}): **{len(winners)}** {winners if winners else ''}.",
          f"- Fals-pozitive așteptate sub H0: la poarta CI95 (unilateral 2,5%) ≈ {len(opened) * 0.025:.2f} din {len(opened)} deschise; "
          f"sub Holm, FWER ≤ {alpha:.2f} pe întreaga familie.", ""]
    L += ["## Metodă", "",
          f"- Perioadă: {iso(mde['start_ms'])} → {iso(mde['end_ms'])} UTC (36 luni) + încălzire per timeframe (5m: 10 zile, 1h: 30 zile, 4h: 100 zile, 1d: 320 zile). "
          f"Granițe walk-forward: {', '.join(iso(b) for b in bounds)}.",
          "- Bare: mirror Binance spot (`data-api.binance.vision`), doar bare închise; funding MEXC (istoric real doar din 2025-06; înainte: estimare marcată `funding_est`).",
          "- Reguli de decizie și convenții: vezi `docs/search/registry.md` (comis înainte de OOS); convențiile de execuție = PB6 (entry open bara următoare, SL-first, costuri complete).",
          f"- Etapa MDE a rulat pe seria tăiată la {iso(bounds[1])} (nicio bară OOS vizibilă); `SEARCH-mde.json` comis înainte de cifrele OOS.", ""]
    L += ["## Screening MDE (înghețat înainte de OOS)", "",
          "| id | ipoteză | tf | n antrenare | σ (R) | n necesar (+0,15R) | rată/zi | proiecție OOS | raport proiecție/necesar | cost_R median | structural dezavantajată | OOS deschis |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for h, r in rows.items():
        m, s = r["mde"], r["spec"]
        L.append(f"| {h} | {s['name']} | {s['tf']} | {m['n_train']} | {_f(m['sd'], 2)} | {m['n_needed_for_verdict']} | {_f(m['train_rate_per_day'], 3)} | "
                 f"{m['projected_oos_n']:.0f} | {m['projection_ratio']:.2f} | {_f(m['cost_r_median_train'], 3)} | {'DA' if m['structural_disadvantage'] else 'nu'} | "
                 f"{'DA' if m['open_oos'] else 'nu'} |")
    L += ["", f"Regula de deschidere (scrisă în registru): proiecție ≥ 0,5 × max(100, n necesar). Cele nedeschise nu au cifre OOS în acest raport (jurnalul de semnale arată semnalele, nu rezultatele lor).", ""]
    L += ["## Cifre OOS (doar ipotezele deschise)", "",
          "| id | ipoteză | n | expectancy R net | CI95 cluster-zi | CI Bonferroni (1−α/N) | p (bilateral) | prag Holm | PF | win | maxDD (R) | MDE_R(n) | verdict |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for h in opened:
        r = rows[h]
        a, d = r["agg"], r["dec"]
        L.append(f"| {h} | {r['spec']['name']} | {a['n']} | {_f(a['mean'])} | {_ci(a)} | "
                 f"{'—' if r['bon_lo'] is None else f'[{r['bon_lo']:.3f}; {r['bon_hi']:.3f}]'} | {_f(r['p'], 4)} | {r['holm'][1]:.4f} | "
                 f"{_f(a['pf'], 2)} | {_f(a['win'], pct=True)} | {_f(a['max_dd'], 1)} | {_f(d['mde_r_at_n'])} | **{r['verdict']}** |")
    if not opened:
        L.append("| — | niciuna deschisă | | | | | | | | | | | |")
    L.append("")
    for h in opened:
        r = rows[h]
        a = r["agg"]
        L += [f"### {h} — {r['spec']['name']} ({r['spec']['tf']})", "",
              f"- n OOS={a['n']} (purge {r['pe']['purged']}, embargo {r['pe']['embargoed']}); expectancy net {_f(a['mean'])} R; brut {_f(a['gross_r'])} R; "
              f"fee −{_f(a['fee_r'])} R, slippage −{_f(a['slip_r'])} R, funding {_f(a['funding_r'])} R (estimat la {a['funding_est_n']} din {a['n']} trade-uri).",
              f"- Concentrare: top-5 trade-uri = {_f(r['top5'], 1)} R din ΣR={_f(r['tot'], 1)} R; cele mai bune 3: {[round(x, 2) for x in r['best']]}; cele mai proaste 3: {[round(x, 2) for x in r['worst']]}; "
              f"durată mediană de deținere {_f(r['hold_med_h'], 1)} h.",
              f"- Porți: (1) mean>0 și CI95 jos>0: {'da' if r['dec']['gate1'] else 'nu'}; (2) efect > MDE_R(n): {'da' if r['dec']['gate2'] else 'nu'}; "
              f"(3) n ≥ 100: {'da' if r['dec']['gate3'] else 'nu'}; Holm: {'respinge H0' if r['holm'][2] else 'nu respinge'} (rang {r['holm'][0]}, prag {r['holm'][1]:.4f}).",
              f"- Semnale în OOS: {r['supp']['signals']}, tranzacționate {r['supp']['traded']}; suprimări: {r['supp']['reasons'] or 'niciuna'}.",
              "", "| fold | n | expectancy R | CI95 cluster-zi | PF | win |", "|---|---|---|---|---|---|"]
        for f, s in r["folds"].items():
            L.append(f"| {f} ({iso(bounds[f])} → {iso(bounds[f + 1])}) | {s['n']} | {_f(s['mean'])} | {_ci(s)} | {_f(s['pf'], 2)} | {_f(s['win'], pct=True)} |")
        L.append("")
        bysym = {}
        for t in r["oos"]:
            bysym.setdefault(t["sym"], []).append(t)
        L += ["| simbol | n | expectancy R | CI95 cluster-zi | PF |", "|---|---|---|---|---|"]
        for sym in sorted(bysym):
            s = stats.summarize(bysym[sym])
            L.append(f"| {sym} | {s['n']} | {_f(s['mean'])} | {_ci(s)} | {_f(s['pf'], 2)} |")
        L.append("")
    L += ["## Verdict per ipoteză", "", "| id | ipoteză | tf | verdict |", "|---|---|---|---|"]
    for h, r in rows.items():
        L.append(f"| {h} | {r['spec']['name']} | {r['spec']['tf']} | {r['verdict']} |")
    L += ["", "## Acces la date (fapte verificate)", ""]
    if access_log:
        from collections import Counter
        c = Counter((x["host"], x["status"]) for x in access_log)
        L += [f"- {h}: status {s} × {n}" for (h, s), n in sorted(c.items(), key=str)]
    else:
        L.append("- Fără erori de acces înregistrate.")
    L += ["", "## Sursa barelor (amprentă)", "", "| simbol | " + " | ".join(f"{tf} (n, sha)" for tf in sorted({s['tf'] for s in S.SPECS})) + " | settle-uri funding |",
          "|---|---|---|---|---|"]
    fp = mde["fingerprint"]
    for sym, v in fp.items():
        L.append(f"| {sym} | " + " | ".join(f"{v[tf]['n']}, {v[tf]['hash']}" for tf in sorted({s['tf'] for s in S.SPECS})) + f" | {v['funding_n']} |")
    return "\n".join(L) + "\n"
