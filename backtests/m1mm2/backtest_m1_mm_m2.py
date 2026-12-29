#!/usr/bin/env python3
"""Independent verification backtest M1/MM/M2 (MSS 8h + Fibonacci).
Rules exactly as received from Mihai 2026-12-24. Declared interpretations:
- EMA200 seeded with SMA of first 200 closes; signals only when EMA defined.
- ATR14 Wilder seeded SMA of first 14 TR.
- A swing is consumed by the first close beyond it, whether EMA filter passes or not.
- Base = min low from swing candle to signal candle inclusive (first occurrence);
  peak = max high from base candle to signal candle inclusive (mirror short).
- While unfilled, a new extreme moves peak/top and levels AND target; stop fixed.
  After first fill everything fixed.
- Pending setup counts as the one position per coin; new signals ignored while
  a setup is pending or a position open (swings still consumed by closes beyond).
- Limit fill at level, or at open if candle opens beyond level (gap in favour).
- Intrabar order: gap-stop at open; fills; stop (SL-first vs target); target
  (not on first-fill candle). Time exit at close of first_fill+100 if not exited.
- Expiry: limit orders live signal+1 .. signal+30 inclusive.
- Cost 0.07% per side on filled weight. No funding (Binance futures API 451 here).
- Trade % return = sum_i w_i*dir*(exit-entry_i)/entry_i - 0.0007*(sum w_i + sum w_i)
  (allocation-weighted, as author PF).
- R (from 2026-12-29, lot AX, Mihai's rule): MONEY on the TOTAL allocated risk of the ladder,
  R = tw*|avg_entry-stop| * R_filled / sum_all_levels(w*|level-stop|), so a full fill stopped out loses 1.
  The old filled-part unit R_filled = dir*(exit-avg_entry)/|avg_entry-stop| - 0.0007*(avg_entry+exit)/|avg_entry-stop|
  is kept as R_filled for comparison only (it counts partial fills, which win by construction, at full weight).
"""
import gzip, json, math, os, random, statistics, time
from datetime import datetime, timezone
import requests
import sys as _sys
_sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from backtests import money

SYMBOLS = ["BTC","ETH","SOL","DOGE","XRP","ADA","LINK","AVAX","DOT","NEAR","ARB","LTC"]
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
START_MS = int(datetime(2020,1,1,tzinfo=timezone.utc).timestamp()*1000)
END_MS = int(datetime(2026,12,24,tzinfo=timezone.utc).timestamp()*1000)
H8 = 8*3600*1000

def download(sym):
    os.makedirs(DATA, exist_ok=True)  # prima rulare: folderul data/ nu există încă
    path = os.path.join(DATA, f"{sym}USDT_1h.json.gz")
    if os.path.exists(path):
        with gzip.open(path,"rt") as f: return json.load(f)
    rows, start = [], START_MS
    s = requests.Session()
    while start < END_MS:
        for attempt in range(8):
            r = s.get("https://data-api.binance.vision/api/v3/klines",
                      params=dict(symbol=sym+"USDT", interval="1h", startTime=start,
                                  endTime=END_MS, limit=1000), timeout=30)
            if r.status_code not in (429,418): break
            time.sleep(60*(attempt+1))
        r.raise_for_status()
        batch = r.json()
        if not batch: break
        rows += [[int(b[0]), float(b[1]), float(b[2]), float(b[3]), float(b[4])] for b in batch]
        nxt = int(batch[-1][0]) + 3600*1000
        if nxt <= start: break
        start = nxt
        if len(batch) < 1000: break
        time.sleep(0.35)
    rows = [r for r in rows if r[0] < END_MS]
    with gzip.open(path,"wt") as f: json.dump(rows,f)
    return rows

def to_8h(rows1h):
    out = {}
    for ts,o,h,l,c in rows1h:
        b = ts - (ts % H8)
        if b not in out: out[b] = [b,o,h,l,c,1]
        else:
            x = out[b]; x[2]=max(x[2],h); x[3]=min(x[3],l); x[4]=c; x[5]+=1
    # keep only complete 8h candles
    return [v[:5] for k,v in sorted(out.items()) if v[5]==8]

