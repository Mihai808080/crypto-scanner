# Lot DU — preînregistrare: aurul în zilele de șoc macro → BTC/ETH (31 dec. 2026, idee de la Mihai)

Regulile au fost fixate în cod (`lotdu.py`, `sig2.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere,
fără semn (`mde_DU.json`).

**Unitatea:** bani, % din notional, net de comision 2 × 0,05%, slippage și funding real (perpetue Binance), o singură
intrare pe monedă și eveniment. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- Aurul nu apare în niciun lot: în CL e doar exclus din lista de monede.
- CN a testat dolarul plus randamentul pe 10 ani, saltul de VIX și deriva pre-Fed, toate sărite fără putere.
- Nimic n-a folosit **direcția aurului în zilele de șoc pe acțiuni** ca semnal pentru BTC. DU e nou și se socotește
  (1 ipoteză).

## Ideea
Într-o zi de șoc macro, aurul arată dacă piața caută refugiu (aur sus) sau vinde tot pentru lichiditate (aur jos). Dacă
BTC se comportă ca „aurul digital” sau doar reacționează mai încet, în zilele următoare ar trebui să urmeze direcția
aurului.

## Date (gratuite)
- Yahoo, bare zilnice, fără cheie: `^GSPC` (S&P 500) și `GC=F` (aur, futures front-month).
- Data barei e ziua de tranzacționare la New York.
- FRED nu mai publică prețul aurului (seriile LBMA au fost retrase), iar stooq cere acum cheie. Yahoo dă aceeași piață.

## Regula (fixată ex-ante, fără scanare de praguri)
- **Zi de șoc D:** |r S&P 500(D)| ≥ 2%, închidere la închidere. Pragul de 2% e convenția „zilelor de 2%”, nu e ales pe
  date.
- **Direcția** = semnul lui r aur(D) în aceeași zi.
- **H1:** poziție pe BTCUSDT **și** ETHUSDT în direcția aurului. Intrarea e la D+1 01:00 UTC, după închiderea SUA în ambele
  regimuri de oră de vară. **Ieșirea după 24h (primar)**; 72h e descriptiv. Pauză de 1 zi.
- Fereastra e ian. 2020 – nov. 2026, iar costurile vin din evkit.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de zile aleatoare din același an, la > 14 zile, de aceeași parte a EMA200 orare, același sens.
- **Null C (fără șoc):** zile cu |S&P| < 1% și aurul în același sens, potrivite pe randamentul monedei în ziua D (bandă
  max(1%, 25% din |r D|)), până la 20. Separă „șocul” de simpla mișcare a aurului.
- Câștigător = toate cele 6 criterii (Holm m = 1; ani pozitivi doar cei cu ≥ 20 de evenimente). Holm cumulat pe 320
  (contorul e 293 înainte de DU).
- Clusterele sunt zilele: BTC și ETH din aceeași zi formează un cluster.

## Poarta de putere
MDE 24h ≤ 2% în ambele variante (deff 3 pe toate evenimentele și pe clustere-zile), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 130 de zile de șoc din 2020. 127 dau evenimente pe ambele monede: **254 de evenimente** (118 cu aurul în sus).
- Pe ani: 2020: 86, 2021: 14, 2022: 92, 2023: 4, 2024: 14, 2025: 26, 2026: 18. Ani cu ≥ 20 de evenimente: 2020, 2022,
  2025.
- σ 24h 6,1%, **MDE 1,85%** (deff 3) și **1,48%** (pe clustere-zile). Ambele ≤ 2%, deci **rulează**. Contorul urcă de la
  293 la 294.
