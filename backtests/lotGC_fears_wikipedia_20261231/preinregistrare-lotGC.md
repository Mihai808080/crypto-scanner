# Preînregistrare — lot GC (31 dec. 2026): indicele FEARS din Wikipedia → BTC/ETH (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgc.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- FEARS, Da–Engelberg–Gao și termenii de frică economică nu apar în registru.
- BY a folosit vizualizările articolelor „Bitcoin" și „Ethereum", adică atenția pentru crypto. Aici e frica gospodăriilor față de economie: alt concept, alte articole.

## Sursă și literatură
- Wikimedia REST API (gratuit): vizualizări zilnice, doar utilizatori, en.wikipedia, iulie 2015 – decembrie 2026.
- **12 articole fixate înainte de date:** Recession, Great Recession, Unemployment, Bankruptcy, Inflation, Stock market crash, Financial crisis, Economic bubble, Stagflation, Bank run, Layoff, Depression (economics).
- Da, Engelberg & Gao (2015, *RFS*): când gospodăriile caută mult termeni de frică economică (indicele FEARS), randamentele sunt mici în ziua respectivă și revin în zilele următoare.

## Semnal
- Pentru fiecare termen: d7(D) = ln(vizualizări D) − ln(vizualizări D−7), adică aceeași zi a săptămânii, ca să scoată sezonalitatea săptămânală.
- d7 se transformă în scor z față de cele 252 de zile anterioare (minimum 200), tăiat la ±3.
- FEARS(D) = media scorurilor z (minimum 10 termeni).
- p(D) = procentila lui FEARS față de cele 252 de zile anterioare.

## Ipoteze (BTCUSDT + ETHUSDT, intrare D+2 00:00 UTC, primar 72h, 24h descriptiv, răcire 2 zile, iunie 2020 – noiembrie 2026)
- **H1:** p ≥ 0,9 (frică economică în vârf) → **LONG** (revenire).
- **H2:** p ≤ 0,1 (frică minimă) → **SHORT**.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = numărul de ipoteze care trec poarta) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_GC.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 340 | 170 | 2,07% | 1,59% |
| H2 | 316 | 158 | 1,71% | 1,31% |

- **H1** nu trece poarta, deci e **sărită, nenumărată**. Nu schimb orizontul după ce am văzut MDE-ul.
- **H2** trece poarta → contor +1. Rulez doar H2 (m = 1 în lot).

## După rulare (adăugat după rezultate)
- **H2 respins.** Short-ul pierde −0,83% net (p 0,051), negativ în toți cei 7 ani. Semnul e deci opus: când frica economică e minimă, BTC/ETH urcă în următoarele 72h.
- Față de null B diferența e doar −0,43% (p 0,32, percentila 9). O mare parte vine din regimul pieței, nu din FEARS.
- **Confirmarea pe 2016–2020** (spot Coinbase, același semnal, long) ar avea 182 de evenimente și MDE 72h de 2,79%. Nu are putere, deci nu am rulat-o.
- Observația rămâne post-hoc și neconfirmabilă. Nu e candidat.
