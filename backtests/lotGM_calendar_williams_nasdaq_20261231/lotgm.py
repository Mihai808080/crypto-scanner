"""Lot GM (2026-12-31, video Algovibes despre regula calendaristica Larry Williams pe Nasdaq futures). Zilele exacte nu sunt date
in video, deci se testeaza filtrul sezonier GENERIC, fara privire in viitor (invatat doar din trecut), pe piata originala.
Instrument: QQQ (Yahoo, zilnic, mar. 1999 - dec. 2026), pozitie open -> close in aceeasi zi (flat la inchidere = sesiunea de zi,
ca la Williams). Costuri: 1,5 bp pe picior (3 bp pe zi tranzactionata). Reguli: preinregistrare-lotGM.md.
  H1 ziua saptamanii, walk-forward: pentru ziua D cu ziua saptamanii w, media randamentelor open->close ale zilelor w din
     ultimii 3 ani calendaristici (min. 100 de observatii); > 0 -> LONG open->close, < 0 -> SHORT.
  H2 ziua de tranzactionare din luna (TDOM 1..23 de la inceputul lunii), walk-forward pe ultimii 5 ani (min. 40 de observatii).
  H3 turnul de luna clasic (Lakonishok-Smidt / Williams): LONG open->close in ultima zi de tranzactionare a lunii si in primele 3.
"""
import os, json, random, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "..", "perp_univ", ".cache", "lotGM", "QQQ.json")
COST = 2 * 0.00015; NPERM = 1000


def load():
    r = json.load(open(CACHE))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; out = []
    for i, t in enumerate(r["timestamp"]):
        d = dt.datetime.fromtimestamp(t, dt.timezone(dt.timedelta(hours=-5))).date()
        out.append((d, q["open"][i], q["close"][i]))
    return out


def rows():
    X = load(); R = []
    for k, (d, o, c) in enumerate(X):
        first = k == 0 or X[k - 1][0].month != d.month
        tdom = 1 if first else R[-1]["tdom"] + 1
        last = k == len(X) - 1 or X[k + 1][0].month != d.month
        R.append({"d": d, "r": c / o - 1, "wd": d.weekday(), "tdom": tdom, "last": last})
    return R


def positions(R, hk):
    pos = {}
    for k, x in enumerate(R):
        d = x["d"]
        if hk == "H3":
            if x["last"] or x["tdom"] <= 3: pos[k] = 1
            continue
        yrs, key, minw = (3, "wd", 100) if hk == "H1" else (5, "tdom", 40)
        lo = d.replace(year=d.year - yrs) if not (d.month == 2 and d.day == 29) else d.replace(year=d.year - yrs, day=28)
        past = [y["r"] for y in R[max(0, k - 260 * yrs - 10):k] if y["d"] >= lo and y[key] == x[key]]
        if len(past) >= minw:
            m = sum(past) / len(past)
            if m != 0: pos[k] = 1 if m > 0 else -1
    return pos


def trades(R, pos):
    return [{"k": k, "d": R[k]["d"], "dir": s, "gross": s * R[k]["r"], "net": s * R[k]["r"] - COST} for k, s in sorted(pos.items())]
