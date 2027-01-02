"""Date pentru lotul GK: indicele Nasdaq 100 (HistData NSXUSD, CFD/indice, 1 minut, ora New York cu DST, fara volum), 2010-2026.
Sesiunea US 09:30-16:00 ET -> 78 de bare de 5m. O zi intra doar daca are bara 09:30 si cel putin 74 din 78 de bare de 5m
(barele lipsa se completeaza cu inchiderea anterioara, fara miscare). Cache: sesiuni.json.gz."""
import os, json, gzip, zipfile, glob
HERE = os.path.dirname(os.path.abspath(__file__))
HD = os.path.join(HERE, "..", "perp_univ", ".cache", "lotGK", "hd")
CACHE = os.path.join(HERE, "..", "perp_univ", ".cache", "lotGK", "sesiuni.json.gz")
NB = 78


def build():
    mins = {}
    for f in sorted(glob.glob(os.path.join(HD, "NSX_*.zip"))):
        z = zipfile.ZipFile(f); n = [x for x in z.namelist() if x.endswith(".csv")][0]
        for ln in z.read(n).decode().splitlines():
            p = ln.split(";"); d, t = p[0].split(); m = int(t[:2]) * 60 + int(t[2:4]) - 570   # minute de la 09:30
            if 0 <= m < 390: mins.setdefault(d, {})[m] = (float(p[1]), float(p[2]), float(p[3]), float(p[4]))
    out = []
    for d in sorted(mins):
        M = mins[d]
        if 0 not in M: continue
        bars = []; have = 0; pc = M[0][0]
        for b in range(NB):
            xs = [M[m] for m in range(5 * b, 5 * b + 5) if m in M]
            if xs:
                have += 1; bars.append([xs[0][0], max(x[1] for x in xs), min(x[2] for x in xs), xs[-1][3]]); pc = xs[-1][3]
            else:
                bars.append([pc, pc, pc, pc])
        if have >= 74: out.append([d, bars])
    with gzip.open(CACHE, "wt") as f: json.dump(out, f)
    return out


def sessions():
    if not os.path.exists(CACHE): return build()
    with gzip.open(CACHE, "rt") as f: return json.load(f)


if __name__ == "__main__":
    s = build(); import collections
    print(len(s), s[0][0], s[-1][0], collections.Counter(x[0][:4] for x in s))
