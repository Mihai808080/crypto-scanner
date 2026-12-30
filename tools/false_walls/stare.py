"""Arata pe scurt daca colectorul merge si cat a strans."""
import json, os, subprocess, time
from datetime import datetime, timezone
BASE = os.path.dirname(os.path.abspath(__file__))
pidf = os.path.join(BASE, "colector.pid")
def alive(pid):
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH", "/FO", "CSV"], capture_output=True, text=True).stdout
    return "python" in out.lower()
pid = open(pidf).read().strip() if os.path.exists(pidf) else None
merge = bool(pid) and alive(pid)
print("Colectorul de ziduri:", "MERGE" if merge else "OPRIT")
st = os.path.join(BASE, "stare.json")
if merge and os.path.exists(st):
    s = json.load(open(st)); now = time.time() * 1000
    print(f"  pornit acum {(now - s['pornit']) / 3600000:.1f} ore, memorie {s.get('ram_mb')} MB, ultima stare acum {(now - s['acum']) / 1000:.0f} s")
    for sym, v in s["simboluri"].items():
        age = (now - v["ultim_mesaj"]) / 1000 if v["ultim_mesaj"] else None
        print(f"  {sym}: {v['stare']}, pret {v['mid']}, ziduri active {v['ziduri_active']}, evenimente in sesiune {v['evenimente_sesiune']}, "
              f"ultim mesaj acum {age:.0f} s" if age is not None else f"  {sym}: astept date")
    print(f"  urmariri in asteptare: {s['in_asteptare_urmarire']}")
ev = os.path.join(BASE, "date", "evenimente"); tot = 0; size = 0
for root, _, files in os.walk(os.path.join(BASE, "date")):
    for f in files: size += os.path.getsize(os.path.join(root, f))
today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
p = os.path.join(ev, today + ".jsonl")
n = sum(1 for _ in open(p, encoding="utf-8")) if os.path.exists(p) else 0
print(f"  evenimente azi (UTC): {n}; fisiere de date: {len(os.listdir(ev)) if os.path.isdir(ev) else 0} zile; spatiu folosit: {size / 1e6:.1f} MB")
