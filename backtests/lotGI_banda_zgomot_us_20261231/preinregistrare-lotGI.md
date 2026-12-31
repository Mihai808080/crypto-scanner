# Preînregistrare — lot GI (31 dec. 2026): banda de zgomot la deschiderea US (video Algovibes, Nasdaq intraday adaptat la crypto) + varianta V (video Fabio Valentini)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgi.py`, `mde.py`, `run_lot.py` (partea principală); `lotgi_v.py`, `mde_v.py`, `run_lot_v.py` (varianta V).
Motorul e cel al lotului AR (ORB 5m): bare de 5m Binance USDT-M din cache, costuri evkit, rezultat în R.

## Verificare în registru
- **AR** (29 dec., respins) = Opening Range Breakout pe **prima lumânare**, direcția ei, țintă 10R. Nu avea bandă de zgomot, trend sau filtre.
- **DM** = momentumul intraday Gao et al. (semnul primei ½ h → ultima ½ h), fără breakout și fără stop.
- **M11/M12** = breakout pe 1h (ziua anterioară, Asia→Londra), fără ancorare la deschiderea US.
- Banda de zgomot (Zarattini, Aziz & Barbon 2024, „Beat the Market") nu apare în registru. **Partea principală nu e duplicat.**
- **Varianta V** e din familia ORB (rudă cu AR și M11), dar are alte reguli: breakout pe închidere, filtrele de volum, de maxim anterior și de range, plus țintă 1R. La cererea lui Mihai are **contor și Holm separate**. Ipotezele ei intră totuși și în contorul cumulat, ca să nu ascundem teste.

## Bani pe riscul total alocat
- Intrarea e mereu completă (taker, open-ul barei următoare), deci 1R = riscul planificat (intrare − stopul inițial) = banii alocați.
- Nu există umpleri parțiale care să umfle R-ul. Raportez și randamentul net în % din preț pe tranzacție.

## Partea principală (Algovibes)
- **Sesiunea US:** 09:30–16:00 ET (cu DST-ul SUA), luni–vineri, 78 de bare de 5m. o0 = open-ul primei bare.
- **Banda de zgomot:** σ(τ) = media pe ultimele 14 sesiuni complete a |close(τ)/o0 − 1|, unde τ = indexul barei în sesiune.
- **Long** la închiderea barei i (τ 0..76), dacă sunt îndeplinite toate:
  - close > o0·(1+σ(τ));
  - close > maximul celor 8 bare anterioare;
  - close > SMA16, iar SMA16 crește;
  - ER20 > 0,40 (efficiency ratio Kaufman pe 20 de bare).
- **Intrare și ieșire:**
  - Intrare la open-ul barei i+1.
  - Stop inițial 2×ATR14 (Wilder, 5m).
  - Trailing: cel mai mare high de la intrare − 3,5×ATR14 curent.
  - Flat la închiderea sesiunii.
  - O poziție deschisă per instrument; reintrarea e permisă la un semnal nou.
  - Risc minim 0,15% din preț.
- **Costuri:** taker 0,05% + slippage pe benzi la ambele capete, funding real.
- **H1:** LONG pe BTCUSDT + ETHUSDT. **H2:** LONG pe coșul larg (universul A, 312 monede, fără BTC/ETH).
- **Descriptiv, fără vot:** oglinda SHORT pe ambele.

### Testare (identică pentru varianta V)
- **Null:** pentru fiecare tranzacție, 50 de intrări la bare aleatoare din sesiunile aceleiași monede, în același an, cu același sens și aceleași reguli de ieșire.
- **Criterii de câștigător (toate):**
  - Holm în lot și medie > 0;
  - media reală peste percentila 95 a null-ului;
  - ≥ 2/3 dintre anii cu ≥ 30 de tranzacții pozitivi;
  - fără top 1% încă pozitivă;
  - pre-2024 pozitiv.
- Holm cumulat cu M_CUM = 400, raportat separat.
- **Poarta de putere:** MDE în lot (ICC 0,2, m = 2) ≤ 0,15R, ca în registru și în lotul AR. Dispersia e măsurată fără semn, ca rădăcina mediei pătratelor R brut.

### MDE (`mde_GI.json`)
| Ipoteză | n | zile | cost mediu | risc median | MDE lot (ICC 0,2) |
|---|---|---|---|---|---|
| H1 BTC+ETH | 942 | 519 | 0,25R | 0,62% | **0,29R** → sărit |
| H2 coș | 30.684 | 1.261 | 0,26R | 1,16% | **0,068R** → rulează |
| short BTC+ETH (descriptiv) | 1.119 | 564 | 0,23R | 0,66% | 0,18R |
| short coș (descriptiv) | 36.089 | 1.230 | 0,25R | 1,22% | 0,071R |

- **H1** nu trece poarta, deci e **sărit, nenumărat**. Îl raportez doar descriptiv.
- **H2** trece → **contor +1**. Rulez cu m = 1 în lot: `python run_lot.py H1`.
- Datele de 5m acoperă din 2022 până în februarie 2026 (cache-ul k5).

## Varianta V (Fabio Valentini), contor și Holm separate
- **Range:** primele 3 bare de 5m ale sesiunii US (09:30–09:45 ET): RH, RL.
- **Long** la închiderea barei i (τ 3..76), dacă sunt îndeplinite toate:
  - close > RH;
  - close > maximul sesiunii US anterioare (sesiunea completă precedentă, ultima zi lucrătoare);
  - volumul barei i ≥ volumul oricărei bare de la începutul range-ului;
  - (RH − RL)/o0 < media aceleiași mărimi pe ultimele 10 sesiuni.
- **Short:** oglinda (close < RL, sub minimul sesiunii anterioare, aceleași filtre de volum și de range).
- **Intrare și ieșire:**
  - Intrare la open-ul barei următoare (taker).
  - Stop = capătul opus al range-ului. Țintă = 1R, ordin limită (maker 0,02%, fără slippage).
  - Pe o bară care atinge și stopul, și ținta, se ia **stopul**.
  - Flat la închiderea sesiunii.
  - Max. o tranzacție pe sens pe zi; o singură poziție deschisă odată.
  - Risc minim 0,15% din preț.
- **V1:** BTCUSDT + ETHUSDT, ambele sensuri. **V2:** coșul larg (universul A), ambele sensuri.
- **Null:** intrări la bare aleatoare (τ ≥ 4), același sens, același risc în % din preț, țintă 1R.

### MDE (`mde_GIV.json`)
| Ipoteză | n | zile | cost mediu | risc median | MDE lot (ICC 0,2, m = 2) |
|---|---|---|---|---|---|
| V1 BTC+ETH | 844 | 555 | 0,12R | 1,10% | **0,097R** → rulează |
| V2 coș | 29.371 | 1.215 | 0,15R | 1,72% | **0,037R** → rulează |

- Ambele trec poarta → **contorul variantei: +2** (Holm în lot cu m = 2, separat de partea principală).
- **Contorul cumulat:** 395 → **398** (partea principală +1, H2; varianta +2). Holm cumulat cu M_CUM = 400.
- Rulare: `python run_lot_v.py`.
