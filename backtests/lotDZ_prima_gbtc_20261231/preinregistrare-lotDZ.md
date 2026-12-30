# Lot DZ — preînregistrare: prima / discountul GBTC → BTC (31 dec. 2026, idee proprie) — SĂRIT fără putere

Regulile au fost fixate în cod (`lotdz.py`) înainte de orice calcul cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_DZ.json`).

## Verificarea registrului
„GBTC” și „Grayscale” nu apar în niciun lot. Prima Coinbase (BA, BB) e alt instrument. DZ e nou.

## Regula
- prima(D) = GBTC la închiderea de la 16:00 New York / (BTC la aceeași oră × BTC pe acțiune) − 1.
- BTC pe acțiune = 0,000920 × 0,98^ani față de 1 ian. 2023 (comisionul de 2%/an). Doar diferențele contează, deci
  nivelul aproximat se anulează.
- x = schimbarea primei pe 5 zile de tranzacționare; p = percentila față de cele 252 de zile anterioare (≥ 120).
- **H1:** p ≥ 0,9 (prima urcă: cerere instituțională din SUA) → LONG BTC.
- **H2:** p ≤ 0,1 → SHORT BTC.
- Intrarea e la D+1 01:00 UTC, ieșirea după 24h (primar). Pauză 3 zile.
- Fereastra e ian. 2020 – 10 ian. 2024 (ziua dinaintea conversiei în ETF; după ea prima e ~0).

## Etapa MDE (nesemnat)
| Ipoteză | Evenimente | σ 24h | MDE 24h deff 3 | Decizie |
|---|---|---|---|---|
| H1 | 50 | 3,9% | 2,93% | **sărit** |
| H2 | 45 | 3,2% | 2,58% | **sărit** |

Fereastra GBTC cu primă reală e prea scurtă (4 ani, ~890 de zile cu percentilă). **Nu se rulează cu semn și nu se
socotește**; contorul rămâne 301.
