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
- **Lane-uri live:** PB1 (doar jurnal, fără alerte), DCA1H (12 core),
  DCA1HX (38 extinse) — PB6/PB6X retrase 2026-12-25 (vezi mai jos); după merge-ul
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

### 2026-12-26 — Lane nou DCA1HF (flip la Take Profit) — PR deschis, merge la decizia lui Mihai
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

### 2026-12-26 — Lane nou DCA1HT (trailing stop, varianta A) — PR deschis, merge la decizia lui Mihai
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

### 2026-12-25 — Crypto Intel v28 PUBLICAT: Strategii MSS 8h + ƒx pe mobil în Terminal
Publicat pe Netlify ca **v28** (25 dec. 2026, cu aprobarea lui Mihai): secțiunea
„Strategii MSS 8h" descrisă mai jos, plus o mică schimbare în Terminal pe telefon.
- **Terminal pe mobil:** în rândul de deasupra graficului, căsuța intervalului ales
  din afara celor 4 de bază (ex. 8H) nu mai apare pe telefon — împingea butonul
  „ƒx" Indicatori în afara ecranului. Acum rândul e `5M 15M 1H 4H ⋯ ƒx ✎`;
  8H (și restul) se alege din „⋯", care se colorează discret cât e ales un
  interval de acolo. Pe PC rândul a rămas neschimbat.
- **Verificat live:** „Strategii MSS 8h" apare în meniul Derivatives; pagina
  `/mss-8h` arată eticheta de onestitate și cele 3 carduri; pe 375×812 rândul
  din Terminal încape fără tăiere și ƒx deschide lista de indicatori.
- Nimic schimbat în scanner, lane-uri sau alerte.

### 2026-12-25 — Crypto Intel v29 PUBLICAT: PB6 / PB6X scoase din afișare + axa de preț ca în TradingView
Publicat pe Netlify ca **v29** (25 dec. 2026, cu aprobarea lui Mihai) și
verificat live pe cryptointel-mm.netlify.app.
Decizia lui Mihai: **PB6 și PB6X ies complet din Crypto Intel** (PB6: 18 rezolvate,
1/17, −14,6R; PB6X: 63 rezolvate, 9/54, −43,3R). Scanner-ul le-a scos în paralel
(PR #48 merge-uit de Mihai, vezi intrarea următoare).
- **Aplicația:** PB6 / PB6X scoase din lista de lane-uri; jurnalul e filtrat la citire,
  deci rândurile vechi PB6 / PB6X (deschise sau rezolvate) nu mai apar nicăieri — pagina
  Strategii (rămân cardurile DCA1H și DCA1HX), Terminal, HUD, Alerte, insigna „urmărită de
  scanner”, meniul („Strategii (DCA1H)”). Verificat în preview cu un jurnal de test care
  conținea și rânduri PB6 / PB6X și live după publicare: nimic nu se rupe, nu apare
  nicio referință PB6/PB6X.
- **Rămân neatinse:** DCA1H, DCA1HX, DW3 (nu e afișat în aplicație) și Strategii MSS 8h.
- **Tot aici (UI, fără legătură cu scanner-ul):** pe axa de preț a graficului (Terminal + HUD)
  eticheta prețului live are countdown-ul până la închiderea lumânării, plus etichete H / L
  pentru maximul / minimul lumânărilor vizibile. Verificat live desktop + 375×812.
- Nimic schimbat în scanner, lane-uri sau alerte din partea aplicației.

### 2026-12-24 — Crypto Intel: secțiunea „Strategii MSS 8h" (M1 / MM / M2), doar afișare
Decizia lui Mihai: cele trei variante MSS 8h verificate independent de Muse
intră în Crypto Intel ca **secțiune de context** — nu semnal, fără sizing,
fără alerte. **Scannerul, lane-urile și alertele Telegram NU sunt atinse**;
alertele pentru aceste strategii nu sunt aprobate.
- **Unde:** meniul Derivatives, sub Smart Money Dumb Money (ruta `/mss-8h`;
  în HUD: modulul „MSS 8h"). Strat opțional „Strategii MSS 8h" în Straturi
  pe orice grafic (Terminal + HUD), oprit implicit, salvat pe aparat.
- **Date:** lumânări 8h Binance Futures (publice, deja folosite), doar cele
  închise, 1500 de bare; calcul local (`src/lib/mss8h.js`). Cost 0.
- **Stări afișate separat:** Fără setup / Armat (niveluri + ponderi 30/30/40,
  stop, țintă, distanța % până la nivelul 1, lumânări rămase din 30) / În
  poziție pe hârtie (preț mediu, lumânări rămase din 100) / Încheiat recent (R).
- **Etichete de onestitate** vizibile exact ca în brief (cifrele Muse: M1 PF
  1,32 +0,245R; MM PF 1,29 +0,328R; M2 PF 1,21 +0,212R; 2022 negativ;
  fără top 5% toate pierd, PF 0,78–0,87; stop median 6–8%).
- **Interpretări unde brief-ul tace** (de confirmat de Muse dacă diferă de
  implementarea lui): (1) cât timp o variantă are setup activ, MSS-urile noi
  se ignoră, dar swing-ul străpuns se consumă; (2) într-o lumânare fără
  umplere, întâi se verifică umplerile pe nivelurile de la deschidere, apoi
  maximul lumânării mută vârful; (3) umplere prin gap = la deschidere; în
  lumânarea cu stopul, nivelurile rămase se umplu întâi, stopul înaintea
  țintei, ținta nu se verifică în lumânarea primei umpleri; (4) ieșirea pe
  timp = închiderea lumânării a 100-a de la prima umplere; (5) R pe partea
  umplută, față de prețul mediu.
- **Control propriu al motorului** (aceleași 12 monede, 2020–2026, costuri
  aproximative 0,02% intrare + 0,05% ieșire + 0,03% la stop, fără funding):
  PF 1,52 / 1,56 / 1,42 cu R pe partea umplută; **cu R pe riscul planificat
  (toate 3 nivelurile) PF 1,20 / 1,18 / 1,13, 2022 negativ la toate trei,
  fără top 5% toate sub 1 (0,95 / 0,85 / 0,93)** — aceeași concluzie ca la
  Muse, cifre apropiate dar nu identice (convenția R și costurile diferă).
  Stop median 7,5% / 5,6% / 6,9%, p90 13–17%. Starea pe ultimele 1500 de bare
  = starea pe tot istoricul (432/432 momente verificate).
- **Publicare:** preview verificat (desktop + 375×812); Netlify doar pe
  aprobarea lui Mihai.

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
