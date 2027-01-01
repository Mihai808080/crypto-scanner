# Lot HS — preînregistrare: discountul coreean extrem (kimchi negativ) → LONG BTC, 24h / 72h (1 ian. 2027)

Idea (a) a lui Mihai (a treia listă din 1 ian.): prima kimchi extremă → revenire pe BTC în 24–72h. Regulile sunt fixate aici și în
`loths.py` (motorul sig2 din lotul ET și seria `lotcf.kimchi()`, ambele neschimbate) înainte de orice rulare cu semn.

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision, slippage și funding real (evkit). O singură intrare.

## Verificarea registrului (înainte de MDE)
- **CF** = aceeași serie (prima Upbit BTC+ETH față de Binance × cursul BCE, percentila pe 90 de zile), partea de **sus**
  (p ≥ 0,90 → SHORT BTC), 24h primar, **72h raportat descriptiv** (−0,41%, p 0,23) — respins. Revenirea după prima mare e deci deja
  testată la ambele orizonturi: **sărită, nenumărată.**
- **AZ** = prima idiosincratică pe monede Upbit; **BC** = volumul coreean pe monede. Niciunul nu e partea de jos a primei de piață.
- **Partea nouă:** coada de **jos** (discount coreean, p ≤ 0,10) → LONG BTC (revenire). Nu a fost rulată niciodată; se numără.

## Regula
- p(D) = percentila lui K(D) față de cele 90 de zile anterioare (≥ 60), exact ca în CF.
- **H1:** p ≤ 0,10 → LONG BTC, 24h, pauză 1 zi. **H2:** p ≤ 0,10 → LONG BTC, 72h, pauză 3 zile. Intrare D+1 01:00 UTC (ca CF).
- Fereastra: 1 mar. 2020 – nov. 2026. Holm m = 2.
- Null B: zile din același an, aceeași parte a EMA200. Null C: zile cu 0,25 ≤ p ≤ 0,75 și randamentul zilei D potrivit.
- Câștigător = cele 6 criterii sig2 plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 2). Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.

## Idea (b) — pinning la max-pain la expirarea de vineri: sărită, nenumărată
Aceeași verificare ca în lotul HR de azi: fără open interest istoric gratuit pe strike (Deribit dă doar instantaneul, arhiva Binance ~5 luni,
~20 de expirări), deja în registru ca „fără date” (și FG). Efectul de calendar al expirării = DO (respins).

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HS.json`)
| Ipoteza | Evenimente | σ primar | MDE deff 3 (m = 2) | Decizie |
|---|---|---|---|---|
| H1 discount → LONG 24h | 390 | 2,89% | **0,78%** | **rulează** |
| H2 discount → LONG 72h | 173 | 5,09% | 2,07% | **sărit** fără putere (peste 2%) |

Rulează doar H1 (Holm rămâne m = 2, cum s-a declarat). Contorul urcă cu 1.

## Rezultat (`results_lotHS.json`, `run_HS.log`): RESPINS
- **H1** discount coreean → LONG BTC 24h: **−0,07% net** (brut +0,07%, cost 0,14%), p 0,63, n 390; mediana −0,18%, fără primele 5% −0,46%.
  Nu bate null B (percentila 75) și e sub null C. Anii: 3 din 7 pozitivi, toți aproape de zero.
- Descriptiv (72h, nu e ipoteză): −0,04%, p 0,89.
- Împreună cu CF (partea de sus): prima coreeană de piață nu dă revenire tranzacționabilă pe BTC în niciun sens.
