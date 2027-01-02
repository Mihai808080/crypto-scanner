# Preînregistrare — lot FO (31 dec. 2026): fan tokenii cluburilor și rezultatele meciurilor (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Codul: `fetch_fo.py` (date) și `lotfo.py` (motorul `sig2` din lotul DU, adaptat la spot).

## Verificare în registru
- Nou. Niciun lot nu a folosit fan tokenii sau rezultatele sportive.

## Date
- **Tokeni Binance spot:** PSG, JUV, ACM, ASR, LAZIO, BAR, ATM, CITY, PORTO.
  - Lumânări orare de pe data.binance.vision, de la listare (2020–2021) până în noiembrie 2026.
  - SANTOS e exclus: openfootball nu are campionatul Braziliei pe 2021–2024.
- **Meciuri:** doar campionatul (Serie A, La Liga, Ligue 1, Premier League, Primeira Liga), sezoanele 2020/21 – 2026/27, din openfootball/football.json (GitHub, gratuit).
  - Cupele și cupele europene nu sunt incluse.
  - Ziua D = data meciului. Rezultat: V / E / Î din perspectiva clubului.
- **Costuri spot:**
  - comision 0,1% pe parte;
  - slippage după volumul median pe 30 de zile (0,2% pe parte sub 10 mil. USD);
  - lichiditate minimă: 1 mil. USD pe zi;
  - fără funding.
- Primele 60 de zile după listare sunt excluse.

## Ipoteze (efectul de rezultat din literatura despre fan tokeni: pierderile lovesc mai tare decât ajută victoriile)
- **H1:** înfrângere → **SHORT**, intrare la D+1 00:00 UTC, orizont primar 24h. Executabil doar pe tokenii cu perpetuă; aici se măsoară pe spot.
- **H2:** victorie → **LONG**, aceeași intrare, 24h.
- **H3:** „cumpără zvonul" înainte de meci → **LONG**, intrare la D−2 00:00 UTC, ieșire la D 00:00 UTC (orizont primar 48h). Programul meciurilor e cunoscut dinainte.
- **Răcire:** 1 zi pentru H1 și H2, 2 zile pentru H3. Orizonturile 24/48/72h sunt raportate descriptiv.

## Testare
- **Null B:** zile aleatoare ale aceluiași token, din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** pentru H1 și H2, zilele de după un egal (același sens), potrivite pe randamentul zilei D; pentru H3, zilele fără meci.
- **Holm:** în lot (m = 3) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE pe orizontul primar ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FO.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE primar (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 (24h) | 149 | 118 | 1,78% | 1,13% |
| H2 (24h) | 478 | 307 | 1,40% | 1,06% |
| H3 (48h) | 785 | 385 | 1,89% | 1,51% |

- Toate trec poarta → contor 372 → 375.
- Filtrul de lichiditate taie aproape tot 2025–2026, când volumul fan tokenilor a scăzut. Eșantionul e deci în principal 2021–2024.
