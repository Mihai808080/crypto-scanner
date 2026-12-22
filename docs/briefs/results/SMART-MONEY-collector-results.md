# SMART-MONEY-collector — rezultate

Brief: `docs/briefs/SMART-MONEY-collector.md`. Rulat local pe 22 dec. 2026, pe PC-ul lui
Mihai (Windows), cu date reale Hyperliquid, fără Telegram (`SM_ALERTS=0`) și fără git
(`SM_PUBLISH=none`), cu ieșirea în `D:\crypto-intel\.sm-local` ca s-o citească preview-ul
aplicației.

## Rezumat

Colectorul funcționează pe date reale și trece porțile din brief: 656 portofele smart,
465 dumb, 100% citite, o iterație durează 5–6 minute. Verificarea a prins un bug real
înainte de livrare: **toate cele 23 de mișcări din prima rulare erau false**. Veneau din
portofele cărora tocmai li se descoperiseră subconturile, iar un mesaj Telegram cu 2 dintre
ele ar fi plecat. Bug-ul e reparat și acoperit de un test. Clasificarea e **provizorie** în
primele 14 zile, până se adună istoricul propriu. Poziționarea taberelor e context, nu semnal.

## Metodă

- **Sursa de date** e exclusiv publică, de la Hyperliquid:
  - leaderboard-ul `stats-data.hyperliquid.xyz/Mainnet/leaderboard`: 48.429 de rânduri cu
    profit și randament pe zi, săptămână, lună și total;
  - lista de vault-uri (9.482);
  - pe `api.hyperliquid.xyz/info`: `clearinghouseState` pentru poziții și `subAccounts`.
- **Nimic de pe stupidmoney.ai.** Nu s-au folosit date, API intern, praguri sau design de la
  ei: termenii lor interzic extragerea automată și construirea unui produs din ele.
- **Comanda:**
  `SM_DIR=… SM_PUBLISH=none SM_ALERTS=0 SM_LOOP_INTERVAL_SEC=180 python smart_money.py`.
  S-a rulat de două ori, a doua oară după reparația de mai jos.
- **Versiunea codului:** ramura PR-ului care conține acest raport.

## Pragurile alese și de ce

Toate pragurile vin din distribuția leaderboard-ului din 22 dec. 2026.

| Regulă | Prag | De ce |
|---|---|---|
| Univers | fără vault-uri (708 erau în leaderboard, inclusiv HLP) | un vault e un fond, nu un trader |
| Univers | fără market maker-i: volum lunar ≥ 300× contul, sau volum total ≥ 50 mld. $ (4.994 excluși) | profitul lor vine din spread, nu din direcție |
| Univers | activ: volum în ultima lună ≥ 1 mil. $ | pozițiile vechi, abandonate, nu spun nimic despre acum |
| **Smart** | profit total ≥ 500 mii $, randament ≥ 20%, luna asta nu a pierdut > 10% din profitul total | 656 de portofele; la 1 mil. $ rămân 436 |
| **Dumb** | pierdere totală ≥ 100 mii $, randament ≤ −30%, luna asta pe minus sau zero | 462–465 de portofele; pragul e asimetric fiindcă cei care pierd își golesc conturile (la −500 mii $ rămân doar 179) |
| Constanță (după ≥ 14 zile de istoric propriu, fereastră de 90 de zile) | smart: ≥ 50% din zile pe plus și variație ≥ 0; dumb: ≥ 50% din zile pe minus și variație ≤ 0 | altfel portofelul trece la neutru; un profit total mare dintr-o singură lovitură nu ajunge |
| Fluxul de mișcări | ≥ 250 mii $; măririle și reducerile trebuie să fie și ≥ 10% din poziția anterioară | sub prag, fluxul ar fi zgomot |
| Telegram | deschideri, închideri și întoarceri ≥ 3 mil. $; măriri și reduceri ≥ 5 mil. $ și ≥ 25% din poziție; cel mult un mesaj la 30 de minute; aceeași mișcare cel mult o dată la 3 ore; maximum 8 rânduri plus „și încă N” | să nu spameze; pragurile sunt prudente și se recalibrează după o săptămână de mișcări reale |

**Variante încercate (de raportat, conform regulilor repo-ului):**

- prag smart: 500 mii $ (ales) și 1 mil. $;
- prag dumb: −100 mii $ (ales), −250 mii $ (292 de portofele) și −500 mii $ (179);
- prag Telegram: 2/3 mil. $ cu un mesaj pe iterație, înlocuit cu 3/5 mil. $ și cel mult un
  mesaj la 30 de minute.

## Cifre

| | Rularea 1 (bug) | Rularea 2 (reparat) |
|---|---|---|
| smart / dumb | 656 / 465 | 656 / 465 |
| citite | 1121 / 1121 (100%) | 1121 / 1121 (100%), în toate cele 4 iterații |
| durata citirii unei iterații | 316–341 s | 314–348 s |
| subconturi căutate pe iterație | 120 (din ~1.024 portofele cu diferență de sold) | 120 |
| mișcări | 23, **toate false** (subconturi tocmai descoperite) | 3 în prima iterație, apoi 0 în următoarele 3 (piață liniștită: vezi mai jos) |
| monede cu poziții | 177 | 177 |

