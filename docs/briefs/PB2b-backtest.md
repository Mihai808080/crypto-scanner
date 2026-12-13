# Brief PB2b-backtest — trend continuation SMC pe univers extins (executabil de Claude Code)

Data: 13 decembrie 2026. Brief pre-înregistrat de playbook:
`docs/playbooks/PB2b.md`. Acest brief e contractul de execuție al
retestului; nu necesită context suplimentar. Regulile generale din
`CLAUDE.md` (rădăcina repo-ului) se aplică integral.

Context măsurat: PB2 (PR #5) a ieșit sub-powered pe 4 simboluri
(n=21 OOS, +0,33R, CI95 [−0,46; +1,12]). PB2b retestează aceleași
reguli înghețate pe 12 simboluri × 36 de luni pentru un verdict
decisiv.

## 1. Obiectiv și ipoteză

**Ipoteză (identică PB2):** în regim de trend 4h, pullback la EMA21 /
Fib 0,618–0,786 + BOS/CHoCH M15 cu confirmare CVD → expectancy net
pozitiv (R net de fees + slippage + funding), măsurat out-of-sample.

**Obiectiv:** backtest walk-forward care acceptă, respinge sau declară
sub-powered ipoteza, față de porțile din §6 — fără retunare.

## 2. Date

- **Simboluri fixe (12, aceleași ca PB3–PB6):** BTCUSDT, ETHUSDT,
  SOLUSDT, DOGEUSDT, XRPUSDT, ADAUSDT, LINKUSDT, AVAXUSDT, DOTUSDT,
  NEARUSDT, ARBUSDT, LTCUSDT.
- **Timeframe-uri:** M15 execuție, 4h regim/context (ca PB2).
- **Perioadă:** 36 de luni până la data rulării (start/end UTC exacte
  în raport).
- **Surse:** Binance spot mirror (`data-api.binance.vision`, `15m`/`4h`,
  taker-buy real pentru CVD) primar; fallback MEXC kline doar dacă
  mirror-ul lipsește, cu `cvd_missing` marcat ca în PB2 (fără delta
  inventat). `src` raportat per simbol.
- **Funding:** istoric MEXC real unde există; estimare marcată unde
  lipsește (convenția PB3–PB6), cu numărul de trade-uri afectate
  raportat.
- **Eșecuri de acces:** 403/451 — o încercare, log, fallback; fără
  retry agresiv.

## 3. Reguli exacte — înghețate din PB2

Se reutilizează `backtests/pb2/` (detector, simulare, raport) și
modulele v2 fără modificări de comportament ale detectorului.
Singurele schimbări permise: universul, perioada, etapa MDE în forma
PB3–PB6 și numele livrabilelor (PB2b-*). Orice altă schimbare de
reguli oprește execuția și se raportează ca abatere.

- **Regim:** `regime.classify_regime` pe 4h închise; activ doar în
  `trend_up`/`trend_down`, evaluat pe ultima bară 4h închisă înainte
  de bara M15 de semnal.
- **Impuls/pullback/BOS/CHoCH:** exact definițiile din
  `backtests/pb2/signals.py` (impuls = ultimul higher-high confirmat
  k=3; BOS = închidere peste extremul impulsului; CHoCH = închidere
  peste ultimul lower-high al pullback-ului; pullback valid la Fib
  0,618–0,786 sau EMA21, fără expirare; zona doar din pivoturi
  confirmate).
- **Confirmare CVD:** semnul delta CVD pe 12 bare M15 = direcția
  trade-ului; `cvd_missing` exclus din varianta principală.
- **Entry:** open-ul barei M15 următoare după BOS/CHoCH.
- **Invalidare/stop:** extrema pullback-ului, fără buffer.
- **Ieșire:** TP1 1,5R (50%), restul la pool opus sau 3R, time-stop
  24 de bare M15, worst-case SL-first (convenția PB2).
- **Poartă de cost:** cost_R > 0,25 → suprimat, loghat. Un singur
  trade deschis per simbol.
- **Jurnal orb complet:** fiecare semnal loghat (tranzacționat /
  suprimat + motiv; tip BOS/CHoCH inclus).

## 4. Costuri

- Fee 0,05%/leg; slippage 0,02% fix/leg (alegerea PB2, documentată);
  funding pe deținere −dir × Σrate / slPct, real unde există,
  estimare marcată altfel.

## 5. Validare

- **Walk-forward:** 5 blocuri cronologice egale; blocul 1 =
  antrenare (σ + proiecție), 4 fold-uri OOS; purge pe trade-uri care
  traversează granițe + embargo 1 zi.
- **MDE + proiecție (etapă separată, forma PB3–PB6):**
  `PB2b-mde.json` înghețat și comis înainte de cifrele OOS; etapa
  `oos` refuză fără el și verifică amprenta datelor + reproducerea n
  de antrenare. σ din antrenare (fallback 1,2R la <30 trade-uri), n
  necesar pentru +0,15R, proiecție OOS comparată explicit cu n
  necesar.
- **Metrici (OOS, agregat + per fold):** expectancy R net cu CI95
  cluster-zi, PF, win rate, maxDD R, n, suprimări per poartă,
  descompunere costuri, per simbol, BOS vs CHoCH separat (descriptiv,
  în afara verdictului).
- **Variante:** aceleași 2 pre-declarate ca PB2: (a) doar BOS;
  (b) CVD pe 6 bare. Contor cumulativ declarat: 18 variante.
- **Test anti-look-ahead obligatoriu:** semnale pe serie trunchiată =
  semnale pe seria completă.

## 6. Porți de acceptare (scrise înainte de rezultate)

PB2b e **acceptat** doar dacă, OOS agregat:

1. expectancy R net > 0 ȘI CI95 jos (cluster-zi) > 0;
2. efectul observat > MDE_R(n_OOS);
3. n ≥ 100 de trade-uri OOS.

Altfel **respins** (n suficient, porți 1–2 eșuate) sau
**sub-powered** (n < MDE ori n < 100). CI integral sub zero se
raportează explicit ca observație, fără reformularea verdictului.
Un verdict sub-powered la PB2b închide familia PB2 (fără a treia
încercare pe aceleași reguli).

## 7. Livrabile

- Cod în `backtests/pb2b/` (sau `backtests/pb2/` extins, cu README
  care documentează etapele `mde`/`oos` și ce s-a schimbat față de
  PB2 — doar univers/perioadă/MDE).
- Teste în `tests/` (inclusiv anti-look-ahead); suita completă trece.
- Raport `docs/briefs/results/PB2b-backtest-results.md`, jurnal
  `PB2b-signal-log.csv`, `PB2b-mde.json`.
- PR către `main`, corp în română. **Fără merge.**

## 8. Constrângeri

- Fără trading live, fără credențiale, fără secrete.
- SFP și modulele v2/PB3–PB6 neatinse ca comportament; detectorul
  PB2 neatinse ca reguli.
- Comentarii și commit-uri în română.
- Fapte separate de presupuneri.
