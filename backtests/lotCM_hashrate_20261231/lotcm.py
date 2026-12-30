"""Lot CM (2026-12-31): scaderi mari de hashrate pe 7 zile / ajustari negative mari de dificultate -> randamentul BTC
in saptamana urmatoare (168h primar, 72h descriptiv). Reguli: preinregistrare-lotCM.md.
Date: blockchain.info charts (hash-rate, difficulty), valori zilnice. Intrare D+1 06:00 UTC."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sigcore as S  # noqa
H, DAY = S.H, S.DAY
S.HZ = {"168": 168 * H, "72": 72 * H}; S.PRIM = "168"
S.LAST = S.K.END_MS - 9 * DAY

M_LOT, M_CUM = 2, 230
RUN_HYPS = ("H1", "H2")
C = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCM")
START = S.ms("2020-01-01")


def series(name):
    j = json.load(open(os.path.join(C, name + ".json"), encoding="utf-8"))
    return {int(p["x"]) * 1000 // DAY * DAY: float(p["y"]) for p in j["values"]}


def hr_score():
    hr = series("hashrate"); x = {}
    for D in hr:
        a = [hr.get(D - k * DAY) for k in range(7)]; b = [hr.get(D - k * DAY) for k in range(7, 14)]
        if None in a or None in b: continue
        x[D] = (sum(a) / 7) / (sum(b) / 7) - 1
    return S.pct_prior(x, 365, 180)


def diff_score():
    df = series("difficulty"); ks = sorted(df); out = {}
    for i in range(1, len(ks)):
        if ks[i] - ks[i - 1] <= 3 * DAY and df[ks[i - 1]] > 0 and df[ks[i]] != df[ks[i - 1]]:
            out[ks[i]] = df[ks[i]] / df[ks[i - 1]] - 1
    return out


def diff_all():  # pentru null C: zilele fara ajustare au scor 0
    df = series("difficulty"); adj = diff_score(); return {D: adj.get(D, 0.0) for D in df}


_SC = {}
def sc(k, f):
    if k not in _SC: _SC[k] = f()
    return _SC[k]


HYPS = {"H1": lambda: S.events(sc("hr", hr_score), lambda p: p <= 0.10, lambda p: 0.3 <= p <= 0.7, +1, 6, "CM-H1", START, cool_days=7),
        "H2": lambda: S.events(sc("df", diff_all), lambda v: v <= -0.05, lambda v: v == 0.0, +1, 6, "CM-H2", START, cool_days=7)}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1:] == ["mde"]:
        hr = series("hashrate"); ks = sorted(hr)
        print("hashrate puncte", len(hr), "pasul median zile", sorted(ks[i] - ks[i - 1] for i in range(1, len(ks)))[len(ks) // 2] / DAY)
        adj = diff_score(); print("ajustari de dificultate din 2020:", sum(1 for k in adj if k >= START),
                                  "<= -5%:", sorted((S.YEAR(k), round(v, 3)) for k, v in adj.items() if k >= START and v <= -0.05))
        S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(here, "mde_CM.json"))
    elif sys.argv[1:] == ["run"]:
        S.stage_run(HYPS, RUN_HYPS, M_LOT, M_CUM, os.path.join(here, "results_lotCM.json"))
