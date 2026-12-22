# Brief: colector Smart Money / Dumb Money (Hyperliquid)

Cerere: Mihai, decisă împreună cu Muse (22 dec. 2026). Implementare: Claude Code.
Consumator: Crypto Intel, secțiunea „Smart Money Dumb Money".

## 1. Obiectiv

Un colector gratuit, propriu, care împarte portofelele active de pe Hyperliquid în două
tabere — **Smart Money** (câștigători constanți) și **Dumb Money** (pierzători constanți) —
și publică pozițiile lor deschise, clasamentul după profit și mișcările mari. Alertele
mari pleacă pe Telegram prin botul scannerului.

**Nu e un semnal de trading.** Studiul `hl-copytrade` (nov. 2026, 3000 de conturi, 2
ferestre) n-a găsit persistență a performanței pe Hyperliquid (Spearman ≈ 0, top ROI =
cel mai rău la copiere). Clasificarea e context; aplicația și alertele o spun explicit.
Nu se trage nicio concluzie de edge din acest colector fără un test forward separat,
cu criterii scrise înainte.

## 2. Date (exclusiv publice, Hyperliquid)

| Sursă | Ce dă | Frecvență |
|---|---|---|
| `GET stats-data.hyperliquid.xyz/Mainnet/leaderboard` | ~48 mii portofele: capital, profit/ROI/rulaj pe zi/săpt./lună/total (adună subconturile) | la 6h |
| `GET stats-data.hyperliquid.xyz/Mainnet/vaults` | lista vault-urilor (de exclus) | la 6h |
| `POST api.hyperliquid.xyz/info` `clearinghouseState` | pozițiile deschise ale unui cont (greutate 2) | la fiecare iterație (10 min) |
| `POST …/info` `subAccounts` | subconturile unui portofel (greutate 20) | o dată pe zi, doar când leaderboard-ul vede >1,2× capitalul contului principal |

Limita Hyperliquid: 1200 greutate/min/IP; colectorul se ține la 900. Erorile de rețea se
reîncearcă de max. 5 ori; un portofel necitit într-o iterație își păstrează pozițiile
vechi și **nu generează mișcări** (altfel am raporta închideri false).

Nu se folosesc date, API-uri sau design-ul altor site-uri (inclusiv stupidmoney.ai —
termenii lor interzic extragerea și reutilizarea).

## 3. Specificație

**Univers:** toate rândurile leaderboard-ului, minus:
- vault-urile (lista publică);
- market maker / HFT: rulaj lunar ≥ 300× capitalul (≥ 10×/zi) sau rulaj total ≥ 50 mld. $ —
  inventarul lor nu e o convingere direcțională;
- inactivii: rulaj lunar < 1 mil. $.

**Smart Money** (toate condițiile):
- profit total ≥ +500 000 $ (sub atât, norocul pe conturi mici domină);
- ROI total ≥ +20%;
- profitul lunii curente ≥ −10% din profitul total (nu dă înapoi câștigul acum).

**Dumb Money** (toate condițiile):
- pierdere totală ≥ 100 000 $ (prag asimetric: pierzătorii își golesc contul, deci
  pierderea absolută e plafonată de depuneri; un prag de −500 mii $ lasă doar 179 de
  portofele, prea puține pentru o poziționare pe monede);
- ROI total ≤ −30%;
- luna curentă tot pe minus (pierde și acum).

**Constanța (se maturizează):** colectorul salvează zilnic profitul total al portofelelor
cu |profit| ≥ 50 mii $. După ≥ 14 zile de istoric propriu (fereastră max. 90 zile):
- smart rămâne smart doar dacă ≥ 50% din zilele cu schimbare sunt pe plus și profitul pe
  fereastră ≥ 0;
- dumb rămâne dumb doar dacă ≥ 50% din zile sunt pe minus și schimbarea pe fereastră ≤ 0.
Sub 14 zile clasificarea e marcată „provizorie" (în date: `prov`, `historyDays`).

