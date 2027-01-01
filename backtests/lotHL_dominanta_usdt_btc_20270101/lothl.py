"""Lot HL (2027-01-01): dominanta USDT (USDT.D, aproximare Coin Metrics) -> BTC. Reguli: preinregistrare-lotHL.md.
d(D) = USDT / suma capitalizarilor celor 18 active din CL (serie completa); x(D) = d(D)/d(D-7) - 1;
p = percentila fata de 365 de zile anterioare (>= 250). H1 p>=0,90 -> SHORT 72h; H2 p<=0,10 -> LONG 72h; pauza 3 zile;
H3 p>=0,90 -> SHORT 24h; H4 p<=0,10 -> LONG 24h; pauza 1 zi.
Null C 0,3<=p<=0,7. Motor sig2 din lotul ET. 'dup' = Jaccard fata de zilele HH (oferta USDT+USDC pe 7 zile)
si fata de extremele randamentului BTC pe 7 zile (descriptiv)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa

M_LOT, M_CUM = 4, 500
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}
S.PRIMS = {"H1": "72", "H2": "72", "H3": "24", "H4": "24"}
START = S.ms("2020-11-20")  # prima zi cu 365 de zile de istoric complet (dai din 2019-11-20)
ASSETS = ["btc", "eth", "usdt", "usdc", "xrp", "ada", "doge", "ltc", "bch", "link", "xlm", "xmr", "etc", "dai",
          "cro", "algo", "busd", "tusd"]  # aceleasi 18 active ca in CL
_D = {}


def dom():
    if not _D:
        c = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCL", "cm_caps.json")))
        tot, cnt, us = {}, {}, {}
        for a in ASSETS:
            for d, v in c[a]:
                t = S.ms(d); tot[t] = tot.get(t, 0.0) + v; cnt[t] = cnt.get(t, 0) + 1
                if a == "usdt": us[t] = v
        _D.update({t: us[t] / tot[t] for t in us if cnt.get(t) == len(ASSETS) and tot[t] > 0})
    return _D


def score():
    d = dom(); x = {t: d[t] / d[t - 7 * S.DAY] - 1 for t in d if t - 7 * S.DAY in d}
    return S.pct_prior(x, 365, 250)


def mk(tag, is_ev, sgn, cool):
    def f():
        return S.events(score(), is_ev, lambda q: 0.3 <= q <= 0.7, sgn, 1, "HL-" + tag, START, cool_days=cool, sym="BTCUSDT")
    return f


HYPS = {"H1": mk("H1", lambda q: q >= 0.90, -1, 3), "H2": mk("H2", lambda q: q <= 0.10, +1, 3),
        "H3": mk("H3", lambda q: q >= 0.90, -1, 1), "H4": mk("H4", lambda q: q <= 0.10, +1, 1)}


def dup():
    sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotHH_*"))[0])
    import lothh
    hh = lothh.score(); p = score()
    c = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotCL", "cm_caps.json")))
    b = {S.ms(d): v for d, v in c["btc"]}
    r7 = S.pct_prior({t: b[t] / b[t - 7 * S.DAY] - 1 for t in b if t - 7 * S.DAY in b}, 365, 250)
    out = {}
    for h, f, g in (("H1 (USDT.D sus)", lambda q: q >= 0.9, lambda q: q <= 0.1), ("H2 (USDT.D jos)", lambda q: q <= 0.1, lambda q: q >= 0.9)):
        a = {t for t, v in p.items() if f(v) and START <= t <= S.LAST}
        for nm, src, fn in (("HH_acelasi_semn_oferta", hh, g), ("HH_semn_opus", hh, f), ("BTC_r7_opus", r7, g)):
            o = {t for t, v in src.items() if fn(v) and START <= t <= S.LAST}
            out[h + " vs " + nm] = {"zile": len(a), "alt": len(o), "comune": len(a & o), "jaccard": round(len(a & o) / max(1, len(a | o)), 3)}
    json.dump(out, open(os.path.join(HERE, "dup_HL.json"), "w"), indent=1); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "dup": dup()
    elif sys.argv[1] == "mde": S.stage_mde(HYPS, M_LOT, M_CUM, os.path.join(HERE, "mde_HL.json"))
    else: S.stage_run(HYPS, tuple(sys.argv[2].split(",")), M_LOT, M_CUM, os.path.join(HERE, "results_lotHL.json"))
