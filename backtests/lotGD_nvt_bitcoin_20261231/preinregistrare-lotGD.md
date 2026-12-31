# Preînregistrare — lot GD (31 dec. 2026): NVT Signal pentru bitcoin → BTC/ETH (idee „fără date" reluată cu sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgd.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- NVT apare în ER doar ca **fără date gratuite** (CoinMetrics `TxTfrValAdjUSD` dă 403). Nu a fost rulat niciodată, deci nu e duplicat.
- ER a testat NVM (capitalizare / adrese active²), care e altă măsură.

## Sursă și literatură
- blockchain.com, gratuit:
  - `estimated-transaction-volume-usd`: volumul on-chain zilnic estimat, în USD;
  - `market-cap`: ultima valoare din fiecare zi UTC.
- NVT Signal (Kalichkin, 2018) = capitalizarea împărțită la media pe 90 de zile a volumului on-chain. „P/E-ul" rețelei: dacă e mare, prețul a fugit înaintea utilizării.
- **Limită:** acum seriile blockchain.com au câteva săptămâni întârziere (ultima valoare e 8 dec. 2026). Istoric, erau actualizate zilnic.

## Semnal
- NVTS(D) = capitalizarea(D) / media volumului on-chain pe D−89 … D (minimum 80 de zile cu date).
- p(D) = procentila lui NVTS față de cele 365 de zile anterioare (minimum 250).

## Ipoteze (BTCUSDT + ETHUSDT, intrare D+1 01:00 UTC, primar 72h, 24h descriptiv, răcire 3 zile, iunie 2020 – noiembrie 2026)
- **H1:** p ≥ 0,9 (rețea supraevaluată) → **SHORT**.
- **H2:** p ≤ 0,1 (rețea subevaluată) → **LONG**.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = numărul de ipoteze care trec poarta) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_GD.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 342 | 171 | 1,94% | 1,47% |
| H2 | 182 | 91 | 2,81% | 2,17% |

- **H1** trece poarta → contor +1.
- **H2** nu trece poarta, deci e **sărită, nenumărată**. Rulez doar H1 (m = 1 în lot).
- Atenție la H1: evenimentele vin în perioade lungi (2020–21, 2023, 2025–26; niciunul în 2022). Independența reală e mai mică decât arată numărul de zile.

## După rulare (adăugat după rezultate)
- **H1 respins.** Short-ul pierde −1,19% net (p 0,012), negativ în 5 din 6 ani. Semnul e deci opus: NVT mare apare în piețele pe creștere, iar prețul continuă să urce.
- Față de null B diferența e −0,60% (p 0,21, percentila 5). Față de null C e −1,16% (p 0,015). Efectul vine în mare parte din regimul pieței (momentum), nu din evaluarea rețelei.
- **Confirmarea pe 2016–2020** (spot Coinbase, long la NVT ≥ p90) ar avea 329 de evenimente și MDE 72h de 2,77%. Nu are putere, deci nu am rulat-o.
- Observația rămâne post-hoc, neconfirmabilă și foarte probabil același lucru cu momentum-ul deja respins (M1/FG). Nu e candidat.
