"""Lot GG (2026-12-31, idee de la Mihai): miscari mari ale cotelor Polymarket pe evenimente macro -> directia BTC in 24h.
Operationalizare (singura familie macro cu piete Polymarket pentru fiecare eveniment si semn economic neambiguu): probabilitatea unei
taieri de dobanda la urmatoarea sedinta FOMC. Sursa: gamma-api.polymarket.com (evenimentele "Fed Interest Rates: <Luna> <An>" /
"Fed decision in <Luna>?", 22 de sedinte, mai 2024 - dec. 2026) + data-api.polymarket.com/v2/prices-history (bucket zilnic; valoarea la
eticheta t = pretul la momentul t, verificat pe sedinta din 18.09.2024). P(D) = suma preturilor "Yes" ale pietelor "decrease/cut" pentru
cea mai apropiata sedinta cu data > D, luata la D+1 00:00 UTC (sfarsitul zilei D). dP(D) = P(D) - P(D-1), aceeasi sedinta;
zilele de sedinta (pretul devine 0/1) nu intra. H1: dP >= +0,10 (piata trece brusc spre taiere, relaxare) -> LONG BTC/ETH.
H2: dP <= -0,10 (taierea devine brusc mai putin probabila) -> SHORT BTC/ETH. Intrare D+1 01:00 UTC, PRIMAR 24h (cum a cerut Mihai),
72h descriptiv, racire 1 zi. Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile cu |dP| < 0,02.
Reguli: preinregistrare-lotGG.md."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {"H1": "24", "H2": "24"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotGG"); START = S.ms("2020-06-01")
TH = 0.10


def score():
    M = json.load(open(os.path.join(CD, "fed_meet.json")))
    meets = []
    for m in M:
        Dm = S.ms(m["end"][:10]); P = {}
        for k in m["markets"]:
            for t, p in k["h"]:
                P[t * 1000] = P.get(t * 1000, 0.0) + p          # pret la momentul t (ms)
        meets.append((Dm, P, len(m["markets"])))
    meets.sort(); dP = {}
    lo = min(min(P) for _, P, _ in meets if P) // S.DAY * S.DAY
    hi = meets[-1][0]
    D = lo
    while D < hi:
        nxt = [x for x in meets if x[0] > D]
        if nxt:
            Dm, P, _ = nxt[0]
            a, b = P.get(D), P.get(D + S.DAY)                 # sfarsitul zilei D-1 si al zilei D
            if a is not None and b is not None: dP[D] = b - a
        D += S.DAY
    return dP


def build(hk):
    sc = score(); ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        f = (lambda v: v >= TH) if hk == "H1" else (lambda v: v <= -TH)
        e, _ = S.events(sc, f, lambda v: abs(v) < 0.02, 1 if hk == "H1" else -1, 1, f"GG-{hk}", START, cool_days=1, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev), "zile_scor": len(sc)}


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_GG.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotGG.json"))