def ema_series(closes, n=200):
    out=[None]*len(closes)
    if len(closes)<n: return out
    k=2/(n+1); e=sum(closes[:n])/n; out[n-1]=e
    for i in range(n,len(closes)):
        e = closes[i]*k + e*(1-k); out[i]=e
    return out

def atr_series(bars, n=14):
    out=[None]*len(bars); trs=[]
    for i,b in enumerate(bars):
        if i==0: tr=b[2]-b[3]
        else:
            pc=bars[i-1][4]; tr=max(b[2]-b[3], abs(b[2]-pc), abs(b[3]-pc))
        trs.append(tr)
        if i==n-1: out[i]=sum(trs[:n])/n
        elif i>=n: out[i]=(out[i-1]*(n-1)+tr)/n
    return out

VARIANTS = {
 "M1": dict(k=3, levels=[0.382,0.5,0.618], weights=[0.30,0.30,0.40], ext=1.0),
 "MM": dict(k=3, levels=[0.5,0.68,0.78],   weights=[0.30,0.30,0.40], ext=1.0),
 "M2": dict(k=2, levels=[0.382,0.5,0.618], weights=[0.30,0.30,0.40], ext=0.618),
}

def run_symbol(sym, bars, cfg):
    k=cfg["k"]; closes=[b[4] for b in bars]
    ema=ema_series(closes); atr=atr_series(bars)
    n=len(bars)
    # swing confirmation: swing at i known at close of i+k
    swing_high_at={}  # confirm index -> (swing idx, price)
    swing_low_at={}
    for i in range(k, n-k):
        h=bars[i][2]; l=bars[i][3]
        if all(h>bars[j][2] for j in range(i-k,i)) and all(h>=bars[j][2] for j in range(i+1,i+k+1)):
            swing_high_at[i+k]=(i,h)
        if all(l<bars[j][3] for j in range(i-k,i)) and all(l<=bars[j][3] for j in range(i+1,i+k+1)):
            swing_low_at[i+k]=(i,l)
    last_sh=None; last_sl=None  # (idx, price, used)
    trades=[]; setup=None
    for i in range(n):
        ts,o,h,l,c=bars[i]
        if i in swing_high_at: last_sh=[swing_high_at[i][0], swing_high_at[i][1], False]
        if i in swing_low_at: last_sl=[swing_low_at[i][0], swing_low_at[i][1], False]
        # --- manage active setup (orders live from signal+1) ---
        if setup is not None and i>setup["signal"]:
            d=setup["dir"]; filled_now=False
            # gap beyond stop at open (only if already filled)
            exit_price=None; exit_reason=None
            if setup["fills"] and ((d==1 and o<=setup["stop"]) or (d==-1 and o>=setup["stop"])):
                exit_price, exit_reason = o, "stop_gap"
            if exit_price is None:
                # fills
                for li,(lvl,w) in enumerate(zip(setup["level_prices"], cfg["weights"])):
                    if li in setup["filled_idx"]: continue
                    if d==1 and l<=lvl:
                        fp=min(o,lvl) if o<lvl else lvl
                        setup["fills"].append((w,fp,i)); setup["filled_idx"].add(li); filled_now=True
                    elif d==-1 and h>=lvl:
                        fp=max(o,lvl) if o>lvl else lvl
                        setup["fills"].append((w,fp,i)); setup["filled_idx"].add(li); filled_now=True
                if setup["fills"] and setup["first_fill"] is None:
                    setup["first_fill"]=i
                # move peak while still unfilled (after checking fills this candle:
                # a new extreme in the same candle as no fill updates levels for next candle)
                if not setup["fills"]:
                    if d==1 and h>setup["peak"]:
                        setup["peak"]=h; recompute(setup,cfg)
                    elif d==-1 and l<setup["peak"]:
                        setup["peak"]=l; recompute(setup,cfg)
                # stop / target
                if setup["fills"]:
                    if (d==1 and l<=setup["stop"]) or (d==-1 and h>=setup["stop"]):
                        exit_price, exit_reason = setup["stop"], "stop"
                    elif i!=setup["first_fill"] and ((d==1 and h>=setup["target"]) or (d==-1 and l<=setup["target"])):
                        exit_price = max(o,setup["target"]) if d==1 and o>setup["target"] else \
                                     min(o,setup["target"]) if d==-1 and o<setup["target"] else setup["target"]
                        exit_reason="target"
                    elif i>=setup["first_fill"]+100:
                        exit_price, exit_reason = c, "time"
                elif i>=setup["signal"]+30:
                    setup=None  # expired, no fill
            if exit_price is not None and setup is not None:
                trades.append(close_trade(sym,setup,exit_price,exit_reason,i,bars))
                setup=None
        # --- signal detection at close i ---
        sig=None
        if last_sh and not last_sh[2] and c>last_sh[1]:
            last_sh[2]=True; sig=(1,last_sh[0])
        elif last_sl and not last_sl[2] and c<last_sl[1]:
            last_sl[2]=True; sig=(-1,last_sl[0])
        if sig and setup is None and ema[i] is not None and atr[i] is not None:
            d,sw=sig
            if (d==1 and c>ema[i]) or (d==-1 and c<ema[i]):
                if d==1:
                    base_i=min(range(sw,i+1), key=lambda j:bars[j][3]); base=bars[base_i][3]
                    peak=max(bars[j][2] for j in range(base_i,i+1))
                    stop=base-0.3*atr[i]
                else:
                    base_i=max(range(sw,i+1), key=lambda j:bars[j][2]); base=bars[base_i][2]
                    peak=min(bars[j][3] for j in range(base_i,i+1))
                    stop=base+0.3*atr[i]
                if peak!=base:
                    setup=dict(dir=d,signal=i,base=base,peak=peak,stop=stop,atr=atr[i],
                               fills=[],filled_idx=set(),first_fill=None)
                    recompute(setup,cfg)
    return trades

