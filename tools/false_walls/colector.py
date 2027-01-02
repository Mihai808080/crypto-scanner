"""Colector de ziduri din registrul de ordine (BTC/ETH, perpetue Binance USDT-M). Doar date publice, fara chei, fara tranzactii.

Ce face:
- tine o copie locala a registrului de ordine (flux de diferente @depth@100ms + fotografie REST, regulile oficiale Binance);
- un "zid" = un nivel de pret cu valoare >= prag_usd si >= raport_mediana_minim x mediana nivelurilor din +-1%, la 0,02%-2% de pret,
  care sta cel putin confirmare_secunde;
- salveaza DOAR evenimente: "apare" (zidul confirmat) si "dispare" (retras / consumat / departat / oprire), plus cantitatea
  tranzactionata exact la pretul zidului cat a trait (flux aggTrade), ca sa se deosebeasca anularea de umplere;
- pentru fiecare eveniment calculeaza urmarirea la 1h / 4h / 24h / 72h din lumanari de 1 minut (functioneaza si dupa o oprire,
  cat timp istoricul Binance exista);
- noteaza acoperirea (porniri, opriri, deconectari, resincronizari), ca testul viitor sa stie unde lipsesc date;
- curata singur: comprima fisierele vechi de 2 zile, sterge ce e mai vechi de pastrare_zile, jurnal rotit (3 x 2 MB).
Oprire: fisierul STOP din acest folder (il creeaza "Opreste colector ziduri.cmd")."""
import asyncio, ctypes, gzip, json, logging, os, shutil, statistics, sys, time
from datetime import datetime, timezone, timedelta
from logging.handlers import RotatingFileHandler
import aiohttp
import numpy as np
from websockets.asyncio.client import connect

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
DATA = os.path.join(BASE, "date"); EV_DIR = os.path.join(DATA, "evenimente"); FU_DIR = os.path.join(DATA, "urmarire")
ST_DIR = os.path.join(DATA, "intern"); LOG_DIR = os.path.join(BASE, "jurnal")
for d in (EV_DIR, FU_DIR, ST_DIR, LOG_DIR): os.makedirs(d, exist_ok=True)
STOP = os.path.join(BASE, "STOP"); PIDF = os.path.join(BASE, "colector.pid"); STARE = os.path.join(BASE, "stare.json")
REST = "https://fapi.binance.com"; WSURL = "wss://fstream.binance.com/stream?streams="
HZ = {"1h": 3600_000, "4h": 4 * 3600_000, "24h": 24 * 3600_000, "72h": 72 * 3600_000}
MIN = 60_000
SYMS = CFG["simboluri"]; CONF_MS = int(CFG["confirmare_secunde"] * 1000)
DMIN, DMAX, FRAC, RATIO = CFG["distanta_minima"], CFG["distanta_maxima"], CFG["sfarsit_fractie_din_varf"], CFG["raport_mediana_minim"]

log = logging.getLogger("ziduri"); log.setLevel(logging.INFO)
_h = RotatingFileHandler(os.path.join(LOG_DIR, "colector.log"), maxBytes=2_000_000, backupCount=3, encoding="utf-8")
_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s")); log.addHandler(_h)

now_ms = lambda: int(time.time() * 1000)
day_of = lambda ms: datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d")
_disk_ok = [True, 0]


def disk_ok():
    t = time.time()
    if t - _disk_ok[1] > 300:
        _disk_ok[1] = t; free = shutil.disk_usage(BASE).free / 1e9
        _disk_ok[0] = free >= CFG["disc_liber_minim_gb"]
        if not _disk_ok[0]: log.warning("disc liber %.1f GB sub minim; nu mai scriu evenimente", free)
    return _disk_ok[0]


