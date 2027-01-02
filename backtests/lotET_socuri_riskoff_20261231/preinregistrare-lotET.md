# Lot ET — preînregistrare: șocuri risk-off din alte piețe (yen, credit high-yield) → short BTC 24h (31 dec. 2026)

Regulile au fost fixate în cod (`lotet.py`, motorul sig2) înainte de orice rulare cu semn. S-a rulat doar etapa de
putere, fără semn (`mde_ET.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Au fost testate până acum, din alte piețe:
  - CN: dolarul + randamentul pe 10 ani, saltul de VIX (sărit, MDE 2,07%) și ziua Fed;
  - DU: aurul la șocuri macro;
  - CK: basis-ul CME.
- **Yenul** (lichidarea carry-trade-ului, ca pe 5 aug. 2024) și **creditul high-yield** nu apar în niciun lot. Ideea
  e nouă și se socotește: 2 ipoteze, contorul ajunge de la 328 la 330.

## Mecanismul invocat
- Când yenul se apreciază brusc, pozițiile finanțate în yeni se închid forțat, iar reducerea levierului se propagă la
  activele riscante.
- Când obligațiunile high-yield cad brusc, se scumpește finanțarea riscului.
- Ambele sunt șocuri de lichiditate. Ipoteza e că BTC, activ de risc cu levier mare, **continuă să scadă** în
  următoarele 24h. Direcția e declarată dinainte: SHORT.

## Date (gratuite)
- Yahoo, bare zilnice din 2018 (`.cache/lotET/`):
  - `JPY=X` (USD/JPY, bara zilei UTC);
  - `HYG` (iShares iBoxx High Yield, prețul ajustat pentru dividendele lunare, ca să nu apară căderi false la
    ex-dividend).
- BTCUSDT perpetual Binance (evkit).

## Regula
- x(D) = ln(închiderea D / închiderea zilei de tranzacționare anterioare) (pauze ≤ 5 zile).
- p(D) = percentila față de cele 252 de zile de tranzacționare anterioare (≥ 200).
- **H1:** USD/JPY, p ≤ 0,10 (yenul se apreciază brusc) → **SHORT BTC**.
- **H2:** HYG, p ≤ 0,10 (creditul cade brusc) → **SHORT BTC**.
- Intrarea e la D+1 01:00 UTC, după închiderea zilei FX și a ședinței SUA în ambele regimuri de oră de vară.
  **Ieșirea e după 24h (primar)**; 72h e descriptiv. Pauză de 1 zi.

## Null-uri, criterii
- **Null B:** motorul sig2.
- **Null C:** zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul BTC din ziua D. Null C răspunde la întrebarea dacă
  șocul extern adaugă ceva peste propria cădere a BTC din aceeași zi.
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|
| H1 yen se apreciază brusc → short | 183 | 3,51% | **1,38%** | 0,80% | 2020: 27, 2021: 25, 2022: 48, 2023: 18, 2024: 29, 2025: 16, 2026: 20 |
| H2 HYG cade brusc → short | 185 | 4,57% | **1,79%** | 1,04% | 2020: 36, 2021: 16, 2022: 66, 2023: 6, 2024: 12, 2025: 23, 2026: 26 |

Ambele trec, deci **rulează**.
