# Brief PB5-backtest — crowding fade pe funding extrem (executabil de Claude Code)

Data: 13 decembrie 2026. Brief pre-înregistrat de playbook:
`docs/playbooks/PB5.md`. Acest brief e contractul de execuție al
backtestului; nu necesită context suplimentar. Regulile generale din
`CLAUDE.md` (rădăcina repo-ului) se aplică integral.

Context măsurat: PB2 sub-powered, PB3 respins decizional, PB4 respins
(efect ~0 după costuri). PB5 testează un mecanism structural:
poziționare aglomerată (funding extrem) lichidată forțat la sweep.

## 1. Obiectiv și ipoteză

**Ipoteză:** la percentila extremă de funding (≥95% long aglomerat /
≤5% short aglomerat, pe 540 de settle-uri reale), un sweep împotriva
părții aglomerate urmat de reclaim M15 produce un fade cu expectancy
net pozitiv (R net de fees + slippage + funding, unde funding-ul e de
regulă venit pentru fade), măsurat out-of-sample.

**Obiectiv:** backtest walk-forward care acceptă, respinge sau declară
sub-powered ipoteza, față de porțile din §6 — fără retunare.

## 2. Date

- **Simboluri fixe (12, aceleași ca PB3/PB4):** BTCUSDT, ETHUSDT,
  SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT,
  NEARUSDT, ARBUSDT, LTCUSDT.
- **Funding (semnal + taxare):** istoric MEXC real
  (`/api/v1/contract/funding_rate/history`). **Doar settle-uri reale
  intră în percentilă și în semnal.** Un simbol cu mai puțin de 540 de
  settle-uri reale de încălzire + 12 luni de evaluare se raportează ca
  neeligibil pentru varianta principală (nu se înlocuiește, nu se
  estimează).
- **Perioadă:** ancorată la acoperirea reală a funding-ului: start =
  primul settle real + 540 de settle-uri de încălzire; end = data
  rulării. Start/end UTC exacte per simbol în raport. Barele M15/4h
  acoperă aceeași fereastră (+ încălzire pentru pivoturi/ATR).
- **Bare:** Binance spot mirror (`data-api.binance.vision`, `15m`/`4h`)
  primar; fallback MEXC kline doar dacă mirror-ul lipsește. `src`
  raportat. Paritate spot–perp 30 de zile raportată ca în PB3/PB4.
- **Open interest (doar varianta (a)):** se verifică acoperirea
  istorică OI (MEXC/Binance) pe perioadă; varianta (a) rulează doar
  dacă acoperirea e ≥80% din zilele perioadei pentru ≥8 simboluri.
  Altfel se raportează „nerulabilă pe date" cu acoperirea măsurată —
  fără proxy-uri.
- **Eșecuri de acces:** 403/451 — o încercare, log, fallback; fără
  retry agresiv.

## 3. Reguli exacte

Se reutilizează modulele v2 (`features.py`, `regime.py`,
`journal2.py`) și infrastructura PB3/PB4 (descărcare, statistici,
`resolve_trade`, raport) fără modificări de comportament ale
PB2–PB4. Mecanica sweep/reclaim e cea din PB3 (pivoturi 4h k=3,
sweep ≥0,05%, reclaim ≤2 bare, invalidare la breakout confirmat),
aplicată pe pivoturi 4h confirmate, nu pe granițe de range.

- **Percentila de funding:** la fiecare settle real, percentila ratei
  curente în ultimele 540 de rate reale (inclusiv curentă; rang
  cauzal: fracția ratelor ≤ curentă). Percentila e cunoscută după
  settle și se aplică barelor M15 de după settle.
- **Episod de aglomerare:** începe la primul settle cu percentila
  ≥95% (long) sau ≤5% (short); se termină când percentila iese din
  banda extremă (<90% pentru long, >10% pentru short) la 3 settle-uri
  consecutive. Un singur trade per episod per simbol; episoadele fără
  trigger se numără în raport (rata de conversie).
- **Trigger (în episod activ):**
  - Aglomerare long: bară M15 cu high > ultimul swing high 4h
    confirmat ×1,0005, urmată de închidere M15 sub swing high în
    aceeași bară sau următoarele 2 → semnal short. O închidere M15
    peste swing high cu >0,05% în fereastră = breakout, episodul
    rămâne activ dar trigger-ul curent e invalidat (loghat).
  - Aglomerare short: mirror (sweep sub swing low confirmat ×0,9995,
    reclaim deasupra) → semnal long.
  - Swing-ul de referință e ultimul pivot 4h confirmat (k=3) cunoscut
    la bara de sweep; extremul sweep-ului = extremul atins până la
    reclaim inclusiv.
