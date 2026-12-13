# Brief PB6-backtest — Donchian HTF breakout cu filtru de trend (executabil de Claude Code)

Data: 13 decembrie 2026. Brief pre-înregistrat de playbook:
`docs/playbooks/PB6.md`. Acest brief e contractul de execuție al
backtestului; nu necesită context suplimentar. Regulile generale din
`CLAUDE.md` (rădăcina repo-ului) se aplică integral.

Context măsurat: PB2 sub-powered, PB3 respins decizional, PB4
respins, PB5 sub-powered cu efect negativ. PB6 testează familia
clasică de trend-following (Turtle) pe 4h, cu filtru EMA200
pre-înregistrat.

## 1. Obiectiv și ipoteză

**Ipoteză:** breakout 4h dincolo de canalul Donchian de 20 de bare,
în direcția EMA200 4h, stop 2×ATR(14,4h), ieșire pe canalul invers
de 10 bare → expectancy net pozitiv (R net de fees + slippage +
funding), măsurat out-of-sample.

**Obiectiv:** backtest walk-forward care acceptă, respinge sau declară
sub-powered ipoteza, față de porțile din §6 — fără retunare.

## 2. Date

- **Simboluri fixe (12, aceleași ca PB3–PB5):** BTCUSDT, ETHUSDT,
  SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT,
  NEARUSDT, ARBUSDT, LTCUSDT.
- **Perioadă:** 36 de luni până la data rulării (start/end UTC exacte
  în raport), + încălzire suficientă pentru EMA200 și canale
  (≥220 bare 4h înainte de start).
- **Bare:** 4h Binance spot mirror (`data-api.binance.vision`)
  primar; fallback MEXC kline doar dacă mirror-ul lipsește. `src`
  raportat. Paritate spot–perp 30 de zile raportată ca în PB3–PB5.
- **Funding (doar taxare):** istoric MEXC real unde există; unde
  lipsește, estimare marcată ca în PB3/PB4 (convenția existentă),
  cu numărul de trade-uri afectate raportat. Funding-ul nu e semnal
  la PB6.
- **Eșecuri de acces:** 403/451 — o încercare, log, fallback; fără
  retry agresiv.

## 3. Reguli exacte

Se reutilizează modulele v2 (`features.py`, `journal2.py`) și
infrastructura PB3–PB5 (descărcare, statistici, raport) fără
modificări de comportament ale PB2–PB5.

- **Canal Donchian:** pentru bara 4h `i`, canalul de intrare e
  [min, max] pe barele închise `i−20 … i−1`; canalul de ieșire e
  [min, max] pe `i−10 … i−1`. Bara curentă nu intră în canalul ei.
- **Semnal:** închiderea barei `i` > max20 → semnal long; < min20 →
  semnal short. Egalitate nu e breakout.
- **Filtru de trend:** EMA200 4h calculată cauzal pe închideri până
  la `i` inclusiv. Long acceptat doar dacă close > EMA200; short
  doar dacă close < EMA200. Semnalele respinse de filtru se
  loghează (`ema_filter`).
- **Entry:** open-ul barei `i+1`. O singură poziție per simbol: un
  semnal nou în timp ce o poziție e deschisă pe simbol se loghează
  și se ignoră (`position_open`), inclusiv semnalele contrare
  (ieșirea o face canalul invers sau stopul, nu semnalul opus).
- **Stop:** entry ∓ 2×ATR(14,4h) la bara `i` (ATR cauzal, cunoscut la
  închidere). Distanță minimă 0,15% din preț, altfel suprimat
  (`stop_too_tight`).
- **Ieșire:** la fiecare bară închisă ulterioară entry-ului:
  - stop intrabar atins (low ≤ stop pentru long / high ≥ stop
    pentru short) → ieșire la stop, în aceeași bară (worst-case;
    dacă bara atinge și condiția de canal, stopul câștigă);
  - altfel, închidere dincolo de canalul invers de 10 bare →
    ieșire la open-ul barei următoare.
  Fără TP, fără time-stop. Pozițiile deschise la sfârșitul perioadei
  se închid la ultimul close disponibil și se marchează
  (`period_end`), incluse în metrici cu mențiune separată.
- **Poartă de cost:** cost_R > 0,25 → suprimat, loghat.
- **Jurnal orb complet:** fiecare semnal loghat (tranzacționat /
  suprimat + motiv; EMA200, ATR, canal la semnal incluse).

## 4. Costuri

- Fee 0,05%/leg; slippage 0,02% fix/leg; funding pe deținere
  −dir × Σrate / slPct pe settle-uri în (entryTs, exitTs], real
  unde există, estimare marcată altfel (număr raportat).

## 5. Validare

- **Walk-forward:** 5 blocuri cronologice egale; blocul 1 =
  antrenare (σ + proiecție), 4 fold-uri OOS; purge pe trade-uri care
  traversează granițe + embargo 1 zi. Trade-urile lungi care
  traversează o graniță se purge-uiesc după regula PB3–PB5 (atribuire
  după entry, purge dacă exit-ul trece granița).
- **MDE + proiecție (etapă separată):** `PB6-mde.json` înghețat și
  comis înainte de cifrele OOS; etapa `oos` refuză fără el și
  verifică amprenta datelor + reproducerea n de antrenare. σ din
  antrenare (fallback 1,2R la <30 trade-uri), n necesar pentru
  +0,15R, proiecție OOS comparată explicit cu n necesar.
- **Metrici (OOS, agregat + per fold):** expectancy R net cu CI95
  cluster-zi, PF, win rate, maxDD R, n, suprimări per poartă,
  descompunere costuri (funding separat), per simbol, durată mediană
  de deținere, distribuția R (cele mai bune/cele mai proaste 5
  trade-uri — trend-following trăiește din coadă dreaptă; raportul o
  arată explicit), concentrare: ponderea top-5 trade-uri în ΣR.
- **Variante:** maxim 2 pre-declarate: (a) fără filtru EMA200;
  (b) canale 55/20 cu filtru EMA200. Contor cumulativ declarat: 15
  variante (PB2–PB6 câte 3).
- **Test anti-look-ahead obligatoriu:** semnale pe serie trunchiată =
  semnale pe seria completă (canale și EMA cauzale).

## 6. Porți de acceptare (scrise înainte de rezultate)

PB6 e **acceptat** doar dacă, OOS agregat:

1. expectancy R net > 0 ȘI CI95 jos (cluster-zi) > 0;
2. efectul observat > MDE_R(n_OOS);
3. n ≥ 100 de trade-uri OOS.

Altfel **respins** (n suficient, porți 1–2 eșuate) sau
**sub-powered** (n < MDE ori n < 100). CI integral sub zero se
raportează explicit ca observație, fără reformularea verdictului.

## 7. Livrabile

- Cod în `backtests/pb6/` + README (etapele `mde`/`oos`, o comandă).
- Teste în `tests/` (inclusiv anti-look-ahead pe canale/EMA); suita
  completă trece.
- Raport `docs/briefs/results/PB6-backtest-results.md`, jurnal
  `PB6-signal-log.csv`, `PB6-mde.json`.
- PR către `main`, corp în română. **Fără merge.**

## 8. Constrângeri

- Fără trading live, fără credențiale, fără secrete.
- SFP și modulele v2/PB2–PB5 neatinse ca comportament.
- Comentarii și commit-uri în română.
- Fapte separate de presupuneri.
