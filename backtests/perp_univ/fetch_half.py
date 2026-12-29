"""Descarca klines + funding doar pentru jumatatea ceruta (A acum; seiful B abia la lotul Z)."""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
import data
h = sys.argv[1]
u = json.load(open("universe.json", encoding="utf-8"))
syms = [r["symbol"] for r in u["A"]] if h == "A" else u["B_seif"]
t0 = time.time(); done = [0]
def one(s):
    data.klines(s); data.funding(s); done[0] += 1
    if done[0] % 20 == 0: print(done[0], round(time.time() - t0), flush=True)
with ThreadPoolExecutor(12) as ex: list(ex.map(one, syms))
print("gata", len(syms), round(time.time() - t0), flush=True)
