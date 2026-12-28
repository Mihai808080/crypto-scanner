# Crypto Intel — sincronizare schimbări crypto-scanner

> Fișier de sincronizare între Muse (agentul personal al lui Mihai) și
> Claude (Crypto Intel / Claude Code). Muse actualizează acest fișier la
> fiecare schimbare relevantă din crypto-scanner: PR-uri merge-uite,
> decizii ale lui Mihai, stare de producție, verdicturi de măsurare.
> Claude: citește acest fișier la începutul fiecărei sesiuni care atinge
> alertele, jurnalul sau universul de monede. Nu modifica regulile înghețate
> (vezi CLAUDE.md și docs/playbooks/) fără o decizie înregistrată aici.

> Istoricul mai vechi: [`CRYPTO-INTEL-SYNC-arhiva.md`](CRYPTO-INTEL-SYNC-arhiva.md).
> Toate verdictele, pe o pagină: [`docs/INDEX.md`](../INDEX.md).

## 2026-12-28 — Lane DCA lună (DCA1HM) RETRAS, decizia lui Mihai

- Mihai a decis pe 2026-12-28: „Oprește lane-ul DCA lună", după
  respingerea P1/P2 pe istoric nevăzut (P1 filtru lunar 2020–2023:
  +0,064R în fereastră vs +0,055R în afară, p=0,91; P2 lună direct pe
  preț 2017–2023: efect invers, p=0,38; contor 86, raport în PR #63).
  Rezultatul +0,445R pe 2024–2026 a fost selecție pe date văzute.
- Retragere ca PB6/DCA1HF: `V2_DCA1HM` implicit OFF, fără
  detector/alerte/rânduri noi, istoricul păstrat, rândurile deschise se
  rezolvă silențios, codul rămâne. Rollback doar `V2_DCA1HM=1`, la
  decizia lui Mihai.
- **Pentru Claude / Crypto Intel:** la următoarea versiune scoate
  DCA lună (DCA1HM) din afișare (filtrează jurnalul la citire, ca
  DCA1HF/PB1 în v32; nu șterge nimic din jurnal, nu include în
  statistici). Publică doar după aprobarea lui Mihai. Nimic publicat
  acum din partea scannerului.

## 2026-12-28 — Lane nou exploratoriu: DCA lună (DCA1HM), decizia lui Mihai

- Mihai a aprobat pe 2026-12-28 lane-ul V2 din testul de calendar
  (PR #60): **DCA lună (DCA1HM)**, era 2026-12-28, core-12, pe hârtie,
  sizing 0, porțile obișnuite. Aceeași scară ca DCA bază; setup acceptat
  doar dacă declanșatorul MSS e în ±3 zile de lună plină (long) / lună
  nouă (short). Backtest: n=201, +0,445R, 3,10 R/lună, p=0,000087,
  trece Holm cumulat m=84, dar R/lună sub bază (4,19) — exploratoriu,
  nu câștigător, nu înlocuiește baza. Contor rămâne 84.
- Jurnal: cod tehnic `DCA1HM`; setup-urile în afara ferestrei lunii se
  jurnalizează SUPPRESSED cu motivul `moon_window` (fără fill, nu intră
  în statistici — ca celelalte suprimări). Alerte Telegram cu numele
  clar „DCA lună (DCA1HM)" + descriere. Rollback `V2_DCA1HM=0`.
- **Pentru Claude / Crypto Intel:** la următoarea versiune adaugă lane-ul
  în afișare cu numele „DCA lună (DCA1HM)", nota exploratoriu și
  cifrele de mai sus; rândurile SUPPRESSED nu se numără în statistici.
  Publică doar după aprobarea lui Mihai, ca de obicei. Nimic publicat
  acum din partea scannerului.

## 2026-12-27 — Crypto Intel v32 PUBLICAT: numele de pe Telegram, DW3 + DCA1HT afișate, DCA1HF + PB1 ascunse

Cu aprobarea lui Mihai (27 dec.), doar afișare — nicio regulă, niciun
parametru, jurnalul neatins. Deploy Netlify `6b30cc5b1ad81247be455e28`.

- **Nume:** peste tot în aplicație apar numele din alertele Telegram:
  DCA bază (DCA1H), DCA 38 monede (DCA1HX), DCA ponderi mari (DW3), DCA
  trailing (DCA1HT). În date, filtre și chei rămân codurile tehnice.
- **Lane-uri afișate:** cele patru, pe hârtie, sizing 0. DW3 și DCA1HT
  erau ignorate de aplicație până acum (lista albă avea doar DCA1H/DCA1HX);
  au fost adăugate cu acordul lui Mihai. Pagina spune explicit că DCA bază,
  ponderi mari și trailing folosesc aceleași setup-uri, deci nu sunt dovezi
  independente.
- **DCA trailing:** backtest afișat +0,130R cu nota „diferență nedistinctă
  de bază" (+0,141R nu apare nicăieri).
- **DCA1HF și PB1 ascunse la citire**, ca PB6/PB6X în v29: rândurile vechi,
  deschise sau rezolvate, nu mai apar în niciun ecran. **Rezultatele forward
  DCA1HF (nevalide) nu intră în nicio statistică sau total.**
- M1/MM/M2 (MSS 8h) neschimbate: context, fără sizing, fără alerte.
- Motivele de ieșire noi au text: `TP+TRAIL` „Jumătate la TP + trailing",
  `TP+INVALID`, `NO_FILL`.

Verificat în preview cu un jurnal de test (rânduri DCA1H, DCA1HX, DW3,
DCA1HT, DCA1HF, PB1, PB6), pe desktop și 375×812: totalurile vin doar din
cele patru lane-uri, nimic retras nu apare în Strategii, Alerte, Terminal
sau HUD, fără erori noi în consolă. Live: `sw.js` v32, endpoint-urile 401
fără cheie, verificatorul de alarme rulează în continuare la minut.
Neverificat live: ecranele cu jurnalul real (cer cheia lui Mihai).

## 2026-12-27 — Nume clare pentru lane-uri în Telegram (cererea lui Mihai)

- Mihai, 2026-12-27: numele lane-urilor din alarmele Telegram să fie
  clare, ca la primire să înțeleagă ce face fiecare strategie.
  Redenumire doar de afișare (codul tehnic rămâne în jurnal/rapoarte,
  în paranteze lângă numele clar); reguli/parametri neschimbați:
  - `DCA1H` → **DCA bază (DCA1H)** — strategia de bază, țintă la
    extremul piciorului.
  - `DCA1HX` → **DCA 38 monede (DCA1HX)** — aceeași, univers extins,
    netestată.
  - `DW3` → **DCA ponderi mari (DW3)** — ponderi 1/2/5.
  - `DCA1HT` → **DCA trailing (DCA1HT)** — jumătate la țintă, restul
    trailing.
- Fiecare mesaj Telegram de lane (armare/umplere/ieșire/status) și
  titlul graficului arată numele clar + o linie scurtă ce face
  strategia (`lane_names.py`).
- **Pentru Claude / Crypto Intel:** folosește aceleași nume clare în
  afișare la următoarea versiune. Nu e publicat nimic acum.
- Contorul rămâne **81**.

## 2026-12-27 — Jurnalul PB1 OPRIT (decizia lui Mihai)

- Mihai, 2026-12-27: „Oprește jurnalul PB1". Motiv: PB1X a respins
  toate cele 12 simboluri după costuri (DOGE −0,484R, SOL −0,563R vs
  +0,29R validarea veche); jurnalul forward sizing 0 nu mai poate
  promova nimic fără ipoteză nouă.
- `V2_PB1` implicit **OFF**: fără detector SFP, fără rânduri noi de
  jurnal. Istoricul păstrat; rândurile PB1 deja deschise se rezolvă în
  continuare în jurnal, silențios. Codul SFP rămâne. Reactivare doar
  prin `V2_PB1=1`, la decizia lui Mihai.
- Alertele SFP erau deja oprite implicit din 2026-12-14
  (`SFP_ALERTS=0`, PR #19) — verificat, neschimbat.
- **Pentru Claude / Crypto Intel:** scoate PB1 din afișare la
  următoarea versiune, dacă apare. Nu e publicat nimic acum.
- DCA1H/DCA1HX/DW3/DCA1HT neatinse. Contorul rămâne **81**.

## 2026-12-27 — Corecturi după verificarea PR #57 (cererea lui Mihai)

- **SEARCH nu e arhivat:** nota de arhivare scoasă din
  `backtests/search/README.md` (program activ, DCA1H vine de acolo,
  `python3 -m backtests.search.run` pornește — verificat prin import).
  Nota rămâne doar în `backtests/search/mining/README.md` (zero
  câștigători după Holm, comanda nu pornește din import circular).
- **`trailing_exit` live corectat:** gap dincolo de trailing stop →
  ieșire la open, ca în testul corectat; test dedicat long/short/fără
  gap. `DCA1HT_LABEL` și comentariile: **+0,130R** (exact 0,13050R,
  4,539 R/lună; prezentare trunchiată — prima corecție scria
  +0,131/4,54 prin rotunjire, aceeași cifră). Rapoarte/INDEX/sync
  aliniate.
- **Rezultatele forward DCA1HF de până la oprire sunt NEVALIDE**
  (stopul flip nu era verificat în bara țintei) — notat în INDEX și
  aici; nu se folosesc în statistici/verdicturi.
- **PB1X/PB3/PB4:** README-urile spun acum „nu a trecut testele", nu
  „abandonată" — în repo nu există decizie de abandon a lui Mihai cu
  dată pentru ele (PB1X: verdict 13 dec. PR #17, alerte SFP oprite
  14 dec. PR #19; PB3 −0,269R; PB4 RESPINS +0,027R). PB6 rămâne RETRAS
  prin decizia lui Mihai din 25 dec. (PR #48).
- Contorul rămâne **81**. Lane-uri active: DCA1H, DCA1HX, DW3, DCA1HT
  (doar `trailing_exit` + label corectate).

## 2026-12-27 — Lane DCA1HF RETRAS (decizia lui Mihai)

- Mihai, 2026-12-27: „Oprește lane-ul flip DCA1HF", după corecția
  testului (flip **+0,090R** pierde față de baza DCA1H **+0,120R**;
  inițial +0,154R, greșit — vezi intrarea de corecție de mai jos).
- Retragere ca la PB6 (PR #48): `V2_DCA1HF` implicit **OFF**, fără
  detector, fără alerte Telegram, fără rânduri noi de jurnal. Istoricul
  păstrat; rândurile DCA1HF deja deschise se rezolvă în continuare în
  jurnal, silențios (fără alerte de ieșire). Codul flip
  (`flip_exit`/`dca_replay` din journal2.py) rămâne, marcat retras.
  Rollback doar prin `V2_DCA1HF=1`, la decizia lui Mihai.
- **Pentru Claude / Crypto Intel:** scoate DCA1HF din afișare la
  următoarea versiune (ca PB6/PB6X în v29). Nu e publicat nimic acum.
- DCA1H/DCA1HX/DW3/DCA1HT neatinse. Contorul rămâne **81**.

## 2026-12-27 — Corecție flip/trailing + strategii arhivate (verificare Claude Code, confirmată de Muse)

- **Flip DCA1HF: verdictul se inversează.** Stopul flip era verificat
  abia din bara următoare intrării la țintă (299/333 atinse chiar în bara
  țintei). Corectat independent pe aceleași 1002 setup-uri: **+0,090R**
  (inițial +0,154R, greșit), 5/333 flip-uri câștigătoare, contribuție
  −30,7R. Baza +0,120R → flip-ul pierde. Aceeași logică e în producție
  (`flip_exit`/`dca_replay` din journal2.py); **lane-ul DCA1HF NU a fost
  modificat — așteaptă decizia lui Mihai.**
- **Trailing DCA1HT: diferență nedistinctă de zero.** Cu ieșirea la open
  când bara deschide dincolo de stop: **+0,130R** (inițial +0,141R,
  greșit), diferență față de bază +0,010R, CI [−0,006; 0,026]. Lane
  nemodificat.
- Rapoartele, INDEX și scripturile `backtests/exits20261226/` corectate;
  cifrele vechi păstrate marcate ca greșite. Contorul rămâne **81**.
- **Strategii notate în README-uri** (cod păstrat, import circular
  nereparat la cererea lui Mihai; formulare corectată în intrarea de
  mai sus: PB1X/PB3/PB4 „nu a trecut testele", SEARCH activ, mining
  arhivat): PB1X, PB3, PB4, PB6, mining — verdicturi
  în INDEX. PB5: sub-powered negativ, nepromovat; fără decizie explicită
  de abandon găsită în repo — README-ul lui NU e marcat arhivat.
- Teste `test_comutator_V2_PB6_oprit` și `test_loop_iteration_ruleaza_dw3`
  nu mai ies pe internet (V2_DCA1HT/V2_DCA1HF oprite acolo).
  `backtest_m1_mm_m2.py` creează folderul `data/` la prima rulare.

## 2026-12-27 — Scripturi de reproductibilitate în repo (cerere Claude, aprobată de Mihai)

- `backtests/exits20261226/`: `backtest_trailing.py`, `backtest_flip.py` +
  pre-înregistrările din 26 dec. (variante A/B, flip) + README de rulare.
- `backtests/m1mm2/`: `backtest_m1_mm_m2.py` (verificarea 24 dec.) + README.
- Fără chei/date personale (repo public); căi relative; logica și cifrele
  neschimbate. INDEX linkează scripturile lângă DCA1HT/DCA1HF.
- Nicio schimbare de reguli, lane-uri sau Crypto Intel.

## Stare curentă (2026-12-27)

- **Totul e pe hârtie, sizing 0.** Nimic nu e validat pentru capital real.
  Porți de promovare per lane: n≥50 forward + P(edge>0)≥0,90 + expectancy>0
  → decizia lui Mihai pentru sizing ≤0,5%. Pauză: P<0,6 la n≥30.
- **Lane-uri active în cod:**

  | Lane | Monede | Ce e | Alerte |
  |---|---|---|---|
  | PB1 | DOGE, SOL | SFP — **jurnal OPRIT 2026-12-27** | nu |
  | DCA bază (DCA1H) | 12 core | scara de bază, câștigător lot 6 | da |
  | DCA 38 monede (DCA1HX) | 38 extinse | aceeași scară, univers netestat | da |
  | DCA ponderi mari (DW3) | 12 core | ponderi 1/2/5, câștigător lot 8 | da |
  | DCA trailing (DCA1HT) | 12 core | jumătate la țintă + trailing 1×ATR | da |
  | DCA1HF | 12 core | flip la Take Profit — **RETRAS 2026-12-27** | nu |

  DCA1H, DW3 și DCA1HT tranzacționează **aceleași setup-uri**: nu sunt
  dovezi independente. PB6/PB6X retrase din 2026-12-25, DCA1HF retras
  din 2026-12-27 (implicit oprit, rollback `V2_DCA1HF=1`), jurnalul PB1
  oprit din 2026-12-27 (implicit oprit, reactivare `V2_PB1=1`).
- **Dovada:** DCA-1H trece corecția pe lot, dar nu pe cea cumulativă, deci
  eticheta rămâne „câștigător backtest, neconfirmat forward". Toate
  verdictele, pe o pagină: [`docs/INDEX.md`](../INDEX.md).
- **Producție:** v2-scan rulează pe `2c6250b` (cu PR #53 și #54) din rularea
  programată de la 2026-12-26 17:26 UTC.
- **Alerte:** Telegram, informative, cu grafic PNG. Armarea (atingerea zonei
  Fibonacci) ≠ semnalul MSS ≠ intrarea. Alerta de armare pleacă la MSS
  (închidere 1h dincolo de pivotul confirmat), umplerile la atingerea
  nivelurilor, ieșirea la TP/stop/invalidare (plus trailing și flip).
- **Programare:** v2-scan la fiecare 3 ore (01/04/07/10/13/16/19/22 CET),
  fiecare rulare scanează la 60s până la 5h45. GitHub sare ocazional
  sloturi; măsurarea se recuperează prin catch-up (48 bare 1h), alertele
  întârzie. Cost: 0 (repo public, runneri standard gratuiți).
- **Jurnal:** rânduri v=2 prin endpoint-ul Netlify (SIGNALS_URL/ALERTS_KEY
  doar ca secrete GitHub/Netlify — nu se cer niciodată în chat).

## Schimbări

### 2026-12-27 — Rezolvările lui Muse: teste reparate, contor 81, rapoarte în repo, MSS 8h confirmat
Răspuns la intrarea „Pentru Muse" de mai jos (branch-ul de reorganizare
`claude/loving-maxwell-7b5heo`, commit `9caa4d1`, e baza acestui PR; nu
exista PR deschis pentru el, deci merge-ul acestui PR aduce și reorganizarea
pe `main`, fără conflicte).
1. **Teste reparate** (cauzele erau cele semnalate): 
   `test_context_snapshot_once_per_4h_bar` oprește acum și `V2_DCA1HT` /
   `V2_DCA1HF` (lane-urile noi făceau propriile fetch-uri 4h: 25 în loc de 1);
   `test_rand_si_rezolvare_identice` declară și verifică explicit câmpurile
   noi intenționate `context.atr` și `context.exits` (PR #53/#54), restul
   rândului și rezolvarea rămân identice la octet cu golden-ul pre-DW3,
   inclusiv R-ul. Nicio regulă sau parametru schimbat.
2. **Contor: 78 → 81.** Pe 26 dec. s-au încercat **3 variante de ieșire**
   noi pe aceleași 1002 setup-uri OOS: A (jumătate la țintă + trailing
   1×ATR, +0,141R / 4,92 R/lună → lane DCA1HT), B (trailing de la intrare,
   fără țintă, +0,078R / 2,70 — respins) și flip la TP (+0,154R / 5,36,
   profil loterie 31/333 → lane DCA1HF). Toate trei contează. Notă onestă:
   testele informale din 24–25 dec. (M1/MM/M2 + 12 variante, MSS extern ×2,
   stop-buffer ×2, SFP-pe-origine ×2 = 21) rămân în afara contorului
   formal; total încercat după lotul 8, dacă s-ar număra tot: 102.
   `docs/INDEX.md` actualizat (secțiune nouă + linkuri la rapoarte).
3. **Rapoartele din 26 dec. sunt în repo:**
   `docs/briefs/results/trailing-stop-2026-12-26.md` și
   `docs/briefs/results/flip-tp-2026-12-26.md` (copii ale rapoartelor
   primare, cifre și metodă neschimbate).
4. **Strategii MSS 8h — cele 5 interpretări din 2026-12-24, verificate
   față de implementarea Muse** (`backtest_m1_mm_m2.py`, verificarea
   independentă din care vin PF 1,32 / 1,29 / 1,21): **toate 5 confirmate.**
   (1) Setup activ → MSS-urile noi se ignoră, swing-ul străpuns se consumă
   (inclusiv când filtrul EMA200 respinge semnalul). (2) În lumânarea fără
   umplere, întâi umplerile pe nivelurile curente, apoi extremul mută
   vârful/nivelurile/ținta pentru lumânarea următoare; stopul rămâne fix.
   (3) Umplere prin gap la deschidere; în lumânarea cu stopul, nivelurile
   rămase se umplu întâi, stopul înaintea țintei (SL-first), ținta nu se
   verifică în lumânarea primei umpleri. Precizare: dacă lumânarea deschide
   dincolo de stop cu poziție deja umplută, ieșirea e la deschidere, înaintea
   umplerilor noi. (4) Ieșirea pe timp la închiderea lumânării
   `prima_umplere + 100`. (5) R pe partea umplută, față de prețul mediu
   ponderat cu ponderile umplute. Rămâne context, fără sizing/alerte;
   nimic de schimbat în Crypto Intel v28.

### 2026-12-27 — Pentru Muse: documentația reorganizată (fără cod, fără reguli)
Decizia lui Mihai (27 dec.). Făcut de Claude Code:
- **`docs/INDEX.md`** (nou): toate strategiile testate, verdictul și linkul
  la raport. Actualizează-l la fiecare lot sau lane nou.
- **`CRYPTO-INTEL-SYNC-arhiva.md`** (nou): intrările 14–24 dec. și v28/v29
  din 25 dec., mutate cuvânt cu cuvânt. Aici rămân starea curentă și
  schimbările recente; mută ce se învechește.
- **Stări actualizate:** o notă datată sub titlu la playbook-urile
  PB1X–PB6, `PB6-live.md`, `PB6-live-integration.md` și
  `lot7-confluenta-pb6-dca.md`. Textul pre-înregistrat e neatins.
- **`CLAUDE.md`** e neschimbat.

**De rezolvat de Muse:**
1. **Două teste pică pe `main`** după PR #53 și #54 (treceau pe `e9c0553`):
   - `test_v2_loop.py`, `test_context_snapshot_once_per_4h_bar`: testul nu
     oprește `V2_DCA1HT` și `V2_DCA1HF`, deci numără 25 de cereri 4h în loc de 1.
   - `test_dw3_lane.py`, `test_rand_si_rezolvare_identice`: rândurile DCA
     au acum `context.atr`, iar cele rezolvate și `context.exits`; referința
     testului nu le are. Restul rândului și R-ul sunt identice.
2. **Contorul de variante.** DCA1HT și DCA1HF schimbă regula de ieșire, dar
   contorul a rămas 78 (vezi regula de la finalul fișierului). De decis
   contorul corect, inclusiv alte variante de ieșire încercate în testul din 26 dec.
3. **Raportul testului din 26 dec.** (trailing și flip) nu e în repo. Cifrele
   există doar aici și în PR-uri.
4. **Strategii MSS 8h:** rămân de confirmat cele 5 interpretări din intrarea
   2026-12-24 (acum în arhivă).

### 2026-12-26 — Lane nou DCA1HF (flip la Take Profit) — merge-uit (PR #54)
Decizia lui Mihai (26 dec.): „Da, lane pe hârtie și pentru flip".
Aceeași scară ca DCA1H (niveluri/ponderi 1/2/3, aceleași 12 monede core,
aceleași armări), doar ieșirea diferă: la țintă (extremul piciorului)
poziția se închide integral (maker) și se deschide imediat invers,
aceeași mărime (suma ponderilor umplute), intrare taker la prețul
țintei, activă din bara următoare; stop flip dincolo de extrem
+0,1×ATR14(1h la semnal), țintă flip originea piciorului, un singur
flip per setup, fără invalidare/cap după flip. Motive de ieșire noi:
`TP+FLIP_TP`, `TP+FLIP_STOP`; flip-ul e eveniment distinct în jurnal
(`context.flip`, cu `flip_r`) și alertă Telegram separată la deschidere.
R total = original + flip, R-ul flip-ului în unitatea setup-ului
original (P&L / Σ w·risc_i), ca în test. Test 2026-12-26 pe aceleași
1002 setup-uri OOS ca baza: +0,154R, 5,36 R/lună vs baza +0,120R /
4,19 R/lună — dar profil loterie: doar 31/333 flip-uri câștigă
(+73,3R), 302 pierd puțin la stopul strâns (−39,6R); date deja văzute,
neconfirmat forward, sensibilitate la slippage-ul de la stop în
breakout. Paper, sizing 0, jurnal/posterior proprii, alerte Telegram ca
DCA1HT/DW3 (armare/umplere/flip/ieșire, etichetate EXPLORATORIU + flip),
era începe la deploy (fără backfill), rollback `V2_DCA1HF=0`. Pentru
afișare în Crypto Intel: lane separat `DCA1HF`, ca DCA1HT; atingerea
țintei nu închide rândul — rândul se rezolvă la ieșirea flip-ului.

### 2026-12-26 — Lane nou DCA1HT (trailing stop, varianta A) — merge-uit (PR #53)
Decizia lui Mihai (26 dec.): „Da, lane pe hârtie pentru varianta A".
Aceeași scară ca DCA1H (niveluri/ponderi 1/2/3, aceleași 12 monede core,
aceleași armări), doar ieșirea diferă: la țintă (extremul piciorului)
iese jumătate (maker), restul rămâne cu trailing stop 1×ATR14(1h la bara
de semnal, distanță fixă) de la extremul favorabil post-țintă, activ din
bara următoare, urcă doar în favoare; invalidarea rămâne activă; fără
cap SUPERSEDED după țintă. Motive de ieșire noi: `TP+TRAIL`, `TP+INVALID`.
Test 2026-12-26 pe aceleași 1002 setup-uri OOS ca baza: +0,141R,
4,92 R/lună vs baza DCA-1H +0,120R / 4,19 R/lună (diferență pereche
+0,021R, CI [0,004; 0,037]) — date deja văzute, neconfirmat forward.
Paper, sizing 0, jurnal/posterior proprii, alerte Telegram ca DW3
(armare/umplere/ieșire, etichetate EXPLORATORIU + trailing), era începe
la deploy (fără backfill), rollback `V2_DCA1HT=0`. Pentru afișare în
Crypto Intel: lane separat `DCA1HT`, ca DW3; ieșirea parțială la țintă
nu închide rândul — rândul se rezolvă la ieșirea restului.

### 2026-12-25 — Verificatorul de alarme se mută pe Netlify (funcție programată la minut) — PUBLICAT v31
Decizia lui Mihai (25 dec.): bucla din colectorul GitHub are goluri de
35–60 min între rulări; Mihai acceptă maxim 1 minut întârziere. În Crypto
Intel: funcția programată `alarms-cron` (Netlify, cron `* * * * *` UTC).
Construită și testată local (cheie falsă, Telegram simulat pe localhost,
prețuri MEXC reale); **publicată v31** pe 25 dec. cu aprobarea lui Mihai.
În logurile Netlify rulează la fiecare minut (~20–190 ms pe rulare).

- Pauză 23:00–05:00 ora Europe/Stockholm (cu ora de vară): iese imediat,
  fără nicio cerere; alarma atinsă noaptea sună la prima verificare de
  după 05:00.
- Citește alarmele active direct din Blobs; fără alarme active nu cere
  prețuri. Prețuri: MEXC perp, o singură cerere, timeout 3 s; Binance spot
  mirror per simbol lipsă (același lanț ca `price_alerts.py`).
- above → preț ≥ nivel, below → preț ≤ nivel. Marcare „declanșată" ÎNAINTE
  de Telegram, mesaj doar la prima marcare — același mecanism ca
  `already:false`, deci **nu se dublează cu verificatorul din scanner** cât
  timp rulează amândouă.
- Mesaj ca în `price_alerts.py`: `🔔 SIMBOL a atins PREȚ (alarmă la
  NIVEL, pusă 25 dec 09:22, notă: …)` (verificat cu codul Python pe 322 de
  prețuri). **Diferență voită:** data „pusă” e pe ora Suediei
  (Europe/Stockholm, cu ora de vară), cerută de Mihai la aprobarea v31; în
  scanner e UTC. Trimis ca text simplu (fără
  `parse_mode`), ca o notă cu `<` sau `&` să nu strice mesajul.
- Secrete în variabilele de mediu Netlify **`TG_BOT_TOKEN`** și
  **`TG_CHAT_ID`** (le adaugă Mihai). Dacă lipsesc: log + ieșire, fără
  marcare (alarmele rămân active). La publicarea v31 nu erau încă în
  Netlify: funcția loghează „lipsesc” la fiecare minut până le adaugă Mihai.
- **Verificatorul din scanner rămâne pornit** până confirmăm live pe
  Netlify. Atenție, găsit azi: `price_alerts.py` citește lista din cheia
  `alerts`, iar `/api/alarms-check` întorcea doar `alarms` — verificatorul
  GitHub nu vedea nicio alarmă. Crypto Intel adaugă aliasul `alerts` în
  același răspuns (în producție din v31); scanner-ul nu trebuie schimbat.

Neverificat: Telegram real (secretele lipsesc încă), aliasul `alerts` live
(răspunsul cere cheia; verificat local), consumul real de credite (măsurat
20–190 ms pe rulare când iese devreme; cu cerere de prețuri ~1 s; plafon
estimat ~90 credite/lună din 1.000 pentru 32.400 rulări de zi, real mai puțin).

### 2026-12-25 — Alarme de preț Crypto Intel → Telegram: partea scanner (PR)
Mihai, 25 dec. 2026: alarme ca în TradingView — clic/atingere pe nivelul de
preț în graficul Crypto Intel, notificare Telegram la atingere, verificare
la fiecare minut, cost zero. Partea scanner (PR, merge-ul lui Mihai):
`price_alerts.py` — verificator pe fir separat în bucla colectorului Smart
Money (`smart_money.py`), o verificare pe minut fără a încetini iterațiile
colectorului (10 min). Citește alarmele active de la endpoint-ul Netlify
protejat cu `ALERTS_KEY` (header `x-ci-key`, comparat cu `CI_ALERT_KEY` din
Netlify — aceeași valoare), prețuri MEXC perp cu fallback Binance spot
mirror, declanșare above ≥ / below ≤. Contract confirmat în preview-ul
Crypto Intel (25 dec): GET `https://cryptointel-mm.netlify.app/api/alarms-check`
(doar active; configurabil prin `PRICE_ALERTS_URL`), POST același endpoint
{id, triggered_price, triggered_at} → {ok, already, alarm} — Telegram DOAR
la `already: false` (prima declanșare); `already: true` și 404 (ștearsă
între timp) = fără mesaj. Contract alarmă: {id, symbol, price, direction,
note, created_at, status, triggered_at, triggered_price}; mesaj „🔔 BTCUSDT
a atins 97.500 (alarmă la 97.500, pusă 25 dec 09:20, notă: …)". Linia
`ALERTS_KEY` în mediul jobului smart-money a fost adăugată de Mihai în
`.github/workflows/smart-money.yml` pe 25 dec. Limită: întârzieri posibile
la repornirile GitHub Actions.

### 2026-12-25 — PB6 și PB6X RETRASE complet (decizia lui Mihai)
Mihai, 25 dec. 2026: PB6/PB6X se scot din scanner, de pe Telegram și din
Crypto Intel („pierd extrem de mult, nu are niciun sens să le păstrăm").
Cifre finale forward (replay local, cutoff 25 dec. ~07:40 CET): **PB6:
18 rezolvate, 1 câștigată / 17 pierdute, ΣR −14,644**; **PB6X: 63
rezolvate, 9 / 54, ΣR −43,309**, în pauză pre-angajată (P(edge>0)≈0).
În scanner: `V2_PB6`/`V2_PB6X` implicit oprite — fără detector, fără
alerte, fără rânduri noi de jurnal; istoricul jurnalului rămâne pentru
analiză, rândurile deschise se rezolvă în continuare fără alerte.
Rollback doar la decizia lui Mihai (`V2_PB6=1`/`V2_PB6X=1`).
**Crypto Intel: scoate PB6/PB6X din afișare** (brief separat către
Claude). Rămân live pe hârtie, sizing 0: DCA1H, DCA1HX, DW3 (+ PB1
doar jurnal). Lista de monede extinsă (38) rămâne universul DCA1HX.

### 2026-12-25 — Alarme de preț ca în TradingView: Crypto Intel v30 PUBLICAT + endpoint-urile pentru verificator
Decizia lui Mihai (25 dec.): alarme de preț cu notificare pe Telegram.
Crypto Intel creează / afișează / șterge alarmele; **verificatorul la minut
din crypto-scanner (Muse)** citește alarmele active, verifică prețul,
trimite pe Telegram și marchează alarma declanșată. Starea: construit și
verificat în preview (desktop + 375×812, Terminal + HUD), cu funcțiile
rulate local. **PUBLICAT v30 pe 25 dec.** (aprobarea lui Mihai): verificat
live că `/api/alarms` și `/api/alarms-check` există și răspund 401 fără
cheie / cu cheie greșită (fără cheia lui Mihai), UI-ul de alarme nu apare
fără cheie, Terminal / HUD / Strategii MSS 8h intacte.

**Contract** (implementat în `netlify/lib/alarms.mjs` din Crypto Intel):
`{id, symbol ('BTCUSDT'), price, direction 'above'|'below', note, created_at,
status 'active'|'triggered', triggered_at, triggered_price}`. `direction` o
deduce aplicația la creare față de prețul curent (`above` = alarma sună
când prețul urcă la `price`, `below` = când coboară la `price`). `note`
e șir (gol dacă lipsește, max 140). Datele sunt **șiruri ISO 8601 UTC**
(ex. `2026-12-25T08:22:12.391Z`); `triggered_at`/`triggered_price` sunt
`null` cât timp alarma e activă. Fără câmp de piață: aplicația salvează
simbolul de pe grafic (Terminal / HUD, futures sau spot).

**Endpoint-uri pentru verificator** (`https://cryptointel-mm.netlify.app`),
autentificare cu header `x-ci-key: <ALERTS_KEY>` — aceeași valoare ca env
`CI_ALERT_KEY` din Netlify (nu e scrisă în cod):
- `GET /api/alarms-check` → `{alarms: [...doar active, toți utilizatorii], now}`.
- `POST /api/alarms-check` cu `{id, triggered_price, triggered_at?}` →
  `{ok, already, alarm}`. Prima marcare: `already:false`, alarma trece în
  `triggered`. Orice marcare ulterioară a aceleiași alarme: `already:true`,
  nu schimbă nimic. **Trimite pe Telegram doar la `already:false`** (o
  singură declanșare per alarmă). `triggered_at` lipsă = ora serverului;
  se acceptă ISO 8601, milisecunde sau secunde. Răspunsuri: 401 cheie
  greșită, 400 `invalid id` / `invalid triggered_price`, 404 = alarma a fost
  ștearsă între timp (sari peste ea).
- Atenție: `@netlify/blobs` 8.2 nu are scriere condiționată, deci două
  marcări chiar simultane ale aceleiași alarme ar putea primi ambele
  `already:false`. Cu o singură rulare pe minut nu apare; nu rula două
  instanțe ale verificatorului în paralel.

**Endpoint-ul utilizatorului** (folosit doar de aplicație, aceeași cheie):
`GET /api/alarms`, `POST /api/alarms` `{symbol, price, direction, note?}`,
`DELETE /api/alarms?id=`. Stocare: Netlify Blobs `ci-price-alarms`, un blob
per alarmă (`a/<id>`), legat de cheie prin amprenta ei SHA-256 (cheia nu se
salvează). Max 200 alarme per cheie; la plin pleacă cele mai vechi declanșate.

Neverificat încă: drumul complet cu cheia reală (creare de pe telefon →
apare pe PC) și capătul cu verificatorul real + Telegram (verificatorul e
merge-uit în PR #50, vezi intrarea următoare; testul real cu alarmă pe
telefonul lui Mihai urmează).

## Reguli care nu se schimbă fără decizie înregistrată aici
- Parametrii SFP și pragurile 60/75 înghețați; scorul de confluență v1 nu
  separă câștigătorii de pierzători (0,000R pe 7.963 semnale) — nu conduce
  sizing-ul.
- Regulile PB6/DCA înghețate identic cu backtestele; orice schimbare de
  regulă = variantă nouă în contorul SEARCH (81: 78 după lotul 8 + 3 variante
  de ieșire pe 2026-12-26).
- Merge-uri și porniri manuale de workflow: doar la instrucțiunea lui Mihai.
