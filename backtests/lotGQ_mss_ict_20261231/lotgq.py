"""Lot GQ (31 dec. 2026, cererea lui Mihai): MSS "corect" ICT 2022 contra varianta actuala a scannerului (DCA-1H).
Universul nevazut la dezvoltarea scannerului: perpetuele A din perp_univ (cache k5, bare de 5m agregate in 15m/1h/4h),
FARA cele 12 simboluri SEARCH pe care s-a construit DCA-1H. Motorul de executie e cel al scannerului (backtests.search.engine,
neschimbat: umpleri limit, costuri maker/taker, funding, BANI pe riscul total alocat). Reguli: preinregistrare-lotGQ.md.

REF  = DCA-1H exact (copia cautata a lui signals.mss_retrace, paritate verificata cu originalul). Descriptiv, nenumarat.
A    = DCA-1H + displacement la MSS: corpul barei de MSS >= 1,0 x ATR14(1h), in sensul piciorului, SI un FVG in sensul
       piciorului format de ultimele doua triplete de bare (l[i] > h[i-2] sau l[i-1] > h[i-3] pentru long). Scara neschimbata.
C    = A + sweep de lichiditate + killzone: extremul retragerii a luat un pivot 1h confirmat (k=2) de pe partea retragerii,
       format in ultimele 48 de bare inainte de extrem; bara de MSS se deschide in killzone (07-10 sau 12-15 UTC). Scara neschimbata.
B15/B1H = model ICT 2022 complet pe 15m / 1h (vezi ict2022)."""
import os, sys, gzip, json, bisect
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
import journal2  # noqa  (doar import, ca in backtest_calendar: rupe importul circular engine<->journal2)
import features  # noqa
from backtests.search import signals, engine, hypotheses as H  # noqa
CACHE5 = os.path.join(REPO, "backtests", "perp_univ", ".cache")
KZ_HOURS = {7, 8, 9, 12, 13, 14}; DISP_X = 1.0; SWEEP_LB = 48
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]; MIN_LIQ = 10e6


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def agg(rows, step):
    out = []; cur = None
    for r in rows:
        k = r[0] - r[0] % step
        if cur is None or cur["t"] != k:
            if cur: out.append(cur)
            cur = {"t": k, "o": r[1], "h": r[2], "l": r[3], "c": r[4], "v": r[5], "tb": r[6] if len(r) > 6 else 0.0}
        else:
            cur["h"] = max(cur["h"], r[2]); cur["l"] = min(cur["l"], r[3]); cur["c"] = r[4]; cur["v"] += r[5]
            cur["tb"] += r[6] if len(r) > 6 else 0.0
    if cur: out.append(cur)
    return out


