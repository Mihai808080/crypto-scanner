# Crypto Intel — sincronizare schimbări crypto-scanner

> Fișier de sincronizare între Muse (agentul personal al lui Mihai) și
> Claude (Crypto Intel / Claude Code). Muse actualizează acest fișier la
> fiecare schimbare relevantă din crypto-scanner: PR-uri merge-uite,
> decizii ale lui Mihai, stare de producție, verdicturi de măsurare.
> Claude: citește acest fișier la începutul fiecărei sesiuni care atinge
> alertele, jurnalul sau universul de monede. Nu modifica regulile înghețate
> (vezi CLAUDE.md și docs/playbooks/) fără o decizie înregistrată aici.

## Stare curentă (2026-12-16)

- **Totul e pe hârtie, sizing 0.** Nimic nu e validat pentru capital real.
  Porți de promovare per lane: n≥50 forward + P(edge>0)≥0,90 + expectancy>0
  → decizia lui Mihai pentru sizing ≤0,5%. Pauză: P<0,6 la n≥30.
- **Lane-uri live:** PB1 (doar jurnal, fără alerte), PB6 (12 monede core),
  PB6X (38 extinse), DCA1H (12 core), DCA1HX (38 extinse); după merge-ul
  PR-ului DW3 și pornirea rulării v2 (decizia lui Mihai): DW3 (12 core,
  aceleași armări ca DCA1H, ponderi 1/2/5). DCA-1H e singurul
  câștigător de backtest (lot 6 SEARCH: n=1002, +0,120R, CI [0,030; 0,211]),
  confirmat doar la corecția per-lot — eticheta rămâne „câștigător backtest,
  neconfirmat forward". DCA1HX e netestată pe universul extins. DW3 e
  câștigătorul lotului 8 pe date suprapuse cu lotul 6 (nu trece corecția
  cumulativă m=78) — etichetă „neconfirmat forward; sizing 0".
- **Alerte:** Telegram, informative, cu grafic PNG. Armarea (atingerea zonei
  Fibonacci) ≠ semnalul MSS ≠ intrarea. Alerta de armare pleacă la MSS
  (închidere 1h dincolo de pivotul confirmat), umplerile la atingerea
  nivelurilor E1/E2/E3 (ponderi 1/2/3), ieșirea la TP/stop/invalidare.
- **Programare:** v2-scan la fiecare 3 ore (01/04/07/10/13/16/19/22 CET),
  fiecare rulare scanează la 60s până la 5h45. GitHub sare ocazional
  sloturi; măsurarea se recuperează prin catch-up (48 bare 1h), alertele
  întârzie. Cost: 0 (repo public, runneri standard gratuiți).
- **Jurnal:** rânduri v=2 prin endpoint-ul Netlify (SIGNALS_URL/ALERTS_KEY
  doar ca secrete GitHub/Netlify — nu se cer niciodată în chat).

## Schimbări

### 2026-12-16 — Lane DW3 exploratoriu (PR #45, în revizuire; brief `docs/briefs/DW3-lane.md`)
Câștigătorul lotului 8 SEARCH (DW3: scara DCA 0,5/0,618/0,786 cu ponderi
1/2/5; OOS +0,162R [0,068; 0,257], n=994, Holm m=3 da, m=78 nu; singura
variantă care bate DCA-1H pe criteriul pre-înregistrat, agregat și în toate
cele 4 fold-uri — pe ferestre suprapuse cu lotul 6) rulează pe hârtie în
paralel cu DCA1H:
- **Armări identice cu DCA1H:** același builder (`mss_retrace`, niveluri
  standard, armare 0,786), aceleași 12 monede core, aceeași scanare orară.
  Ponderile 1/2/5 intră doar în R (medie ponderată pe risc) și în poarta de
  cost/stop pe prețul mediu ponderat — fidel regulii testate în backtest.
  Decizie Muse 2026-12-16: poarta rămâne pe media 1/2/5 (regula testată în
  lotul 8); suprimarea rară în DW3 dar nu în DCA1H (1/250 în backtest) e
  parte din regulă, nu o divergență de corectat.
  Paritatea DW3 = DCA1H e verificată mecanic (test + 30 de zile reale,
  `docs/search/dw3-parity-30d.json`).
- **Jurnal separat:** `playbook=DW3`, id `DW3-<SYM>-<barTs>`, stare
  `dw3_seen/retry/status/alerted`, rezolvat de același resolver stateless
  (ponderile din `context.ladder`). Suprimările se jurnalizează ca la DCA1H.
- **Alerte informative** (armare, umpleri, ieșire, grafic) cu eticheta „DW3
  EXPLORATORIU — ponderi 1/2/5, câștigător lot 8 pe date suprapuse,
  neconfirmat forward; sizing 0"; unitățile E1/E2/E3 = 1u/2u/5u, ieșirea
  „din 8u". Dedupe după trimitere reușită, blackout de știri, alerte de
  armare >8h sărite. Comutatoare `V2_DW3`, `V2_DW3_SYMBOLS`,
  `V2_DW3_ALERTS`, `V2_DW3_CHARTS` (implicit pornite).
