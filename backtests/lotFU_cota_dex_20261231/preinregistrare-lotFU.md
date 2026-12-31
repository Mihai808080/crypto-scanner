# Preînregistrare — lot FU (31 dec. 2026): cota DEX în volum → BTC/ETH (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotfu.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- Volumul DEX nu apare în registru:
  - BG folosește TVL pe categorii DeFi, nu volumul de tranzacționare;
  - CU compară perp cu spot pe burse centralizate.
- Nu e duplicat.

## Sursă
- DefiLlama, `api.llama.fi/overview/dexs`: volumul zilnic însumat al tuturor DEX-urilor urmărite, în USD, gratuit.
- Volumul centralizat: volumul Binance futures BTCUSDT + ETHUSDT din aceeași zi UTC, în USDT, din cache-ul motorului.
- **Limită cunoscută:** DefiLlama completează retroactiv istoricul DEX-urilor nou adăugate. Valorile sunt volume reale on-chain, dar nu toate erau vizibile în timp real pe DefiLlama.

## Semnal
- R(D) = volum DEX(D) / volum Binance futures BTC + ETH (D). R mare înseamnă că speculația on-chain (altcoini, memecoini) crește față de tranzacționarea pe majore.
- Procentila lui R față de cele 90 de zile anterioare (minimum 60).

## Ipoteze (BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, răcire 1 zi, iunie 2020 – noiembrie 2026)
- **H1:** R ≥ p90 (speculație on-chain în vârf) → **SHORT**.
- **H2:** R ≤ p10 (activitate on-chain stinsă) → **LONG**.
- **Intrare** la D+1 01:00 UTC.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = 2) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FU.json`)
| Ipoteză | Evenimente (BTC + ETH) | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 878 | 439 | 1,12% | 0,85% |
| H2 | 616 | 308 | 1,44% | 1,11% |

- Ambele trec poarta → contor +2.
- Observație fără semn: H1 se adună mult în 2020–2021, când volumul DEX creștea abrupt (vara DeFi). De aceea criteriul „2 din 3 ani pozitivi" contează aici.