def recompute(setup,cfg):
    d,base,peak=setup["dir"],setup["base"],setup["peak"]; length=abs(peak-base)
    setup["level_weights"]=list(cfg["weights"])
    if d==1:
        setup["level_prices"]=[peak-lv*length for lv in cfg["levels"]]
        setup["target"]=peak+cfg["ext"]*length
    else:
        setup["level_prices"]=[peak+lv*length for lv in cfg["levels"]]
        setup["target"]=peak-cfg["ext"]*length

def close_trade(sym,setup,exit_price,reason,exit_i,bars):
    d=setup["dir"]; fills=setup["fills"]; tw=sum(w for w,_,_ in fills)
    avg=sum(w*p for w,p,_ in fills)/tw
    risk=abs(avg-setup["stop"])
    pct=sum(w*d*(exit_price-p)/p for w,p,_ in fills) - 0.0007*2*tw
    R_filled=d*(exit_price-avg)/risk - 0.0007*(avg+exit_price)/risk
    alloc=money.allocated_risk(list(zip(setup["level_prices"],setup["level_weights"])),setup["stop"])
    R=money.to_money(R_filled,tw*risk,alloc)
    return dict(symbol=sym,dir=d,signal_ts=bars[setup["signal"]][0],
                first_fill_ts=bars[setup["first_fill"]][0],exit_ts=bars[exit_i][0],
                exit_reason=reason,avg_entry=avg,stop=setup["stop"],target=setup["target"],
                exit=exit_price,filled_weight=tw,n_fills=len(fills),pct=pct,R=R,R_filled=R_filled,risk_filled_share=tw*risk/alloc,
                stop_pct=risk/avg*100, stop_atr=risk/setup["atr"],
                hold_candles=exit_i-setup["first_fill"])

def pf(vals):
    g=sum(v for v in vals if v>0); l=-sum(v for v in vals if v<0)
    return g/l if l>0 else float("inf")

