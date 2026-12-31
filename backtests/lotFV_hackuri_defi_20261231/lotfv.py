"""Lot FV (2026-12-31, idee proprie, sursa noua): hack-urile crypto (lista DefiLlama /hacks) -> short.
Reguli: preinregistrare-lotFV.md. Ziua D = data hack-ului din lista (UTC). H1: hack >= 10 mil. USD (orice retea) -> SHORT BTCUSDT + ETHUSDT;
H2: hack >= 5 mil. USD pe o retea cu moneda proprie listata pe Binance futures (fara Ethereum si Bitcoin) -> SHORT moneda acelei retele.
Intrare D+1 01:00 UTC, primar 72h, 24h descriptiv, racire 2 zile pe moneda. Null B: zile aleatoare (acelasi an, > 14 zile, aceeasi parte a EMA200).
Null C: zile fara niciun hack >= 1 mil. USD pe reteaua respectiva (H1: pe nicio retea), potrivite pe randamentul zilei."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72", "H2": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotFV"); START = S.ms("2020-06-01")
CHAIN = {"BSC": "BNB", "Binance Smart Chain": "BNB", "Arbitrum": "ARB", "Solana": "SOL", "Polygon": "MATIC", "Tron": "TRX", "TRON": "TRX",
         "Avalanche": "AVAX", "Optimism": "OP", "XRP": "XRP", "Fantom": "FTM", "zkSync Era": "ZK", "Stellar": "XLM", "Algorand": "ALGO",
         "Sui": "SUI", "Linea": "LINEA", "Celo": "CELO", "Elrond": "EGLD", "MultiversX": "EGLD", "Polkadot": "DOT", "Moonriver": "MOVR",
         "Moonbeam": "GLMR", "Near": "NEAR", "Aptos": "APT", "Cardano": "ADA", "Cosmos": "ATOM", "Kava": "KAVA", "Harmony": "ONE",
         "Hedera": "HBAR", "Klaytn": "KLAY", "Kaia": "KLAY", "Conflux": "CFX", "Injective": "INJ", "Sei": "SEI", "Starknet": "STRK",
         "Ton": "TON", "TON": "TON", "Waves": "WAVES", "Terra": "LUNA", "Scroll": "SCR", "Manta": "MANTA", "Metis": "METIS",
         "Hyperliquid": "HYPE", "Berachain": "BERA", "Stacks": "STX", "ICP": "ICP", "Filecoin": "FIL", "Immutable": "IMX", "Oasis": "ROSE",
         "Zetachain": "ZETA", "Kaspa": "KAS", "Bittensor": "TAO"}
POL_SWITCH = S.ms("2024-09-10")


def hacks():
    return [x for x in json.load(open(os.path.join(CD, "hacks.json"))) if x.get("date") and (x.get("amount") or 0) > 0]


def days():
    return [d for d in range(S.ms("2019-01-01"), S.ms("2026-12-31"), S.DAY)]


def build_h1():
    sc = {d: 0.0 for d in days()}
    for x in hacks():
        D = (int(x["date"]) * 1000) // S.DAY * S.DAY
        if D in sc: sc[D] = max(sc[D], float(x["amount"]))
    ev = []
    for sym in ("BTCUSDT", "ETHUSDT"):
        e, _ = S.events(sc, lambda v: v >= 10e6, lambda v: v < 1e6, -1, 1, "FV-H1", START, cool_days=2, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
    return ev, {"events": len(ev)}


def build_h2():
    per = {}
    for x in hacks():
        D = (int(x["date"]) * 1000) // S.DAY * S.DAY
        for ch in set(CHAIN.get(c) for c in (x.get("chain") or []) if CHAIN.get(c)):
            t = ch
            if t == "MATIC" and D >= POL_SWITCH: t = "POL"
            per.setdefault(t, {})
            per[t][D] = max(per[t].get(D, 0.0), float(x["amount"]))
    cache = os.path.join(S.REPO, "backtests", "perp_univ", ".cache"); ev = []; used = {}
    for t, hd in sorted(per.items()):
        sym = t + "USDT"
        if not os.path.exists(os.path.join(cache, f"k_{sym}.json.gz")): continue
        sc = {d: hd.get(d, 0.0) for d in days()}
        e, _ = S.events(sc, lambda v: v >= 5e6, lambda v: v < 1e6, -1, 1, "FV-H2", START, cool_days=2, sym=sym)
        for z in e: z["sym"] = sym
        ev += e
        if e: used[sym] = len(e)
    return ev, {"events": len(ev), "monede": used}


HYPS = {"H1": build_h1, "H2": build_h2}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); skip = set(sys.argv[2:])
    if sys.argv[1] == "mde":
        S.stage_mde({h: f for h, f in HYPS.items() if h not in skip}, 2, M_CUM, os.path.join(here, "mde_FV.json"))
    else:
        run = [h for h in HYPS if h not in skip]
        S.stage_run(HYPS, run, len(run), M_CUM, os.path.join(here, "results_lotFV.json"))
