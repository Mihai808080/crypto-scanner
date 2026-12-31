"""Lot GK (2026-12-31, decizia lui Mihai: strategiile Algovibes si pe piata originala). Instrument: indicele Nasdaq 100
(HistData NSXUSD, 1m -> 5m, sesiunea US 09:30-16:00 ET), nov. 2010 - nov. 2026. Reguli: preinregistrare-lotGK.md.
Costuri (futures NQ/MNQ sau QQQ): 1,5 bp pe picior (comision + spread + slippage), 3 bp dus-intors; sensibilitate la 3 bp pe picior.
Fara finantare overnight (totul se inchide in aceeasi sesiune). Rezultat in R pe riscul planificat (intrarea e completa)."""
import os, sys, math, random, statistics as stt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nqdata import sessions, NB  # noqa
COST_LEG = 0.00015
MIN_RISK = 0.0005
NNULL = 200


def flat(S):
    """bare concatenate (doar sesiunea), indicatori ATR14 Wilder, SMA16, ER20 pe seria concatenata."""
    B = [b for _, bars in S for b in bars]; n = len(B); C = [b[3] for b in B]
    atr = [None] * n; a = None; trs = []
    for i in range(1, n):
        tr = max(B[i][1] - B[i][2], abs(B[i][1] - C[i - 1]), abs(B[i][2] - C[i - 1]))
        if a is None:
            trs.append(tr)
            if len(trs) == 14: a = sum(trs) / 14
        else: a = (a * 13 + tr) / 14
        atr[i] = a
    sma = [None] * n; s = 0.0
    for i in range(n):
        s += C[i]
        if i >= 16: s -= C[i - 16]
        if i >= 15: sma[i] = s / 16
    er = [None] * n; run = 0.0
    for i in range(1, n):
        run += abs(C[i] - C[i - 1])
        if i > 20: run -= abs(C[i - 20] - C[i - 21])
        if i >= 20 and run > 0: er[i] = abs(C[i] - C[i - 20]) / run
    return B, atr, sma, er


def sim_trail(B, atr, j, last, d, atr0, cost_leg=COST_LEG):
    e = B[j][0]; stop = e - d * 2 * atr0; risk = d * (e - stop)
    if risk <= 0 or risk / e < MIN_RISK: return None
    ext = None; px = None; mx = last
    for m in range(j, last + 1):
        o, h, l = B[m][0], B[m][1], B[m][2]
        if m > j and ((o <= stop) if d == 1 else (o >= stop)): px, mx = o, m; break
        if (l <= stop) if d == 1 else (h >= stop): px, mx = stop, m; break
        ext = (h if ext is None or h > ext else ext) if d == 1 else (l if ext is None or l < ext else ext)
        if atr[m] is not None:
            t = ext - d * 3.5 * atr[m]; stop = max(stop, t) if d == 1 else min(stop, t)
    if px is None: px = B[last][3]
    rp = risk / e; gross = d * (px - e) / risk; cr = 2 * cost_leg / rp
    return {"gross": gross, "net": gross - cr, "net_hi": gross - 2 * cr, "cost_r": cr, "risk_pct": rp, "net_pct": (gross - cr) * rp, "mx": mx}


def noise_band(S, d_want):
    """Partea (1): banda de zgomot + breakout 8 bare + SMA16 + ER20 > 0,40, stop 2xATR, trailing 3,5xATR, flat la inchidere."""
    B, atr, sma, er = flat(S); out = []
    moves = [[abs(bars[t][3] / bars[0][0] - 1) for t in range(NB)] for _, bars in S]
    years = {}
    for k, (dd, _) in enumerate(S): years.setdefault(dd[:4], []).append(k)
    for k in range(14, len(S)):
        i0 = k * NB; last = i0 + NB - 1; o0 = B[i0][0]
        sig = [sum(moves[k - q][t] for q in range(1, 15)) / 14 for t in range(NB)]; busy = -1
        for t in range(NB - 1):
            i = i0 + t
            if i <= busy or i < 21 or atr[i] is None or sma[i - 1] is None or er[i] is None: continue
            c = B[i][3]
            if d_want == 1: ok = c > o0 * (1 + sig[t]) and c > max(B[x][1] for x in range(i - 8, i)) and c > sma[i] > sma[i - 1]
            else: ok = c < o0 * (1 - sig[t]) and c < min(B[x][2] for x in range(i - 8, i)) and c < sma[i] < sma[i - 1]
            if not ok or er[i] <= 0.40: continue
            r = sim_trail(B, atr, i + 1, last, d_want, atr[i])
            if r is None: continue
            busy = r["mx"]; rng = random.Random(f"GK1-{d_want}-{i}"); pool = years[S[k][0][:4]]; nul = []
            for _ in range(NNULL):
                for _t in range(10):
                    kk = pool[rng.randrange(len(pool))]; jj = kk * NB + rng.randrange(1, NB - 1)
                    if atr[jj - 1] is None: continue
                    y = sim_trail(B, atr, jj, kk * NB + NB - 1, d_want, atr[jj - 1])
                    if y: nul.append(y["net"]); break
            r.pop("mx"); r.update({"day": S[k][0], "t": t, "dir": d_want, "null": nul}); out.append(r)
    return out


