# Preînregistrare — lot FS (31 dec. 2026): lichiditatea TGA + RRP → BTC/ETH (date noi pentru o idee rămasă „fără date")

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotfs.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- „Lichiditatea netă a Fed" apare în registru ca **fără date, nenumărat**: FRED nu răspundea. N-a fost rulată niciodată, deci nu e duplicat.
- Acum folosesc surse oficiale gratuite:
  - **TGA:** Daily Treasury Statement (`api.fiscaldata.treasury.gov`), soldul contului Trezoreriei la închidere;
  - **RRP:** NY Fed (`markets.newyorkfed.org`), reverse repo acceptat.
- Bilanțul Fed (WALCL) lipsește: FRED tot nu răspunde. Bilanțul se mișcă însă săptămânal și lent. Variațiile zilnice ale lichidității vin în principal din TGA și RRP.

## Semnal
- L(D) = TGA(D) + RRP(D) pe zilele lucrătoare din DTS; RRP lipsă = 0.
- X(D) = L(D) − L(cu 5 zile lucrătoare înainte). O scădere a lui X înseamnă bani eliberați spre piață.
- Procentila lui X față de cele 252 de zile anterioare (minimum 120).

## Ipoteze (BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, răcire 5 zile, iunie 2020 – noiembrie 2026)
- **H1:** X ≤ p20 (lichiditate injectată) → **LONG**.
- **H2:** X ≥ p80 (lichiditate drenată) → **SHORT**.
- **Intrare** la D+2 00:00 UTC: DTS-ul pentru ziua D apare în D+1 la 16:00 ET, deci fără privire în viitor.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = 2) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FS.json`)
| Ipoteză | Evenimente (BTC + ETH) | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 302 | 151 | 1,69% | 1,29% |
| H2 | 276 | 138 | 1,89% | 1,42% |

Ambele trec poarta → contor 379 → 381.
