# Preînregistrare — lot GA (31 dec. 2026): riscul geopolitic (GPR zilnic) → BTC/ETH — **SĂRIT (fără putere)**

Cod: `lotga.py` (motorul `sig2` din lotul DU). Doar etapa fără semn a fost rulată.

## Verificare în registru
- „Geopolitic" și „GPR" nu apar în registru. FZ (EPU) e alt indice: incertitudinea politicii economice, nu riscul geopolitic.

## Sursă și literatură
- Indicele zilnic GPR (Caldara & Iacoviello, `matteoiacoviello.com`, `data_gpr_daily_recent.xls`), coloana `GPRD_MA7`.
- Aysan, Demir, Gozgor & Lau (2019): GPR are putere predictivă asupra randamentelor bitcoin.
- **Limită:** fișierul se actualizează cu întârziere, nu zilnic. Intrarea la D+2 ar fi fost optimistă.

## Ipoteze (BTCUSDT + ETHUSDT, intrare D+2 00:00 UTC, primar 72h, răcire 3 zile)
- **H1:** GPRD_MA7 ≥ p90 față de cele 90 de zile anterioare → **SHORT**.
- **H2:** GPRD_MA7 ≤ p10 → **LONG**.

## MDE (`mde_GA.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 72h (deff 3) |
|---|---|---|---|
| H1 | 268 | 134 | 2,16% |
| H2 | 292 | 146 | 2,29% |

**Concluzie:** niciuna nu trece poarta de 2%. Lotul e **sărit, nenumărat**. Nu am rulat nimic cu semn.
