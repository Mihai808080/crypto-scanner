"""Detector PB2 (trend continuation SMC) — cauzal, doar bare închise.

Toate regulile sunt cele din docs/briefs/PB2-backtest.md §3. Interpretările
alese acolo unde brief-ul lasă loc (scrise aici, înainte de rezultate):

- Impuls: ultimul pivot extrem confirmat (high pentru long) care îl depășește
  pe cel curent (higher high); originea = ultimul pivot opus confirmat
  dinaintea lui. Lower-high-urile din pullback NU redefinesc impulsul.
- Pullback valid la bara i (se măsoară doar pe barele H.index+1..i-1):
  low-ul pullback-ului atinge nivelul Fib 0,618 SAU atinge EMA21(M15), și
  nicio închidere M15 nu coboară sub nivelul Fib 0,786 (invalidarea zonei).
- BOS = close M15 > H (extremul impulsului); CHoCH = close M15 > ultimul
  pivot high confirmat din pullback (lower high), sub H. Eticheta BOS are
  prioritate. Un singur semnal per impuls (primul trigger după pullback).
- Fiecare funcție depinde doar de barele <= i: pivoturile se filtrează
  după confirm_index <= i (confirmed_pivots pe serie completă = pe serie
  trunchiată, la indicii comuni — verificat în teste).

Toate calculele pe direcția d sunt făcute în „spațiu oglindit” (p' = d·p),
ca scurtul să fie imaginea în oglindă a lungului, fără cod duplicat.
"""

from collections import defaultdict

import features
import regime

K_PIVOT = 3
FIB_TOUCH = 0.618
FIB_INVALID = 0.786
EMA_SPAN = 21
REGIME_WINDOW = 300  # bare 4h pe care se rulează classify_regime (cauzal, determinist)
H4_MS = 4 * 3600 * 1000


def regime_per_4h(bars4h, window=REGIME_WINDOW):
    """Regimul după fiecare bară 4h închisă (fereastra se termină la bara k)."""
    return [regime.classify_regime(bars4h[max(0, k - window + 1):k + 1])["regime"]
            for k in range(len(bars4h))]


def regime_series(bars15, bars4h, reg4=None):
    """Regimul valabil la fiecare bară M15: ultima bară 4h ÎNCHISĂ înainte
    de deschiderea barei M15 (t4 + 4h <= t15). None dacă nu există încă."""
    reg4 = reg4 if reg4 is not None else regime_per_4h(bars4h)
    out, k = [], -1
    for b in bars15:
        while k + 1 < len(bars4h) and bars4h[k + 1]["t"] + H4_MS <= b["t"]:
            k += 1
        out.append(reg4[k] if k >= 0 else None)
    return out


def cvd_window_delta(bars, i, window):
    """Delta CVD pe ultimele `window` bare M15 (≤ i) sau None dacă lipsește tb."""
    if i - window + 1 < 0:
        return None
    s = features.cvd_series(bars[i - window + 1:i + 1])
    return None if s is None else s[-1]


def detect_signals(bars, regimes, cvd_window=12, allow_choch=True, k=K_PIVOT):
    """Toate semnalele PB2 brute (ambele direcții), indiferent de porți.

    Întoarce lista sortată după (i, -dir) de dict-uri:
    {i, t, dir, kind, regime, entry_ref, inval, impulse_ext, impulse_origin,
     depth, cvd_delta, cvd_window}. Porțile (regim/CVD/cost/trade deschis)
    se aplică în sim.py, ca semnalele suprimate să rămână în jurnal.
    """
    closes = [b["c"] for b in bars]
    ema = features.ema(closes, EMA_SPAN)
    pivots = features.confirmed_pivots(bars, k)
    by_conf = defaultdict(list)
    for p in pivots:
        by_conf[p["confirm_index"]].append(p)
    out = []
    for d in (1, -1):
        out.extend(_detect_dir(bars, regimes, ema, by_conf, d, cvd_window, allow_choch, k))
    out.sort(key=lambda s: (s["i"], -s["dir"]))
    return out


def _lo(b, d):  # extrema „adversă” în spațiul oglindit (low pentru long, -high pentru short)
    return b["l"] if d == 1 else -b["h"]


def _detect_dir(bars, regimes, ema, by_conf, d, cvd_window, allow_choch, k):
    ext_kind = "high" if d == 1 else "low"
    exts, orgs = [], []
    st = None  # starea impulsului curent
    out = []

    def acc_bar(m):
        lo = _lo(bars[m], d)
        st["pb_low"] = min(st["pb_low"], lo)
        st["inv_low"] = min(st["inv_low"], lo)
        if lo <= d * ema[m]:
            st["ema_touch"] = True
        if d * bars[m]["c"] < st["p786"]:
            st["dead"] = True

    for i in range(len(bars)):
        for p in by_conf.get(i, ()):
            if p["kind"] != ext_kind:
                orgs.append(p)
        for p in by_conf.get(i, ()):
            if p["kind"] != ext_kind:
                continue
            exts.append(p)
            if st is not None and d * p["price"] <= st["H"]:
                continue  # lower-high / equal: nu e impuls nou
            origin = next((o for o in reversed(orgs) if o["index"] < p["index"]), None)
            if origin is None or d * origin["price"] >= d * p["price"]:
                st = None
                continue
            H, L = d * p["price"], d * origin["price"]
            st = {"H": H, "L": L, "h_idx": p["index"],
                  "p618": H - FIB_TOUCH * (H - L), "p786": H - FIB_INVALID * (H - L),
                  "pb_low": float("inf"), "inv_low": _lo(bars[p["index"]], d),
                  "ema_touch": False, "dead": False, "used": False}
            for m in range(p["index"] + 1, i):
                acc_bar(m)
        if st is None:
            continue
        # evaluare trigger la bara i (pullback = barele h_idx+1 .. i-1)
        if not st["dead"] and not st["used"] and i - 1 >= st["h_idx"] + 1:
            zone_ok = st["pb_low"] <= st["p618"] or st["ema_touch"]
            if zone_ok:
                c = d * bars[i]["c"]
                kind = None
                if c > st["H"]:
                    kind = "BOS"
                elif allow_choch and exts and exts[-1]["index"] > st["h_idx"] \
                        and c > d * exts[-1]["price"]:
                    kind = "CHoCH"
                if kind:
                    st["used"] = True
                    rng = st["H"] - st["L"]
                    out.append({
                        "i": i, "t": bars[i]["t"], "dir": d, "kind": kind,
                        "regime": regimes[i], "entry_ref": bars[i]["c"],
                        "inval": d * st["inv_low"],
                        "impulse_ext": d * st["H"], "impulse_origin": d * st["L"],
                        "depth": (st["H"] - st["pb_low"]) / rng if rng > 0 else None,
                        "cvd_delta": cvd_window_delta(bars, i, cvd_window),
                        "cvd_window": cvd_window,
                    })
        acc_bar(i)  # bara i intră în pullback pentru evaluările următoare
    return out
