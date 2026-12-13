# Brief PB3-backtest — range mean-reversion cu sweep (executabil de Claude Code)

Data: 13 decembrie 2026. Brief pre-înregistrat de playbook:
`docs/playbooks/PB3.md`. Acest brief e contractul de execuție al
backtestului; nu necesită context suplimentar. Regulile generale din
`CLAUDE.md` (rădăcina repo-ului) se aplică integral.

Lecția PB2 (PR #5, sub-powered la n=21): puterea statistică se
proiectează **înainte** de rezultate. Acest brief dimensionează
universul și perioada pentru frecvență și cere proiecția de
eșantion în etapa MDE.

## 1. Obiectiv și ipoteză

**Ipoteză:** în regim de range HTF (4h), un sweep al graniței
range-ului urmat de reclaim pe M15 (închidere înapoi în interior)
continuă spre mijlocul range-ului cu expectancy net pozitiv (R net de
fees + slippage + funding), măsurat out-of-sample.

**Obiectiv:** backtest walk-forward care acceptă, respinge sau declară
sub-powered ipoteza, față de porțile din §6 — fără retunare pe datele
de evaluare.

## 2. Date

- **Simboluri fixe (12):** BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT,
  XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT, NEARUSDT, ARBUSDT,
  LTCUSDT. Fără adăugări sau eliminări după rezultate. Un simbol fără
  date complete pe perioadă se raportează ca atare (nu se înlocuiește).
- **Timeframe-uri:** M15 pentru execuție; 4h pentru regim și granițele
  range-ului.
- **Perioadă:** 36 de luni continue per simbol, încheiate la data
  rulării (start/end UTC exacte se scriu în raport), plus încălzire
  suficientă pentru pivoturi/ATR înainte de start (nefolosită pentru
  semnale).
- **Surse (în ordinea asta):**
  1. Binance spot mirror (`https://data-api.binance.vision/api/v3/klines`,
     intervale `15m` / `4h`) — include taker-buy real (câmpul 9),
     necesar pentru varianta cu CVD;
  2. fallback MEXC futures kline (`https://contract.mexc.com/api/v1/contract/kline/<SIMBOL_USDT>`,
     intervale `Min15` / `Hour4`) doar dacă mirror-ul lipsește pentru
     un simbol/perioadă.
- **Funding:** istoric MEXC (`/api/v1/contract/funding_rate/history`),
  pentru taxarea deținerii. Dacă funding-ul lipsește pentru o
  perioadă, se folosește estimarea documentată din
  `journal2._funding_r`, marcată ca estimare în raport.
- **Eșecuri de acces:** MEXC contract API poate da 403 (Akamai) de pe
  unele rețele; Binance futures dă 451 — nu se folosește. La 403: o
  singură încercare, log, trecere pe fallback; fără retry agresiv.
  Sursa folosită per simbol/perioadă se scrie în raport (`src`).
- **CVD pe MEXC:** MEXC nu expune taker-buy. Dacă datele M15 vin de pe
  MEXC, varianta cu CVD e indisponibilă pentru acele trade-uri
  (`cvd_missing`, raportate separat); nu se inventează delta.
- **Paritate spot–perp:** se măsoară și se raportează paritatea
  close spot (mirror) vs perp (MEXC) pe ultimele 30 de zile, M15, per
  simbol (mediană/p95/max în bps), ca în raportul PB2.

## 3. Reguli exacte

Se reutilizează modulele v2 de pe `main` (`features.py`, `regime.py`,
`journal2.py`, `measure.py`) și, unde e util, infrastructura din
`backtests/pb2/` (descărcare, statistici, raport) — fără a modifica
comportamentul PB2. Nu reimplementa EMA/ADX/pivoturi/CVD/ATR.

- **Regim:** `regime.classify_regime` pe bare 4h închise. PB3 e activ
  doar în `range`. Regimul se evaluează pe ultima bară 4h închisă
  înainte de bara M15 de semnal.
- **Granițele range-ului:** din pivoturi 4h confirmate k=3
  (`features.confirmed_pivots` pe barele 4h): granița superioară =
  prețul ultimului swing high confirmat, granița inferioară = prețul
  ultimului swing low confirmat, ambele cunoscute la momentul
  semnalului (confirm_index ≤ bara 4h curentă). Range valid doar dacă
  1,5×ATR(14,4h) ≤ înălțime ≤ 6×ATR(14,4h) la momentul semnalului.
  Dacă o graniță lipsește sau range-ul e invalid, nu există setup
  (se loghează în jurnalul de semnale doar sweep-urile, vezi mai jos).
- **Sweep:** o bară M15 al cărei extrem depășește o graniță cu cel
  puțin 0,05% din preț (high > graniță×1,0005 pentru granița
  superioară; low < graniță×0,9995 pentru cea inferioară). Extremul
  sweep-ului = extremul maxim atins de la prima bară de sweep până la
  reclaim (inclusiv).
- **Reclaim:** închiderea unei bare M15 înapoi în interiorul
  range-ului (close < granița superioară pentru sweep sus; close >
  granița inferioară pentru sweep jos), în bara de sweep sau în
  următoarele 2 bare M15. Dacă reclaim-ul nu vine în fereastră,
  setup-ul expiră (loghat ca semnal suprimat, motiv `no_reclaim`).
  Dacă în fereastră apare o închidere M15 dincolo de graniță cu mai
  mult de 0,05% (breakout confirmat), setup-ul e invalidat (motiv
  `breakout`).
- **Entry:** open-ul barei M15 următoare după închiderea de reclaim.
  Direcția: sweep la granița superioară → short; sweep la granița
  inferioară → long.
- **Invalidare / stop:** extremul sweep-ului + buffer 0,1×ATR(14,M15)
  dincolo de el. Dacă distanța entry→stop e sub 0,15% din preț,
  semnalul se loghează ca suprimat (`stop_too_tight`).
- **Ieșire:** TP1 la mijlocul range-ului ((sup+inf)/2) închide 50% și
  mută SL la entry; restul la granița opusă minus 10% din înălțimea
  range-ului (pentru short: granița inferioară + 10%×înălțime);
  time-stop 48 de bare M15 de la intrare. Worst-case: bară care atinge
  SL și TP → SL câștigă. Granițele folosite la ieșire sunt cele de la
  momentul semnalului (înghețate per trade, nu recalculate).
- **Un singur trade deschis per simbol** la un moment dat (semnalele
  noi în timpul unui trade deschis se loghează ca suprimate, cu
  motivul).
- **Poartă de cost:** semnalele cu cost_R > 0,25 (`features.cost_r`)
  se loghează ca suprimate și nu intră în trade-uri; rata de
  suprimare se raportează.
- **Jurnal orb complet:** fiecare sweep detectat în regim de range se
  loghează (tranzacționat sau suprimat, cu motivul), ca în PB2.

## 4. Costuri

- Fee: 0,05% per leg (`FEE_PER_SIDE=0.0005`), intrare full + ieșiri pe
  fracțiuni (convenția `journal2`).
- Slippage: 0,02% fix per leg, documentat (aceeași convenție ca PB2,
  pentru comparabilitate între playbook-uri).
- Funding: taxat pe deținere, settle-uri în (entryTs, exitTs], semn
  −dir × Σrate / slPct (ca `journal2._funding_r`).

## 5. Validare

- **Walk-forward:** 5 blocuri cronologice egale; blocul 1 = antrenare
  (doar estimarea σ pentru MDE și proiecția de frecvență — nimic nu
  se retunează), blocurile 2–5 = 4 fold-uri OOS. Purge: trade-urile
  care traversează o graniță se exclud; embargo 1 zi după fiecare
  graniță.
- **MDE + proiecție înainte de rezultate (etapă separată, ca PB2):**
  etapa `mde` calculează și îngheață (`PB3-mde.json`, comis înainte de
  cifrele OOS; etapa `oos` refuză să ruleze fără el):
  - σ din blocul de antrenare (fallback documentat σ=1,2R dacă
    antrenarea are <30 de trade-uri, ca PB2);
  - n necesar pentru +0,15R la putere 80%, α=0,05 bilateral;
  - **proiecția OOS:** rata de trade-uri din antrenare (trade-uri/zi,
    toate simbolurile) × zilele OOS, comparată explicit cu n necesar.
- **Metrici raportate (OOS, agregat și per fold):** expectancy R net
  cu CI95 cluster-robust pe zi (clustere = zile UTC), profit factor,
  win rate, max drawdown în R (curba cumulată, ordinea ieșirilor), n
  trade-uri, rata de suprimare per poartă, descompunere costuri
  (fees/slippage/funding în R), rezultate per simbol.
- **Variante:** maxim 2 iterații de rafinare pre-declarate aici:
  (a) confirmare CVD: semnul delta CVD pe ultimele 6 bare M15 până la
  reclaim = direcția trade-ului (spre interior); (b) granițe doar din
  niveluri cu ≥2 atingeri (equal highs/lows în toleranță 0,1×ATR4h).
  Fiecare iterație se raportează separat. Contorul total de variante
  încercate în proiect se declară în raport (PB2: 3; PB3: 3). Orice
  altă variantă e ipoteză nouă, alt brief.
- **Test anti-look-ahead obligatoriu:** semnalele generate pe seria
  trunchiată la T coincid cu semnalele de pe seria completă pentru
  barele ≤ T (test automat în suită).

## 6. Porți de acceptare (scrise înainte de rezultate)

PB3 e **acceptat** (promovat la forward journal) doar dacă, pe datele
out-of-sample agregate:

1. expectancy R net > 0 ȘI limita inferioară a CI95 (cluster-robust
   pe zi) > 0;
2. efectul observat > MDE-ul calculat în §5;
3. n ≥ 100 de trade-uri OOS.

Altfel verdictul e **respins** (porți 1–2 eșuate cu n suficient) sau
**sub-powered** (n < MDE ori n < 100) — declarat ca atare, fără
reformulări. Un rezultat „aproape" nu trece.

## 7. Livrabile

- Cod în `backtests/pb3/`, rulat cu o singură comandă documentată în
  `backtests/pb3/README.md` (descărcare date + etapele `mde`/`oos` +
  raport).
- Teste în `tests/` pentru logica nouă (inclusiv testul
  anti-look-ahead din §5); suita completă trece:
  `python3 -m unittest discover -s tests`.
- Raport `docs/briefs/results/PB3-backtest-results.md` (formatul din
  `docs/briefs/results/README.md`), cu MDE-ul și proiecția scrise
  înainte de cifrele OOS și verdictul față de porțile din §6; jurnal
  de semnale `docs/briefs/results/PB3-signal-log.csv`.
- PR către `main`, cu corpul în română: metodă, cifre-cheie,
  limitări, interpretările alese unde brief-ul lasă loc (documentate
  în docstring-uri), ce trebuie revizuit de Mihai. **Fără merge** —
  merge-ul e al lui Mihai.

## 8. Constrângeri

- Fără trading live, fără credențiale, fără secrete în cod/loguri.
- Parametrii SFP din `sfp.py` neatinși; modulele v2 și codul PB2 se
  reutilizează fără modificări de comportament (modificările cer
  motiv scris în raport + teste).
- Comentarii și mesaje de commit în română.
- Fapte verificate separate de presupuneri în raport (inclusiv fiecare
  403/451 întâlnit și fallback-ul folosit).