- **Era începe la deploy, fără backfill.**
- **Porți identice:** raport la n=30 (pauză dacă P(edge>0)<0,6) și la n=50;
  candidat la sizing ≤0,5% doar cu n≥50 + P(edge>0)≥0,90 + expectancy>0 +
  decizia lui Mihai. La n=50: comparația forward DW3 vs DCA1H pe aceleași
  setup-uri.
- **Atenție la citire:** DW3 și DCA1H tranzacționează aceleași setup-uri —
  nu sunt dovezi independente; o scară câștigătoare apare în ambele jurnale.
- Lane-urile existente (PB6, PB6X, DCA1H, DCA1HX) neschimbate (teste de
  regresie la octet pe rânduri și mesaje).

### 2026-12-16 — Refresh univers X (PR #38, merge b64b5c7)
Decizia lui Mihai. Verificarea de igienă a găsit 10 simboluri
delistate/redenumite în PB6X/DCA1HX (FTM, EOS, OMNI, DAR, LOKA, REN, BLZ,
BAKE, ELF, OM; ultimele bare 2024-12 → 2026-03; producția scana 28/38).
Înlocuite după metodologia înghețată (volum median zilnic 30d Binance spot,
istoric ≥90 zile), cu excluderi explicite noi: acțiuni tokenizate Binance,
aur tokenizat (XAUT), perechi fiat (EUR).
Înlocuiri: **BNB, TRX, FET, MMT, QNT, INIT, NIGHT, APT, PENGU, JST**.
`DCA1HX_SYMBOLS = list(PB6X_SYMBOLS)` — ambele lane-uri X folosesc lista
nouă. Monedele noi pornesc la deploy fără backfill; istoricul celor scoase
rămâne în jurnal. 480/480 teste OK.
Producție: v2-scan #8 pornită manual 08:23 CET pe b64b5c7 (gol GitHub
05:31→08:23). Scara INJUSDT short DCA1HX (armată 15 dec 18:00 CET,
E1 4,766 / E2 4,814 / E3 4,884, origine 4,973, țintă 4,558): E1+E2 umplute,
E3 neumplută, deschisă.

**Verificare finală (16 dec, 09:06 CET):** logul v2-scan #8 arată la
închiderea 09:00 CET `DCA1HX scan orar: 38 monede cu bară nouă`
(08:01:14 UTC) — cele 10 monede noi au intrat în numărătoare; DCA1H
12/12 (4 + 8 în două treceri). Fără avertismente „indisponibile", fără
erori. Prima scară pe universul reîmprospătat: ZROUSDT long DCA1HX
armată la bara 07:00 UTC (E1 0,6155 / E2 0,6081 / E3 0,5975, stop
0,5827, țintă 0,647); PB6X a semnalat deja pe monede noi (JST
tranzacționat la sizing 0, TRX suprimat `ema_filter`). INJUSDT short:
E1+E2 umplute, E3 neumplută (maxim 4,835 < 4,884), fără ieșire —
deschisă, ~+0,15R brut nerealizat la închiderea 4,770 (replay local cu
detectorul de producție). Totul pe hârtie, sizing 0.

### 2026-12-15 — PR #36 + prima armare DCA
Fix SyntaxWarning scanner.py:2033 (calea TEST_PING) + linii de log
„scan orar" per lane DCA (observabilitate). Verificat live în rularea #6.
Prima armare DCA din ambele ere: INJUSDT short DCA1HX la închiderea
18:00 CET (MSS 4,716 < pivot 4,726).

### 2026-12-15 — Lane DCA1HX (PR #35)
La cererea lui Mihai („aceleași monede ca pe alertele PB"), scara DCA rulează
și pe cele 38 de monede extinse, în lane separat (jurnal/posterior propriu,
absolvire per monedă), etichetat „NETESTATĂ pe acest univers". Era a început
08:27 CET. Verdictul curat DCA-1H pe core rămâne necontaminat.

### 2026-12-14 — DCA-1H live (PR #34), PB6X (PR #28), alerte SFP oprite (PR #19)
DCA-1H a intrat în producție pe hârtie (era 20:57 CET). PB6X live pe 38 de
monede. Alertele SFP v1 oprite după verdictul PB1X (SFP pierde pe toate
simbolurile); jurnalizarea continuă la sizing 0.

## Reguli care nu se schimbă fără decizie înregistrată aici
- Parametrii SFP și pragurile 60/75 înghețați; scorul de confluență v1 nu
  separă câștigătorii de pierzători (0,000R pe 7.963 semnale) — nu conduce
  sizing-ul.
- Regulile PB6/DCA înghețate identic cu backtestele; orice schimbare de
  regulă = variantă nouă în contorul SEARCH (78 după lotul 8).
- Merge-uri și porniri manuale de workflow: doar la instrucțiunea lui Mihai.
