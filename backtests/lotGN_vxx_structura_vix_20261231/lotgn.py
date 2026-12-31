"""Lot GN (2026-12-31, video Algovibes "Volatility Edge"): VXX dupa structura la termen a futures VIX, zilnic, piata originala.
Date: preturile de DECONTARE ale futures VIX de la CBOE (gratuit, fetch_vx.py). VXX real e pe Yahoo doar din ian. 2018 (seria noua),
deci se construieste indicele pe care il urmareste VXX (S&P 500 VIX Short-Term Futures, excess return): portofoliu luna 1 + luna 2,
greutatea pe luna 1 scade liniar pe perioada de rostogolire (maturitate constanta ~30 de zile), minus comisionul ETN 0,89%/an.
Validare: corelatia randamentelor zilnice cu VXX-ul real (Yahoo) pe 2018-2026.
Semnal: contango daca decontarea lunii 2 > decontarea lunii 1 (VX2 > VX1); altfel backwardation.
Executie fara privire in viitor: semnalul din decontarea zilei i-2 se tranzactioneaza la decontarea zilei i-1 si tine pana la
decontarea zilei i (o zi de intarziere; varianta "trade at settlement" pe semnalul zilei i-1 e doar descriptiva).
  H1 short VXX in contango, plat in backwardation.   H2 short VXX in contango, long VXX in backwardation.
Costuri: 3 bp pe fiecare schimbare de pozitie (|delta pozitie| x 3 bp), imprumut 4%/an pe short (VXX e scump de imprumutat),
long plateste comisionul ETN (inclus in indice). Unitate: randament zilnic net pe toate zilele (zilele plate = 0).
Poarta de putere (declarata INAINTE de calcul): MDE (Holm m=2, eroare rms/radical n; Newey-West lag 5 in rulare) <= 0,15%/zi
(aproximativ jumatate din pierderea zilnica medie documentata a VXX in contango). Reguli: preinregistrare-lotGN.md."""
import os, csv, json, math, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
VXDIR = os.path.join(HERE, "..", "perp_univ", ".cache", "lotGN", "vx")
VXXY = os.path.join(HERE, "..", "perp_univ", ".cache", "lotGN", "VXX_yahoo.json")
FEE = 0.0089; BORROW = 0.04; TCOST = 0.0003; NSHIFT = 1000


def _d(s):
    s = s.strip()
    return dt.date.fromisoformat(s) if "-" in s else dt.datetime.strptime(s, "%m/%d/%Y").date()


def contracts():
    C = []
    for f in sorted(os.listdir(VXDIR)):
        S = {}
        for r in csv.DictReader(open(os.path.join(VXDIR, f), encoding="utf-8-sig")):
            try:
                v = float(r["Settle"])
            except (ValueError, KeyError):
                continue
            if v > 0: S[_d(r["Trade Date"])] = v
        if S: C.append((max(S), S))
    C.sort(key=lambda x: x[0]); return C


def build():
    """Intoarce lista zilelor: (data, randament indice zi, contango_flag) pentru zilele cu luna 1 si luna 2 consecutive."""
    C = contracts(); T = sorted({d for _, S in C for d in S}); out = []
    pos_in_T = {d: i for i, d in enumerate(T)}
    for i in range(1, len(T)):
        d0, d1 = T[i - 1], T[i]
        k = next((k for k, (E, _) in enumerate(C) if E > d0), None)
        if k is None or k + 1 >= len(C) or k == 0: continue
        (E1, S1), (E2, S2) = C[k], C[k + 1]; E0 = C[k - 1][0]
        if (E2 - E1).days > 40 or (E1 - E0).days > 40: continue
        if not all(x in S for x, S in ((d0, S1), (d1, S1), (d0, S2), (d1, S2))):
            if not (d0 in S1 and d0 in S2 and d1 in S2 and d1 >= E1): continue
        P = pos_in_T.get(E1, None); P0 = pos_in_T.get(E0, None)
        if P is None or P0 is None: continue
        w1 = max(0.0, min(1.0, (P - pos_in_T[d0] - 1) / max(1, P - P0 - 1)))
        f1d1 = S1.get(d1, S1[max(S1)]) if d1 >= E1 else S1[d1]
        num = w1 * f1d1 + (1 - w1) * S2[d1]; den = w1 * S1[d0] + (1 - w1) * S2[d0]
        out.append({"d": d1, "r": num / den - 1 - FEE / 252, "cont": S2[d0] > S1[d0], "vx1": S1[d0], "vx2": S2[d0]})
    for j in range(len(out)):
        out[j]["sig_lag"] = out[j - 1]["cont"] if j > 0 else None   # semnal din decontarea i-2 (executie la i-1)
    return out[1:]


def positions(D, hk, lag=True):
    key = "sig_lag" if lag else "cont"
    return [(-1 if x[key] else (1 if hk == "H2" else 0)) for x in D]


def net_returns(D, pos):
    out = []; prev = 0
    for x, p in zip(D, pos):
        r = p * x["r"] - abs(p - prev) * TCOST - (BORROW / 252 if p == -1 else 0.0); out.append(r); prev = p
    return out


def nw_se(x, L=5):
    n = len(x); m = sum(x) / n; e = [v - m for v in x]; g0 = sum(v * v for v in e) / n; s = g0
    for l in range(1, L + 1):
        g = sum(e[t] * e[t - l] for t in range(l, n)) / n; s += 2 * (1 - l / (L + 1)) * g
    return math.sqrt(s / n)


def vxx_yahoo():
    r = json.load(open(VXXY))["chart"]["result"][0]; c = r["indicators"]["quote"][0]["close"]
    tz = dt.timezone(dt.timedelta(hours=-5))
    return {dt.datetime.fromtimestamp(t, tz).date(): v for t, v in zip(r["timestamp"], c) if v}
