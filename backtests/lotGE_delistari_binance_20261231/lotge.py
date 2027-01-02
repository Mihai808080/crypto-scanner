"""Lot GE (2026-12-31, idee de la Mihai): anunt de delistare pe Binance (spot sau perp) -> SHORT moneda delistata 72h.
Sursa: Binance CMS, catalogul 161 "Delisting" (458 de anunturi, feb. 2022 - dec. 2026; API-ul public nu da mai vechi).
Evenimente: (a) "Binance Will Delist X, Y and Z on DATA" (delistare spot, monedele din titlu); (b) "Binance Futures Will Delist ..."
(perpetue USDT-M, simbolurile ...USDT din corpul anuntului). O moneda apare o singura data intr-o fereastra de 30 de zile (primul anunt).
Pret: perpetua Binance USDT-M a monedei (data.binance.vision, include delistatele). Ziua D = ziua UTC a anuntului; intrare D+1 00:00 UTC
(dupa reactia initiala), primar 72h, 24h descriptiv. Evenimentul cade daca perpetua nu mai are bare la +72h (delistare perp < 72h).
Null B: zile aleatoare ale aceleiasi monede (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile fara anunt cu randament D similar.
Reguli: preinregistrare-lotGE.md."""
import os, sys, json, re, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotGE"); START = S.ms("2020-06-01")
SKIP = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "USDCUSDT", "FDUSDUSDT"}


def announcements():
    A = {}
    for f in sorted(glob.glob(os.path.join(CD, "p*.json"))):
        for a in json.load(open(f, encoding="utf8"))["data"]["catalogs"][0]["articles"]: A[a["code"]] = a
    B = json.load(open(os.path.join(CD, "fut_bodies.json"), encoding="utf8")); ev = []
    for code, a in A.items():
        t = a["title"]; D = a["releaseDate"] // S.DAY * S.DAY
        m = re.match(r"Binance Will Delist (.+?) on \d{4}-\d{2}-\d{2}", t)
        if m:
            for c in [x.strip() for x in re.split(r",| and ", m.group(1)) if x.strip()]:
                ev.append((D, c + "USDT", "spot"))
        elif t.startswith("Binance Futures Will Delist") and code in B:
            body = json.loads(B[code])["data"].get("body", "") + " " + t
            for s in sorted(set(re.findall(r"\b([A-Z0-9]{2,20}USDT)\b", body))):
                if s not in SKIP: ev.append((D, s, "perp"))
    ev.sort(); last = {}; out = []
    for D, s, src in ev:
        if s in last and D - last[s] < 30 * S.DAY: continue
        last[s] = D; out.append((D, s, src))
    return out


def resolve(sym):
    for s in (sym, "1000" + sym):
        try:
            c, _ = S.coin(s)
            if c.rows: return s
        except Exception:
            pass
    return None


def build(hk):
    ann = announcements(); by = {}
    for D, s, src in ann: by.setdefault(s, []).append(D)
    ev = []; miss = 0
    for s, Ds in sorted(by.items()):
        r = resolve(s)
        if r is None: miss += 1; continue
        c, _ = S.coin(r); days = sorted({x[0] // S.DAY * S.DAY for x in c.rows}); Dset = set(Ds)
        sc = {d: (1 if d in Dset else 0) for d in days}
        e, _ = S.events(sc, lambda v: v == 1, lambda v: v == 0, -1, 0, f"GE-{hk}", START, cool_days=30, sym=r)
        for z in e: z["sym"] = r
        ev += e
    return ev, {"events": len(ev), "anunturi_moneda": len(ann), "fara_perp": miss}


HYPS = {"H1": lambda: build("H1")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 1, M_CUM, os.path.join(here, "mde_GE.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotGE.json"))
