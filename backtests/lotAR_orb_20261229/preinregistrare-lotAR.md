# Pre-înregistrare — Lot AR: Opening Range Breakout 5m la deschiderea US și europeană (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn.** S-au calculat doar
numărătorile, costul în R și dispersia simetrică, fără semn (`mde.json`).
**Contor 146 → 148** (m=2 după MDE, vezi mai jos).

## Sursa
Mihai a trimis videoclipul lui Lewis Jackson despre ORB 5m. Ideea vine din
studiul Zarattini–Aziz pe TQQQ:
- intrare în direcția închiderii primei lumânări de 5m după deschidere;
- stop la capătul opus al lumânării;
- țintă la 10× riscul;
- ieșire la închiderea sesiunii;
- rezultatul raportat: rata de câștig ~25%, câștigul mediu ≈ 3,6× pierderea
  medie.

## Suprapunerea cu lotul AE (verificată)
**AE (PR #94, respins)** a testat deriva pe ora 10–11 ET, cu ieșire după 1h,
în două variante:
- un short fix;
- un semn învățat din trecut.

**ORB e alt mecanism:**
- **direcția** e condiționată de prima lumânare a zilei (momentum
  intraday), nu un semn fix;
- **stopul** e structural (capătul opus al lumânării), iar ținta e asimetrică
  (10R);
- **ținerea** durează toată sesiunea.

AE a arătat doar că **media necondiționată** a orei US e ≈ 0. Asta nu spune
nimic despre o direcție condiționată și o plată asimetrică.

**Alte loturi înrudite, verificate:**
- **T (momentum VWAP zilnic, respins):** altă ancoră și altă ieșire.
- **AC (compresie → breakout pe 4h, respins):** altă scară de timp.

Niciunul nu testează intervalul de deschidere al sesiunii, deci ORB se
testează.

## Regulile (fixe)
- **Datele:** barele de 5m ale perpetuelor Binance, 2021-12 → 2026-11.
  - Pentru altcoin-uri: jumătatea A, doar zilele lichide din cache-ul de 5m.
  - BTC și ETH: toate zilele.
  - Lichiditatea minimă e de $10 mil. (mediana zilnică pe 30 de zile).
- **Zilele:** luni–vineri. Sărbătorile nu sunt scoase (declarat).
- **Sesiunile:**
  - **US:** deschidere la 09:30 ET, închidere la 16:00 ET. Ora de vară US
    după regula oficială (ca în lotul AE).
  - **Europa:** deschidere la 08:00 Londra, închidere la 16:30 Londra. Ora de
    vară UK: ultima duminică din martie → ultima duminică din octombrie,
    la 01:00 UTC.
  - Ziua se sare dacă lipsește vreo bară de 5m în sesiune.
- **Semnalul:** prima lumânare de 5m a sesiunii.
  - Direcția = semnul (close − open). Un doji înseamnă fără tranzacție.
  - Intrarea e la open-ul barei următoare.
  - Stopul e la low (long) sau la high (short) al primei lumânări.
  - R = |intrare − stop|. Tranzacția se sare dacă stopul e deja depășit la
    intrare sau dacă **R < 0,15% din preț**.
- **Ieșirea:**
  - la stop (pe gap, la open);
  - la ținta de **10R**;
  - la ultima bară dinaintea închiderii sesiunii (pe close-ul ei).
  - Dacă o bară atinge și stopul, și ținta, se ia **stopul**.
- **Frecvența:** o tranzacție pe zi pe instrument.
- **Costurile:**
  - intrarea e taker, 0,05% + banda de slippage după lichiditate
    (0,02 / 0,05 / 0,10 / 0,20%);
  - stopul și ieșirea la închidere sunt taker, cu același cost;
  - ținta e o limită maker, 0,02%;
  - funding-ul e real.
- **Măsura primară:** R net pe tranzacție, clusterizat pe zi (UTC). Se
  raportează și % net.

## Variantele (planificat m = 3; după MDE, m = 2)
- **AR1:** deschiderea US, altcoin-uri (jumătatea A, fără BTC și ETH).
- **AR2:** deschiderea US, BTC + ETH. E cel mai apropiat analog de
  instrumentul unic din lucrare.
- **AR3:** deschiderea europeană, altcoin-uri.

**Descriptiv, fără vot:** aceleași trei, cu prima lumânare de **15m**.

## Puterea (înainte de rezultate, din `mde.json`)
| | n | zile | pe zi | σ R simetric | cost mediu (median) în R | risc median | MDE lot m=2/3 (ICC 0,1 / 0,2) | MDE cumulat (ICC 0,2) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AR1 US altcoin-uri | 38.606 | 1.300 | 29,7 | 3,03R | 0,57R (0,47R) | 0,54% | 0,10R / 0,13R | 0,18R |
| AR2 US BTC + ETH | **661** | 449 | 1,5 | 3,08R | 0,37R (0,33R) | 0,41% | **0,40R** / 0,41R | 0,56R |
| AR3 Europa altcoin-uri | 25.407 | 1.303 | 19,5 | 3,06R | 0,70R (0,59R) | 0,42% | 0,11R / 0,14R | 0,18R |
| AR1 15m (descriptiv) | 59.341 | 1.304 | 45,5 | 2,71R | 0,41R | 0,81% | 0,08R / 0,11R | |
| AR2 15m (descriptiv) | 1.350 | 839 | 1,6 | 2,65R | 0,30R | 0,55% | 0,24R / 0,25R | |
| AR3 15m (descriptiv) | 45.334 | 1.304 | 34,8 | 2,88R | 0,53R | 0,60% | 0,09R / 0,12R | |

- **AR2 trece la DESCRIPTIV, fără vot, decizie luată înainte de rezultate.**
  - Prima lumânare de 5m la BTC și ETH e de obicei sub 0,15% din preț, așa
    că rămân doar 661 de tranzacții în cinci ani.
  - MDE-ul (0,40R) e de 2–3 ori efectul raportat în lucrare
    (0,25 × 3,6 − 0,75 ≈ +0,15R pe tranzacție).
  - Rămân în vot **AR1 și AR3, m=2**, cu Holm cumulat m=148.
- **AR1 și AR3:** MDE-ul (0,10–0,14R) e sub efectul din lucrare, deci un
  efect brut de mărimea aceea se vede.
- **Costul:** e 0,57–0,70R pe tranzacție, deoarece riscul e mic (0,4–0,5%).
  Netul are nevoie de un brut de ~0,6R, adică de patru ori cât arată
  lucrarea. **Mă aștept la respingere pe net; brutul spune dacă mecanismul
  există.**

## Criteriile (toate obligatorii pentru CÂȘTIGĂTOR)
1. p < 0,05 Holm m=2 (cluster pe zi), cu media netă > 0.
2. Bate ≥ 95% din **null-ul cu direcție aleatorie**: 200 de replici, fiecare
   tranzacție cu direcția reală sau cea opusă (stopul la celălalt capăt, aceeași
   intrare și aceleași reguli).
   - Asta e întrebarea centrală: direcția primei lumânări contează?
   - Un null „de regim” nu se aplică aici, pentru că strategia nu are filtru
     de trend.
3. > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:**
   - > 0 **fără top 1%**. Adaptare decisă înainte de rezultate: câștigurile
     sunt plafonate prin construcție la 10R, deci o singură tranzacție nu
     poate exploda media, iar top 5% ar elimina exact mecanismul.
   - Se raportează și fără top 5%, fără vot.
5. Media > 0 înainte de 2024-01-01.

**Se raportează și:**
- Holm cumulat cu m=148;
- costul în R;
- brutul;
- rata de câștig și raportul câștig/pierdere (comparate cu 25% și 3,6× din
  lucrare);
- motivele de ieșire;
- long și short.

**Confirmarea:** un CÂȘTIGĂTOR pe altcoin-uri se confirmă o singură dată pe
seiful B. Seiful nu are 5m în cache, deci s-ar descărca abia atunci.

**BTC + ETH (AR2):** nu au seif.
- Un câștigător aici se raportează ca „neconfirmabil pe istoric”.
- Pentru 4 ian. ar fi informație, nu strategie.

Semnul opus nu se adoptă după rezultat.
