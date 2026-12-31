"""Verificare cerută de Mihai (31 dec. 2026): setup-urile DCA1HX (38 de monede) de la pornirea lane-ului (15 dec. 2026, 06:44 UTC)
recalculate cu varianta MSS a lui Mihai. ATENTIE: verificare pe aceleasi date, NU dovada.
Setup-urile sunt RECONSTRUITE (detectorul lane-ului = DCA-1H lotul 6, neschimbat, pe 1h Binance USDT-M public); jurnalul live nu
poate fi citit fara cheia CryptoIntel. Rezultatul "lane" = rezolvarea motorului scannerului (aceeasi ca resolver-ul lane-ului).
Varianta Mihai pe ACELASI setup (acelasi picior 4h, acelasi moment de MSS): scara 30/30/40 la 0,618/0,786/0,886, stop = originea
-/+ 0,1xATR14(1h) (ca lane-ul), invalidare la inchidere dincolo de origine, TP jumatate la extremul piciorului + trailing pe rest
(a swing 1h, b 2xATR, c 3%, d Fib 0,382), scara neumpluta anulata la setup-ul urmator. Activarea la 0,5 e deja indeplinita (setup-ul
DCA1HX se armeaza abia dupa atingerea lui 0,786). Costuri: conventiile motorului + funding real. Unitate: bani pe risc total alocat."""
import os, sys, json, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
import journal2  # noqa
import features, playbooks  # noqa
from backtests.search import engine, hypotheses as H  # noqa
from backtests import money  # noqa
C = os.path.join(REPO, "backtests", "perp_univ", ".cache", "verifDCAX")
START = int(dt.datetime(2026, 12, 15, 6, 44, tzinfo=dt.timezone.utc).timestamp() * 1000)
LAD = ((0.618, 0.5), (0.786, 0.5)) if os.environ.get("LAD") == "50" else ((0.618, 0.3), (0.786, 0.3), (0.886, 0.4))
SUF = "_50" if os.environ.get("LAD") == "50" else ""


def bars(sym):
    d = json.load(open(os.path.join(C, f"{sym}.json"))); now = d["k"][-1][0]
    b1 = [{"t": r[0], "o": r[1], "h": r[2], "l": r[3], "c": r[4], "v": r[5], "tb": r[6]} for r in d["k"] if r[0] < now]   # fara bara in curs
    b4 = []
    for b in b1:
        k = b["t"] - b["t"] % 14400000
        if b4 and b4[-1]["t"] == k: x = b4[-1]; x["h"] = max(x["h"], b["h"]); x["l"] = min(x["l"], b["l"]); x["c"] = b["c"]; x["v"] += b["v"]
        else: b4.append(dict(b, t=k))
    if b4 and b4[-1]["t"] + 14400000 > b1[-1]["t"] + 3600000: b4 = b4[:-1]   # bara 4h incompleta
    return b1, b4, d["f"]


def mihai(b1, atr1, fund, e, d, org, tp, cap, mode, pl, ph):
    h = abs(tp - org); levels = [(tp - d * r * h, w) for r, w in LAD]; left = list(levels); stop = org - d * 0.1 * atr1[e - 1]
    fills = []; half = None; trail = hh = None; exits = None; why = None; m = e
    while m < len(b1):
        b = b1[m]
        if half is None:
            if not fills and m > cap: why = "ANULAT (setup nou)"; break
            if (b["h"] > tp) if d == 1 else (b["l"] < tp):
                if not fills: why = "RATAT (TP fara umplere)"; break
                half = (tp, b["t"] + 3600000, "maker"); hh = tp; tpm = m; m += 1; continue
            for lv in list(left):
                f = engine.entry_fill(d, b, lv[0])
                if f is not None: fills.append((m, f[0], f[1], lv[1])); left.remove(lv)
            if fills and ((b["l"] <= stop) if d == 1 else (b["h"] >= stop)): why = "STOP"; exits = [(stop, b["t"] + 3600000, "taker", 1.0)]; break
            if (b["c"] < org) if d == 1 else (b["c"] > org):
                if fills and m + 1 < len(b1): why = "INVALID"; exits = [(b1[m + 1]["o"], b1[m + 1]["t"], "taker", 1.0)]
                else: why = "MORT (inchidere dincolo de origine)"
                break
            m += 1; continue
        avg = sum(w * p for (_, p, _, w) in fills) / sum(w for (_, _, _, w) in fills)

        def cand(j):
            if mode == "b": return hh - d * 2 * atr1[j]
            if mode == "c": return hh * (1 - d * 0.03)
            if mode == "d": return hh - 0.382 * (hh - tp)
            q = [pv for pv in (pl if d == 1 else ph) if pv["index"] > tpm and pv["confirm_index"] <= j]
            return q[-1]["price"] if q else None
        if trail is None:
            c0 = cand(m - 1); trail = avg if c0 is None else (max(avg, c0) if d == 1 else min(avg, c0))
        if (b["l"] <= trail) if d == 1 else (b["h"] >= trail):
            px = min(b["o"], trail) if d == 1 else max(b["o"], trail); why = "TP1+TRAIL"; exits = [half, (px, b["t"] + 3600000, "taker", 0.5)]; exits[0] = (half[0], half[1], "maker", 0.5); break
        hh = max(hh, b["h"]) if d == 1 else min(hh, b["l"]); c1 = cand(m)
        if c1 is not None: trail = max(trail, c1) if d == 1 else min(trail, c1)
        m += 1
    if not fills: return {"r": None, "why": why or "fara umplere inca"}
    if exits is None:   # inca deschis: marcat la ultimul close
        last = b1[-1]; exits = ([(half[0], half[1], "maker", 0.5), (last["c"], last["t"] + 3600000, "taker", 0.5)] if half else [(last["c"], last["t"] + 3600000, "taker", 1.0)])
        why = "DESCHIS (marcat la piata)" + (" dupa TP1" if half else "")
    num = 0.0
    for (fm, ep, kind, w) in fills:
        risk = abs(ep - stop); sl = risk / ep; fee_in, slip_in = (engine.MAKER_FEE, 0.0) if kind == "maker" else (engine.FEE, engine.SLIP); net = 0.0
        for (px, xt, xk, part) in exits:
            fee_out, slip_out = (engine.MAKER_FEE, 0.0) if xk == "maker" else (engine.FEE, engine.SLIP)
            fr, _ = engine.s3.funding_r(d, b1[fm]["t"], xt, fund, sl)
            net += part * (d * (px - ep) / risk - (fee_in + fee_out) / sl - (slip_in + slip_out) / sl + fr)
        num += w * risk * net
    return {"r": num / money.allocated_risk(levels, stop), "why": why, "fills": len(fills)}


