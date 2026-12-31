# Lot HJ — preînregistrare: zilele de anunț macro din SUA (CPI, locuri de muncă, FOMC) → LONG BTC 24h (31 dec. 2026)

Ideea 3 a lui Mihai (clasa eveniment de calendar), în varianta de calendar: deriva dinaintea FOMC (long în cele 24h
dinaintea anunțului) e **duplicat exact** al CN-H4 (sărit fără putere, 54 de ședințe), iar reacția la CPI peste/sub
așteptări cere consensul analiștilor, pe care nu-l am gratuit. Rămâne efectul zilelor de anunț (Savor & Wilson 2013:
randamentele sunt mai mari în zilele cu CPI, locuri de muncă și FOMC, ca primă pentru riscul macro). Regulile sunt fixate
aici și în cod (`lothj.py`) înainte de orice rulare cu semn.

**Unitatea:** bani, % din notional, net, o singură intrare.

## Verificarea registrului
CN-H4 (14:00 → 14:00 New York în ziua dinaintea FOMC, sărit, nenumărat); GG (cotele Polymarket pentru Fed, sărit).
Zilele CPI și locuri de muncă nu au fost testate → idee nouă.

## Date (gratuite)
- Datele de publicare CPI și Employment Situation (NFP) din arhivele BLS (linkurile arhivelor conțin data), plus programul
  CPI curent (10 dec. 2026); citite în browser pe 31 dec. 2026 (`.cache/lotHJ/dates.json`).
- Ședințele FOMC programate: calendarul din cache-ul lotului CN (`fomc_dates`).

## Regula
- Calendarul e cunoscut dinainte → intrare **în ziua anunțului la 01:00 UTC**, ieșire după **24h** (prinde 13:30 UTC
  pentru CPI/NFP și 18:00–19:00 UTC pentru FOMC). Pauză 1 zi.
- **H1:** zilele CPI. **H2:** zilele NFP. **H3:** zilele FOMC. **H4:** reuniunea lor (ipoteza Savor–Wilson). Toate **LONG**.
- Din octombrie 2019 (BTCUSDT perpetual).

## Null-uri, criterii
- Null B: motorul sig2. Null C: zile fără niciun anunț din cele trei, potrivite pe randamentul zilei dinainte.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 4), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe 24h ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HJ.json`)
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 zilele CPI | 81 | 3,74% | 2,40% | sărit, fără putere |
| H2 zilele NFP | 81 | 2,90% | **1,86%** | **rulează** |
| H3 zilele FOMC | 54 | 4,10% | 3,23% | sărit, fără putere |
| H4 reuniunea (Savor–Wilson) | 214 | 3,56% | **1,41%** | **rulează** |

## Rezultat (`results_lotHJ.json`, `run_HJ.log`) — RESPINS
- H2, NFP: net **+0,04%** (p 0,91); 0 condiții din 6.
- H4, toate zilele macro: net **+0,38%** (p 0,12), brut +0,52%; percentila 96 față de null B, dar diferența față de null B
  +0,40% (p 0,10) și față de null C +0,47% (p 0,057) nu sunt semnificative; 6 din 7 ani pozitivi; fără top 5% −0,13%
  → **2 din 6 condiții**. Direcția e cea din literatură, efectul e mic și dus de câteva zile mari. Nu se păstrează.
  O confirmare pe 2016–19 ar avea MDE ~1,8%, de patru ori efectul văzut → fără sens. Contorul: +2.