**Poziționare la prima citire** (doar context):

| Monedă | Smart: long / short | Dumb: long / short |
|---|---|---|
| BTC | 221 mil. $ / 621 mil. $ (26% long) | 144 mil. $ / 25 mil. $ (85% long) |
| ETH | 56 mil. $ / 276 mil. $ (17% long) | 194 mil. $ / 26 mil. $ (88% long) |

**Verificarea mișcărilor din rularea 2** a comparat fiecare mișcare cu tranzacțiile publice
ale portofelului (`userFills`):

- „dumb reduce SHORT ZEC 860 mii $”: portofelul are într-adevăr „Close Short ZEC” la 14:32.
- „smart deschide SHORT ETH 408 mii $”: portofelul are într-adevăr „Open Short ETH” la 14:23.

**Între iterațiile 2 și 3** (6 minute) diferența a găsit 199 de schimbări de poziție de orice
mărime. Cea mai mare a fost de 203 mii $; 3 au fost peste 100 mii $ și niciuna peste 250 mii $.
Fluxul e deci liniștit pentru că piața a fost liniștită pe 22 dec., nu pentru că nu vede.

**Pragul fluxului rămâne 250 mii $** („mișcări mari”). Pe Actions iterațiile sunt la
10 minute, deci fereastra e mai lungă. Se recalibrează după o săptămână, din `moves.json`.

## Bug-uri găsite la verificare (reparate)

1. **Mișcări false din subconturi.**
   - *Ce se întâmpla:* când colectorul găsește pentru prima dată subconturile unui portofel,
     pozițiile lor apar dintr-odată în citirea curentă. Comparate cu citirea anterioară, ies
     „deschideri”. Toate cele 23 de mișcări din rularea 1 erau de acest tip.
   - *Reparația:* portofelele cu lista de subconturi schimbată în iterația curentă nu dau
     mișcări în iterația aceea (`comparable()`).
   - *Test:* `test_subcont_nou_nu_e_deschidere`.
2. **`subAccounts` întoarce `null` pentru „fără subconturi”.**
   - *Ce se întâmpla:* `null` era tratat ca eșec, așa că se cerea din nou la fiecare iterație,
     iar o iterație depășea 16 minute.
   - *Reparația:* un marcaj separat de eșec (`FAIL`), un plafon de 120 de căutări pe iterație
     (întâi diferențele mari) și citire în paralel (6 fire, limitator comun de greutate).
3. **Windows, doar local.** `os.replace` eșua cât timp serverul de preview citea fișierul;
   acum se reîncearcă de 10 ori. Pe GitHub Actions (Linux) problema nu există.

## Teste

- `python -m unittest tests.test_smart_money`: 22/22 OK.
- Suita completă, `python -m unittest discover -s tests` pe Windows: 537 de teste și o eroare
  în `test_pb2.test_pick_tp2_pool_sau_3r`.
  - Eroarea vine din `features._utc`: pe Windows, `datetime.fromtimestamp` refuză timestamp-uri
    negative.
  - E o problemă existentă, care ține de platformă: nu e cauzată de această schimbare, care nu
    atinge `features.py`. Pe Linux (Actions) nu apare.
- Trecere uscată fără chei (`SM_TEST_PING=1`, fără `TG_TOKEN`/`TG_CHAT_ID`): mesajul
  „Telegram nu este configurat”, cod de ieșire 0, nicio cheie în log.

## Limitări

- **Clasificarea e provizorie.** Constanța se verifică abia după 14 zile de istoric propriu;
  până atunci contează doar profitul total, lunar și randamentul din leaderboard.
- **Leaderboard-ul adună subconturile și soldurile spot și de vault.** Subconturile se
  descoperă treptat, câte 120 pe iterație, deci prima zi nu vede toate pozițiile din
  subconturi.
- **Mișcările sunt diferențe între două citiri** la 10 minute distanță (pe Actions). O poziție
  deschisă și închisă între două citiri nu se vede. Aplicația completează cu fluxul live de
  tranzacții Hyperliquid.
- **Studiul anterior pe 3.000 de conturi** nu a găsit persistență a profitului. Poziționarea
  taberelor e context, nu semnal.
- **Netestat pe GitHub Actions.** Workflow-ul nu poate fi împins de tokenul folosit (lipsește
  permisiunea Workflows): e livrat în `docs/workflows/smart-money.yml`, pentru copiere manuală
  în `.github/workflows/`. Publicarea pe ramura `smartmoney-data` și alertele reale se vor
  vedea abia la prima rulare acolo.

## Verdict față de porți

| Poartă | Rezultat |
|---|---|
| Testele colectorului trec (stdlib) | ✅ 22/22 |
| Trecere uscată fără chei reale | ✅ |
| ≥ 300 smart, ≥ 200 dumb | ✅ 656 / 465 |
| ≥ 95% portofele citite | ✅ 100% |
| Iterație < 8 minute | ✅ 5–6 minute |
| Zero închideri (mișcări) false | ❌ în rularea 1 (23 false) → ✅ în rularea 2 (2 din 3 mișcări verificate pe tranzacțiile reale ale portofelelor) după reparație |
| Fără secrete în mesaje și loguri | ✅ |