**Pozițiile** unui portofel = cont principal + subconturi active, adunate pe monedă
(intrare = medie ponderată; lichidare/levier = ale componentei celei mai mari).

**Poziționare pe monedă:** pentru fiecare tabără, $ long / $ short (notional la prețul
mark) și numărul de portofele.

**Mișcări** (între două iterații consecutive, doar portofele citite în ambele):
deschidere, închidere, întoarcere (long↔short), mărire, reducere. Notional = |Δmărime| ×
prețul mark curent (schimbarea de preț NU e mișcare). Feed: ≥ 250 000 $ și, la
mărire/reducere, ≥ 10% din poziția anterioară. Păstrate 48h, max. 600.

**Alerte Telegram** (botul scannerului, `TG_TOKEN`/`TG_CHAT_ID`):
- deschidere / închidere / întoarcere ≥ 3 mil. $;
- mărire / reducere ≥ 5 mil. $ și ≥ 25% din poziția anterioară;
- aceeași mișcare (portofel + monedă + tip) cel mult o dată la 3h;
- cel mult un mesaj la 30 de minute (≤ 2/oră): mișcările se adună în coadă între mesaje,
  pleacă cele mai mari 8, restul rezumate „și încă N"; ce stă în coadă > 90 min se renunță;
- un portofel căruia i s-au găsit / pierdut subconturi chiar în iterația curentă nu dă
  mișcări în iterația aceea (pozițiile subconturilor ar apărea fals ca deschideri);
- fiecare mesaj se încheie cu „Context, nu semnal" + maturitatea istoricului.
- Comutator `SM_ALERTS` (rularea manuală le poate opri).

## 4. Livrabile

- `smart_money.py` — colectorul (buclă de 5h45m, iterații la 10 min; `RUN_ONCE=1` = o
  trecere; `SM_PUBLISH=none` = fără git; `SM_ALERTS=0` = fără Telegram).
- `tests/test_smart_money.py` — clasificare, constanță, subconturi, agregare, mișcări,
  praguri de alertă, dedupe, limitator.
- `docs/workflows/smart-money.yml` (de copiat de Mihai în `.github/workflows/`) — cron la 3h (`30 */3`), `concurrency` la coadă.
- Ieșire pe branch-ul **`smartmoney-data`** (rescris ca un singur commit orfan la fiecare
  iterație — istoricul nu crește; `main` nu se atinge):
  `smartmoney/{meta,positioning,traders,positions,moves}.json` + `state/` (istoric
  zilnic gzip, pozițiile anterioare, dedupe, subconturi).
- Aplicația citește `raw.githubusercontent.com/Mihai808080/crypto-scanner/smartmoney-data/smartmoney/…`.

## 5. Porți de acceptare (scrise înainte de rezultate)

- Suita de teste trece; rulare uscată locală fără credențiale (`RUN_ONCE=1 SM_PUBLISH=none SM_ALERTS=0`).
- Rularea reală pe date publice: ≥ 300 smart, ≥ 200 dumb, ≥ 95% din portofelele
  clasificate citite cu succes, o iterație < 8 minute.
- Două iterații consecutive: zero mișcări „închidere" pentru portofele necitite.
- Mesajele Telegram nu conțin secrete; doar adrese publice scurtate / nume publice
  curățate de e-mailuri și linkuri.

## 6. Constrângeri

- Fără secrete în cod/loguri; fără trading; fără API-uri private.
- Workflow-ul are `permissions: contents: write` doar ca să împingă branch-ul de date.
- Dacă Muse nu poate împinge `.github/workflows/`, fișierul rămâne în PR pentru adăugare
  manuală de Mihai (vezi CLAUDE.md).
- Pragurile de mai sus sunt v1; orice schimbare se notează în CRYPTO-INTEL-SYNC.md.