def load(sym):
    p = os.path.join(CACHE5, f"k5_{sym}.json.gz")
    if not os.path.exists(p): return None
    with gzip.open(p, "rt") as f: rows = json.load(f)
    fp = os.path.join(CACHE5, f"f_{sym}.json.gz"); fund = []
    if os.path.exists(fp):
        with gzip.open(fp, "rt") as f: fund = [{"settleTime": a, "fundingRate": b} for a, b in json.load(f)]
    dv = {}
    for r in rows: dv[r[0] // 86400000] = dv.get(r[0] // 86400000, 0.0) + r[5]  # corectat 31 dec.: coloana 5 din k5 e deja volum in $ (versiunea 1 inmultea cu pretul)
    return rows, fund, dv


def liq_at(dv, dk, t):
    j = bisect.bisect_left(dk, t // 86400000); prev = [dv[x] for x in dk[max(0, j - 30):j]]
    return sorted(prev)[len(prev) // 2] if len(prev) >= 20 else None


def _fvg(bars, i, d):
    ok = lambda a, c: (bars[c]["l"] > bars[a]["h"]) if d == 1 else (bars[c]["h"] < bars[a]["l"])
    return (i >= 2 and ok(i - 2, i)) or (i >= 3 and ok(i - 3, i - 1))


def _hour(t): return (t // 3600000) % 24


def mss_filtered(bars, p, ctx):
    """Copie a lui signals.mss_retrace (mod ladder786) cu cautarea pivotilor O(1) (aceleasi rezultate) + filtrele lotului:
    p['disp'] (A), p['sweep'], p['kz'] (C). Fara filtre = DCA-1H exact."""
    bars_ctx = ctx["ctx_bars"]; atr = features.atr(bars, 14); atr_ctx = features.atr(bars_ctx, 14)
    legs = signals._legs(bars_ctx, p["pivot_k_ctx"], p["min_leg_atr"], atr_ctx)
    piv = features.confirmed_pivots(bars, p["pivot_k_trig"]); step = ctx["step"]
    by_conf = {"high": [], "low": []}
    for pv in piv: by_conf[pv["kind"]].append(pv)
    ptr = {"high": 0, "low": 0}; last = {"high": None, "low": None}; lows_hist = {"high": [], "low": []}
    ts = [b["t"] for b in bars]; events = []; setup = None; li = 0

    def close_setup(i, reason):
        nonlocal setup
        if setup is not None:
            leg = setup["leg"]
            events.append(signals._ev(i, bars, leg["dir"], atr, [reason], {"leg_origin": leg["origin"], "leg_extreme": leg["extreme"], "touched": setup["touched"]}))
            setup = None

    for i in range(len(bars)):
        for kd in ("high", "low"):
            L = by_conf[kd]
            while ptr[kd] < len(L) and L[ptr[kd]]["confirm_index"] <= i:
                last[kd] = L[ptr[kd]]; lows_hist[kd].append(L[ptr[kd]]); ptr[kd] += 1
        if i < p["min_idx"] or atr[i] is None: continue
        bar_close_t = bars[i]["t"] + step
        while li < len(legs) and legs[li]["available_from"] <= bar_close_t:
            if setup is not None and legs[li]["extreme_t"] > setup["leg"]["extreme_t"]:
                close_setup(i, "setup_superseded")
            if setup is None:
                leg = legs[li]; setup = {"leg": leg, "touched": False, "retr_extreme": None, "retr_idx": None, "deadline_idx": i + p["expiry_bars"]}
                d0 = leg["dir"]; zone0 = leg["extreme"] - d0 * p["retrace"] * abs(leg["extreme"] - leg["origin"])
                for j in range(bisect.bisect_left(ts, leg["extreme_t"]), i + 1):
                    ext = bars[j]["l"] if d0 == 1 else bars[j]["h"]
                    if setup["retr_extreme"] is None or (ext < setup["retr_extreme"] if d0 == 1 else ext > setup["retr_extreme"]):
                        setup["retr_extreme"], setup["retr_idx"] = ext, j
                    if (bars[j]["l"] <= zone0) if d0 == 1 else (bars[j]["h"] >= zone0): setup["touched"] = True
            li += 1
        if setup is None: continue
        leg, d = setup["leg"], setup["leg"]["dir"]; height = abs(leg["extreme"] - leg["origin"]); zone = leg["extreme"] - d * p["retrace"] * height
        if (bars[i]["c"] < leg["origin"]) if d == 1 else (bars[i]["c"] > leg["origin"]):
            close_setup(i, "setup_invalid"); continue
        if i > setup["deadline_idx"]:
            close_setup(i, "setup_expired"); continue
        if bars[i]["t"] >= leg["extreme_t"]:
            ext = bars[i]["l"] if d == 1 else bars[i]["h"]
            if setup["retr_extreme"] is None or (ext < setup["retr_extreme"] if d == 1 else ext > setup["retr_extreme"]):
                setup["retr_extreme"], setup["retr_idx"] = ext, i
            if not setup["touched"] and ((bars[i]["l"] <= zone) if d == 1 else (bars[i]["h"] >= zone)): setup["touched"] = True
        if not setup["touched"] or setup["retr_idx"] is None: continue
        sw = last["high" if d == 1 else "low"]
        if sw is None or sw["index"] <= setup["retr_idx"]: continue
        swing = sw["price"]
        if not ((bars[i]["c"] > swing) if d == 1 else (bars[i]["c"] < swing)): continue
        if p.get("disp"):
            body = d * (bars[i]["c"] - bars[i]["o"])
            if body < DISP_X * atr[i] or not _fvg(bars, i, d): continue
        if p.get("kz") and _hour(bars[i]["t"]) not in KZ_HOURS: continue
        if p.get("sweep"):
            r = setup["retr_idx"]; kd = "low" if d == 1 else "high"
            took = any(pv["confirm_index"] < r and pv["index"] >= r - SWEEP_LB and ((setup["retr_extreme"] < pv["price"]) if d == 1 else (setup["retr_extreme"] > pv["price"]))
                       for pv in reversed(lows_hist[kd][-60:]))
            if not took: continue
        ladder = [(leg["extreme"] - d * rr * height, w) for rr, w in signals.LADDER_DCA1H]
        stop_px = leg["origin"] - d * p["stop_buf_atr"] * atr[i]
        events.append(signals._ev(i, bars, d, atr, [], {"leg_origin": leg["origin"], "leg_extreme": leg["extreme"], "zone": zone, "ladder": ladder,
                                                         "retr_extreme": setup["retr_extreme"], "mss_swing": swing}, stop_px=stop_px, tp_px=leg["extreme"], ladder=ladder))
        setup = None
    return events, None


def ict2022(bars, p, ctx):
    """Model ICT 2022 complet: bias = sensul ultimului picior 4h confirmat (aceeasi definitie ca scannerul); sweep in killzone
    (bara cu deschidere 07-10 / 12-15 UTC trece dincolo de ultimul pivot confirmat k=2 de pe partea opusa bias-ului); in
    urmatoarele `win` bare, MSS cu displacement (close dincolo de ultimul pivot confirmat de pe partea bias-ului format inainte
    de sweep, corp >= 1,0xATR14, FVG in sens format dupa sweep). Fib pe piciorul de displacement (extremul sweep-ului -> extremul
    de la sweep la MSS); OTE = 0,62-0,79; intrare limit la marginea dinspre pret a suprapunerii FVG∩OTE (fara suprapunere -> nu);
    stop = extremul sweep-ului -/+ 0,1xATR14; tinta = lichiditatea opusa: ultimul pivot confirmat de pe partea bias-ului,
    format inainte de sweep (max. 200 de bare), dincolo de extremul displacement-ului; fara un astfel de pivot -> fara tranzactie.
    Limita valabila `limit_bars` bare."""
    bars_ctx = ctx["ctx_bars"]; atr = features.atr(bars, 14); atr_ctx = features.atr(bars_ctx, 14)
    legs = signals._legs(bars_ctx, 3, 1.0, atr_ctx); piv = features.confirmed_pivots(bars, 2); step = ctx["step"]
    by_conf = {"high": [], "low": []}
    for pv in piv: by_conf[pv["kind"]].append(pv)
    ptr = {"high": 0, "low": 0}; hist = {"high": [], "low": []}; li = 0; bias = 0; sweep = None; events = []
    for i in range(len(bars)):
        for kd in ("high", "low"):
            L = by_conf[kd]
            while ptr[kd] < len(L) and L[ptr[kd]]["confirm_index"] <= i:
                hist[kd].append(L[ptr[kd]]); ptr[kd] += 1
        while li < len(legs) and legs[li]["available_from"] <= bars[i]["t"] + step:
            bias = legs[li]["dir"]; li += 1; sweep = None
        if i < p["min_idx"] or atr[i] is None or bias == 0: continue
        d = bias; b = bars[i]
        if sweep is not None:
            if i - sweep["i"] > p["win"]: sweep = None
            else:
                sweep["ext"] = min(sweep["ext"], b["l"]) if d == 1 else max(sweep["ext"], b["h"])
                sweep["dext"] = max(sweep["dext"], b["h"]) if d == 1 else min(sweep["dext"], b["l"])
        if sweep is None:
            opp = hist["low" if d == 1 else "high"]
            if _hour(b["t"]) in KZ_HOURS and opp and ((b["l"] < opp[-1]["price"]) if d == 1 else (b["h"] > opp[-1]["price"])):
                same = [pv for pv in hist["high" if d == 1 else "low"][-50:] if pv["index"] < i]
                if same:
                    sweep = {"i": i, "ext": b["l"] if d == 1 else b["h"], "dext": b["h"] if d == 1 else b["l"], "swing": same[-1]["price"],
                             "pre": [pv for pv in hist["high" if d == 1 else "low"][-50:] if i - 200 <= pv["index"] < i]}
            continue
        if not ((b["c"] > sweep["swing"]) if d == 1 else (b["c"] < sweep["swing"])): continue
        body = d * (b["c"] - b["o"])
        fv = None
        for j in range(i, sweep["i"] + 1, -1):
            if j >= 2 and ((bars[j]["l"] > bars[j - 2]["h"]) if d == 1 else (bars[j]["h"] < bars[j - 2]["l"])):
                fv = (bars[j - 2]["h"], bars[j]["l"]) if d == 1 else (bars[j]["h"], bars[j - 2]["l"]); break
        if body < DISP_X * atr[i] or fv is None:
            continue
        lo, hi = (sweep["ext"], sweep["dext"]) if d == 1 else (sweep["dext"], sweep["ext"]); h = hi - lo
        ote = (hi - 0.79 * h, hi - 0.62 * h) if d == 1 else (lo + 0.62 * h, lo + 0.79 * h)
        a, c = max(fv[0], ote[0]), min(fv[1], ote[1])
        sweep_ext = sweep["ext"]; pre = sweep["pre"]; sweep = None
        if a >= c:
            events.append(signals._ev(i, bars, d, atr, ["no_fvg_ote_overlap"], {})); continue
        tg = [pv["price"] for pv in pre if ((pv["price"] > hi) if d == 1 else (pv["price"] < lo))]
        if not tg:
            events.append(signals._ev(i, bars, d, atr, ["no_target"], {})); continue
        entry = c if d == 1 else a; stop = sweep_ext - d * 0.1 * atr[i]; tp = tg[-1]
        events.append(signals._ev(i, bars, d, atr, [], {"sweep_ext": sweep_ext, "ote": ote, "fvg": fv}, stop_px=stop, tp_px=tp,
                                  limit_px=entry, limit_bars=p["limit_bars"]))
    return events, None


signals.BUILDERS["gq_mss"] = mss_filtered; signals.BUILDERS["gq_ict"] = ict2022


def hyp(hid):
    base = dict(H.BY_ID_LOT6["DCA-1H"]); base = json.loads(json.dumps(base)); base["id"] = hid
    if hid in ("REF", "A", "C"):
        base["signal"] = "gq_mss"; base["params"]["disp"] = hid in ("A", "C"); base["params"]["sweep"] = base["params"]["kz"] = hid == "C"
        return base
    tf = "15m" if hid == "B15" else "1h"
    return H._h(hid, f"ICT 2022 {tf}", "smc_mss", tf, "gq_ict", {"min_idx": 300, "win": 12, "limit_bars": 48}, stop_mult=0.0, max_bars=0,
                cost_model="maker", ctx_tf="4h", prior_sl_pct=0.006 if tf == "15m" else 0.008, mechanism="", rules="")