def write_line(folder, rec, ms):
    if not disk_ok(): return
    with open(os.path.join(folder, day_of(ms) + ".jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, separators=(",", ":")) + "\n")


def coverage(kind, **kw):
    rec = {"tip": kind, "t": now_ms(), **kw}
    if disk_ok():
        with open(os.path.join(DATA, "acoperire.jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(rec) + "\n")
    log.info("acoperire %s %s", kind, kw)


def atomic_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(obj, f)
    os.replace(tmp, path)


def rss_mb():
    try:
        class PMC(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong)] + [(n, ctypes.c_size_t) for n in (
                "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
                "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p
        ps = ctypes.windll.psapi; ps.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_ulong]
        pmc = PMC(); pmc.cb = ctypes.sizeof(PMC)
        ps.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb)
        return round(pmc.WorkingSetSize / 1e6, 1)
    except Exception:
        return None


# ---------------- registrul de ordine ----------------
class Book:
    def __init__(self, sym):
        self.sym = sym; self.thr = CFG["prag_usd"][sym]
        self.side = {"b": {}, "a": {}}; self.cov = {"b": (0.0, 0.0), "a": (0.0, 0.0)}
        self.state = "buffer"; self.buf = []; self.u = None; self.L = None; self.rec = None
        self.walls = {}; self.cand = {}; self.prices = set(); self.med = {"b": 0.0, "a": 0.0}
        self.bb = self.ba = self.mid = None; self.last_msg = 0; self.n_upd = 0; self.n_ev = 0; self.resyncing = False

    def best(self):
        b, a = self.side["b"], self.side["a"]
        self.bb = max(b) if b else None; self.ba = min(a) if a else None
        self.mid = (self.bb + self.ba) / 2 if self.bb and self.ba else None

    def dist(self, sd, p):
        return (self.mid - p) / self.mid if sd == "b" else (p - self.mid) / self.mid

    def apply(self, ev, t, only_range=None):
        ends = []
        for sd in ("b", "a"):
            book = self.side[sd]
            for ps, qs in ev[sd]:
                p = float(ps); q = float(qs)
                if only_range and not (only_range[sd][0] <= p <= only_range[sd][1]): continue
                prev = book.get(p)
                if q == 0.0: book.pop(p, None)
                else: book[p] = q
                self.n_upd += 1; k = (sd, p); w = self.walls.get(k)
                if w is not None:
                    w["q"] = q
                    if q > w["peak"]: w["peak"] = q
                    if q * p < 0.5 * self.thr or q < FRAC * w["peak"]: ends.append(k)
                elif q * p >= self.thr and k not in self.cand and only_range is None:
                    stiut = prev is not None or (self.cov[sd][0] <= p <= self.cov[sd][1])
                    self.cand[k] = (t, (prev or 0.0) if stiut else None, stiut)  # qty_inainte*pret >= prag => zid preexistent
        self.best()
        for k in ends:
            if k in self.walls: self.end(k, t, None)

    def depth_usd(self, sd):
        return sum(p * q for p, q in self.side[sd].items() if abs(p - self.mid) / self.mid <= 0.01)

    def confirm(self, t):
        if self.mid is None: return
        for k, (t0, qb, stiut) in list(self.cand.items()):
            sd, p = k; q = self.side[sd].get(p, 0.0)
            if q * p < self.thr: del self.cand[k]; continue
            if t - t0 < CONF_MS: continue
            del self.cand[k]
            d = self.dist(sd, p)
            if not (DMIN <= d <= DMAX): continue
            ratio = q * p / max(self.med[sd], 1.0)
            if ratio < RATIO: continue
            wid = f"{self.sym}-{sd}-{p}-{t}"
            self.walls[k] = {"id": wid, "t": t, "t0": t0, "q": q, "peak": q, "q0": q, "traded": 0.0, "dmin": d,
                             "touched": None, "after_gap": False, "nou": (qb * p < self.thr) if stiut else None}
            self.prices.add(p); self.n_ev += 1
            rec = {"tip": "apare", "id": wid, "sym": self.sym, "parte": "bid" if sd == "b" else "ask", "pret": p, "t": t,
                   "t_prima_vedere": t0, "qty": q, "usd": round(q * p), "raport_mediana": round(ratio, 1),
                   "mediana_usd": round(self.med[sd]), "dist_pct": round(100 * d, 4), "mid": self.mid, "best_bid": self.bb,
                   "best_ask": self.ba, "stiut_inainte": stiut, "qty_inainte": qb,
                   "nou": (qb * p < self.thr) if stiut else None, "adancime_1pct_usd": round(self.depth_usd(sd))}
            write_line(EV_DIR, rec, t); FU.schedule(rec)

    def watch(self, t):
        if self.mid is None: return
        for k, w in list(self.walls.items()):
            sd, p = k; d = self.dist(sd, p)
            if d < w["dmin"]: w["dmin"] = d
            if w["touched"] is None and ((sd == "b" and self.bb <= p) or (sd == "a" and self.ba >= p)): w["touched"] = t
            if d > 0.03: self.end(k, t, "departat")

    def end(self, k, t, reason):
        w = self.walls.pop(k); sd, p = k; self.prices.discard(p)
        at_touch = (sd == "b" and self.bb is not None and self.bb <= p) or (sd == "a" and self.ba is not None and self.ba >= p)
        decline = max(w["peak"] - w["q"], 1e-12)
        if reason is None: reason = "consumat" if (at_touch or w["traded"] >= 0.5 * decline) else "retras"
        self.n_ev += 1
        rec = {"tip": "dispare", "id": w["id"], "sym": self.sym, "parte": "bid" if sd == "b" else "ask", "pret": p, "t": t,
               "durata_s": round((t - w["t0"]) / 1000, 1), "qty_final": w["q"], "qty_varf": w["peak"], "usd_varf": round(w["peak"] * p),
               "tranzactionat_qty": round(w["traded"], 6), "scadere_qty": round(decline, 6), "motiv": reason, "la_atingere": at_touch,
               "atins_in_viata": w["touched"] is not None, "dist_min_pct": round(100 * w["dmin"], 4),
               "dist_pct": round(100 * self.dist(sd, p), 4) if self.mid else None, "mid": self.mid, "best_bid": self.bb,
               "best_ask": self.ba, "dupa_gol": w["after_gap"], "nou": w["nou"]}
        write_line(EV_DIR, rec, t); FU.schedule(rec)

    def medians(self):
        if self.mid is None: return
        for sd in ("b", "a"):
            v = [p * q for p, q in self.side[sd].items() if abs(p - self.mid) / self.mid <= 0.01]
            self.med[sd] = statistics.median(v) if v else 0.0

    def prune(self):
        if self.mid is None: return
        for sd in ("b", "a"):
            book = self.side[sd]
            for p in [p for p in book if abs(p - self.mid) / self.mid > 0.035 and (sd, p) not in self.walls]: del book[p]
        t = now_ms()
        for k in [k for k, v in self.cand.items() if t - v[0] > 600_000]: del self.cand[k]

    def trade(self, d):
        p = float(d["p"])
        if p in self.prices:
            for sd in ("b", "a"):
                w = self.walls.get((sd, p))
                if w is not None: w["traded"] += float(d["q"])

    def end_all(self, reason):
        t = now_ms()
        for k in list(self.walls): self.end(k, t, reason)
        self.cand.clear()


async def snapshot(sess, sym):
    async with sess.get(f"{REST}/fapi/v1/depth", params={"symbol": sym, "limit": 1000}, timeout=aiohttp.ClientTimeout(total=20)) as r:
        r.raise_for_status(); return await r.json()


def load_snap(bk, snap, keep_outside=True):
    rng = {}
    for sd, key in (("b", "bids"), ("a", "asks")):
        lv = [(float(p), float(q)) for p, q in snap[key]]
        lo, hi = min(p for p, _ in lv), max(p for p, _ in lv); rng[sd] = (lo, hi)
        book = bk.side[sd]
        for p in [p for p in book if lo <= p <= hi]: del book[p]
        if not keep_outside: book.clear()
        for p, q in lv:
            if q > 0: book[p] = q
        bk.cov[sd] = (lo, hi)
    return rng


def check_walls_after(bk, t):
    for k in list(bk.walls):
        sd, p = k; q = bk.side[sd].get(p, 0.0); w = bk.walls[k]; w["q"] = q
        if q * p < 0.5 * bk.thr or q < FRAC * w["peak"]: bk.end(k, t, "dupa_resincronizare")


async def full_resync(sess, bk, why):
    """Procedura oficiala: tamponez diferentele, iau fotografia, aplic ce e dupa lastUpdateId."""
    if bk.resyncing: return
    bk.resyncing = True; bk.state = "buffer"; bk.buf = []; bk.u = None
    try:
        for attempt in range(5):
            await asyncio.sleep(1.0 + attempt)
            try:
                snap = await snapshot(sess, bk.sym)
            except Exception as e:
                log.warning("%s fotografie esuata: %s", bk.sym, e); continue
            bk.L = snap["lastUpdateId"]; load_snap(bk, snap, keep_outside=True)
            for w in bk.walls.values(): w["after_gap"] = True
            bk.best(); bk.state = "live"; buf, bk.buf = bk.buf, []
            ok = True
            for ev in buf:
                if not on_depth(sess, bk, ev, replay=True): ok = False; break
            if ok:
                check_walls_after(bk, now_ms()); coverage("resincronizat", sym=bk.sym, motiv=why); return
            bk.state = "buffer"; bk.buf = []; bk.u = None
        coverage("resincronizare_esuata", sym=bk.sym, motiv=why)
    finally:
        bk.resyncing = False


def on_depth(sess, bk, ev, replay=False):
    """Intoarce False daca trebuie resincronizare."""
    t = now_ms(); bk.last_msg = t
    if bk.rec is not None: bk.rec.append(ev)
    if bk.state == "buffer": bk.buf.append(ev); return True
    if bk.u is None:
        if ev["u"] < bk.L: return True
        if ev["U"] > bk.L:
            if not replay: spawn(full_resync(sess, bk, "fotografie_veche"))
            return False
    elif ev["pu"] != bk.u:
        if not replay: spawn(full_resync(sess, bk, "gol_in_flux"))
        return False
    bk.apply(ev, t); bk.u = ev["u"]; return True


async def refresh(sess, bk):
    """Reimprospatare fara oprire: fotografia inlocuieste nivelurile din intervalul ei, apoi reaplic diferentele mai noi."""
    if bk.state != "live" or bk.u is None or bk.resyncing: return
    bk.rec = []
    try:
        snap = await snapshot(sess, bk.sym)
    except Exception as e:
        bk.rec = None; log.warning("%s reimprospatare esuata: %s", bk.sym, e); return
    rec, bk.rec = bk.rec, None; L = snap["lastUpdateId"]
    if not rec or rec[0]["U"] > L + 1 or bk.state != "live": return
    rng = load_snap(bk, snap, keep_outside=True)
    for ev in rec:
        if ev["u"] > L: bk.apply(ev, now_ms(), only_range=rng)
    bk.best(); check_walls_after(bk, now_ms())


# ---------------- urmarirea 1h/4h/24h/72h ----------------
class FollowUps:
    def __init__(self):
        self.path = os.path.join(ST_DIR, "in_asteptare.json")
        self.pending = json.load(open(self.path)) if os.path.exists(self.path) else []
        self.dirty = False; self.kl = {s: {} for s in SYMS}

    def schedule(self, rec):
        for h in HZ:
            self.pending.append({"id": rec["id"], "tip": rec["tip"], "sym": rec["sym"], "t": rec["t"], "p0": rec["mid"],
                                 "pret": rec["pret"], "parte": rec["parte"], "h": h})
        self.dirty = True

    def save(self):
        if self.dirty: atomic_json(self.path, self.pending); self.dirty = False

    async def klines(self, sess, sym, start, end):
        out = {}; s = start
        while s < end:
            async with sess.get(f"{REST}/fapi/v1/klines", params={"symbol": sym, "interval": "1m", "startTime": s, "endTime": end, "limit": 1500},
                                timeout=aiohttp.ClientTimeout(total=30)) as r:
                r.raise_for_status(); rows = await r.json()
            if not rows: break
            for k in rows:
                if k[6] < now_ms(): out[k[0]] = (float(k[2]), float(k[3]), float(k[4]))
            s = rows[-1][0] + MIN
            await asyncio.sleep(0.2)
        return out

    async def update(self, sess):
        t = now_ms(); keep = t - 77 * 3600_000
        for sym in SYMS:
            kl = self.kl[sym]
            start = max(kl) + MIN if kl else keep
            try:
                kl.update(await self.klines(sess, sym, start, t))
            except Exception as e:
                log.warning("lumanari %s: %s", sym, e)
            for k in [k for k in kl if k < keep]: del kl[k]
        done, left = 0, []; arr = {}
        for sym in SYMS:
            kl = self.kl[sym]
            if kl:
                ks = np.array(sorted(kl), dtype=np.int64); v = np.array([kl[k] for k in ks.tolist()], dtype=float)
                arr[sym] = (ks, v)
        for e in self.pending:
            end = e["t"] + HZ[e["h"]]
            if end + 2 * MIN > t: left.append(e); continue
            a0 = e["t"] // MIN * MIN; b0 = (end - 1) // MIN * MIN; A = arr.get(e["sym"])
            if A is None or A[0][0] > a0:
                try:
                    kl = await self.klines(sess, e["sym"], a0, b0 + MIN)
                except Exception as ex:
                    log.warning("lumanari vechi %s: %s", e["sym"], ex); left.append(e); continue
                if not kl: left.append(e); continue
                ks = np.array(sorted(kl), dtype=np.int64); A = (ks, np.array([kl[k] for k in ks.tolist()], dtype=float))
            ks, v = A; i0 = int(np.searchsorted(ks, a0)); i1 = int(np.searchsorted(ks, b0, side="right"))
            if i1 == 0 or ks[i1 - 1] != b0 or i1 <= i0: left.append(e); continue
            w = v[i0:i1]; hi = float(w[:, 0].max()); lo = float(w[:, 1].min()); close = float(w[-1, 2])
            bid = e["parte"] == "bid"; hit = np.nonzero(w[:, 1] <= e["pret"])[0] if bid else np.nonzero(w[:, 0] >= e["pret"])[0]
            touch = int(ks[i0 + hit[0]]) if len(hit) else None
            rec = {"tip": "urmarire", "id": e["id"], "eveniment": e["tip"], "sym": e["sym"], "h": e["h"], "t_eveniment": e["t"],
                   "t_tinta": end, "pret_inchidere": close, "ret": round(close / e["p0"] - 1, 6), "max_sus": round(hi / e["p0"] - 1, 6),
                   "max_jos": round(lo / e["p0"] - 1, 6), "atins_zid": touch is not None, "t_atins": touch,
                   "minute_lipsa": (b0 - a0) // MIN + 1 - (i1 - i0)}
            write_line(FU_DIR, rec, t); done += 1
        if done: self.pending = left; self.dirty = True; log.info("urmariri scrise: %d, in asteptare: %d", done, len(left))
        self.save()


FU = None
TASKS = set()


def spawn(coro):
    t = asyncio.get_running_loop().create_task(coro); TASKS.add(t); t.add_done_callback(TASKS.discard)


# ---------------- curatenie ----------------
def housekeeping():
    today = datetime.now(timezone.utc).date()
    for folder in (EV_DIR, FU_DIR):
        for fn in os.listdir(folder):
            try:
                d = datetime.strptime(fn[:10], "%Y-%m-%d").date()
            except ValueError:
                continue
            p = os.path.join(folder, fn)
            if (today - d).days > CFG["pastrare_zile"]: os.remove(p); log.info("sters vechi %s", fn); continue
            if fn.endswith(".jsonl") and (today - d).days >= 2:
                with open(p, "rb") as fi, gzip.open(p + ".gz", "ab") as fo: shutil.copyfileobj(fi, fo)
                os.remove(p); log.info("comprimat %s", fn)
    cov = os.path.join(DATA, "acoperire.jsonl")
    if os.path.exists(cov) and os.path.getsize(cov) > 5_000_000:
        lines = open(cov, encoding="utf-8").readlines(); open(cov, "w", encoding="utf-8").writelines(lines[len(lines) // 2:])


# ---------------- bucla principala ----------------
async def ws_loop(sess, books, stop):
    streams = "/".join(f"{s.lower()}@depth@{CFG['flux_adancime']}/{s.lower()}@aggTrade" for s in SYMS)
    backoff = 1
    while not stop.is_set():
        try:
            async with connect(WSURL + streams, max_size=2 ** 23, ping_interval=20, ping_timeout=60, open_timeout=20) as ws:
                coverage("conectat"); backoff = 1
                for bk in books.values(): spawn(full_resync(sess, bk, "conectare"))
                while not stop.is_set():
                    try:
                        raw = await asyncio.wait_for(ws.recv(), timeout=1.0)
                    except asyncio.TimeoutError:
                        continue
                    m = json.loads(raw); d = m.get("data") or {}; bk = books.get(d.get("s"))
                    if bk is None: continue
                    if d.get("e") == "depthUpdate": on_depth(sess, bk, d)
                    elif d.get("e") == "aggTrade": bk.trade(d)
        except Exception as e:
            if stop.is_set(): break
            coverage("deconectat", eroare=str(e)[:200]); log.warning("detalii deconectare", exc_info=True)
            for bk in books.values(): bk.state = "buffer"; bk.buf = []; bk.u = None
            await asyncio.sleep(backoff); backoff = min(backoff * 2, 60)


async def timers(sess, books, stop, started):
    k = 0
    while not stop.is_set():
        await asyncio.sleep(1.0); k += 1; t = now_ms()
        if os.path.exists(STOP): stop.set(); break
        for bk in books.values():
            if bk.state == "live" and bk.u is not None:
                bk.confirm(t); bk.watch(t)
                if k % 5 == 0: bk.medians()
                if k % 60 == 0: bk.prune()
                if k % (CFG["reimprospatare_carte_minute"] * 60) == 0: spawn(refresh(sess, bk))
            if bk.last_msg and t - bk.last_msg > 120_000 and bk.state == "live":
                log.warning("%s fara mesaje de 2 minute", bk.sym)
        if k % 30 == 0:
            atomic_json(STARE, {"pid": os.getpid(), "pornit": started, "acum": t, "ram_mb": rss_mb(),
                                "in_asteptare_urmarire": len(FU.pending),
                                "simboluri": {s: {"stare": b.state, "ultim_mesaj": b.last_msg, "ziduri_active": len(b.walls),
                                                  "candidati": len(b.cand), "niveluri": len(b.side["b"]) + len(b.side["a"]),
                                                  "evenimente_sesiune": b.n_ev, "actualizari": b.n_upd, "mid": b.mid}
                                              for s, b in books.items()}})
        if k % 300 == 150: FU.save()
        if k % 300 == 10:
            try:
                await FU.update(sess)
            except Exception as e:
                log.warning("urmarire: %s", e)
        if k % 3600 == 20:
            try:
                housekeeping()
            except Exception as e:
                log.warning("curatenie: %s", e)


async def main():
    global FU
    FU = FollowUps(); started = now_ms(); stop = asyncio.Event()
    books = {s: Book(s) for s in SYMS}
    coverage("pornit", simboluri=SYMS, config=CFG)
    async with aiohttp.ClientSession(headers={"User-Agent": "walls-collector"}) as sess:
        try:
            await asyncio.gather(ws_loop(sess, books, stop), timers(sess, books, stop, started))
        finally:
            for bk in books.values(): bk.end_all("oprire")
            FU.save(); coverage("oprit")


if __name__ == "__main__":
    if os.path.exists(STOP): os.remove(STOP)
    open(PIDF, "w").write(str(os.getpid()))
    try:
        asyncio.run(main())
    except Exception:
        log.exception("colectorul s-a oprit cu eroare")
    finally:
        try:
            os.remove(PIDF)
        except OSError:
            pass
        if os.path.exists(STOP): os.remove(STOP)
