"""GR3 = copia lotgr.py cu timeframe-ul coborat o treapta: context 1h, executie 15m (constante de timp inlocuite). Lot GR (31 dec. 2026): strategia MSS a lui Mihai, scrisa dupa exemplul ONDO. Context 4h, executie 1h. Reguli fixate in
preinregistrare-lotGR.md, inainte de MDE:
 (1) Sweep: o bara 4h coboara sub ultimul pivot low 4h confirmat (k=3) care e si minimul ultimelor 30 de bare 4h (extrem evident);
     oglinda pentru high. Setup-ul e in sens OPUS sweep-ului (sweep low -> long).
 (2) Displacement contra sweep-ului: o bara 4h de la sweep incoace cu corpul >= 1,0 x ATR14(4h) in sensul setup-ului, si un FVG
     (l[j] > h[j-2] la long) format dupa sweep si inca neumplut la MSS.
 (3) MSS: inchidere 4h dincolo de swing-ul care a dus pretul in sweep (ultimul pivot high 4h confirmat format inainte de sweep),
     in max. 12 bare 4h de la sweep; fara displacement + FVG nu e MSS.
 (4) Picior = extremul sweep-ului (minimul de la sweep la MSS) -> extremul displacement-ului (maximul de la sweep la MSS); Fib pe el.
 (5) Activare la 0,5: inainte de atingerea lui 0,5 nimic (piciorul se extinde cu extremele noi); de la 0,5 setup activ, scara in
     3 runde: 30% la 0,618, 30% la 0,786, 40% la 0,886 (precizarile lui Mihai). (6) Stop = originea - 0,1 x ATR14(1h); inchidere 1h
     dincolo de origine = idee moarta (iesire la open-ul urmator). (7) TP in doua parti: jumatate la extremul piciorului, restul cu
     trailing stop (vezi simulate).
 Executie pe 1h dupa inchiderea barei 4h de MSS. Pana la prima umplere piciorul se extinde: un extrem nou redeseneaza Fib-ul
 (nivelurile si tinta), iar pe bara care face extremul nu se umple nimic; dupa prima umplere nivelurile si tinta sunt inghetate. Un setup nou anuleaza scara neumpluta; cat timp exista umpleri, setup-urile noi se ignora.
 Costuri si bani = conventiile motorului scannerului (engine.resolve_ladder): umpleri maker 0,02%, iesire TP maker, stop/invalidare
 taker 0,05% + slippage, funding real, rezultat in BANI pe riscul total alocat (money.allocated_risk); slippage suplimentar dupa
 lichiditate la iesirile taker.
 Variante: A complet; B fara 0,886 (50% / 50% la 0,618 / 0,786); C = A + FVG-ul de displacement suprapus cu OTE (0,618-0,786 din picior); D = A + sweep-ul facut
 de o bara 1h care se deschide in killzone (07-10 sau 12-15 UTC)."""
import os, sys, gzip, json, bisect
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO)
import journal2  # noqa  (doar import: rupe importul circular engine <-> journal2)
import features  # noqa
from backtests.search import engine, hypotheses as H  # noqa
from backtests import money  # noqa
CACHE = os.path.join(REPO, "backtests", "perp_univ", ".cache")
KZ = {7, 8, 9, 12, 13, 14}; EVIDENT = 30; WIN = 12; DISP_X = 1.0
SLIP = [(200e6, 0.0002), (50e6, 0.0005), (10e6, 0.0010), (0, 0.0020)]; MIN_LIQ = 10e6
LADDERS = {"A": ((0.618, 1), (0.786, 2), (0.886, 3)), "B": ((0.618, 1), (0.786, 2))}


def slip_for(liq):
    for thr, s in SLIP:
        if liq >= thr: return s


