# Brief PB4-backtest — volatility expansion după compresie (executabil de Claude Code)

Data: 13 decembrie 2026. Brief pre-înregistrat de playbook:
`docs/playbooks/PB4.md`. Acest brief e contractul de execuție al
backtestului; nu necesită context suplimentar. Regulile generale din
`CLAUDE.md` (rădăcina repo-ului) se aplică integral.

Context măsurat: PB2 sub-powered (n=21), PB3 respins decizional
(−0,27R, CI integral sub zero). PB4 pariază pe continuarea breakout-ului
din compresie — direcția opusă pariului PB3.

## 1. Obiectiv și ipoteză

**Ipoteză:** după o compresie de volatilitate 4h (ATR percentila ≤20%
susținută ≥6 bare), un breakout M15 din cutia de compresie cu volum
≥1,5× mediana recentă și CVD în direcția mișcării continuă cu
expectancy net pozitiv (R net de fees + slippage + funding), măsurat
out-of-sample.

**Obiectiv:** backtest walk-forward care acceptă, respinge sau declară
sub-powered ipoteza, față de porțile din §6 — fără retunare pe datele
de evaluare.

## 2. Date

- **Simboluri fixe (12, aceleași ca PB3):** BTCUSDT, ETHUSDT, SOLUSDT,
  DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT, NEARUSDT,
  ARBUSDT, LTCUSDT. Fără adăugări sau eliminări după rezultate.
- **Timeframe-uri:** M15 pentru execuție; 4h pentru compresie, cutie
  și ADX.
- **Perioadă:** 36 de luni continue per simbol, încheiate la data
  rulării (start/end UTC exacte în raport), plus încălzire pentru
  percentila ATR (180 bare 4h) și indicatori înainte de start
  (nefolosită pentru semnale).
- **Surse (în ordinea asta):**
  1. Binance spot mirror (`https://data-api.binance.vision/api/v3/klines`,
     `15m` / `4h`) — taker-buy real (câmpul 9) pentru CVD, volum real
     pentru poarta de volum;
  2. fallback MEXC futures kline doar dacă mirror-ul lipsește pentru
     un simbol/perioadă (CVD indisponibil acolo → `cvd_missing`).
- **Funding:** istoric MEXC; estimare documentată `journal2._funding_r`
  unde istoricul nu acoperă intrarea, marcată în raport.
- **Eșecuri de acces:** 403 MEXC / 451 Binance futures — o încercare,
  log, fallback; fără retry agresiv. `src` per simbol/perioadă în
  raport. Paritate spot–perp pe ultimele 30 de zile, M15, raportată
  ca în PB2/PB3.

## 3. Reguli exacte

Se reutilizează modulele v2 de pe `main` (`features.py`, `regime.py`,
`journal2.py`, `measure.py`) și infrastructura din `backtests/pb3/`
(descărcare, statistici, raport) fără modificări de comportament ale
PB2/PB3. Nu reimplementa ATR/ADX/CVD/percentile dacă există în
`features.py`; dacă percentila cauzală lipsește, adaug-o în codul PB4
cu test de cauzalitate (nu modifica `features.py` fără motiv scris).

- **Compresie (evaluată pe ultima bară 4h închisă înainte de bara M15
  de semnal):** percentila ATR(14,4h) curent ≤20% în distribuția
  ultimelor 180 de valori ATR 4h (inclusiv curentul; doar bare
  închise), și condiția a fost adevărată la fiecare dintre ultimele 6
  bare 4h închise (inclusiv curentul). În plus ADX(14,4h) < 25.
- **Cutia de compresie:** high = max(high) și low = min(low) pe
  ultimele 12 bare 4h închise (inclusiv ultima închisă). Mijloc =
  (high+low)/2. Cutia se îngheață la bara de breakout pentru trade.
- **Breakout:** închiderea unei bare M15 cu close > high + 0,1×ATR(14,M15)
  (long) sau close < low − 0,1×ATR(14,M15) (short), în timp ce
  compresia e activă. Confirmări obligatorii în varianta principală:
  volum M15 al barei de breakout ≥1,5× mediana volumului ultimelor 48
  de bare M15 (excluzând bara curentă din mediană); semnul delta CVD
  pe ultimele 12 bare M15 (inclusiv bara de breakout) = direcția
  breakout-ului. Breakout-urile fără confirmări se loghează ca
  suprimate, cu motivul (`volume`, `cvd_contra`, `cvd_missing`).
- **Armare:** după un breakout (tranzacționat sau suprimat), același
  simbol nu mai produce semnale PB4 până când compresia se resetează
  (percentila >20% la o bară 4h închisă) și se formează din nou —
  un singur trade per episod de compresie per simbol. Episoadele se
  loghează în jurnalul de semnale.
