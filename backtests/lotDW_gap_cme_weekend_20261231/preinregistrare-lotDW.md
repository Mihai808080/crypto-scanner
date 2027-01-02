# Lot DW — preînregistrare: gap-ul CME de weekend la BTC, cu control pe weekenduri fără gap (31 dec. 2026, idee de la Mihai)

Regulile au fost fixate în cod (`lotdw.py`, `sig2.py` = copia motorului din DU) înainte de orice rulare cu semn. S-a rulat
doar etapa de putere, fără semn (`mde_DW.json`).

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision 2 × 0,05%, slippage și funding real, o singură
intrare. Null-urile sunt în aceeași unitate.

## Verificarea registrului: de ce se rulează acum, deși a fost notat „duplicat”
- Lotul **O** (28 dec.) a pregătit regula „fade la gap-ul CME, |gap| ≥ 1%, ieșire 24h/72h”, dar **n-a rulat-o niciodată cu
  semn**. A fost sărit pe un criteriu de putere mai vechi: „efectul trebuie să recupereze aproape tot gap-ul”.
- În rundele din 30–31 dec. (BZ, CN) l-am notat „duplicat, lotul O”. Formularea era inexactă: nu a existat niciun test cu
  semn, deci nu există un rezultat pe care să-l repetăm.
- Rularea acum nu adaugă testare multiplă ascunsă. Se socotește normal în contor (2 ipoteze) și trece prin poarta de
  putere de azi (MDE ≤ 2%), aceeași pentru toate loturile.
- **BZ** (efectul de luni) a testat ziua de luni ca zi, fără gap; e distinct.

## Date
- Prețul de referință e perpetua Binance BTCUSDT, bare 1h. Perpetua e instrumentul tranzacționat; CME urmează spotul,
  deci gap-ul CME ≈ mișcarea BTC între închiderea și redeschiderea CME.
- Programul CME pentru Bitcoin futures: închidere vineri 16:00 Chicago, redeschidere duminică 17:00 Chicago. Ora de vară
  e tratată prin fusul America/Chicago.
- Sărbătorile CME (de exemplu Vinerea Mare) nu sunt tratate separat; adaugă doar zgomot.

## Regula (aceeași ca în lotul O, fără scanare de praguri)
- gap = P(redeschidere duminică) / P(închidere vineri) − 1.
- **Eveniment:** |gap| ≥ 1%, pragul fixat de lotul O pe 28 dec.
- Direcția e **contra gap-ului** („umplerea”). Intrarea e la redeschidere, prețul care definește gap-ul.
- **H1:** ieșire fixă după **24h (primar)**; 72h e descriptiv. Lotul O nu fixase un orizont primar; îl fixez acum, înainte
  de semn.
- **H2:** ținta e prețul de vineri (gap umplut, verificat pe high/low-ul barelor de 1h, umplut la nivelul țintei); altfel
  ieșire la 72h. E tranzacția „gap fill” propriu-zisă.
- Fereastra e oct. 2019 – nov. 2026.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de ore aleatoare din același an, la > 14 zile, de aceeași parte a EMA200 orare, același sens.
  La H2, ținta e la aceeași distanță relativă.
- **Null C (weekenduri fără gap comparabil, cerința lui Mihai):** weekenduri din același an cu |gap| < 0,25%, la
  aceeași oră de intrare (redeschiderea), același sens, până la 20. La H2, ținta e la aceeași distanță relativă. Testează
  dacă gap-ul contează dincolo de simpla oră de duminică seara.
- Câștigător = toate cele 6 criterii (Holm m = 2; ani pozitivi doar cei cu ≥ 20 de evenimente). Holm cumulat pe 320
  (contorul e 296 după DV).

## Poarta de putere
MDE pe orizontul primar ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 359 de weekenduri, din care **183 de evenimente** (exact numărul din lotul O): 109 gap-uri în sus și 74 în jos.
  Weekenduri liniștite (|gap| < 0,25%): 54.
- Pe ani: 2020: 27, 2021: 37, 2022: 26, 2023: 22, 2024: 26, 2025: 22, 2026: 23. Toți anii au ≥ 20 de evenimente.
- **H1:** σ 24h 4,53%, **MDE 1,79%** (72h ar fi 2,52%, de aceea e doar descriptiv).
- **H2:** σ 5,06%, **MDE 1,997%**, foarte aproape de poartă, dar sub ea.
- Ambele **rulează**. Contorul urcă de la 296 la 298.
- Transparență: etapa de putere a afișat și rata de umplere la H2: 61% dintre gap-uri se umplu în 72h, ținerea medie
  42h. E o descriere a evenimentelor, nu un randament. Nu schimbă nicio regulă: codul era deja fixat.