def load(sym):
    """GR3: bare de executie 15m (din k5 agregat), context 1h; acelasi format ca lotgr.load (b1 = 15m, b4 = 1h)."""
    p = os.path.join(CACHE, f"k5_{sym}.json.gz")
    if not os.path.exists(p): return None
    with gzip.open(p, "rt") as f: rows = json.load(f)
    b1 = []
    for r in rows:
        k = r[0] - r[0] % 900000
        if b1 and b1[-1]["t"] == k:
            x = b1[-1]; x["h"] = max(x["h"], r[2]); x["l"] = min(x["l"], r[3]); x["c"] = r[4]; x["qv"] += r[5]
        else: b1.append({"t": k, "o": r[1], "h": r[2], "l": r[3], "c": r[4], "qv": r[5]})
    fp = os.path.join(CACHE, f"f_{sym}.json.gz"); fund = []
    if os.path.exists(fp):
        with gzip.open(fp, "rt") as f: fund = [{"settleTime": a, "fundingRate": b} for a, b in json.load(f)]
    b4 = []
    for b in b1:
        k = b["t"] - b["t"] % 3600000
        if b4 and b4[-1]["t"] == k:
            x = b4[-1]; x["h"] = max(x["h"], b["h"]); x["l"] = min(x["l"], b["l"]); x["c"] = b["c"]; x["n1"].append(b)
        else:
            b4.append({"t": k, "o": b["o"], "h": b["h"], "l": b["l"], "c": b["c"], "n1": [b]})
    dv = {}
    for b in b1: dv[b["t"] // 86400000] = dv.get(b["t"] // 86400000, 0.0) + b["qv"]
    return b1, b4, fund, dv


def liq_at(dv, dk, t):
    j = bisect.bisect_left(dk, t // 86400000); prev = [dv[x] for x in dk[max(0, j - 30):j]]
    return sorted(prev)[len(prev) // 2] if len(prev) >= 20 else None


def setups(b4):
    """Evenimentele MSS pe 4h: dict cu i (indexul barei 4h de MSS), d, origin, extreme, fvg, kz (sweep in killzone)."""
    atr = features.atr(b4, 14); piv = features.confirmed_pivots(b4, 3)
    by = {"high": [], "low": []}
    for pv in piv: by[pv["kind"]].append(pv)
    ptr = {"high": 0, "low": 0}; known = {"high": [], "low": []}; out = []; st = None
    for i in range(len(b4)):
        b = b4[i]
        if atr[i] is not None and i > EVIDENT:
            # (1) sweep la un extrem evident (pivotii cunoscuti INAINTE de bara i)
            for d, kd, opp in ((1, "low", "high"), (-1, "high", "low")):
                P = known[kd][-1] if known[kd] else None
                if P is None: continue
                win = b4[i - EVIDENT:i]
                evident = (P["price"] <= min(x["l"] for x in win)) if d == 1 else (P["price"] >= max(x["h"] for x in win))
                took = (b["l"] < P["price"]) if d == 1 else (b["h"] > P["price"])
                sw = [pv for pv in known[opp] if pv["index"] < i]
                if evident and took and sw:
                    h1 = min(b["n1"], key=lambda x: x["l"]) if d == 1 else max(b["n1"], key=lambda x: x["h"])
                    st = {"d": d, "si": i, "origin": b["l"] if d == 1 else b["h"], "ext": b["h"] if d == 1 else b["l"], "swing": sw[-1]["price"],
                          "disp": False, "fvgs": [], "kz": (h1["t"] // 3600000) % 24 in KZ}
            if st is not None and st["si"] < i or (st is not None and st["si"] == i):
                d = st["d"]
                if i - st["si"] > WIN: st = None
                else:
                    if i > st["si"]:
                        st["origin"] = min(st["origin"], b["l"]) if d == 1 else max(st["origin"], b["h"])
                        st["ext"] = max(st["ext"], b["h"]) if d == 1 else min(st["ext"], b["l"])
                    if d * (b["c"] - b["o"]) >= DISP_X * atr[i]: st["disp"] = True
                    if i - 2 >= st["si"] and ((b["l"] > b4[i - 2]["h"]) if d == 1 else (b["h"] < b4[i - 2]["l"])):
                        st["fvgs"].append((b4[i - 2]["h"], b["l"]) if d == 1 else (b["h"], b4[i - 2]["l"]))
                    # FVG ramas: neumplut complet de barele de dupa formare
                    st["fvgs"] = [z for z in st["fvgs"] if ((b["l"] > z[0]) if d == 1 else (b["h"] < z[1]))]
                    if i > st["si"] and ((b["c"] > st["swing"]) if d == 1 else (b["c"] < st["swing"])):
                        if st["disp"] and st["fvgs"]:
                            out.append({"i": i, "t_close": b["t"] + 3600000, "d": d, "origin": st["origin"], "extreme": st["ext"],
                                        "fvg": st["fvgs"][-1], "kz": st["kz"]})
                        st = None
        for kd in ("high", "low"):
            L = by[kd]
            while ptr[kd] < len(L) and L[ptr[kd]]["confirm_index"] <= i:
                known[kd].append(L[ptr[kd]]); ptr[kd] += 1
    return out


def keep(ev, var):
    if var == "C":
        d = ev["d"]; h = abs(ev["extreme"] - ev["origin"]); lo, hi = sorted((ev["extreme"] - d * 0.786 * h, ev["extreme"] - d * 0.618 * h))
        z = ev["fvg"]; return max(lo, z[0]) < min(hi, z[1])
    if var == "D": return ev["kz"]
    return True


def simulate(b1, b4, fund, dv, var, trail_mode="b"):
    """Executie 1h (precizarile lui Mihai, 31 dec.): pana la atingerea lui 0,5 piciorul se extinde cu fiecare extrem nou si nu exista
    ordine; la prima atingere a lui 0,5 setup-ul devine activ, nivelurile se ingheata si ordinele limit se plaseaza (umpleri de la
    bara urmatoare). Ponderi 30% / 30% / 40% la 0,618 / 0,786 / 0,886 (B: 50% / 50% la 0,618 / 0,786). TP in doua parti: la extremul
    piciorului se inchide jumatate (maker) si se anuleaza nivelurile neumplute; restul merge cu trailing stop, niciodata sub intrarea
    medie, actualizat doar in favoare la inchiderea fiecarei bare 1h, executat taker la atingere. Moduri (cererea lui Mihai):
      a = sub ultimul swing 1h: ultimul pivot low 1h confirmat (k=2) format dupa TP;
      b = cel mai mare maxim de dupa TP - 2 x ATR14(1h);
      c = cel mai mare maxim de dupa TP x (1 - 3%);
      d = Fib 0,382 al miscarii de dupa TP: maxim - 0,382 x (maxim - nivelul TP)."""
    dk = sorted(dv); atr1 = features.atr(b1, 14); pl = [pv for pv in features.confirmed_pivots(b1, 2) if pv["kind"] == ("low")]
    ph = [pv for pv in features.confirmed_pivots(b1, 2) if pv["kind"] == "high"]; t1 = [b["t"] for b in b1]; evs = [e for e in setups(b4) if keep(e, var)]
    lad = ((0.618, 0.5), (0.786, 0.5)) if var == "B" else ((0.618, 0.3), (0.786, 0.3), (0.886, 0.4))
    trades = []; busy_until = -1; k = 0
    while k < len(evs):
        ev = evs[k]; e = bisect.bisect_left(t1, ev["t_close"])
        if e >= len(b1) or ev["t_close"] < busy_until or atr1[e - 1] is None: k += 1; continue
        d = ev["d"]; org = ev["origin"]; tp = ev["extreme"]; stop = org - d * 0.1 * atr1[e - 1]
        nxt_t = evs[k + 1]["t_close"] if k + 1 < len(evs) else None
        active = False; levels = left = None; fills = []; reason = None; m = e; half = None; trail = hh = None; exits = []
        while m < len(b1):
            b = b1[m]
            if not fills and nxt_t is not None and b["t"] >= nxt_t: reason = "REPLACED"; break
            if half is None:
                if not active:
                    if (b["c"] < org) if d == 1 else (b["c"] > org): reason = "DEAD"; break
                    if (b["h"] > tp) if d == 1 else (b["l"] < tp): tp = b["h"] if d == 1 else b["l"]
                    h = abs(tp - org)
                    if (b["l"] <= tp - d * 0.5 * h) if d == 1 else (b["h"] >= tp - d * 0.5 * h):
                        active = True; levels = [(tp - d * r * h, w) for r, w in lad]; left = list(levels)
                    m += 1; continue
                if (b["h"] > tp) if d == 1 else (b["l"] < tp):
                    if not fills: reason = "MISSED"; break
                    half = (tp, b["t"] + 900000, "maker"); left = []; hh = tp; trail = None; tpm = m; m += 1; continue
                for lv in list(left):
                    f = engine.entry_fill(d, b, lv[0])
                    if f is not None: fills.append((m, f[0], f[1], lv[1])); left.remove(lv)
                if fills and ((b["l"] <= stop) if d == 1 else (b["h"] >= stop)):
                    reason = "STOP"; exits = [(stop, b["t"] + 900000, "taker", 1.0)]; break
                if (b["c"] < org) if d == 1 else (b["c"] > org):
                    if fills and m + 1 < len(b1): reason = "INVALID"; exits = [(b1[m + 1]["o"], b1[m + 1]["t"], "taker", 1.0)]
                    else: reason = "DEAD"
                    break
                m += 1; continue
            # dupa TP1: trailing pe jumatatea ramasa
            avg = sum(w * p for (_, p, _, w) in fills) / sum(w for (_, _, _, w) in fills)
            def cand(j):
                if trail_mode == "b": return hh - d * 2 * atr1[j]
                if trail_mode == "c": return hh * (1 - d * 0.03)
                if trail_mode == "d": return hh - 0.382 * (hh - tp)
                P = ph if d == -1 else pl; q = [pv for pv in P if pv["index"] > tpm and pv["confirm_index"] <= j]
                return q[-1]["price"] if q else None
            if trail is None:
                c0 = cand(m - 1); trail = avg if c0 is None else (max(avg, c0) if d == 1 else min(avg, c0))
            if (b["l"] <= trail) if d == 1 else (b["h"] >= trail):
                px = min(b["o"], trail) if d == 1 else max(b["o"], trail)
                reason = "TP+TRAIL"; exits = [(half[0], half[1], "maker", 0.5), (px, b["t"] + 900000, "taker", 0.5)]; break
            hh = max(hh, b["h"]) if d == 1 else min(hh, b["l"])
            c1 = cand(m)
            if c1 is not None: trail = max(trail, c1) if d == 1 else min(trail, c1)
            m += 1
        if not fills or not exits:
            if reason == "DEAD": busy_until = max(busy_until, b1[min(m, len(b1) - 1)]["t"])
            k += 1; continue
        lq = liq_at(dv, dk, b1[fills[0][0]]["t"])
        if lq is None or lq < MIN_LIQ: busy_until = exits[-1][1]; k += 1; continue
        extra = slip_for(lq) - engine.SLIP
        num = den = gnum = 0.0
        for (fm, ep, kind, w) in fills:
            risk = abs(ep - stop); sl = risk / ep
            fee_in, slip_in = (engine.MAKER_FEE, 0.0) if kind == "maker" else (engine.FEE, engine.SLIP)
            net = g = 0.0
            for (px, xt, xk, part) in exits:
                fee_out, slip_out = (engine.MAKER_FEE, 0.0) if xk == "maker" else (engine.FEE, engine.SLIP + extra)
                gi = d * (px - ep) / risk; fr, _ = engine.s3.funding_r(d, b1[fm]["t"], xt, fund, sl)
                g += part * gi; net += part * (gi - (fee_in + fee_out) / sl - (slip_in + slip_out) / sl + fr)
            num += w * risk * net; gnum += w * risk * g; den += w * risk
        alloc = money.allocated_risk(levels, stop)
        trades.append({"t": b1[fills[0][0]]["t"], "d": d, "r": num / alloc, "r_gross": gnum / alloc, "fill": den / alloc, "why": reason, "n_fills": len(fills), "liq": lq})
        busy_until = exits[-1][1]; k += 1
    return trades
