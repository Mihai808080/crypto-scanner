# Lot EL — preînregistrare: rata de împrumut pe marja Bitfinex (cererea de levier) → BTC (31 dec. 2026)

Regulile au fost fixate în cod (`lotel.py`, motorul sig2 ca la ED și DR) înainte de orice rulare cu semn. S-a rulat doar
etapa de putere, fără semn (`mde_EL.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- **ED** a testat dobânda DeFi (Aave v3, depuneri USDC/USDT) → ETH: respins, −0,28%.
- **DR** a testat **pozițiile** pe marjă Bitfinex (cantități): sărit fără putere la 72h.
- **Prețul** împrumutului pe Bitfinex (fUSD, fBTC) nu a fost testat. E piața centralizată de împrumut pe marjă, cu
  istoric din 2016, separată de Aave și de funding-ul perpetuelor.
- EL e nou și se socotește (2 ipoteze).

## Mecanismul invocat
- Cine vrea long pe levier la Bitfinex împrumută USD, deci **fUSD scump** înseamnă longuri aglomerate. Vânzarea
  forțată ulterioară ar trebui să apese prețul.
- Cine vrea short împrumută BTC, deci **fBTC scump** înseamnă shorturi aglomerate, cu risc de squeeze în sus.

## Date (gratuite)
- API public Bitfinex: `candles/trade:1D:f<X>:a30:p2:p30/hist`, rata zilnică agregată pe perioadele 2–30 de zile.
  3.796 de zile pentru fUSD și fBTC, din iul. 2016 (`fetch_bfx_rates.py`, `.cache/lotEL/`).
- Lumânarea e etichetată la 00:00 UTC. Închiderea e rata de la sfârșitul zilei D.

## Regula
- r(D) = închiderea zilei. q(D) = percentila față de cele 365 de zile anterioare (≥ 300), fără ziua D.
- **H1:** fUSD, q ≥ 0,90 → **SHORT BTCUSDT**.
- **H2:** fBTC, q ≥ 0,90 → **LONG BTCUSDT**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**; 72h e descriptiv. Pauză de 3 zile. Fereastra e
  dec. 2019 – nov. 2026 (perpetua Binance).

## Null-uri, criterii, contor
- **Null B:** motorul sig2 (100 de zile aleatoare din același an, de aceeași parte a EMA200, la > 14 zile).
- **Null C:** zilele cu 0,4 ≤ q ≤ 0,6, potrivite pe randamentul zilei D.
- Câștigător = toate cele 6 criterii (Holm m = 2). Holm cumulat pe 320 (contorul e 312 înainte de EL).

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | σ 24h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|
| H1 fUSD scump → short | 154 | 2,90% | **1,25%** | 0,72% | 2020: 17, 2021: 11, 2022: 34, 2023: 24, 2024: 19, 2025: 36, 2026: 13 |
| H2 fBTC scump → long | 118 | 3,83% | **1,88%** | 1,09% | 2020: 39, 2021: 4, 2022: 29, 2024: 20, 2025: 26 |

Ambele trec, deci **rulează**. Contorul urcă de la 312 la 314.
