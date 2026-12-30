# Lot EO — preînregistrare: funding-ul Deribit mult peste Binance → LONG, BTC și ETH (31 dec. 2026) — SĂRIT fără putere

Regula a fost fixată în cod (`loteo.py`) înainte de orice calcul. S-a rulat doar etapa de putere, fără semn.

## De ce
- **BL** a observat post-hoc, pe altcoin-uri, că după zilele cu funding Bybit mult peste Binance prețul **urcă**.
- **BJ H3** a repetat direcția pe Hyperliquid, peste null-uri, dar în bani a dat doar +0,51% (p 0,32).
- **Deribit** e o a treia bursă de perpetue, cu altă clientelă (instituțională, de opțiuni), iar datele lui nu au fost
  văzute. EO ar fi fost o ipoteză nouă, socotită (2 ipoteze), cu direcția declarată dinainte (LONG) și regula din BJ H3.

## Date (gratuite)
- `deribit.com/api/v2/public/get_funding_rate_history`, BTC-PERPETUAL și ETH-PERPETUAL. Sunt 60.622 de ore pe
  fiecare, ian. 2020 – nov. 2026 (`fetch_deribit_funding.py`, `.cache/lotEO/`).
- Funding-ul Binance vine din cache-ul evkit.

## Regula
- s(D) = media zilei a funding-ului orar Deribit exprimat pe 8h (`interest_8h`) − media ratelor Binance pe 8h
  decontate în ziua D.
- z = standardizare față de cele 30 de zile anterioare (≥ 20).
- **H1:** BTC, z ≥ 2,5 → LONG BTCUSDT. **H2:** ETH, z ≥ 2,5 → LONG ETHUSDT.
- Intrarea e la D+1 01:00 UTC, ieșirea la 72h (primar, ca BJ H3), cu pauză de 3 zile. Null C: |z| ≤ 1.
- Poarta: MDE 72h ≤ 2% (deff 3), M_CUM 400.

## Etapa MDE (nesemnat) — SĂRIT fără putere
- **H1:** 65 de evenimente (2.506 zile cu scor), σ 72h 4,55%, **MDE 3,01%**.
- **H2:** 49 de evenimente, σ 72h 6,68%, **MDE 5,10%**.
- Ambele sunt peste poarta de 2%. **Nu se rulează cu semn și nu se socotește**; contorul rămâne 320.
- Regula nu se schimbă după ce s-a văzut puterea (de exemplu la percentile sau la 24h). Asta ar fi o căutare a unei
  variante cu putere.