def ci_cluster_day(trades, reps=2000, seed=42):
    by_day={}
    for t in trades:
        day=datetime.fromtimestamp(t["exit_ts"]/1000,timezone.utc).date().isoformat()
        by_day.setdefault(day,[]).append(t["R"])
    days=list(by_day.values()); rng=random.Random(seed); means=[]
    for _ in range(reps):
        vals=[]
        for _ in range(len(days)): vals+=days[rng.randrange(len(days))]
        means.append(sum(vals)/len(vals))
    means.sort()
    return means[int(0.025*reps)], means[int(0.975*reps)]

def stats(name,trades,months):
    trades=sorted(trades,key=lambda t:t["exit_ts"])
    R=[t["R"] for t in trades]; P=[t["pct"] for t in trades]
    cum=peak=mdd=0.0
    for r in R:
        cum+=r; peak=max(peak,cum); mdd=max(mdd,peak-cum)
    streak=mx=0
    for r in R:
        streak=streak+1 if r<0 else 0; mx=max(mx,streak)
    top5=sorted(R,reverse=True)[:5]
    cut=max(1,int(math.ceil(0.05*len(P))))
    p_sorted=sorted(P,reverse=True)
    years={}
    for t in trades:
        y=datetime.fromtimestamp(t["exit_ts"]/1000,timezone.utc).year
        years.setdefault(y,[]).append(t["pct"])
    lo,hi=ci_cluster_day(trades)
    def sub(d):
        s=[t for t in trades if t["dir"]==d]
        return dict(n=len(s),pf_pct=pf([t["pct"] for t in s]),
                    exp_R=sum(t["R"] for t in s)/len(s) if s else None,
                    win=sum(1 for t in s if t["pct"]>0)/len(s)*100 if s else None)
    return dict(variant=name,n=len(trades),
        win_pct=sum(1 for p in P if p>0)/len(P)*100, pf_pct=pf(P), pf_R=pf(R),
        exp_R=sum(R)/len(R), ci95_R=[lo,hi], sum_R=sum(R), R_per_month=sum(R)/months,
        trades_per_month=len(trades)/months, maxDD_R=mdd, max_loss_streak=mx,
        median_stop_pct=statistics.median(t["stop_pct"] for t in trades),
        median_stop_atr=statistics.median(t["stop_atr"] for t in trades),
        p90_stop_pct=sorted(t["stop_pct"] for t in trades)[int(0.9*len(trades))],
        pf_pct_no_top5pct=pf(p_sorted[cut:]),
        top5_share_sumR=sum(top5)/sum(R)*100 if sum(R)!=0 else None,
        long=sub(1), short=sub(-1),
        pf_by_year={y:round(pf(v),3) for y,v in sorted(years.items())},
        n_by_year={y:len(v) for y,v in sorted(years.items())},
        exit_reasons={r:sum(1 for t in trades if t["exit_reason"]==r)
                      for r in sorted(set(t["exit_reason"] for t in trades))},
        avg_filled_weight=sum(t["filled_weight"] for t in trades)/len(trades),
        median_hold_days=statistics.median(t["hold_candles"] for t in trades)/3)

def main():
    coverage={}; all_bars={}
    for sym in SYMBOLS:
        rows=download(sym); bars=to_8h(rows); all_bars[sym]=bars
        coverage[sym]=dict(bars_1h=len(rows),bars_8h=len(bars),
            first=datetime.fromtimestamp(bars[0][0]/1000,timezone.utc).isoformat() if bars else None,
            last=datetime.fromtimestamp(bars[-1][0]/1000,timezone.utc).isoformat() if bars else None)
        print(sym, coverage[sym], flush=True)
    months=(END_MS-START_MS)/1000/86400/30.44
    results={}
    for name,cfg in VARIANTS.items():
        trades=[]
        for sym in SYMBOLS: trades+=run_symbol(sym,all_bars[sym],cfg)
        results[name]=stats(name,trades,months)
        with open(os.path.join(HERE,f"trades_{name}.json"),"w") as f: json.dump(trades,f)
        print(name, json.dumps(results[name],indent=1), flush=True)
    with open(os.path.join(HERE,"results.json"),"w") as f:
        json.dump(dict(coverage=coverage,months=months,results=results),f,indent=1)

if __name__=="__main__": main()
