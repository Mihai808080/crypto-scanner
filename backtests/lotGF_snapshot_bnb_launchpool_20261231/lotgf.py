"""Lot GF (2026-12-31, idee de la Mihai): snapshot de airdrop anuntat public -> long inainte de snapshot, short dupa.
Operationalizare cu date gratuite si complete: programele Binance in care detinerea/blocarea de BNB intr-o perioada anuntata dinainte da
dreptul la tokenul nou (Launchpool, Megadrop, Launchpad cu calcul al soldului mediu BNB). Sursa: Binance CMS, catalogul 48
"New Cryptocurrency Listing" (2.326 de anunturi, 2017-2026), titluri "Introducing X on Binance Launchpool/Megadrop" si
"Introducing the X Token Sale on Binance Launchpad". HODLer Airdrops sunt excluse (snapshot retroactiv, anuntat dupa).
H1: LONG BNB (perpetua BNBUSDT) la D+1 00:00 UTC dupa anunt (perioada de snapshot/farming incepe de regula in 1-2 zile), primar 72h.
H2: SHORT BNB dupa sfarsitul perioadei de snapshot (doar daca H1 trece de testul de putere; are cel mult acelasi numar de evenimente,
pe acelasi instrument si orizont, deci MDE-ul lui nu poate fi mai mic decat al lui H1).
Racire 3 zile. Null B: zile aleatoare BNB (acelasi an, > 14 zile, aceeasi parte a EMA200). Null C: zile fara anunt cu randament D similar.
Reguli: preinregistrare-lotGF.md."""
import os, sys, json, glob, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lotDU_aur_socuri_macro_20261231"))
import sig2 as S  # noqa
M_CUM = 400
S.HZ = {"24": 24 * S.H, "72": 72 * S.H}; S.PRIM = "72"; S.PRIMS = {"H1": "72"}
CD = os.path.join(S.REPO, "backtests", "perp_univ", ".cache", "lotGF"); START = S.ms("2020-06-01")
PAT = re.compile(r"^Introducing .+ on Binance (Launchpool|Megadrop)|^Introducing the .+ Token Sale .*on Binance Launchpad")


def ann_days():
    A = []
    for f in glob.glob(os.path.join(CD, "p*.json")):
        c = json.load(open(f, encoding="utf8"))["data"]["catalogs"]
        if c: A += c[0]["articles"]
    return sorted({a["releaseDate"] // S.DAY * S.DAY for a in A if PAT.search(a["title"])})


def build(hk):
    c, _ = S.coin("BNBUSDT"); days = sorted({x[0] // S.DAY * S.DAY for x in c.rows}); A = set(ann_days())
    sc = {d: (1 if d in A else 0) for d in days}
    ev, _ = S.events(sc, lambda v: v == 1, lambda v: v == 0, 1, 0, f"GF-{hk}", START, cool_days=3, sym="BNBUSDT")
    for z in ev: z["sym"] = "BNBUSDT"
    return ev, {"events": len(ev), "anunturi": len(A)}


HYPS = {"H1": lambda: build("H1")}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    S.stage_mde(HYPS, 2, M_CUM, os.path.join(here, "mde_GF.json"))