- **Entry:** open-ul barei M15 următoare după reclaim.
- **Stop:** extremul sweep-ului + 0,1×ATR(14,M15) dincolo; distanță
  minimă 0,15% din preț, altfel suprimat (`stop_too_tight`).
- **Ieșire:** TP1 la 1R închide 50%, SL→entry de la bara următoare;
  restul la 3R; time-stop 48 de bare M15; worst-case SL-first
  (convenția PB3/PB4).
- **Poartă de cost:** cost_R > 0,25 → suprimat, loghat.
- **Jurnal orb complet:** fiecare episod și fiecare trigger se
  loghează (tranzacționat/suprimat + motiv; percentila și rata la
  semnal incluse în jurnal).

## 4. Costuri

- Fee 0,05%/leg; slippage 0,02% fix/leg; funding pe deținere cu
  settle-uri reale în (entryTs, exitTs], semn −dir × Σrate / slPct.
  Trade-urile al căror holding iese din acoperirea reală a
  funding-ului se exclud și se numără (nu se estimează în varianta
  principală).

## 5. Validare

- **Walk-forward:** 5 blocuri cronologice egale pe fereastra de
  evaluare; blocul 1 = antrenare (σ + proiecție), 4 fold-uri OOS;
  purge pe trade-uri care traversează granițe + embargo 1 zi.
  Episoadele care traversează o graniță: trade-ul se atribuie după
  entry și se purge-uiește dacă exit-ul trece granița (ca PB3/PB4).
- **MDE + proiecție (etapă separată):** `PB5-mde.json` înghețat și
  comis înainte de cifrele OOS; etapa `oos` refuză fără el și
  verifică amprenta datelor + reproducerea n de antrenare. σ din
  antrenare (fallback 1,2R la <30 trade-uri), n necesar pentru
  +0,15R, proiecție OOS comparată explicit cu n necesar.
- **Metrici (OOS, agregat + per fold):** expectancy R net cu CI95
  cluster-zi, PF, win rate, maxDD R, n, suprimări per poartă,
  descompunere costuri (funding separat, cu semn), per simbol,
  conversie episod→trigger→trade, distribuția percentilei la entry.
- **Variante:** maxim 2 pre-declarate: (a) + confirmare OI: OI în
  creștere pe 24h la trigger (doar dacă datele trec poarta de
  acoperire din §2); (b) praguri mai largi: percentila ≥90%/≤10%.
  Contor cumulativ declarat: 12 variante (PB2–PB5 câte 3).
- **Test anti-look-ahead obligatoriu:** semnale pe serie trunchiată =
  semnale pe seria completă (inclusiv percentila de funding: la
  trunchiere, percentilele folosesc doar settle-uri ≤ T).

## 6. Porți de acceptare (scrise înainte de rezultate)

PB5 e **acceptat** doar dacă, OOS agregat:

1. expectancy R net > 0 ȘI CI95 jos (cluster-zi) > 0;
2. efectul observat > MDE_R(n_OOS);
3. n ≥ 100 de trade-uri OOS.

Altfel **respins** (n suficient, porți 1–2 eșuate) sau
**sub-powered** (n < MDE ori n < 100). CI integral sub zero se
raportează explicit ca observație, fără reformularea verdictului.

## 7. Livrabile

- Cod în `backtests/pb5/` + README (etapele `mde`/`oos`, o comandă).
- Teste în `tests/` (inclusiv anti-look-ahead pe percentilă); suita
  completă trece.
- Raport `docs/briefs/results/PB5-backtest-results.md`, jurnal
  `PB5-signal-log.csv`, `PB5-mde.json` — cu acoperirea funding/OI
  măsurată și declarată înainte de cifrele OOS.
- PR către `main`, corp în română. **Fără merge.**

## 8. Constrângeri

- Fără trading live, fără credențiale, fără secrete.
- SFP și modulele v2/PB2–PB4 neatinse ca comportament.
- Comentarii și commit-uri în română.
- Fapte separate de presupuneri (inclusiv acoperirea reală a
  funding-ului și a OI, per simbol).
