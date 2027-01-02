# Lot HY — preînregistrare: prăbușirea adâncimii registrului de ordine BTC → continuare / revenire 24h, 72h (2 ian. 2027)

Idee Mihai #3 din lista a patra din 2 ian. Scrisă **înainte** de descărcare, de MDE și de orice rezultat.

## Verificarea registrului și a datelor
- **Ideea 1** (coada validatorilor ETH, z pe 90 de zile → ETH/BTC 72h/7z) = **dup GT**: singura sursă gratuită
  (validatorqueue.com) e săptămânală până în mai 2025, iar beaconcha.in cere cont. GT n-a avut putere nici pe 72h.
  Sărită, nenumărată (a treia oară când apare).
- **Ideea 2** (dispersia funding BTC Binance/Bybit/OKX) = **dup BL/BJ** și al rândului din 1 ian. („funding Binance −
  media Bybit/OKX”, duplicat). Dispersia e valoarea absolută a aceleiași diferențe; ambele sensuri au fost testate în
  BL. Sărită, nenumărată.
- **Ideea 3**, spread-ul bid-ask și adâncimea pe **Coinbase**: Coinbase nu oferă gratuit istoric de registru (doar
  registrul curent), iar colectorul propriu (D:\FalseWalls) rulează abia din 30 dec. **Spread-ul nu se poate testa.**
- Substitut pentru **adâncime**: `bookDepth` Binance USDT-M (data.binance.vision, public), BTCUSDT, 1 ian. 2023 –
  30 nov. 2026. E aceeași arhivă ca la CO, dar acolo s-a folosit doar **dezechilibrul** bid/ask, nu nivelul adâncimii.
  Nu e duplicat. Amihud/CS (lichiditate din OHLCV) măsoară impactul de preț, nu registrul.

## Semnalul (fără privire în viitor)
- A(D) = log(media pe zi, pe instantanee, a notionalului bid + ask cumulat la ±1%), doar zile cu ≥ 1440 de instantanee.
- z(D) față de cele 90 de zile anterioare (≥ 60 valide), fără ziua D.
- **Eveniment: z ≤ −2** (adâncimea s-a prăbușit). Direcția mișcării: semnul randamentului BTC în ziua D
  (open 00:00 → open D+1 00:00, perpetua Binance).
- Intrare D+1 01:00 UTC. Pauza = orizontul.

## Ipoteze (m = 4)
| | poziție | orizont |
|---|---|---|
| H1 | **continuare** (în sensul zilei D) | 24h |
| H2 | **revenire** (contra zilei D) | 24h |
| H3 | continuare | 72h |
| H4 | revenire | 72h |

## Poarta de putere (fixată acum)
MDE pe orizontul ipotezei, deff 3, Holm m = 4: **≤ 2,00%**. Ce nu trece se sare și nu se numără.

## Null-uri și criteriu
- **Null B:** zile aleatorii din același an, la > 14 zile de eveniment, aceeași regulă de direcție (semnul zilei D).
- **Null C:** zile cu adâncime normală (|z| < 1) și randament în ziua D apropiat (bandă max(1%, 25%)), aceeași regulă.
  Null C e esențial: prăbușirea adâncimii vine de obicei în zile cu mișcare mare.
- Criteriul de câștigător: cele 6 condiții standard (Holm lot cu media > 0, null B ≥ pct. 95, −null B și −null C > 0
  cu p < 0,05, ≥ 2/3 ani pozitivi, pozitiv fără top 5%). Bani: % din notional, net de comision, slippage, funding.
