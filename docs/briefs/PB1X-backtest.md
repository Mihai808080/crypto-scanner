# Brief PB1X-backtest — extinderea SFP pe 12 monede, long și short (executabil de Claude Code)

Data: 13 decembrie 2026. Brief pre-înregistrat de playbook:
`docs/playbooks/PB1X.md`. Acest brief e contractul de execuție al
backtestului; nu necesită context suplimentar. Regulile generale din
`CLAUDE.md` (rădăcina repo-ului) se aplică integral.

Context măsurat: SFP/PB1 e singurul edge validat (12 luni M5, edge
doar pe meme; DOGE +0,29R, PF 1,81; BTC negativ). PB1X testează
extinderea pe 12 monede × 36 de luni, cu verdicte per simbol și per
direcție (long/short).

## 1. Obiectiv și ipoteză

**Ipoteză:** detectorul SFP înghețat produce expectancy net pozitiv
(R net de fees + slippage + funding) pe un subset al universului de
12 monede, identificabil prin porți per simbol, măsurat
out-of-sample, cu descompunere long/short.

**Obiectiv:** backtest walk-forward cu verdicte per simbol
(acceptat/respins/sub-powered) și replicarea DOGE/SOL pe 36 de luni.

## 2. Date

- **Simboluri fixe (12, aceleași ca PB3–PB6):** BTCUSDT, ETHUSDT,
  SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT,
  NEARUSDT, ARBUSDT, LTCUSDT.
- **Timeframe:** M5. **Perioadă:** 36 de luni până la data rulării
  (start/end UTC exacte în raport).
- **Bare:** Binance spot mirror (`data-api.binance.vision`, `5m`,
  taker-buy real pentru CVD) primar; fallback MEXC kline doar dacă
  mirror-ul lipsește (CVD proxy marcat, ca în paritatea SFP — fără
  delta inventat nedeclarat). `src` raportat per simbol.
- **Funding:** istoric MEXC real pentru gradare și taxare; unde
  lipsește, gradul e B (marcat `funding_missing`) și taxarea folosește
  estimarea marcată (convenția PB3–PB6), cu numere raportate.
- **Eșecuri de acces:** 403/451 — o încercare, log, fallback; fără
  retry agresiv.

## 3. Reguli exacte — înghețate din `sfp.py`

Se reutilizează `sfp.py` (`detect_sfp`, `build_levels`,
`opposite_pool`, `funding_grade`) și rezolvarea PB1 din `journal2`
(fill simulat, TP1 1R + BE, pool, time-stop) fără modificări de
comportament. Orice abatere se raportează, nu se ascunde.

- **Parametri:** `BUFFER=0,0005`, `TOL=0,0008`, `PIVOT_K=2`,
  `EQ_LOOKBACK=150`, `CVD_WIN=12`, `MIN_STOP_PCT=0,0015`,
  `FUNDING_PCTILE=0,80`.
- **Ferestre de semnal:** 07:00–08:30 și 13:00–14:30 UTC (bara M5
  închisă în fereastră).
- **Direcții:** ambele — sweep de low → long; sweep de high → short.
  Fiecare semnal își loghează direcția; metricile se raportează
  agregat și per direcție.
- **ROUND_STEP:** BTCUSDT 1000, ETHUSDT 100, SOLUSDT 5, DOGEUSDT
  0,01 (înghețate). Pentru celelalte 8 simboluri: pasul din
  {1,2,5}×10^k cel mai apropiat logaritmic de 3% × prețul median al
  primelor 30 de zile ale perioadei (doar date de încălzire, înainte
  de evaluare). Pașii rezultați se scriu în raport înainte de
  cifrele OOS (în `PB1X-mde.json`).
- **Entry/stop/ieșire:** limit la nivelul sweep-ului; fill dacă
  prețul atinge nivelul în următoarele 30 de minute (6 bare M5),
  altfel `no_fill` loghat; stop = wick ± BUFFER; sub
  `MIN_STOP_PCT` → suprimat; TP1 1R (50%, SL→entry de la bara
  următoare), TP2 = pool opus cu minim 1,5R (altfel 2R); time-stop
  și worst-case conform resolverului PB1 din `journal2`.
