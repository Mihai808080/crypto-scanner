# Lot HE — preînregistrare: raportul put/call pe acțiuni CBOE la extreme → long BTC 24h / 72h, contrarian (31 dec. 2026)

Regulile sunt fixate aici și în cod (`lothe.py`, motorul sig2 din lotul ET) înainte de orice rulare cu semn.
Prima etapă e doar puterea, fără semn (`mde_HE.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Opțiuni testate până acum: CI (skew), EU (fluxul de opțiuni Deribit), DO (expirarea Deribit), EN/EQ (DVOL),
  CC (IVOL), CB (BVOL) — toate pe opțiuni **crypto**. Sentimentul din opțiunile pe **acțiuni SUA** (put/call CBOE)
  nu apare → idee nouă.
- Cerința lui Mihai ideea 3 (USD/JPY scade brusc → short BTC 72h) = **duplicat exact** al lui ET-H1 (același
  semnal, 72h măsurat descriptiv: +0,37% net, p 0,45) → sărită, nenumărată; înlocuită cu lotul HG (cupru/aur).

## Mecanismul și direcția (literatură, declarate dinainte)
Un raport put/call ridicat = frică/acoperire excesivă la investitorii de retail; literatura de sentiment
(de ex. Pan & Poteshman 2006; folosirea clasică contrarian a raportului CBOE) îl tratează ca semnal contrarian:
după frica extremă, activele de risc revin. → **LONG BTC**.

## Date (gratuite)
- CBOE, fișierele zilnice publice de statistici (`cdn.cboe.com/data/us/options/market_statistics/daily/`), câmpul
  „EQUITY PUT/CALL RATIO”, zilele lucrătoare 2019-10-01 … 2026-12-30 (`.cache/lotHE/pc.json`).
- BTCUSDT perpetual Binance (evkit).

## Regula
- PC(D) = raportul put/call pe acțiuni din ziua D (ședința SUA).
- p(D) = percentila lui PC față de cele 252 de zile de tranzacționare anterioare (≥ 200).
- **H1:** p ≥ 0,90 → **LONG BTC 24h**, pauză 1 zi.
- **H2:** p ≥ 0,90 → **LONG BTC 72h**, pauză 3 zile.
- Intrarea la D+1 01:00 UTC (după închiderea ședinței SUA).

## Null-uri, criterii
- Null B: motorul sig2. Null C: zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul BTC din ziua D.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 2), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 2), nesemnat. Ce nu trece se sare și nu se numără.

## Date descărcate
1.818 zile cu valoare (2019-10-07 … 2026-12-30, ~250 pe an; zilele fără fișier = sărbători) (`fetch_pc.log`).

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HE.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 put/call ≥ p90 → long 24h | 181 | 3,08% | **1,22%** | **rulează** |
| H2 put/call ≥ p90 → long 72h | 125 | 5,32% | 2,54% | sărit, fără putere |

## Rezultat (`results_lotHE.json`, `run_HE.log`) — RESPINS
- H1, 24h: net **−0,17%** (p 0,45), brut −0,03%; față de null B −0,04% (p 0,85); față de null C −0,18%; câștig 45%.
- *Descriptiv, nu contează:* pe 72h, după put/call ridicat BTC **scade** în continuare (net −0,91% pentru long, p 0,022),
  dar 72h era H2, sărit fără putere înainte de rulare; nu se distinge de null B (p 0,25) și vine mai ales din 2022
  (88 din 181 de evenimente, piață în scădere) → regim, nu semnal; nu se păstrează. Contorul: +1.
