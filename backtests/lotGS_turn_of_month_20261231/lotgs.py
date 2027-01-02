"""Lot GS (31 dec. 2026, idee Mihai #3): turn-of-month pe BTC si ETH, fluxuri de rebalansare la sfarsit/inceput de luna.
Date: Bitstamp zilnic BTC/USD (aug. 2011 -) si ETH/USD (aug. 2017 -), zile UTC.
Eveniment = fiecare trecere de luna: fereastra TOM = ultimele 2 zile ale lunii + primele 3 zile ale lunii urmatoare (5 zile),
long de la open-ul (00:00 UTC) penultimei zile pana la open-ul zilei 4. Control explicit, pe aceeasi luna: zilele obisnuite
(zilele 4 .. penultima-1 ale lunii care se incheie), randament mediu zilnic x 5. Ipoteza: TOM net - control > 0.
Cost: 2 picioare x (0,05% comision + 0,02% slippage) = 0,14% pe eveniment, scazut din TOM. H1 BTC, H2 ETH (m = 2).
Poarta: MDE <= 2% (studiu de eveniment). Reguli: preinregistrare-lotGS.md."""
import os, json, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, "..", "perp_univ", ".cache", "lotGS")
COST = 2 * (0.0005 + 0.0002)


def load(coin):
    R = json.load(open(os.path.join(C, f"{coin}_bitstamp.json")))
    return {dt.datetime.fromtimestamp(r[0], dt.timezone.utc).date(): (r[1], r[4]) for r in R}


def events(coin):
    D = load(coin); days = sorted(D); last_full = days[-2]; out = []
    months = sorted({(d.year, d.month) for d in days})
    for (y, m) in months:
        first = dt.date(y, m, 1); nxt = dt.date(y + (m == 12), m % 12 + 1, 1); end = nxt - dt.timedelta(days=1)
        a = end - dt.timedelta(days=1); b = nxt + dt.timedelta(days=3)   # open penultima zi -> open ziua 4 a lunii urmatoare
        ctrl = [first + dt.timedelta(days=k) for k in range(3, (a - first).days)]
        need = [a, b] + ctrl
        if b > last_full or any(x not in D for x in need) or len(ctrl) < 15: continue
        tom = D[b][0] / D[a][0] - 1
        cd = [D[x][1] / D[x][0] - 1 for x in ctrl]
        out.append({"luna": f"{y}-{m:02d}", "tom": tom, "ctrl5": 5 * sum(cd) / len(cd), "x": tom - COST - 5 * sum(cd) / len(cd), "an": y})
    return out
