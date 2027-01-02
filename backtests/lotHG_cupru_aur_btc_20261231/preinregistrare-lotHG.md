# Lot HG — preînregistrare: raportul cupru/aur (CPER/GLD) → BTC 24h / 72h (31 dec. 2026)

Înlocuitor ales de mine pentru ideea 3 a lui Mihai (USD/JPY → short BTC 72h = duplicat exact ET-H1).
Regulile sunt fixate aici și în cod (`lothg.py`, motorul sig2 din lotul ET) înainte de orice rulare cu semn.
Prima etapă e doar puterea, fără semn (`mde_HG.json`).

**Unitatea:** bani, % din notional, net, o singură intrare.

## Verificarea registrului
- DU: aurul la șocuri macro (alt semnal: aurul ca refugiu după evenimente) — respins; FP: petrol/KOSPI — respins.
- **Cuprul** și raportul cupru/aur nu apar în niciun lot → idee nouă.

## Mecanismul și direcția (declarate dinainte)
Raportul cupru/aur e un termometru clasic al apetitului de risc / al creșterii (cuprul = cerere industrială, aurul =
refugiu). O creștere bruscă = trecere spre risc → **LONG BTC**; o cădere bruscă = fugă spre siguranță → **SHORT BTC**.

## Date (gratuite)
- Yahoo, bare zilnice din 2017: `CPER` (fondul de cupru, futures) și `GLD`, prețuri ajustate (fondurile evită
  salturile de rollover ale futures-urilor continue) (`.cache/lotHG/`). BTCUSDT perpetual Binance (evkit).

## Regula
- x(D) = Δ ln(CPER_adj/GLD_adj) față de ziua de tranzacționare anterioară (pauze ≤ 5 zile).
- p(D) = percentila lui x față de 252 de zile anterioare (≥ 200).
- **H1:** p ≥ 0,90 → **LONG BTC 24h**, pauză 1 zi. **H2:** ca H1, **72h**, pauză 3 zile.
- **H3:** p ≤ 0,10 → **SHORT BTC 24h**, pauză 1 zi. **H4:** ca H3, **72h**, pauză 3 zile.
- Intrarea la D+1 01:00 UTC.

## Null-uri, criterii
- Null B: motorul sig2. Null C: zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul BTC din ziua D.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 4), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HG.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 cupru/aur urcă brusc → long 24h | 173 | 3,39% | **1,49%** | **rulează** |
| H2 idem → long 72h | 153 | 6,07% | 2,84% | sărit, fără putere |
| H3 cupru/aur cade brusc → short 24h | 187 | 3,61% | **1,53%** | **rulează** |
| H4 idem → short 72h | 160 | 6,90% | 3,15% | sărit, fără putere |

## Rezultat (`results_lotHG.json`, `run_HG.log`) — RESPINS
- H1, 24h: net **−0,35%** (p 0,17), brut −0,21%; față de null B −0,27%; 1 din 7 ani pozitivi.
- H3, 24h: net **−0,34%** (p 0,20), brut −0,20%; față de null B −0,14%; 2 din 7 ani pozitivi.
- Ambele direcții pierd (BTC nu urmează raportul cupru/aur a doua zi). 0 din 6 criterii. Contorul: +2.
