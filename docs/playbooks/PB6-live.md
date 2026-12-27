# PB6 live — lane exploratoriu v2

> **Stare la 2026-12-27:** **RETRAS** pe 2026-12-25, prin decizia lui Mihai. Forward: PB6 1 câștigată din 18
> (−14,6R), PB6X 9 din 63 (−43,3R). `V2_PB6` și `V2_PB6X` sunt oprite implicit; repornirea
> cere decizia lui Mihai.
> Textul de mai jos e cel original.

Data: 14 decembrie 2026. Stare: în integrare (brief
`docs/briefs/PB6-live-integration.md`).

PB6 (Donchian 20/10 pe 4h + filtru EMA200, stop 2×ATR) a fost
formal RESPINS în backtest (CI95 [−0,030; +0,394] atinge zero),
dar e cel mai puternic candidat testat (+0,182R, n=1441). La
decizia lui Mihai din 14 decembrie 2026, PB6 repornește în
lane-ul exploratoriu: jurnal forward v2, **sizing 0**, promovare
doar pe dovadă forward (n ≥ 50,
P(edge>0) ≥ 0,90, expectancy > 0 → decizia lui Mihai pentru
sizing confirmatoriu ≤ 0,5%). Pauză la P(edge>0) < 0,6 după
n ≥ 30.

Regulile sunt înghețate identic cu backtestul PB6
(`docs/playbooks/PB6.md`); orice schimbare de reguli = ipoteză
nouă, brief nou.

## Stare (după integrare)

- **Lane:** exploratoriu (`band="exploratory"`), **sizing 0 hard-codat**
  (`playbooks.PB6_SIZING_PCT = 0.0`, nu derivat din posterior).
- **Alerte Telegram informative** (decizia lui Mihai, 14 decembrie 2026):
  la intrare, la ieșire (cu rezultatul în R) și la tranzițiile de status
  (pauză/candidat). Mesajele sunt etichetate „EXPLORATORIU — nevalidată,
  pe hârtie (sizing 0)", arată statistica forward (n, expectancy,
  P(edge>0)) și nu conțin sugestie de risc/levier. Trimitere o singură
  dată (marcare după succes), amânare în blackout de știri la intrare,
  semnalele mai vechi de 8h nu se alertează. Comutator `V2_PB6_ALERTS`
  (implicit `1`; cere și `V2_ALERTS=1`). Alertele nu schimbă jurnalizarea
  sau măsurarea.
- **Comutatoare:** `V2_PB6` (implicit `1`), `V2_PB6_SYMBOLS` (implicit cele 12
  USDT: BTC ETH SOL DOGE XRP ADA LINK AVAX DOT NEAR ARB LTC). Workflow-ul
  `v2-scan.yml` **nu** necesită modificări (valorile implicite pornesc PB6).
- **Date:** `data2.get_bars(sym, "4h", 600)` — 600 de bare ≈ 100 de zile, ca
  încălzirea backtestului (semința EMA200 ≈ 0,25%); minim 221 bare, altfel
  simbolul e sărit cu avertisment. `src` se jurnalizează în context.
- **Ritm:** la fiecare bară 4h nouă închisă, per simbol; după o pauză a buclei
  se recuperează până la 12 bare în ordine. Era începe la deploy: prima vedere
  a unui simbol doar înregistrează bara curentă (fără backfill).
- **Cod:** detector `playbooks.pb6_donchian` (reutilizează
  `backtests.pb6.signals.detect`, neschimbat), resolver
  `journal2.resolve_pb6_row`, stare de poziție `journal2.pb6_position_open`,
  rând de jurnal `journal2.make_pb6_row`, scanare `v2_scan._scan_pb6`,
  porți forward `measure.promotion_status`.

## Jurnalizare (orb și completă)

Fiecare breakout PB6 devine rând `v=2, playbook=PB6`, inclusiv cele suprimate.
Motive la nivel de jurnal (în `gates.reasons`): `ema_filter`,
`position_open`, `stop_too_tight`, `cost_gate` (cost_R > 0,25). Rândurile
suprimate au `exitReason="SUPPRESSED"` (nu se simulează, nu intră în
posterior — ca în backtest). Porțile de risc din `risk.py` (blackout,
expunere etc.) se evaluează doar informativ și stau în
`context.alert_gates`; nu decid ce se măsoară.