- **Entry:** open-ul barei M15 următoare după închiderea de breakout.
- **Invalidare / stop:** mijlocul cutiei înghețate. Dacă distanța
  entry→stop e sub 0,15% din preț, semnal suprimat
  (`stop_too_tight`).
- **Ieșire:** TP1 la 1,5R închide 50% și mută SL la entry de la bara
  următoare; restul la 3R; time-stop 32 de bare M15 de la intrare.
  Worst-case: bară care atinge SL și TP → SL câștigă (TP1 se
  creditează doar dacă bara nu atinge SL, convenția PB3).
- **Un singur trade deschis per simbol** (armarea de mai sus e mai
  strictă; semnalele din timpul unui trade deschis se loghează ca
  suprimate).
- **Poartă de cost:** cost_R > 0,25 (`features.cost_r`) → suprimat,
  loghat; rata se raportează.
- **Jurnal orb complet:** fiecare breakout detectat în compresie se
  loghează (tranzacționat sau suprimat, cu motivul), plus episoadele
  de compresie fără breakout (numărate, pentru rata de conversie).

## 4. Costuri

- Fee: 0,05% per leg; slippage: 0,02% fix per leg (aceeași convenție
  ca PB2/PB3); funding: settle-uri în (entryTs, exitTs], semn
  −dir × Σrate / slPct (ca `journal2._funding_r`).

## 5. Validare

- **Walk-forward:** 5 blocuri cronologice egale; blocul 1 = antrenare
  (doar σ + proiecție), blocurile 2–5 = 4 fold-uri OOS; purge pe
  trade-uri care traversează o graniță + embargo 1 zi.
- **MDE + proiecție înainte de rezultate (etapă separată):** etapa
  `mde` îngheață `PB4-mde.json` (comis înainte de cifrele OOS; etapa
  `oos` refuză fără el și verifică amprenta datelor + reproducerea n
  de antrenare, ca PB3): σ din antrenare (fallback σ=1,2R la <30
  trade-uri), n necesar pentru +0,15R (putere 80%, α=0,05 bilateral),
  proiecția OOS = rata/zi din antrenare × zilele OOS, comparată
  explicit cu n necesar.
- **Metrici (OOS, agregat și per fold):** expectancy R net cu CI95
  cluster-robust pe zi, profit factor, win rate, max drawdown R, n,
  suprimări per poartă, descompunere costuri, per simbol, rata de
  conversie compresie→breakout→trade.
- **Variante:** maxim 2 iterații pre-declarate: (a) fără confirmare
  CVD (doar volum); (b) compresie mai strictă: percentila ≤10%.
  Fiecare raportată separat. Contor cumulativ de variante în proiect:
  PB2 3 + PB3 3 + PB4 3 = 9 — declarat în raport. Orice altă variantă
  e ipoteză nouă, alt brief.
- **Test anti-look-ahead obligatoriu:** semnale pe serie trunchiată la
  T = semnale pe seria completă pentru bare ≤ T (test automat),
  inclusiv percentila ATR și mediana de volum.

## 6. Porți de acceptare (scrise înainte de rezultate)

PB4 e **acceptat** (promovat la forward journal) doar dacă, OOS
agregat:

1. expectancy R net > 0 ȘI limita inferioară CI95 (cluster-zi) > 0;
2. efectul observat > MDE-ul din §5;
3. n ≥ 100 de trade-uri OOS.

Altfel **respins** (porți 1–2 eșuate cu n suficient) sau
**sub-powered** (n < MDE ori n < 100) — declarat ca atare. Dacă CI95 e
integral sub zero, raportul o spune explicit ca observație (ca PB3),
fără reformularea verdictului formal.

## 7. Livrabile

- Cod în `backtests/pb4/`, o singură comandă documentată în
  `backtests/pb4/README.md` (etapele `mde`/`oos`).
- Teste în `tests/` (inclusiv anti-look-ahead); suita completă trece:
  `python3 -m unittest discover -s tests`.
- Raport `docs/briefs/results/PB4-backtest-results.md` (formatul din
  `docs/briefs/results/README.md`), jurnal
  `docs/briefs/results/PB4-signal-log.csv`, MDE înghețat
  `docs/briefs/results/PB4-mde.json`.
- PR către `main`, corp în română: metodă, cifre-cheie, limitări,
  interpretările alese unde brief-ul lasă loc (documentate în
  docstring-uri), ce trebuie revizuit de Mihai. **Fără merge.**

## 8. Constrângeri

- Fără trading live, fără credențiale, fără secrete în cod/loguri.
- Parametrii SFP neatinși; modulele v2 și codul PB2/PB3 reutilizate
  fără modificări de comportament (modificările cer motiv scris +
  teste).
- Comentarii și mesaje de commit în română.
- Fapte verificate separate de presupuneri în raport (inclusiv fiecare
  403/451 și fallback-ul folosit).
