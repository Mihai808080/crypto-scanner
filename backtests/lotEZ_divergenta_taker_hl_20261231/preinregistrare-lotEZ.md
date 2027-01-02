# Lot EZ — preînregistrare: divergența fluxului taker Hyperliquid − Binance (31 dec. 2026)

Regulile au fost fixate în cod (`lotez.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_EZ.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare (perpetuul Binance).

## Verificarea registrului
- AW: dezechilibrul taker zilnic pe o singură bursă. CP/CQ: divergențe preț–flux pe aceeași bursă. CA: top traderii
  față de mulțime. BJ: funding HL − Binance. EX: ponderea OI.
- **Diferența de flux taker între două burse** (retailul HL față de Binance) n-a fost testată. EZ e nou și se
  socotește: 2 ipoteze, contorul ajunge de la 341 la 343.

## Date
- Coinalyze ohlcv zilnic: volumul total și volumul taker de cumpărare, pe perpetuele Hyperliquid și Binance ale
  aceleiași monede (`fetch_cz.py vH`, `vA`).
- 119 monede din universul CS au perpetuu pe HL. Istoricul HL e limitat (mai ales 2025).

## Regula
- La fiecare formare F, D = ziua lui F − 1. Pe zilele D−2..D (toate trei prezente pe ambele burse):
  b_X = Σ cumpărări taker / Σ volum; x = b_HL − b_Binance.
- Monedele se împart în quintile (≥ 40 de monede la formare).
- **H1:** quintila de sus (retailul HL cumpără relativ mai agresiv) → **SHORT**.
- **H2:** quintila de jos → **LONG**.
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200.
- **Null C:** quintila din mijloc.
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
119 monede, 174 de formări, 4.577 de evenimente.

| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|---|
| H1 HL cumpără mai mult → short | 2.228 | 174 | 11,3% | **1,27%** | 2,01% | 2024: 334, 2025: 1.679, 2026: 215 |
| H2 HL vinde mai mult → long | 2.349 | 174 | 10,8% | **1,18%** | 1,95% | 2024: 353, 2025: 1.762, 2026: 234 |

- Ambele trec poarta (regula deff 3, ca la toate loturile), deci **rulează**.
- **Notat dinainte:** MDE pe clustere e ~2%, iar 2025 domină. Criteriul „2 din 3 ani” e greu de îndeplinit. Orice
  rezultat pozitiv va fi tratat drept slab.
