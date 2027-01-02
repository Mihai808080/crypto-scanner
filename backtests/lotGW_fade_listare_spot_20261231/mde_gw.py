"""Lot GW, etapa de putere (fara semn): listari spot Binance -> short 24h / 72h relativ la BTC. Reguli: preinregistrare-lotGW.md.
Ora listarii = prima lumanare orara XXXUSDT pe Binance spot (API public), acceptata daca e in [anunt - 2h, anunt + 7 zile].
Intrare la open-ul barei a 2-a; iesire +24h / +72h; r_rel = r(token) - r(BTC perp). Lichid: volum USDT 24h >= 1 mil. $.
Poarta: MDE deff3 lot <= 2% pe fiecare orizont."""
import glob, json, math, os, re, sys, time, urllib.request, urllib.error
import statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
import evkit as K  # noqa
H, DAY = K.H, K.DAY
CAT = os.path.join(K.data.CACHE, "lotGF"); CD = os.path.join(K.data.CACHE, "lotGW"); os.makedirs(CD, exist_ok=True)
EXCL = re.compile(r"Futures|Margin|Earn|Convert|Pre-Market|Alpha|Options|Loan|Launchpool|Megadrop|HODLer|Copy Trading", re.I)
GATE = 0.02; LIQ = 1e6; M_LOT = 2; M_CUM = 500


def listings():
    A = {}
    for f in glob.glob(os.path.join(CAT, "p*.json")):
        c = json.load(open(f, encoding="utf8"))["data"]["catalogs"]
        if c:
            for a in c[0]["articles"]: A[a["code"]] = a
    out = {}
    for a in A.values():
        t = a["title"]
        if not re.match(r"^Binance (Will List|Lists) ", t) or EXCL.search(t): continue
        for tk in re.findall(r"\(([A-Z0-9]{2,12})\)", t):
            if tk not in out or a["releaseDate"] < out[tk]: out[tk] = a["releaseDate"]
    return out


def first_bars(tk):
    p = os.path.join(CD, f"{tk}.json")
    if os.path.exists(p): return json.load(open(p))
    url = f"https://api.binance.com/api/v3/klines?symbol={tk}USDT&interval=1h&startTime=0&limit=100"
    rows = None
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-client/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r: rows = json.loads(r.read()); break
        except urllib.error.HTTPError as e:
            if e.code == 400: rows = []; break
            time.sleep(3 * (k + 1))
        except Exception:
            time.sleep(3 * (k + 1))
    if rows is None: raise RuntimeError(tk)
    rows = [[int(r[0]), float(r[1]), float(r[4]), float(r[7])] for r in rows]
    json.dump(rows, open(p, "w")); time.sleep(0.15)
    return rows


def main():
    L = listings(); btc = K.Coin("BTCUSDT"); ev = []; st_ = {"tickers": len(L), "no_api": 0, "late_usdt": 0, "illiquid": 0, "no_btc": 0}
    for tk, ann in sorted(L.items(), key=lambda x: x[1]):
        rows = first_bars(tk)
        if not rows: st_["no_api"] += 1; continue
        t0 = rows[0][0]
        if not (ann - 2 * H <= t0 <= ann + 7 * DAY): st_["late_usdt"] += 1; continue
        if sum(r[3] for r in rows[:24]) < LIQ: st_["illiquid"] += 1; continue
        bt = {r[0]: r for r in rows}; e = {"tk": tk, "t": t0, "dir": -1}
        te = t0 + H
        if te not in bt: continue
        ok = True
        for nm, hz in (("24", 24 * H), ("72", 72 * H)):
            x = bt.get(te + hz); b0, b1 = btc.open_at(te), btc.open_at(te + hz)
            if x is None or not b0 or not b1: ok = False; break
            e["u" + nm] = (x[1] / bt[te][1] - 1) - (b1 / b0 - 1); e["f" + nm] = 0.0
        if not ok: st_["no_btc"] += 1; continue
        e["cost"] = 0.0; ev.append(e)
    out = {"info": st_, "events": len(ev), "gate": GATE,
           "years": {y: sum(1 for e in ev if K.year_key(e) == y) for y in sorted({K.year_key(e) for e in ev})}}
    m = K.mde(ev, ["24", "72"], ckey=K.day_key, m_lot=M_LOT, m_cum=M_CUM); out["mde"] = m
    for nm in ("24", "72"):
        v = [e["u" + nm] for e in ev]
        out[f"robust_{nm}"] = {"median_abs": st.median([abs(x) for x in v]), "iqr_sigma": (st.quantiles(v, n=4)[2] - st.quantiles(v, n=4)[0]) / 1.349}
        out[f"passes_{nm}"] = m[f"mde_{nm}_deff3_lot"] <= GATE
        print(nm + "h n", m["n_events"], "G", m["clusters_G"], "sigma %.3f" % m["sigma_" + nm],
              "MDE deff3 lot %.3f" % m[f"mde_{nm}_deff3_lot"], "poarta", GATE, "TRECE" if out[f"passes_{nm}"] else "SARIT")
    print(json.dumps(st_), out["years"])
    json.dump(out, open(os.path.join(HERE, "mde_GW.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
