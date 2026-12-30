# Lot EP — preînregistrare: confirmarea lotului CB (salt de volatilitate implicită → long 24h) pe DVOL Deribit 2021–2023 (31 dec. 2026) — SĂRIT fără putere

Regula CB e copiată neschimbat (`lotep.py`), cu altă sursă și altă perioadă, înainte de orice calcul. S-a rulat doar etapa
de putere, fără semn.

## De ce
- CB a testat saltul zilnic de BVOL Binance (iun. 2023 – nov. 2026), cu rezultatul BTC +0,30% (p 0,25) și ETH +0,08%.
  A fost respins.
- API-ul DVOL Deribit merge acum, din mar. 2021 (cache-ul lotului EN). Perioada 24 mar. 2021 – 19 iun. 2023 n-a fost
  văzută de CB, deci ar fi un test nou, socotit (2 ipoteze).

## Regula (CB)
- x(D) = ln(DVOL la sfârșitul zilei D / DVOL la sfârșitul zilei D−1).
- p(D) = proporția din cele 90 de zile anterioare (≥ 60) cu x < x(D).
- **H1:** BTC, p ≥ 0,9 → LONG BTCUSDT. **H2:** ETH, p ≥ 0,9 → LONG ETHUSDT.
- Intrarea e la D+1 01:00 UTC, ieșirea la 24h (primar), cu pauză de 1 zi. Null C: 0,25 ≤ p ≤ 0,75.
- Poarta: MDE 24h ≤ 2% (deff 3), M_CUM 400.

## Etapa MDE (nesemnat) — SĂRIT fără putere
- **H1:** 78 de evenimente (2021: 15, 2022: 46, 2023: 17), σ 24h 4,66%, **MDE 2,82%**.
- **H2:** 84 de evenimente, σ 24h 5,55%, **MDE 3,23%**.
- Ambele sunt peste 2%: perioada nevăzută e prea scurtă. **Nu se rulează și nu se socotește**; contorul rămâne 320.
