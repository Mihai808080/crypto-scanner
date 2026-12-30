# Lot EY — preînregistrare: lichidările zilnice agregate pe BTC și ETH → revenire (31 dec. 2026)

Regulile au fost fixate în cod (`lotey.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_EY.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Lotul S a folosit o aproximare pe 5 minute. Lotul EV a folosit lichidările reale, dar **transversal, pe altcoin-uri**:
  BTC și ETH nu sunt în universul CS.
- Lichidările agregate pe mai multe burse, ca serie de timp pe BTC și ETH, n-au fost testate. EY e nou și se socotește:
  4 ipoteze, contorul ajunge de la 337 la 341.
- **Atenție, dependență declarată:** ideea a apărut după ce am văzut EV respins. Direcția (revenire) e însă aceeași cu
  cea declarată în EV dinainte, iar universul și datele (BTC/ETH, agregat pe 4 burse) sunt nevăzute.

## Date
- Coinalyze, lichidările zilnice long / short în USD pentru toate perpetuele BTC (11) și ETH (12) de pe Binance, Bybit,
  OKX și Hyperliquid, însumate (`fetch_major.py`).
- Istoricul e din iun. 2022 (BTC) și aug. 2022 (ETH).

## Regula
- x(D) = ln(1 + lichidările long ale zilei D); y(D) = ln(1 + lichidările short ale zilei D).
- p = percentila față de cele 180 de zile anterioare (≥ 90). Ea absoarbe treptat apariția burselor noi în date.
- **H1:** BTC, p_long ≥ 0,9 → **LONG BTC**. **H2:** BTC, p_short ≥ 0,9 → **SHORT BTC**.
- **H3:** ETH, p_long ≥ 0,9 → **LONG ETH**. **H4:** ETH, p_short ≥ 0,9 → **SHORT ETH**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**; 72h e descriptiv. Pauză de 1 zi.

## Null-uri, criterii
- **Null B:** motorul sig2.
- **Null C:** zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul zilei D. Null C separă lichidările de simpla mișcare de
  preț.
- Câștigător = toate cele 6 criterii (Holm m = 4), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | MDE clustere |
|---|---|---|---|---|
| H1 BTC lichidări long → long | 241 | 3,11% | **1,16%** | 0,67% |
| H2 BTC lichidări short → short | 226 | 3,14% | **1,21%** | 0,70% |
| H3 ETH lichidări long → long | 224 | 3,97% | **1,53%** | 0,89% |
| H4 ETH lichidări short → short | 225 | 3,48% | **1,34%** | 0,77% |

Toate patru trec, deci **rulează**.
