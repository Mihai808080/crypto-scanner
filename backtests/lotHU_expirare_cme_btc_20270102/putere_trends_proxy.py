"""Doar putere (nesemnat), pentru ideea 1 (Google Trends): acelasi design aplicat pe seria zilnica Wikipedia 'Bitcoin' (cache lotBY),
ca limita superioara a puterii unei serii zilnice de atentie: z(D) fata de 90 de zile anterioare (>= 60), z >= 2 -> SHORT BTC 72h, pauza 3 zile.
Google Trends gratuit da serie zilnica doar pe ferestre <= 9 luni si numai prin extragere neoficiala (limite anti-bot), deci nu se descarca."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, glob.glob(os.path.join(HERE, "..", "lotET_*"))[0])
import sig2 as S  # noqa
S.HZ = {"72": 72 * S.H}; S.PRIMS = {"T1": "72"}; S.NNULL = 0; S.NCTL = 0
w = json.load(open(os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotBY", "wiki.json")))["Bitcoin"]
x = {S.ms(f"{d[:4]}-{d[4:6]}-{d[6:]}"): float(v) for d, v in w}
z = S.z_prior(x, 90, 60)
HYPS = {"T1": lambda: S.events(z, lambda q: q >= 2, lambda q: -0.5 <= q <= 0.5, -1, 1, "TR-T1", S.ms("2019-10-01"), cool_days=3, sym="BTCUSDT")}
S.stage_mde(HYPS, 1, 500, os.path.join(HERE, "mde_trends_proxy.json"))
