# Lot HB — preînregistrare: structura la termen a VIX (VIX/VIX3M) → BTC 24h / 72h (31 dec. 2026)

Regulile sunt fixate aici și în cod (`lothb.py`, motorul sig2 din lotul ET) înainte de orice rulare cu semn.
Prima etapă e doar puterea, fără semn (`mde_HB.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare (motorul sig2).

## Verificarea registrului
- CN-H3: **saltul** de VIX într-o zi (≥ p90) → short BTC 24h — sărit fără putere (MDE 2,07%).
- GN: structura la termen a futures VIX → **VXX** (nu BTC) — sărit fără putere.
- ET: șocuri risk-off (yen, HYG) → short BTC — respins.
- **Starea** structurii la termen (VIX față de VIX3M, backwardation / contango adânc) aplicată pe BTC nu apare în
  niciun lot → ideea e nouă și se socotește (ipotezele rulate cu semn).

## Mecanismul și direcția (din literatură, declarate dinainte)
- Backwardation (VIX ≥ VIX3M) = frică acută, cererea de protecție pe termen scurt depășește termenul lung. Literatura
  pe acțiuni (de ex. Simon & Campasano 2014; Fassas & Hourvouzis 2019) găsește randamente **peste medie** după
  backwardation (capitularea trece). Ipoteza: BTC, activ de risc, revine → **LONG**.
- Contango adânc (raport mic, complezență) = risc subevaluat → ipoteza oglindă: **SHORT**.

## Date (gratuite)
- Yahoo, bare zilnice din 2017: `^VIX`, `^VIX3M` (închideri; `.cache/lotHB/`).
- BTCUSDT perpetual Binance (evkit), din sept. 2019.

## Regula
- R(D) = VIX(D) / VIX3M(D), închideri din aceeași zi de tranzacționare SUA.
- p(D) = percentila lui R față de cele 252 de zile de tranzacționare anterioare (≥ 200).
- **H1:** R ≥ 1,00 → **LONG BTC 24h**, pauză 1 zi.
- **H2:** R ≥ 1,00 → **LONG BTC 72h**, pauză 3 zile.
- **H3:** p ≤ 0,10 (contango adânc relativ) și R < 1 → **SHORT BTC 24h**, pauză 1 zi.
- **H4:** ca H3 → **SHORT BTC 72h**, pauză 3 zile.
- Intrarea e la D+1 01:00 UTC (după închiderea VIX de la 16:15 New York, în ambele regimuri de oră de vară).

## Null-uri, criterii
- **Null B:** motorul sig2 (același an, aceeași parte a EMA 200 a BTC, ≥ 14 zile distanță).
- **Null C:** zile cu 0,3 ≤ p ≤ 0,7 și R < 1, potrivite pe randamentul BTC din ziua D.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 4), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar al ipotezei ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HB.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 backwardation → long 24h | 126 | 5,50% | 2,83% | sărit, fără putere |
| H2 backwardation → long 72h | 68 | 8,29% | 5,81% | sărit, fără putere |
| H3 contango adânc → short 24h | 217 | 2,51% | **0,98%** | **rulează** |
| H4 contango adânc → short 72h | 121 | 4,48% | 2,35% | sărit, fără putere |

## Rezultat (`results_lotHB.json`, `run_HB.log`) — RESPINS
- H3, 24h: net **−0,10%** (p 0,57), brut +0,04%, cost 0,14%; față de null B +0,19% (p 0,27, percentila 0,83);
  față de null C −0,02%; câștig 49%; 3 din 6 ani pozitivi (anii cu n ≥ 20: 0 din 3). 72h descriptiv: −0,30%.
- 0 din 6 criterii. Contorul: +1 (doar H3 s-a rulat cu semn).