Resolver: STOP intrabar (câștigă în fața canalului din aceeași bară) /
CHANNEL (close dincolo de canalul invers de 10 bare, execuție la open-ul
barei următoare); R net = brut − 2·(fee+slip)/slPct + `fundingR`
(−dir·Σrate pe settle-uri în (entryTs, exitTs], altfel estimare marcată
`fundingEst`). Un trade încă deschis nu se închide forțat.

## Porți forward pre-angajate și cum se citește posteriorul

Posteriorul vine din `measure.PlaybookPosterior` (prior sceptic N(0; 0,15R),
clustering pe `barTs`); starea curentă e în `v2_state.json → pb6_status` și în
log (`PB6 status → …`). `P(edge>0)` = probabilitatea ca expectancy-ul real în
R net să fie > 0, după prior + date.

| Moment | Condiție | Ce se întâmplă |
|---|---|---|
| n < 30 | — | `accumulating`; doar măsurare |
| n ≥ 30 | P(edge>0) < 0,6 | `pause`: warning „de RAPORTAT lui Mihai", rândurile primesc `context.paused=true`; jurnalul continuă (altfel posteriorul nu se poate reface), sizing rămâne 0 |
| n ≥ 50 | P(edge>0) ≥ 0,90 **și** expectancy > 0 | `candidate`: **nu** schimbă sizing-ul (rămâne 0); decizia de sizing confirmatoriu (≤ 0,5%) îi aparține lui Mihai |
| altfel | — | `accumulating` |

Raportarea la pauză/candidat se face prin log + `pb6_status` (nu prin
Telegram, interzis pentru PB6 în această fază).

## Limitări cunoscute

- Poarta de cost și stopul minim se evaluează la semnal cu close-ul barei ca
  proxy pentru entry (open-ul următor nu există încă); backtestul le evaluează
  cu open-ul real. Pe 790 de semnale reale (120 zile × 12 simboluri) nicio
  diferență de motive.
- Slippage-ul din R net live vine din `scanner.estimate_slippage` (măsurat);
  poarta de cost folosește 0,02%/leg ca în backtest, pentru paritate.
- Backtestul închide pozițiile deschise la sfârșitul datelor (`period_end`); în
  live nu există așa ceva — poziția rămâne deschisă până la ieșire.

## PB6X — lane extins top-50 (14 decembrie 2026)

La cererea lui Mihai, Donchian rulează și pe un univers extins, într-un
**lane separat** (`playbook=PB6X`), ca verdictul core pe 12 monede să
rămână curat:

- **Univers:** cele 12 core (PB6) + 38 extinse = top 50 lichide. Selecția
  celor 38 (înghețată la 2026-12-14, `playbooks.PB6X_SYMBOLS`): clasament
  după volumul cotat median pe 30 de zile (Binance spot, 1d), istoric
  ≥90 zile, stablecoins și duplicate wrapped excluse. Lista se schimbă
  doar la decizia lui Mihai.
- **Refresh 2026-12-16 (decizia lui Mihai):** verificarea de igienă a
  găsit 10 simboluri delistate/redenumite (FTM, EOS, OMNI, DAR, LOKA, REN,
  BLZ, BAKE, ELF, OM — ultimele bare 2024-12 → 2026-03; producția scana
  28/38). Înlocuite după aceeași metodologie, cu excluderi explicite
  suplimentare (acțiuni tokenizate Binance, aur tokenizat, perechi fiat):
  BNB, TRX, FET, MMT, QNT, INIT, NIGHT, APT, PENGU, JST. Monedele noi
  pornesc la deploy fără backfill; istoricul celor scoase rămâne în jurnal.
  DCA1HX urmează automat aceeași listă (`DCA1HX_SYMBOLS = list(PB6X_SYMBOLS)`).
- **Reguli:** identice cu PB6 (Donchian 20/10 4h, EMA200, stop 2×ATR,
  poartă de cost 0,25R — monedele nelichide se suprimă singure prin cost).
- **Măsurare:** posterior propriu PB6X; porți de lane identice (pauză
  P<0,6 la n≥30; candidat n≥50 + P≥0,90). **Absolvire per monedă:** la
  n≥30 și P(edge>0)≥0,90 pentru o monedă, Telegram primește un raport
  unic — moneda devine candidată la promovare, decizia rămâne a lui Mihai.
- **Alerte:** informative, etichetate „PB6X EXPLORATORIU", cu statistica
  lane-ului; sizing 0. Comutatoare: `V2_PB6X` (implicit 1),
  `V2_PB6X_SYMBOLS` (suprascrie lista).
