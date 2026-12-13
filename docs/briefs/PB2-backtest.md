# Brief PB2-backtest — trend continuation SMC (executabil de Claude Code)

Data: 13 decembrie 2026. Brief pre-înregistrat de playbook:
`docs/playbooks/PB2.md`. Acest brief e contractul de execuție al
backtestului; nu necesită context suplimentar. Regulile generale din
`CLAUDE.md` (rădăcina repo-ului) se aplică integral.

## 1. Obiectiv și ipoteză

**Ipoteză:** în regim de trend HTF (4h), un pullback la EMA21 /
Fibonacci 0,618–0,786 urmat de BOS/CHoCH pe M15 cu confirmare CVD
continuă trendul cu expectancy net pozitiv (R net de fees + slippage +
funding), măsurat out-of-sample.

**Obiectiv:** backtest walk-forward care acceptă, respinge sau declară
sub-powered ipoteza, față de porțile din §6 — fără retunare pe datele de
evaluare.

## 2. Date

- **Simboluri fixe:** BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT. Fără adăugări
  sau eliminări după rezultate.
- **Timeframe-uri:** M15 pentru execuție; 4h pentru regim/context.
- **Perioadă:** minimum 12 luni de date continue per simbol, încheiate
  la data rulării; perioada exactă (start/end UTC) se scrie în raport.
- **Surse (în ordinea asta):**
  1. MEXC futures kline (`https://contract.mexc.com/api/v1/contract/kline/<SIMBOL_USDT>`,
     intervale `Min15` / `Hour4`);
  2. fallback Binance spot mirror (`https://data-api.binance.vision/api/v3/klines`,
     intervale `15m` / `4h`) — include taker-buy real (câmpul 9), necesar
     pentru CVD.
- **Funding:** istoric MEXC (`/api/v1/contract/funding_rate/history`),
  pentru taxarea deținerii. Dacă funding-ul lipsește pentru o perioadă,
  se folosește estimarea documentată din `journal2._funding_r`
  (funding la intrare × settle-uri de 8h), marcată ca estimare în raport.
- **Eșecuri de acces:** MEXC contract API poate da 403 (Akamai) de pe
  unele rețele; Binance futures dă 451 — nu se folosește. La 403: o
  singură încercare, log, trecere pe fallback; fără retry agresiv.
  Sursa folosită per simbol/perioadă se scrie în raport (`src`).
- **CVD pe MEXC:** MEXC nu expune taker-buy. Dacă datele M15 vin de pe
  MEXC, confirmarea CVD e indisponibilă: acele trade-uri se marchează
  `cvd_missing` și se raportează separat; nu se inventează delta.
  Varianta principală a backtestului folosește sursa cu taker-buy real
  (mirror Binance) acolo unde există; diferența de sursă se raportează.

## 3. Reguli exacte

Se reutilizează modulele din branch-ul `v2-foundation-2026-12-13`
(`features.py`, `regime.py`, `journal2.py`, `measure.py`) — lucrezi pe
branch stacked peste el. Nu reimplementa EMA/ADX/pivoturi/CVD.

- **Regim:** `regime.classify_regime` pe bare 4h închise. PB2 e activ
  doar în `trend_up` (long) / `trend_down` (short). Regimul se evaluează
  pe ultima bară 4h închisă înainte de bara M15 de semnal.
- **Impuls de referință:** ultimul swing confirmat în direcția trendului
  pe M15 (pivoturi confirmate k=3, `features.confirmed_pivots`): de la
  pivotul de origine la pivotul extrem al impulsului.
- **Pullback:** prețul revine în zona EMA21(M15) sau Fib 0,618–0,786 a
  impulsului (retragere între 61,8% și 78,6% din impuls), fără închidere
  M15 dincolo de invalidare. Zona se calculează doar din pivoturi
  confirmate.
- **BOS/CHoCH:** închiderea unei bare M15 dincolo de ultimul pivot
  confirmat în direcția trendului (BOS), după pullback. CHoCH (schimbare
  de caracter contra micro-structurii pullback-ului, în direcția
  trendului HTF) e acceptat ca trigger echivalent — se loghează tipul.
- **Confirmare CVD:** semnul delta CVD pe ultimele 12 bare M15
  (`features.cvd_series`, diferența pe fereastră) = direcția trade-ului.
  Dacă CVD e indisponibil (`cvd_series` → None), semnalul se loghează
  cu `cvd_missing` și nu intră în varianta principală.
- **Entry:** open-ul barei M15 următoare după închiderea barei de BOS
  (preț executabil; close-ul barei de semnal e doar referință).
- **Invalidare:** minimul pullback-ului (long) / maximul pullback-ului
  (short), definit ca extrema barelor M15 de la pivotul extrem al
  impulsului până la bara de BOS (exclusiv). Stop = invalidare, fără
  buffer adăugat.
