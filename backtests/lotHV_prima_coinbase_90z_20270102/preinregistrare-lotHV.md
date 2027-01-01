# Lot HV — preînregistrare: prima Coinbase BTC extremă față de ultimele 90 de zile → BTC 72h (2 ian. 2027)

Idee Mihai #1 din lista de 2 ian. Scrisă **înainte** de calculul MDE și înainte de orice rezultat.

## Verificarea duplicatului
- **GV** (31 dec.) a testat deja aceeași serie orară (log Coinbase BTC-USD / Binance spot BTCUSDT) cu z pe 7 zile,
  |z| ≥ 2, în **ambele** sensuri, la 4h și **24h** — respins 0 din 4. Revenirea la 24h e oglinda continuării de acolo
  (−brut − cost), deci e deja văzută.
- Prin urmare **24h este duplicat și nu se testează** (altă fereastră de z pe același orizont = variantă de parametru
  pe un test respins). Partea nouă este doar **orizontul de 72h** cu fereastra lentă de 90 de zile.
- BB (z 30 de zile, prag 2,5) n-a rulat niciodată; BA/AZ sunt prima transversală pe altcoin-uri, alt mecanism.
- Prima kimchi (CF, HS) e altă piață.

## Semnalul (fără privire în viitor)
- P(h) = log(închiderea Coinbase BTC-USD / închiderea Binance spot BTCUSDT în ora h), cache-ul lotului BB.
- z(h) față de cele **2160 de ore anterioare (90 de zile)**, cu ≥ 1500 de ore valide.
- Prag |z| ≥ 2 (pragul GV, nemodificat). Intrare la open-ul barei perp BTCUSDT de după ora h. Ieșire la **72h**.
- Pauză pe ipoteză = 72h. Fereastra: 15 ian. 2020 – END − 4 zile. Bani: % din notional (= risc alocat), net de
  comision, slippage și funding real (evkit).

## Ipoteze (m = 4, toate la 72h)
| | condiție | poziție | mecanism |
|---|---|---|---|
| H1 | z ≥ 2 | LONG | continuare: cererea SUA conduce |
| H2 | z ≥ 2 | SHORT | revenire: prima se stinge |
| H3 | z ≤ −2 | SHORT | continuare: vânzare SUA conduce |
| H4 | z ≤ −2 | LONG | revenire |

Holm pe 4 în lot; contorul cumulat 472 → până la 476 (doar ipotezele care trec poarta se numără).

## Poarta de putere (fixată acum)
MDE la 72h, deff 3, Holm m = 4: **≤ 2,00%**. Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.

## Null-uri (aceleași ca la GV)
- **Null B:** 200 de ore aleatorii din același an și de aceeași parte a EMA200 4h, la > 7 zile de eveniment.
- **Null C:** până la 30 de ore calme (|z| < 1) cu randament pe 24h anterior apropiat (bandă max(0,5%, 25%)).

## Criteriul de câștigător (toate)
Holm pe lot cu media netă > 0; bate percentila 95 a null B; diferența față de null B > 0 cu p < 0,05; față de
null C > 0 cu p < 0,05; ≥ 2/3 din anii cu ≥ 20 de evenimente pozitivi; media fără top 5% > 0. Holm pe contorul
cumulat se raportează separat.

## Descriptiv (nu intră în verdict)
Suprapunerea (Jaccard pe zi) cu evenimentele GV.
