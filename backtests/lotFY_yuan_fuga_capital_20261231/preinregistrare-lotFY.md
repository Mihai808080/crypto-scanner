# Preînregistrare — lot FY (31 dec. 2026): șocurile yuanului → BTC/ETH (idee proprie, sursă nouă: fuga de capital chinez)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotfy.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- Yuanul (CNY/CNH), China și fuga de capital nu apar în registru. Nu e duplicat.
- Loturile apropiate au alt mecanism, deci nu sunt duplicate:
  - **ET**: aprecierea yenului ca risc-off (carry trade) și HYG;
  - **FP**: șocurile KOSPI și ale petrolului;
  - **DU**: aurul în zilele de șoc pe S&P.

## Sursă și ipoteză
- Yahoo `CNY=X` (USD/CNY onshore), zilnic, 2015–2026. `CNH=X` nu are istoric pe Yahoo.
- Narațiunea clasică din 2015–2017: când yuanul se devalorizează, chinezii își mută banii în bitcoin. Inversul: un yuan puternic reduce fuga de capital.

## Semnal
- x(D) = ln(USDCNY la închiderea zilei D / ziua precedentă), pe bara zilei UTC.
- Procentila lui x față de cele 252 de zile de tranzacționare anterioare (minimum 200).

## Ipoteze (BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, răcire 2 zile, iunie 2020 – noiembrie 2026)
- **H1:** p ≥ 0,90 (yuanul se devalorizează brusc) → **LONG**.
- **H2:** p ≤ 0,10 (yuanul se apreciază brusc) → **SHORT**.
- **Intrare** la D+1 01:00 UTC, după închiderea zilei FX.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = 2) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FY.json`)
| Ipoteză | Evenimente (BTC + ETH) | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 300 | 150 | 1,63% | 1,24% |
| H2 | 298 | 149 | 1,70% | 1,30% |

Ambele trec poarta → contor +2.