- **Ieșire (politica măsurată):** TP1 la 1,5R închide 50%; restul la
  pool-ul opus de lichiditate (`features.liquidity_levels`, cel mai
  apropiat nivel opus dincolo de entry) sau 3R dacă pool-ul lipsește
  ori e mai aproape de 1,5R; SL la invalidare; time-stop 24 de bare M15
  de la intrare. Worst-case: bară care atinge SL și TP → SL câștigă.
  Rezolvarea se face cu logica din `journal2.resolve_row` adaptată la
  TP2 = pool (documentează adaptarea în cod, nu modifica `journal2.py`
  fără motiv scris în raport).
- **Un singur trade deschis per simbol** la un moment dat (semnalele noi
  în timpul unui trade deschis se loghează ca suprimate, cu motivul).
- **Poartă de cost:** semnalele cu cost_R > 0,25 (`features.cost_r`) se
  loghează ca suprimate și nu intră în trade-uri; rata de suprimare se
  raportează.

## 4. Costuri

- Fee: 0,05% per leg (`FEE_PER_SIDE=0.0005`), intrare full + ieșiri pe
  fracțiuni (convenția `journal2`).
- Slippage: jumătate din spread estimat per simbol, sau 0,02% fix
  documentat dacă spread-ul istoric nu e disponibil — alegerea se scrie
  în raport și e aceeași pentru toate simbolurile.
- Funding: taxat pe deținere, settle-uri în (entryTs, exitTs], semn
  −dir × Σrate / slPct (ca `journal2._funding_r`).

## 5. Validare

- **Walk-forward:** minim 4 fold-uri cronologice; split-uri purged —
  trade-urile care se suprapun peste granița train/test se exclud
  (purge), plus embargo de 1 zi după fiecare graniță. Parametrii sunt
  înghețați în acest brief; fold-urile nu retunează nimic (servesc la
  măsurarea stabilității, nu la optimizare).
- **MDE înainte de rezultate:** calculează și scrie în raport, înainte
  de a privi rezultatele OOS, câte trade-uri trebuie pentru a distinge
  +0,15R de 0 la putere 80%, α=0,05 bilateral, cu deviația standard a
  R-ului estimată din fold-ul de antrenare / distribuția resolverului v1.
- **Metrici raportate (OOS, agregat și per fold):** expectancy R net cu
  CI95 cluster-robust pe zi (clustere = zile UTC), profit factor, win
  rate, max drawdown în R (pe curba cumulată de R, în ordinea
  cronologică a ieșirilor), n trade-uri, rata de suprimare per poartă,
  descompunere costuri (fees/slippage/funding în R).
- **Variante:** maxim 2 iterații de rafinare pre-declarate aici:
  (a) trigger doar BOS (fără CHoCH); (b) confirmare CVD pe fereastră de
  6 bare în loc de 12. Fiecare iterație se raportează separat, cu
  numărul total de variante încercate. Orice altă variantă e ipoteză
  nouă, alt brief.
- **Test anti-look-ahead obligatoriu:** semnalele generate pe seria
  trunchiată la T coincid cu semnalele de pe seria completă pentru
  barele ≤ T (test automat în suită, nu doar afirmație).

## 6. Porți de acceptare (scrise înainte de rezultate)

PB2 e **acceptat** (promovat la forward journal) doar dacă, pe datele
out-of-sample agregate:

1. expectancy R net > 0 ȘI limita inferioară a CI95 (cluster-robust pe
   zi) > 0;
2. efectul observat > MDE-ul calculat în §5;
3. n ≥ 100 de trade-uri OOS.

Altfel verdictul e **respins** (porți 1–2 eșuate cu n suficient) sau
**sub-powered** (n < MDE ori n < 100) — declarat ca atare, fără
reformulări. Un rezultat „aproape" nu trece.

## 7. Livrabile

- Cod în `backtests/pb2/`, rulat cu o singură comandă documentată în
  `backtests/pb2/README.md` (descărcare date + backtest + raport).
- Teste în `tests/` pentru logica nouă (inclusiv testul anti-look-ahead
  din §5); suita completă trece: `python3 -m unittest discover -s tests`.
- Raport `docs/briefs/results/PB2-backtest-results.md` (formatul din
  `docs/briefs/results/README.md`), cu MDE-ul scris înainte de cifrele
  OOS și verdictul față de porțile din §6.
- PR stacked peste `v2-foundation-2026-12-13`, cu corpul în română:
  metodă, cifre-cheie, limitări, ce trebuie revizuit de Mihai.
  **Fără merge** — merge-ul e al lui Mihai.

## 8. Constrângeri

- Fără trading live, fără credențiale, fără secrete în cod/loguri.
- Parametrii SFP din `sfp.py` neatinși; modulele v2 se reutilizează,
  modificările la ele cer motiv scris în raport + teste.
- Comentarii și mesaje de commit în română.
- Fapte verificate separate de presupuneri în raport (inclusiv fiecare
  403/451 întâlnit și fallback-ul folosit).