def sim_fixed(B, j, last, d, stop, tgt_r, cost_leg=COST_LEG):
    """intrare la open-ul barei j, stop fix, tinta tgt_r*R (None = fara tinta), flat la inchidere; stopul primul pe bara ambigua."""
    e = B[j][0]; risk = d * (e - stop)
    if risk <= 0 or risk / e < MIN_RISK: return None
    tgt = e + d * tgt_r * risk if tgt_r else None; px = None; mx = last
    for m in range(j, last + 1):
        o, h, l = B[m][0], B[m][1], B[m][2]
        if m > j and ((o <= stop) if d == 1 else (o >= stop)): px, mx = o, m; break
        if (l <= stop) if d == 1 else (h >= stop): px, mx = stop, m; break
        if tgt is not None:
            if m > j and ((o >= tgt) if d == 1 else (o <= tgt)): px, mx = o, m; break
            if (h >= tgt) if d == 1 else (l <= tgt): px, mx = tgt, m; break
    if px is None: px = B[last][3]
    rp = risk / e; gross = d * (px - e) / risk; cr = 2 * cost_leg / rp
    return {"gross": gross, "net": gross - cr, "net_hi": gross - 2 * cr, "cost_r": cr, "risk_pct": rp, "net_pct": (gross - cr) * rp, "mx": mx}


def _null(B, S, years, k, d, tag, risk_pct, tgt_r, t_min):
    rng = random.Random(tag); pool = years[S[k][0][:4]]; nul = []
    for _ in range(NNULL):
        kk = pool[rng.randrange(len(pool))]; jj = kk * NB + rng.randrange(t_min, NB)
        e = B[jj][0]; y = sim_fixed(B, jj, kk * NB + NB - 1, d, e - d * risk_pct * e, tgt_r)
        if y: nul.append(y["net"])
    return nul


def fabio(S, var):
    """A: long, close > RH si > maximul sesiunii anterioare. B: ambele sensuri + range < media 10 sesiuni. C: ca B cu range > media.
    Range = primele 3 bare (15 min); stop capatul opus; tinta 1R; max. o tranzactie pe sens pe zi; o pozitie odata; flat la inchidere.
    Filtrul de volum din video e SCOS (datele gratuite nu au volum)."""
    B = [b for _, bars in S for b in bars]; out = []; years = {}
    for k, (dd, _) in enumerate(S): years.setdefault(dd[:4], []).append(k)
    rs = [(max(b[1] for b in bars[:3]) - min(b[2] for b in bars[:3])) / bars[0][0] for _, bars in S]
    for k in range(10, len(S)):
        i0 = k * NB; last = i0 + NB - 1; bars = S[k][1]; prev = S[k - 1][1]
        RH = max(b[1] for b in bars[:3]); RL = min(b[2] for b in bars[:3]); PH = max(b[1] for b in prev); PL = min(b[2] for b in prev)
        avg = sum(rs[k - 10:k]) / 10
        if var == "B" and not rs[k] < avg: continue
        if var == "C" and not rs[k] > avg: continue
        dirs = (1,) if var == "A" else (1, -1); done = set(); busy = -1
        for t in range(3, NB - 1):
            i = i0 + t
            if i <= busy: continue
            c = B[i][3]
            for d in dirs:
                if d in done: continue
                if not ((c > RH and c > PH) if d == 1 else (c < RL and c < PL)): continue
                r = sim_fixed(B, i + 1, last, d, RL if d == 1 else RH, 1.0)
                if r is None: continue
                done.add(d); busy = r["mx"]
                r["null"] = _null(B, S, years, k, d, f"GKF{var}-{d}-{i}", r["risk_pct"], 1.0, 4)
                r.pop("mx"); r.update({"day": S[k][0], "t": t, "dir": d}); out.append(r); break
    return out


def orb_wide(S):
    """ORB Zarattini-Aziz, varianta 'survivor' din video: directia primei lumanari de 5m (doji = fara tranzactie), intrare la open-ul
    barei 2, stop = 10% din media range-ului zilnic al sesiunii (high-low 09:30-16:00) pe ultimele 14 sesiuni, fara tinta, flat la inchidere."""
    B = [b for _, bars in S for b in bars]; out = []; years = {}
    for k, (dd, _) in enumerate(S): years.setdefault(dd[:4], []).append(k)
    dr = [max(b[1] for b in bars) - min(b[2] for b in bars) for _, bars in S]
    for k in range(14, len(S)):
        i0 = k * NB; last = i0 + NB - 1; f = B[i0]
        if f[3] == f[0]: continue
        d = 1 if f[3] > f[0] else -1; adr = sum(dr[k - 14:k]) / 14; e = B[i0 + 1][0]
        r = sim_fixed(B, i0 + 1, last, d, e - d * 0.10 * adr, None)
        if r is None: continue
        r["null"] = _null(B, S, years, k, d, f"GKO-{k}", r["risk_pct"], None, 1)
        r.pop("mx"); r.update({"day": S[k][0], "t": 1, "dir": d}); out.append(r)
    return out


def all_hyps(S):
    return {"K1": noise_band(S, 1), "FA": fabio(S, "A"), "FB": fabio(S, "B"), "FC": fabio(S, "C"), "ORB": orb_wide(S),
            "D_K1_SHORT": noise_band(S, -1)}
