# Lot BI — preînregistrare: ponderea volumului Bybit → short pe perpetua Binance (30 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile
sunt în aceeași unitate.

## De ce și ce NU este
- **De unde vine ideea:** lotul BC a găsit pe lot (neconfirmat) că saltul ponderii unei piețe locale de retail
  (Upbit) în volumul unei monede e urmat de o scădere în 72h. Lotul BF (Coinbase) nu a avut putere.
- **Ce testează BI:** același mecanism pe **Bybit**, a doua mare bursă de perpetue, cu o bază de clienți mai
  orientată spre retail. Când tranzacționarea unei monede se mută brusc pe Bybit, presupun un val de retail
  speculativ, urmat de revenire.
- **Ce NU este:** BI nu e o confirmare a lui BC. E o ipoteză nouă, socotită în contor. Direcția (short) și
  orizontul (72h) sunt preluate din BC. Datele Bybit nu au fost folosite niciodată.

## Regula (copie a BC/BF, alta e doar sursa)
- v = log(volumul Bybit în ziua D, USDT / volumul quote al perpetuei Binance în aceeași zi UTC). Doar zile cu
  ≥ 0,7 mil. USDT pe Bybit.
- y = v − mediana zilei (≥ 10 monede). z = standardizare pe cele 30 de zile anterioare (≥ 20 valide).
- Verificarea „aceeași monedă” se face pe prima de preț, ±20%.
- **Eveniment:** z ≥ 2,5 → **SHORT** la D+1 01:00 UTC, **ieșire după 72h**, pauză de 3 zile.
- Universul A ∪ seif, potrivit pe simbol, lichiditate ≥ 10 mil. USDT/zi, fereastra 1 mar. 2020 –
  26 nov. 2026, costurile din evkit.
- Ieșirea la 24h se raportează doar descriptiv.

## Ipoteza (una) și contor
**H1:** media netă la 72h > 0. Contorul cumulat crește de la 168 la **169** (după BH).

## Null-uri
Null B (regim) și null C (aceeași mișcare, pondere Bybit normală), identice cu BC.

## Criteriul de câștigător (toate)
1. Media > 0, cu p < 0,05.
2. Bate percentila 95 a null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente sunt pozitivi.
6. Media fără primele 5% cele mai bune evenimente e > 0.

Holm cumulat (169) se raportează separat.

## Puterea testului
MDE la 72h (deff 3, calculat conservator cu m = 2), doar din numărători și dispersie nesemnată, înainte de
rularea cu semn. **Se rulează doar dacă MDE ≤ 2%.**

## Limitări
- Bybit rulează campanii (concursuri de tranzacționare, „launchpool”) care pot umfla volumul unei monede fără
  legătură cu cererea reală. Null C atenuează doar o parte din efect.
- Doar perpetuele vii azi.

## Etapa MDE (doar numărători și dispersie nesemnată), înainte de rularea cu semn: CU PUTERE
- 610 simboluri prezente pe Bybit, din care 550 cu z; 242.611 zile-monedă; **2.440 de evenimente** în 1.155 de
  zile-cluster.
- σ 72h 13,4%, **MDE 72h 1,45%** (deff 3, lot) ≤ 2%, deci **se rulează**. MDE cumulat: 2,10%.
- Contorul folosit e 169, chiar dacă BH ar fi sărit (variantă conservatoare, prag mai strict).
