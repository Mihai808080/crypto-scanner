"""Lot FO (2026-12-31, idee proprie, sursa noua): fan tokenii cluburilor si rezultatele din campionat. Reguli: preinregistrare-lotFO.md.
Tokeni Binance spot: PSG, JUV, ACM, ASR, LAZIO, BAR, ATM, CITY, PORTO; meciuri de campionat (openfootball/football.json), ziua D = data meciului.
H1: infrangere -> SHORT, intrare D+1 00:00 UTC, 24h. H2: victorie -> LONG, la fel. H3: inainte de meci -> LONG, intrare D-2 00:00 UTC,
iesire D 00:00 UTC (48h). Costuri spot: comision 0,1%/parte + slippage dupa volum (0,2%/parte sub 10 mil.), lichiditate minima 1 mil. USD/zi.
Null B: zile aleatoare (acelasi token, acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: H1/H2 zilele dupa egaluri;
H3 zilele fara meci; potrivite pe randamentul zilei D."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
K = S.K
K.FEE = 0.001; K.MIN_LIQ = 1e6
M_CUM = 400
S.HZ = {"24": 24 * S.H, "48": 48 * S.H, "72": 72 * S.H}; S.PRIM = "24"; S.PRIMS = {"H1": "24", "H2": "24", "H3": "48"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFO"); DAY = S.DAY
TEAM = {"PSG": ("Paris Saint-Germain", "Paris Saint-Germain FC"), "JUV": ("Juventus FC",), "ACM": ("AC Milan",), "ASR": ("AS Roma",),
        "LAZIO": ("SS Lazio",), "BAR": ("FC Barcelona",), "ATM": ("Club Atlético de Madrid",), "CITY": ("Manchester City FC",), "PORTO": ("FC Porto",)}


class Spot(K.Coin):
    def __init__(self, tok):
        self.sym = tok + "USDT"
        self.rows = [r for r in json.load(open(os.path.join(CD, tok + ".json"))) if r[0] < K.END_MS]
        self.idx = {r[0]: i for i, r in enumerate(self.rows)}; v = {}
        for r in self.rows: v[r[0] // DAY] = v.get(r[0] // DAY, 0.0) + r[5]
        self.dv = v; self.dk = sorted(v); self.fts, self.frs = [], []


def results():
    M = json.load(open(os.path.join(CD, "matches.json"))); out = {t: {} for t in TEAM}
    for ms_ in M.values():
        for m in ms_:
            ft = (m.get("score") or {}).get("ft") if isinstance(m.get("score"), dict) else None
            if not ft: continue
            D = S.ms(m["date"])
            for t, names in TEAM.items():
                if m["team1"] in names: g = ft[0] - ft[1]
                elif m["team2"] in names: g = ft[1] - ft[0]
                else: continue
                out[t][D] = "W" if g > 0 else ("L" if g < 0 else "D")
    return out


def build(hk):
    R = results(); ev = []; info = {"events": 0, "per_token": {}}
    for t in TEAM:
        c = Spot(t); S._C[c.sym] = (c, S.ema([r[4] for r in c.rows]))
        days = sorted({r[0] // DAY * DAY for r in c.rows}); sc = {D: R[t].get(D, "N") for D in days}
        if hk == "H1": a = (lambda v: v == "L", lambda v: v == "D", -1, 0, 1)
        elif hk == "H2": a = (lambda v: v == "W", lambda v: v == "D", 1, 0, 1)
        else: a = (lambda v: v in ("W", "D", "L"), lambda v: v == "N", 1, -72, 2)
        e, _ = S.events(sc, a[0], a[1], a[2], a[3], f"FO-{hk}", days[0] + 60 * DAY, cool_days=a[4], sym=c.sym)
        for x in e: x["sym"] = c.sym
        ev += e; info["per_token"][t] = len(e); S._C.pop(c.sym, None)
    info["events"] = len(ev)
    return ev, info


HYPS = {"H1": lambda: build("H1"), "H2": lambda: build("H2"), "H3": lambda: build("H3")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 3, M_CUM, os.path.join(here, "mde_FO.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFO.json"))
