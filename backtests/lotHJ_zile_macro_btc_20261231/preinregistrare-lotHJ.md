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
