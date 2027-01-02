# Lot GW — preînregistrare: fade după listarea spot pe Binance, 24h și 72h față de BTC (31 dec. 2026, idee Mihai)

## Verificarea registrului
- **CT** (31 dec.): short după listarea unei **perpetue** noi pe Binance, 7 / 30 de zile; 574 de listări, σ 41% pe 7
  zile, MDE 9% / 38% → sărit fără putere. Aceeași familie („fade după listare”), dar altă piață (spot) și alte
  orizonturi (24h / 72h). Mihai a cerut explicit verificarea puterii pe spot.
- **AY** (listarea pe Upbit, 51 de evenimente) → sărit. **GH** (valuri de listări → BTC/ETH) → respins; alt semnal.
- **DE** (vârsta perpetuei, cele mai noi → short) → respins; transversal, nu eveniment.

## Direcția (fixată ÎNAINTE de date)
**SHORT.** Literatura despre listările pe burse mari și registrul nostru (AY, CT) descriu același tipar:
prețul urcă la anunț și în primele minute de tranzacționare, apoi revine. Testul nu caută direcția în date.

## Evenimentele
- Sursa: Binance CMS, catalogul 48 (anunțurile „Binance Will List …” / „Binance Lists …”, iul. 2017 – dec. 2026,
  fără Futures/Margin/Earn/Convert/Pre-Market/Alpha), același filtru ca în GH. Tickerele vin din paranteze.
- Ora listării = **prima lumânare orară XXXUSDT pe Binance spot** (API public), acceptată doar dacă e în cele 7 zile
  de după anunț. Altfel perechea USDT a venit mai târziu și evenimentul nu e o listare nouă.
- Intrarea e la open-ul barei a 2-a (după prima oră de haos); ieșirea la +24h (primar) și +72h.
- Randamentul e relativ: r(token) − r(BTC) pe aceeași fereastră, BTC din perpetua Binance.
- **Lichid:** volumul în USDT al primelor 24h ≥ 1 milion $.
- Monedele delistate de atunci nu mai au API; rămân pe dinafară (supraviețuire). Pentru puterea testului asta e
  favorabil: monedele delistate sunt de obicei mai volatile, deci MDE real ar fi și mai mare.

## Ipoteze și contor
H1: short 24h. H2: short 72h. 2 ipoteze, clustere pe zi, Holm pe 2 în lot și pe M_CUM = 500.

## Puterea (poarta fixată ACUM)
Poarta pentru studii de eveniment: **MDE (deff 3, lot) ≤ 2%** pe fiecare orizont. Se calculează doar din
numărul de evenimente și din dispersia fără semn a randamentului relativ. Dacă o ipoteză nu trece, nu rulează cu
semn și nu intră în contor. Pragul de lichiditate nu se schimbă după MDE.

## Execuția (doar dacă trece puterea)
Short pe perpetua Binance a tokenului, dacă există la ora intrării; altfel evenimentul nu e tranzacționabil și iese.
Costuri evkit, bani pe risc total.

## Rezultatul etapei de putere (31 dec. 2026): **SĂRIT fără putere, nenumărat**
- 354 de tokeni anunțați. 40 nu mai au API (delistate), 74 au primit perechea USDT târziu (nu e o listare nouă),
  4 sunt nelichide, iar 19 sunt înainte de datele BTC perp (2019). Rămân **216 listări** (186 de zile).
- Randamentul relativ la BTC e enorm de împrăștiat: σ **21,3%** pe 24h și **54,2%** pe 72h. Și varianta robustă
  (din quartile) e 13,3% / 18,0%.
- **MDE (deff 3, lot): 7,7% pe 24h și 19,7% pe 72h**, de 4–10 ori peste poarta de 2%. Chiar cu dispersia robustă
  ar fi ~4,8% / 6,5%; și cu cele 40 de monede delistate n-ar coborî sub 2%.
- Nu rulează cu semn; contorul rămâne neschimbat. Testul ar vedea doar un fade de peste ~8% în prima zi. Un efect
  mai mic, chiar dacă există, nu se poate deosebi de zgomot pe câte listări a avut Binance.
