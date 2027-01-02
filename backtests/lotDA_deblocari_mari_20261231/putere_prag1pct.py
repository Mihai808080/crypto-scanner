import sys, json
sys.path.insert(0, "D:/cs-wt-lotAY/backtests/lotDA_deblocari_mari_20261231")
import lotda as A

if __name__ == "__main__":
    A.MIN_SIZE = 0.01
    ev, info = A.events()
    print(info, flush=True)
    out = {"info": info, "MIN_SIZE": 0.01}
    for tag, (_, hp) in A.HYP.items():
        s = [e for e in ev if e["hyp"] == tag]
        if len(s) > 20:
            out[tag] = A.K.mde(s, [str(hp)], ckey=A.K.day_key, m_lot=1, m_cum=400)
            print(tag, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out[tag].items()}, flush=True)
    json.dump(out, open("D:/cs-wt-lotAY/backtests/lotDA_deblocari_mari_20261231/mde_DA_prag1pct.json", "w"), indent=1)
