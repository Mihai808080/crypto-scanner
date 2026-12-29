# Plan de cercetare 28 dec. 2026 → 4 ian. 2027

**Mandatul lui Mihai, 28 dec.:** strategii complexe, cu raționament economic,
nu căutare oarbă de parametri.

**Regulile care se aplică fiecărei variante:**
- pre-înregistrare publicată (commit + push) înainte de rezultate;
- MDE înainte de testul decisiv;
- Holm în lot și cumulat;
- test decisiv pe date nevăzute;
- raport prin PR, fără merge;
- **lane doar după decizia lui Mihai pe rezultate.**

**Contor la start: 89** (după N1, PR #68).

## Datele noi, comune tuturor loturilor
Sursa e arhiva publică Binance USDT-M (`data.binance.vision`), cod în
`backtests/perp_univ/`. Folosește:
- klines 1h pe contractele perpetue (nu pe spot), cu volum și taker-buy;
- **funding real** pe fiecare decontare;
- **monedele delistate** (de exemplu FTT, LUNA), deci fără survivorship bias;
- doar luni complete, până în nov. 2026.

**Universul** (`universe.py`, reguli fixate înainte de orice rezultat):
- **Se păstrează:**
  - contracte perpetue crypto (`underlyingType` COIN în exchangeInfo);
  - delistatele cu prima lună ≤ 2025-06, adică înainte de perpetuele TradFi.
- **Se scot:**
  - contractele pe acțiuni, ETF-uri, mărfuri, FX și indici;
  - stablecoin-urile și aurul tokenizat;
  - **toate monedele deja văzute** în program: cele 12 de bază, grila MSS din
    23 dec. și universul DCA1HX de 38;
  - monedele cu istoric sub 6 luni.
- **Dubluri:** se păstrează un singur simbol pe bază (de exemplu 1000X sau X),
  cel cu istoricul mai lung.
- **Seiful:** universul se împarte după SHA-256 al bazei.
  - Jumătatea A e pentru loturile A–E.
  - **Jumătatea B e seiful**, neatins până la confirmarea finală (lotul Z).
    Datele seifului nu se descarcă înainte de lotul Z.
- **Rezultat** (`universe.json`): 613 contracte perpetue crypto eligibile, 320 în
  jumătatea A și 293 în seif. S-au scos 250 de contracte TradFi/indici, 52
  de monede văzute, 12 cu istoric scurt, 6 stablecoin-uri sau mărfuri și o
  dublură.

**Costuri comune:**
- comision 0,05% pe parte la fiecare execuție (taker, conservator și pentru
  ordinele limită);
- slippage la ieșirile pe piață, după lichiditatea monedei (volumul median
  zilnic pe ultimele 30 de zile):
  - ≥ $200 mil: 0,02%;
  - ≥ $50 mil: 0,05%;
  - ≥ $10 mil: 0,10%;
  - sub atât: 0,20%;
- funding real, pe direcția poziției;
- trade-urile pe monede cu volum median sub $2 mil pe zi se exclud, ca
  netranzacționabile;
- test de stres cu costuri dublate, raportat fără vot.

**Control null obligatoriu** (lecția din aug. 2026): o structură de
ieșire/țintă poate da PF > 1 cu intrări aleatorii. Orice strategie cu
semnal trebuie să bată ≥ 95% din 200 de rulări cu direcție aleatorie, pe
aceleași bare de semnal și cu aceleași costuri.

## Loturile, în ordinea priorității

### Lot A: testul formal M1 simplu (1 variantă, contor 89 → 90). Prioritar.
- **Ce testează:** M1 cu regulile înghețate din 24 dec., pe jumătatea A, cu
  funding și slippage.
- **Raționament:** continuarea mișcării după o schimbare de structură pe 8h
  (time-series momentum, documentat în crypto). N1 a arătat descriptiv
  +0,27R pe 32 de monede nevăzute; acum testul e formal.
- **Câștigător doar dacă îndeplinește toate cele patru condiții:**
  1. R net mediu > 0 cu Holm (m=1);
  2. bate ≥ 95% din null;
  3. e pozitiv în ≥ 2/3 din anii cu ≥ 30 de trade-uri;
  4. rămâne > 0 fără cele mai bune 5% din trade-uri.
- **Raportat fără vot:** portofoliul la 0,5% risc pe trade (DD, luni
  negative), long/short separat, win rate.

### Lot B: M1 cu filtre economice (3 variante, contor 90 → 93)
Doar dacă lotul A arată că M1 merită. Fiecare filtru se compară păstrate vs.
excluse, ca la N1.

| ID | Filtru | Raționament economic |
|---|---|---|
| B1 | Fluxul taker pe bara de semnal (8h) în direcția trade-ului > 50% | O spargere susținută de ordine agresive arată cerere informată. Una fără flux e mai des o vânătoare de stopuri. |
| B2 | Fără intrări când funding-ul pe direcția trade-ului e peste percentila 90 a monedei pe ultimele 90 de zile | O tabără aglomerată plătește și e vulnerabilă la squeeze. **Funding-ul e folosit doar ca filtru de risc, nu e carry (P5 rămâne scos);** dacă Mihai nu vrea nici atât, B2 iese. |
| B3 | Fără intrare dacă volatilitatea realizată pe 30 de zile e în top 20% al monedei | Momentumul se prăbușește după șocuri de volatilitate (Daniel–Moskowitz, „momentum crashes”). |

### Lot C: short pe listările noi (1 variantă, contor 93 → 94)
- **Regula:** short pe fiecare contract perpetuu nou, din ziua 7 după listare
  până în ziua 60, cu funding real și stop de urgență la +100%.
- **Raționament:**
  - listarea vine la vârful de atenție, cu ofertă blocată care se deblochează
    treptat;
  - echivalentul din acțiuni e subperformanța IPO-urilor pe termen lung
    (Ritter 1991).
- **Delistatele intră obligatoriu.** Ele sunt exact câștigurile unui short;
  fără ele, rezultatul ar fi mai prost decât în realitate.
- **Comparație, fără vot:** un short pe monedele vechi, în aceleași ferestre
  calendaristice. Arată dacă noutatea aduce ceva peste deriva generală a
  altcoin-urilor.

### Lot D: momentum cross-secțional neutru față de piață (1 variantă, contor 94 → 95)
- **Regula:** în fiecare săptămână, long pe cea mai bună cincime și short pe
  cea mai slabă, după randamentul pe 3 săptămâni. Ponderi egale, filtru de
  lichiditate, funding și costuri.
- **Raționament:** factorul de momentum din crypto (Liu–Tsyvinski–Wu 2022) și
  subreacția investitorilor.
- **Diferența față de ce am testat:** T5/T6 erau momentum pe o singură monedă,
  deci cu expunere la piață. D e relativ, cu piața scoasă.

### Lot E (opțional): UT Bot pe daily (1 variantă, contor 95 → 96)
- **Regula, din video, fără „îmbunătățiri”:** trailing stop ATR cu key 2 și
  ATR14, filtru EMA200, stop la 2×ATR, jumătate din poziție închisă la 1:1,
  restul pe trailing. Doar pe daily.
- **Raționament:** trend-following pe termen lung.
  - Pe intraday nu intră: e aceeași familie cu Supertrend/PB6, deja
    respinse, iar costurile ar mânca PF-ul de 1,06–1,19 al lor.
  - Filtrele ADX, volum și distanță între semnale nu se testează: sunt
    căutare de parametri.
  - Pe 12 monede, daily-ul era fără putere; pe jumătatea A are destule
    trade-uri.

### Lot Z: confirmare în seif (3–4 ian.)
- Fiecare câștigător din A–E se rulează o singură dată pe jumătatea B, cu
  aceleași reguli.
- E aceeași ipoteză, deci contorul nu crește.
- Ce nu se confirmă în seif nu se propune ca lane.

## Ce nu intră și de ce
- **Smart Money (colectorul Hyperliquid):** are doar ~7 zile de istoric; nu
  se poate testa încă.
- **Open interest / lichidări:** arhiva publică are doar fișiere zilnice pe
  5 minute, din 2021-12, deci sute de mii de fișiere pentru universul
  întreg. Nu intră în această fereastră.
- **Calendar, lună, sesiuni:** respinse deja.
- **Ideile I1–I3** (DCA pe universul DCA1HX, PR #67) rămân la decizia lui
  Mihai, în afara acestui plan.

## Calendar orientativ
- 28–29 dec.: lotul A.
- 29–30 dec.: lotul B.
- 30–31 dec.: lotul C.
- 1–2 ian.: lotul D, plus E dacă e timp.
- 3–4 ian.: lotul Z și sinteza finală.

Fiecare lot are PR-ul lui; niciun merge din partea mea.
