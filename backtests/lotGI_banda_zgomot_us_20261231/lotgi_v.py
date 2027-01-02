"""Lot GI, varianta V (2026-12-31, video Fabio Valentini trimis de Mihai): Opening Range de 15 minute la deschiderea US, cu filtre.
Reguli: preinregistrare-lotGI.md, sectiunea "Varianta V" (contor si Holm separate pentru varianta).

Sesiunea US 09:30-16:00 ET (DST SUA), luni-vineri, 78 de bare de 5m. Range = primele 3 bare (09:30-09:45): RH, RL.
LONG la inchiderea barei i (tau 3..76) daca TOATE: close > RH; close > maximul sesiunii US anterioare (sesiunea completa precedenta,
09:30-16:00); volumul barei i >= volumul oricarei bare de la inceputul range-ului (i0..i-1); (RH-RL)/o0 < media aceleiasi marimi pe
ultimele 10 sesiuni complete. SHORT oglinda (close < RL, sub minimul sesiunii anterioare, acelasi filtru de volum si de range).
Intrare la open-ul barei i+1 (taker). Stop = capatul opus al range-ului (RL pentru long, RH pentru short). Tinta = 1R (ordin limita,
maker 0,02%). Pe o bara care atinge si stopul si tinta se ia STOPUL. Flat la inchiderea sesiunii. Max. o tranzactie pe directie pe zi
(o pozitie deschisa o data; al doilea sens poate intra dupa iesirea primului). Risc minim 0,15% din pret.
Costuri: taker 0,05% + slippage pe benzi la intrare si la stop/inchidere; tinta maker 0,02% fara slippage; funding real.
V1: BTCUSDT + ETHUSDT, ambele sensuri.  V2: cosul larg (universul A, fara BTC/ETH), ambele sensuri.
Null: pentru fiecare tranzactie, intrare la o bara aleatoare (tau 3..76) din sesiunile aceleiasi monede in acelasi an, acelasi sens,
acelasi risc in % din pret, tinta 1R, flat la inchidere."""
import os, sys, random
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lotgi import *  # noqa
MAKER = 0.0002


def sim_v(k5, c, j, last, d, stop, liq, rp_fix=None):
    e = k5[j][1]
    if rp_fix is not None: stop = e - d * rp_fix * e
    risk = d * (e - stop)
    if risk <= 0 or risk / e < MIN_RISK: return None
    tgt = e + d * risk; px = kind = None; mx = last
    for m in range(j, last + 1):
        o, h, l = k5[m][1], k5[m][2], k5[m][3]
        if m > j and ((o <= stop) if d == 1 else (o >= stop)): px, kind, mx = o, "stop", m; break
        if (l <= stop) if d == 1 else (h >= stop): px, kind, mx = stop, "stop", m; break
        if m > j and ((o >= tgt) if d == 1 else (o <= tgt)): px, kind, mx = o, "tinta", m; break
        if (h >= tgt) if d == 1 else (l <= tgt): px, kind, mx = tgt, "tinta", m; break
    if px is None: px, kind = k5[last][4], "inchidere"
    rp = risk / e; sl = slip_for(liq); cost = FEE + sl + (MAKER if kind == "tinta" else FEE + sl)
    gross = d * (px - e) / risk; fund = d * c.fund_long(k5[j][0], k5[mx][0] + M5) / rp
    net = gross - cost / rp + fund
    return {"gross": gross, "net": net, "cost_r": cost / rp, "fund_r": fund, "risk_pct": rp, "exit": kind, "net_pct": net * rp, "mx": mx}


def coin_events_v(sym):
    k5 = load5(sym)
    if not k5: return []
    idx = {r[0]: n for n, r in enumerate(k5)}; c = Coin(sym); sess = []
    for dk in sorted({r[0] // DAY for r in k5}):
        t0 = session_open(dk * DAY)
        if t0 is None or t0 + NB * M5 > END_MS: continue
        i0 = idx.get(t0); il = idx.get(t0 + (NB - 1) * M5)
        if i0 is None or il is None or il - i0 != NB - 1: continue
        sess.append((t0, i0))
    pool = {}
    for t0, i0 in sess: pool.setdefault(datetime.fromtimestamp(t0 / 1000, timezone.utc).year, []).append(i0)
    rs = [(max(k5[x][2] for x in range(i0, i0 + 3)) - min(k5[x][3] for x in range(i0, i0 + 3))) / k5[i0][1] for _, i0 in sess]
    out = []
    for s_i in range(10, len(sess)):
        t0, i0 = sess[s_i]; last = i0 + NB - 1; p0 = sess[s_i - 1][1]
        if t0 - sess[s_i - 1][0] > 4 * DAY: continue          # sesiunea anterioara trebuie sa fie ultima zi lucratoare
        liq = c.liq(t0)
        if liq is None or liq < MIN_LIQ: continue
        RH = max(k5[x][2] for x in range(i0, i0 + 3)); RL = min(k5[x][3] for x in range(i0, i0 + 3))
        if not rs[s_i] < sum(rs[s_i - 10:s_i]) / 10: continue
        PH = max(k5[x][2] for x in range(p0, p0 + NB)); PL = min(k5[x][3] for x in range(p0, p0 + NB))
        done = {1: False, -1: False}; busy = -1
        for t in range(3, NB - 1):
            i = i0 + t
            if i <= busy: continue
            cl_ = k5[i][4]; vmax = max(k5[x][5] for x in range(i0, i))
            if k5[i][5] < vmax: continue
            for d in (1, -1):
                if done[d]: continue
                ok = (cl_ > RH and cl_ > PH) if d == 1 else (cl_ < RL and cl_ < PL)
                if not ok: continue
                r = sim_v(k5, c, i + 1, last, d, RL if d == 1 else RH, liq)
                if r is None: continue
                done[d] = True; busy = r["mx"]
                rng = random.Random(f"GIV-{sym}-{d}-{i}"); pl = pool[datetime.fromtimestamp(t0 / 1000, timezone.utc).year]; nul = []
                for _ in range(NNULL):
                    for _try in range(10):
                        j0 = pl[rng.randrange(len(pl))]; jj = j0 + rng.randrange(4, NB)
                        lq = c.liq(k5[j0][0])
                        if lq is None or lq < MIN_LIQ: continue
                        y = sim_v(k5, c, jj, j0 + NB - 1, d, None, lq, rp_fix=r["risk_pct"])
                        if y: nul.append(y["net"]); break
                r.pop("mx"); r.update({"symbol": sym, "t": k5[i][0], "dir": d, "liq": liq, "null": nul}); out.append(r)
                break
    return out


def pool_all_v():
    from multiprocessing import Pool
    with Pool(4) as p: res = p.map(coin_events_v, syms_all(), chunksize=2)
    ev = {"V1": [], "V2": []}
    for r in res:
        for x in r: ev["V1" if x["symbol"] in BIG else "V2"].append(x)
    return ev
