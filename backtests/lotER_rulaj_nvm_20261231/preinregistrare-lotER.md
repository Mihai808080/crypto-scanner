# Lot ER — preînregistrare: rulajul (volum / capitalizare) și NVM (capitalizare / adrese active²), transversal (31 dec. 2026)

Regulile au fost fixate în cod (`loter.py`, motorul transversal din EJ) înainte de orice rulare cu semn. S-a rulat doar
etapa de putere, fără semn (`mde_ER.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- **Rulajul** (volumul raportat la capitalizare) nu apare în niciun lot. CS (Amihud) a folosit randament / volum, BN
  șocul de volum față de propria istorie, EH volatilitatea volumului, DE trendul volumului. Rulajul e un nivel
  raportat la mărimea monedei (Datar, Naik și Radcliffe 1998: titlurile cu rulaj mic au randamente mai mari; Baker și
  Stein: rulajul mare semnalează supraevaluare speculativă). E nou.
- **NVM** (Network Value to Metcalfe) nu apare nicăieri. BV a folosit adresele active în serie de timp, EM creșterea
  numărului de deținători, EJ MVRV-ul transversal.
- **NVT** (capitalizare / valoarea transferurilor), cerut inițial, **nu se poate calcula**: TxTfrValAdjUSD dă 403 pe API-ul
  gratuit CoinMetrics. Nu se testează și nu se socotește.
- ER se socotește: 4 ipoteze, contorul ajunge de la 322 la 326.

## Date (gratuite)
- CoinMetrics community: CapMrktCurUSD și AdrActCnt zilnic, pentru cele 37 de active validate pe preț în EJ (mediana
  |ln(preț CM / preț Binance)| < 5%). Sursa e `fetch_cap.py`, iar datele sunt în `.cache/lotER/cap.json`.
- Volumul zilnic în dolari al perpetuei Binance și formările din cache-ul transversal CS (ca EJ).

## Regula
La fiecare formare F a cache-ului CS, D = ziua lui F − 2 zile (o zi de rezervă pentru publicare).
- **t** = ln(media volumului zilnic în dolari pe zilele D−29..D / capitalizarea în D).
- **n** = ln(capitalizarea în D) − 2 · ln(media adreselor active pe D−29..D).
- Fiecare medie cere minimum 20 de zile valide. Monedele se împart în quintile la fiecare formare (≥ 20 de monede).
- **H1:** quintila cu rulaj sus → **SHORT**. **H2:** quintila cu rulaj jos → **LONG**.
- **H3:** quintila cu NVM sus (scump față de rețea) → **SHORT**. **H4:** quintila cu NVM jos → **LONG**.
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive. Intrarea și costurile sunt cele din cache-ul CS (ca EJ).

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200, aceeași direcție.
- **Null C:** quintila din mijloc la aceeași formare, aceeași direcție.
- Câștigător = toate cele 6 criterii (Holm m = 4), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
37 de monede, 425 de formări, 8.064 de evenimente.

| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|---|
| H1 rulaj sus → short | 2.045 | 425 | 12,4% | **1,59%** | 1,59% | 2021: 577, 2022: 580, 2023: 454, 2024: 366, 2025: 68 |
| H2 rulaj jos → long | 2.386 | 425 | 10,2% | **1,21%** | 1,30% | 2021: 670, 2022: 688, 2023: 528, 2024: 418, 2025: 82 |
| H3 NVM sus → short | 1.677 | 376 | 11,9% | **1,67%** | 1,59% | 2021: 535, 2022: 490, 2023: 293, 2024: 299, 2025: 60 |
| H4 NVM jos → long | 1.956 | 376 | 12,4% | **1,62%** | 1,62% | 2021: 600, 2022: 578, 2023: 356, 2024: 348, 2025: 74 |

Toate patru trec, deci **rulează**. După 2024 rămân puține formări: multe active au fost delistate, iar pragul e de
20 de monede.
