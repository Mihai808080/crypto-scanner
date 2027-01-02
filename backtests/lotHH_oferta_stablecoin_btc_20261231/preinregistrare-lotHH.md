# Lot HH — preînregistrare: creșterea ofertei de stablecoin (USDT+USDC) pe 7 zile → BTC (31 dec. 2026)

Ideea 1 a lui Mihai (clasa on-chain / lichiditate crypto). Regulile sunt fixate aici și în cod (`lothh.py`, motorul sig2
din lotul ET) înainte de orice rulare cu semn. Prima etapă e doar puterea, fără semn (`mde_HH.json`).

**Unitatea:** bani, % din notional, net, o singură intrare.

## Verificarea registrului
- BW: emisiunea **zilnică** anormală (z ≥ 2 pe 90 de zile) → long BTC 24h — respins. CH: arderi z ≤ −2 → short (sărit);
  soldurile de pe burse (alt semnal). EB: stablecoin pe rețele (sărit).
- Aici semnalul e creșterea **pe 7 zile** a ofertei totale, la percentila extremă pe un an, în ambele direcții.
- Suprapunerea cu BW (`dup_HH.json`, calculată înainte de MDE): zilele cu p ≥ 0,90 vs. zilele BW: Jaccard **0,12**
  (31 de zile comune din 201 / 92); contracția: Jaccard 0,004 → sub pragul 0,5, **nu e duplicat**.

## Mecanismul și direcția (declarate dinainte, cerute de Mihai)
Stablecoin-urile noi sunt „praf de pușcă" pentru cumpărare: o creștere extremă pe 7 zile → **LONG BTC**;
o contracție extremă (răscumpărări, bani care ies) → **SHORT BTC**.

## Date (gratuite)
Oferta zilnică USDT și USDC din DeFiLlama Stablecoins (cache-ul lotului BW, până pe 28 dec. 2026). BTCUSDT perpetual Binance.

## Regula
- S(D) = USDT + USDC; x(D) = S(D)/S(D−7) − 1; p(D) = percentila lui x față de cele 365 de zile anterioare (≥ 250).
- **H1:** p ≥ 0,90 → **LONG 72h**, pauză 3 zile. **H2:** p ≤ 0,10 → **SHORT 72h**, pauză 3 zile (orizontul cerut).
- **H3:** p ≥ 0,90 → **LONG 24h**, pauză 1 zi. **H4:** p ≤ 0,10 → **SHORT 24h**, pauză 1 zi.
- Intrarea la D+1 01:00 UTC, din octombrie 2019.

## Null-uri, criterii
- Null B: motorul sig2 (același an, aceeași parte a EMA200). Null C: zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul zilei D.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 4), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HH.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 creștere ≥ p90 → long 72h | 78 | 6,11% | 4,00% | sărit, fără putere |
| H2 contracție ≤ p10 → short 72h | 155 | 5,38% | 2,50% | sărit, fără putere |
| H3 creștere ≥ p90 → long 24h | 194 | 3,59% | **1,49%** | **rulează** |
| H4 contracție ≤ p10 → short 24h | 373 | 3,34% | **1,00%** | **rulează** |

## Rezultat (`results_lotHH.json`, `run_HH.log`) — RESPINS
- H3, long 24h: net **+0,14%** (p 0,58), brut +0,28%; față de null B +0,12% (p 0,64); 1 condiție din 6.
- H4, short 24h: net **+0,07%** (p 0,67); față de null B +0,22% (p 0,21); față de null C +0,46% (p 0,011); 1 condiție din 6.
- Descriptiv (nu e ipoteză rulată): 72h pe aceleași evenimente, long +0,81% (p 0,064), short +0,48% (p 0,10). Niciunul nu bate
  null B la p < 0,05 și ambele pică fără top 5% → nu se păstrează. Variantele pe 72h cerute nu au avut putere. Contorul: +2.