- **Gradare funding:** `funding_grade` pe ultimele 91 de
  settle-uri reale (top 20% |funding| + parte aglomerată = grad A).
  Gradul se loghează; varianta principală tranzacționează toate
  semnalele (ca live-ul PB1, unde gradul informează mesajul, nu
  blochează).
- **Jurnal orb complet:** fiecare semnal loghat (fill/no_fill/
  suprimat + motiv; direcție, grad, nivel, round_step incluse).

## 4. Costuri

- Fee 0,05%/leg; slippage 0,02% fix/leg; funding pe deținere
  −dir × Σrate / slPct, real unde există, estimare marcată altfel.

## 5. Validare

- **Walk-forward:** 5 blocuri cronologice egale; blocul 1 =
  antrenare (σ + proiecție), 4 fold-uri OOS; purge pe trade-uri care
  traversează granițe + embargo 1 zi.
- **MDE + proiecție (etapă separată):** `PB1X-mde.json` înghețat și
  comis înainte de cifrele OOS (include pașii ROUND_STEP calculați);
  etapa `oos` refuză fără el și verifică amprenta datelor +
  reproducerea n de antrenare. σ per simbol din antrenare (fallback
  1,2R la <30 trade-uri), n necesar pentru +0,15R per simbol,
  proiecție OOS per simbol comparată cu n necesar.
- **Metrici:** per simbol (agregat + per fold): expectancy R net cu
  CI95 cluster-zi, PF, win rate, maxDD R, n, rata de fill, suprimări
  per poartă, descompunere costuri; **per direcție** (long/short
  separat: n, expectancy, CI95); grad A vs B (descriptiv);
  replicare DOGE/SOL evidențiată; agregat pe univers raportat
  descriptiv (verdictul e per simbol).
- **Variante:** maxim 2 pre-declarate: (a) doar grad A; (b) doar
  DOGE+SOL (replicarea validării originale pe 36 de luni). Contor
  cumulativ declarat: 21 variante + multiplicitatea de 12 simboluri
  (așteptare ~0,6 pozitive false la α=0,05 — raportul o declară).
- **Test anti-look-ahead obligatoriu:** semnale pe serie trunchiată =
  semnale pe seria completă (inclusiv gradarea funding cauzală).

## 6. Porți de acceptare (scrise înainte de rezultate)

Un simbol e **acceptat** (candidat pentru universul live PB1) doar
dacă, OOS pe simbolul respectiv:

1. expectancy R net > 0 ȘI CI95 jos (cluster-zi) > 0;
2. efectul observat > MDE_R(n_simbol);
3. n ≥ 100 de trade-uri OOS pe simbol.

Altfel simbolul e **respins** sau **sub-powered**, declarat ca
atare. Direcțiile (long/short) se raportează cu aceleași metrici,
dar verdictul de promovare e pe simbol agregat; o direcție cu CI
integral sub zero pe un simbol acceptat se raportează explicit ca
avertisment pentru decizia de promovare. Promovarea efectivă în
live cere decizia lui Mihai — backtestul doar propune candidați.

## 7. Livrabile

- Cod în `backtests/pb1x/` + README (etapele `mde`/`oos`, o comandă).
- Teste în `tests/` (inclusiv anti-look-ahead și regula ROUND_STEP);
  suita completă trece.
- Raport `docs/briefs/results/PB1X-backtest-results.md`, jurnal
  `PB1X-signal-log.csv`, `PB1X-mde.json`.
- PR către `main`, corp în română. **Fără merge.**

## 8. Constrângeri

- Fără trading live, fără credențiale, fără secrete.
- `sfp.py` și `journal2.py` neatinse ca comportament; parametrii SFP
  validați nu se retunează.
- Comentarii și commit-uri în română.
- Fapte separate de presupuneri.
