#!/usr/bin/env python3
"""Filtru calendar pe DCA-1H: V1 zile 1-12, V2 luna +-3z directional, V3 intersectie.
Reguli: variante-preregistrate-2026-12-28.md. Submultimi ale trade-urilor bazei lot 6."""
import json, math, os, sys
from datetime import datetime, timezone
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CACHE = os.path.join(REPO, "backtests/search/.cache")
sys.path.insert(0, REPO); os.chdir(REPO)
import journal2  # noqa
from backtests.search import data, engine, hypotheses as H, stats2
from backtests.pb2 import stats

END_MS = 1797206400000
SYNODIC = 29.530588853
REF_NEW = datetime(2000,1,6,18,14,tzinfo=timezone.utc).timestamp()

def moon_age_days(ts_ms):
    return ((ts_ms/1000 - REF_NEW)/86400) % SYNODIC

def dist_days(age, target):  # target 0=new, SYNODIC/2=full
    d = abs(age-target) % SYNODIC
    return min(d, SYNODIC-d)

def v1(t): return datetime.fromtimestamp(t["sig_ts"]/1000, timezone.utc).day <= 12
def v2(t):
    age = moon_age_days(t["sig_ts"])
    return dist_days(age, SYNODIC/2) <= 3 if t["dir"]==1 else dist_days(age, 0) <= 3

def agg(ts, oos_months):
    if not ts: return {"n":0}
    rs=[t["r_net"] for t in ts]
    ci=stats.cluster_ci(rs,[stats.day_key(t["entry_ts"]) for t in ts])
    return {"n":len(ts),"exp":sum(rs)/len(rs),"sumR":sum(rs),
            "r_per_month":sum(rs)/oos_months,
            "ci":[ci["lo"],ci["hi"]],"se":ci["se"],"clusters":ci["clusters"],
            "p":stats2.p_from_ci(ci),
            "pf":stats.profit_factor(rs),"win":sum(1 for r in rs if r>0)/len(ts),
            "long_n":sum(1 for t in ts if t["dir"]==1),
            "short_n":sum(1 for t in ts if t["dir"]==-1)}

def main():
    hyp=H.BY_ID_LOT6["DCA-1H"]
    ds1=data.load_tf("1h",END_MS,CACHE); ds4=data.load_tf("4h",END_MS,CACHE)
    fund=data.load_funding(END_MS,CACHE)
    bars_by={s:data.to_bars(d["rows"]) for s,d in ds1.items()}
    ctx_by={s:data.to_bars(d["rows"]) for s,d in ds4.items()}
    start=data.window_start("1h",END_MS,hyp["months"])
    bounds=stats.fold_bounds(start,END_MS)
    oos_months=(bounds[-1]-bounds[1])/(30.4375*86400000)
    trades=[]
    for sym,bars in bars_by.items():
        _,tr=engine.process(sym,bars,fund.get(sym,[]),hyp,start,None,ctx_bars=ctx_by[sym])
        trades.extend(tr)
    folds,excl=stats.assign_folds(trades,bounds)
    train=folds[0]; oos=[t for f in range(1,5) for t in folds[f]]
    # MDE inainte de cifre OOS variante: sigma train, n asteptat din baseline
    rs_tr=[t["r_net"] for t in train]
    sd=math.sqrt(sum((r-sum(rs_tr)/len(rs_tr))**2 for r in rs_tr)/(len(rs_tr)-1))
    print("train n",len(train),"sigma",round(sd,4),"oos_months",round(oos_months,2),"excl",excl)
    for name,frac in [("V1",0.40),("V2",0.237),("V3",0.40*0.237)]:
        n_exp=round(1002*frac)
        print("MDE",name,"n_asteptat~",n_exp,"mde_effect_R",round(stats.mde_effect(sd,n_exp),4),
              "n_necesar_0.15R",stats.mde_n(sd))
    base=agg(oos,oos_months)
    print("BASE",json.dumps(base))
    out={"base":base,"oos_months":oos_months,"train_n":len(train),"sigma_train":sd,"variants":{}}
    pvals={}
    for name,f in [("V1",v1),("V2",v2),("V3",lambda t: v1(t) and v2(t))]:
        sub=[t for t in oos if f(t)]; comp=[t for t in oos if not f(t)]
        a=agg(sub,oos_months); c=agg(comp,oos_months)
        # pereche: diferenta sub - complement, CI cluster pe zi (influenta pe zi)
        # estimare: bootstrap-free, delta method pe clustere zi
        days={}
        for t in sub: days.setdefault(stats.day_key(t["entry_ts"]),[0,0,0,0])[0]+=t["r_net"]; days[stats.day_key(t["entry_ts"])][1]+=1
        for t in comp:
            d=days.setdefault(stats.day_key(t["entry_ts"]),[0,0,0,0]); d[2]+=t["r_net"]; d[3]+=1
        ms=a["exp"]; mc=c["exp"]; ns=len(sub); nc=len(comp)
        infl=[(s0-ms*n0)/ns-(s1-mc*n1)/nc for s0,n0,s1,n1 in days.values()]
        g=len(infl); se=math.sqrt(g/(g-1)*sum(x*x for x in infl))
        tq=stats.t_quantile(0.975,g-1)
        diff=ms-mc
        a["complement"]=c; a["share_n"]=ns/len(oos)
        a["diff_vs_complement"]={"diff":diff,"ci":[diff-tq*se,diff+tq*se],"se":se,
                                 "p":stats2.t_two_sided_p(diff/se,g-1) if se else 1.0}
        a["folds"]={str(k):agg([t for t in sub if t in folds[k]],oos_months) for k in range(1,5)}
        a["years"]={str(y):agg([t for t in sub if datetime.fromtimestamp(t["entry_ts"]/1000,timezone.utc).year==y],oos_months)
                    for y in sorted({datetime.fromtimestamp(t["entry_ts"]/1000,timezone.utc).year for t in sub})}
        a["symbols"]={s2:agg([t for t in sub if t["sym"]==s2],oos_months) for s2 in sorted({t["sym"] for t in sub})}
        a["long"]=agg([t for t in sub if t["dir"]==1],oos_months)
        a["short"]=agg([t for t in sub if t["dir"]==-1],oos_months)
        out["variants"][name]=a; pvals[name]=a["p"]
        print(name,json.dumps({k:a[k] for k in ("n","exp","r_per_month","ci","p","pf","win","share_n")}),
              "comp_exp",round(mc,4),"diff",round(diff,4),"diff_ci",[round(x,4) for x in a["diff_vs_complement"]["ci"]],
              "diff_p",round(a["diff_vs_complement"]["p"],4))
    out["holm_m3"]=stats2.holm(pvals,0.05,3)
    out["holm_m84"]=stats2.holm(pvals,0.05,84)
    print("HOLM m3",out["holm_m3"],"m84",out["holm_m84"],"pvals",pvals)
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"results_calendar.json"),"w"),indent=1)
if __name__=="__main__": main()