rows = []; hyp = H.BY_ID_LOT6["DCA-1H"]
for sym in playbooks.DCA1HX_SYMBOLS:
    b1, b4, fund = bars(sym); atr1 = features.atr(b1, 14); piv = features.confirmed_pivots(b1, 2)
    pl = [p for p in piv if p["kind"] == "low"]; ph = [p for p in piv if p["kind"] == "high"]
    log, trades = engine.process(sym, b1, fund, hyp, START, None, ctx_bars=b4)
    armed = [r for r in log if not r["reasons"] or r["traded"] or all(not x.startswith("filter:setup") for x in r["reasons"])]
    armed = [r for r in log if r["info"].get("ladder")]
    byts = {t.get("sig_ts"): t for t in trades}; ti = {b["t"]: i for i, b in enumerate(b1)}
    for k, r in enumerate(armed):
        i = ti[r["t"]]; e = i + 1; nxt = armed[k + 1]["t"] if k + 1 < len(armed) else None; cap = ti[nxt] if nxt else len(b1) - 1
        t = byts.get(r["t"]); lane = None if t is None else {"r": t["r_net"], "why": t["exit_reason"] + (" (deschis, marcat)" if t["period_end"] else ""), "porti": r["reasons"]}
        rec = {"sym": sym, "t": dt.datetime.fromtimestamp(r["t"] / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M"), "dir": "long" if r["dir"] == 1 else "short",
               "lane": lane, "porti_lane": r["reasons"]}
        for mode in "abcd":
            rec["mihai_" + mode] = mihai(b1, atr1, fund, e, r["dir"], r["info"]["leg_origin"], r["info"]["leg_extreme"], cap, mode, pl, ph) if e < len(b1) else {"r": None, "why": "fara bare"}
        rows.append(rec)
json.dump(rows, open(os.path.join(HERE, f"verificare_dca1hx_mss{SUF}.json"), "w"), indent=1)
f = lambda x: "—" if x is None or x.get("r") is None else f"{x['r']:+.2f}"
print(f"setup-uri armate (reconstruite) de la 15 dec.: {len(rows)}; date pana la {dt.datetime.fromtimestamp(b1[-1]['t']/1000, dt.timezone.utc):%Y-%m-%d %H:%M} UTC")
for r in rows:
    print(f"{r['sym']:<13} {r['t']} {r['dir']:<5} lane {f(r['lane']):>6} ({(r['lane'] or {}).get('why','fara umplere/blocat ' + ','.join(r['porti_lane']))}) | "
          + " ".join(f"{m}:{f(r['mihai_'+m]):>6}" for m in "abcd") + f"  [{r['mihai_b'].get('why')}]")
tot = lambda key: [r[key]["r"] for r in rows if r[key] and r[key].get("r") is not None]
L = tot("lane"); print(f"TOTAL lane: {len(L)} tranz., suma {sum(L):+.2f}, medie {sum(L)/max(1,len(L)):+.3f}")
for m in "abcd":
    M = tot("mihai_" + m); print(f"TOTAL Mihai trailing {m}: {len(M)} tranz., suma {sum(M):+.2f}, medie {sum(M)/max(1,len(M)):+.3f}")
