# Preînregistrare lot IM — abaterea extremă a stETH de la ETH → perechea ETH/BTC 24h (2 ian. 2027)

Scrisă după descărcarea datelor (doar acoperirea a fost verificată: număr de zile pe an, fără nicio legătură cu prețul ETH/BTC), înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #2, lista a zecea).** Când stETH (ETH în staking lichid, Lido) se depărtează brusc de ETH, semnalează stres (reducere) sau cerere (primă) pe ETH; perechea ETH contra BTC urmează sau merge invers.

**Registru.** Nu e duplicat: HW = abaterea DAI (stablecoin) de la 1 $ → BTC; EC = prima USDT; HX = comisionul ETH → perechea ETH/BTC; HM = ETH/BTC extrem (preț). Abaterea stETH/ETH (risc de staking / lichiditate Lido) nu a fost testată.

**Date.** DefiLlama `coins.llama.fi/batchHistorical` (gratuit): prețul stETH (`ethereum:0xae7a…fe84`) și ETH (`coingecko:ethereum`) la 00:00 UTC, fereastră ±600 s; se păstrează doar zilele cu ambele prețuri la ≤ 600 s unul de altul (1.929 de zile; 2021 doar 149, din 2022 aproape complet). Observația e la cel târziu 00:10 UTC. Perpetuele Binance ETHUSDT și BTCUSDT.

**Semnal.** dev(T) = stETH/ETH − 1 la T 00:00 UTC, atribuit zilei D = T − 1 zi; z(D) = (dev − media) / abaterea standard din cele 90 de zile calendaristice anterioare (minimum 50 de valori, fără ziua D). Intrare T 01:00 UTC (D+1 01:00), pauză 24h, de la 2021-01-01 până la 2026-12-01 − 8 zile.

**Perechea.** u = 0,5·r(ETH) − 0,5·r(BTC) (long ETH / short BTC); cost 0,14% pe noțional pe fiecare picior, funding inclus (motorul HX).

| Ipoteză | Eveniment | Pereche | Orizont |
|---|---|---|---|
| H1 | z ≥ +2 (stETH se apropie brusc de ETH / primă) | LONG ETH / SHORT BTC | 24h |
| H2 | z ≥ +2 | SHORT ETH / LONG BTC | 24h |
| H3 | z ≤ −2 (reducerea stETH se adâncește, stres) | SHORT ETH / LONG BTC | 24h |
| H4 | z ≤ −2 | LONG ETH / SHORT BTC (contrarian) | 24h |

m_lot = 4, M_CUM = 500. **Poarta de putere:** MDE (deff 3, Holm m = 4) ≤ 2% la 24h; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat (noțional întreg pe pereche). **Criterii (toate 6)** ca la HX: Holm în lot și medie > 0; ≥ 95% din null B (zile aleatoare din același an, > 14 zile); −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = zile cu |z| < 1 și randament trecut al perechii asemănător); ≥ 2/3 din anii cu ≥ 5 evenimente pozitivi; media fără top 5% > 0.
