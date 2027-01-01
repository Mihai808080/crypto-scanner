# Lot HQ — preînregistrare: reversal / momentum transversal săptămânal pe top 30 monede lichide Binance (1 ian. 2027)

Ideea 3 a lui Mihai din 1 ian. (noaptea). Regulile sunt fixate aici și în cod (`lothq.py`) înainte de orice rulare cu semn.
Prima etapă e doar puterea (`mde_HQ.json`).

## Verificarea registrului (înainte de MDE)
- **BR** = momentum săptămânal transversal pe **613 monede** (cozile universului larg) — **sărit fără putere** (MDE 2,9% / 2,08%),
  niciodată rulat cu semn.
- **CO-H1** = rotație între **sectoare** pe 7 zile (respins); **FG** = momentum time-series al coșului (Liu–Tsyvinski);
  **T5/T6** = momentum pe monede pe alte ferestre; **M1** = RSI14 extrem pe fiecare monedă, nu portofoliu transversal.
- În runda exploratorie „ochi noi" (fără preînregistrare) „rotația de forță relativă săptămânală" a ieșit negativă; nu e test din contor.
- Aici: portofoliu long/short pe quintilele **top 30 lichide**, săptămânal, ambele sensuri separat. Nu e duplicat; se numără (2 ipoteze).

## Date și execuție
- Perpetuele Binance USDT-M (nu spot): partea short cere perpetue, iar funding-ul real intră în cost. Top 30 spot și top 30
  perpetue sunt aproape aceleași monede. Sursa: `compact.json` din lotul CL (open la 06:00 UTC, volum zilnic, funding cumulat),
  toate monedele din cache, **inclusiv cele delistate** (fără bias de supraviețuire).
- Rebalansarea: în fiecare luni la 06:00 UTC (ora la care există open-ul și funding-ul cumulat în date).

## Regula
- Universul săptămânii: top 30 după mediana volumului zilnic pe cele 30 de zile anterioare (≥ 10 mil. $/zi, ≥ 20 de zile),
  fără stablecoin-uri, active non-cripto (aur, acțiuni, petrol) și indici (BTCDOM, DEFI etc.).
- Formarea: randamentul pe săptămâna trecută, o06(T)/o06(T − 7 zile) − 1.
- Quintilele: cei 6 cu randamentul cel mai mic („slabi") și cei 6 cu cel mai mare („tari").
- **H1 REVERSAL:** long cei 6 slabi / short cei 6 tari. **H2 MOMENTUM:** invers. Deținere 1 săptămână.
- Banii: % din capitalul total, 50% pe fiecare parte, egal ponderat. Cost dus-întors **întreg** pe fiecare poziție în fiecare
  săptămână (prudent; rotația reală e mai mică), funding real. Dacă o monedă dispare în săptămâna deținerii, ieșirea e la
  ultimul open disponibil. Săptămânile cu mai puțin de 30 de monede eligibile se sar.

## Criterii (CÂȘTIGĂTOR = toate)
1. Media netă săptămânală > 0 și trece Holm în lot (m = 2); fiecare săptămână e o observație (portofolii fără suprapunere).
2. Bate ≥ 95% din null-ul de permutare: 1.000 de portofolii cu 6 long / 6 short aleși la întâmplare din același top 30, aceleași costuri.
3. ≥ 2/3 din ani pozitivi (ani cu ≥ 20 de săptămâni).
4. Pozitiv fără cele mai bune 5% din săptămâni.
5. **Verificarea pe istoric separat (cerută de Mihai):** pozitiv atât pe 2020–2022, cât și pe 2023–2026, fiecare jumătate separat.
- Holm cumulat pe M_CUM = 500 se raportează separat.

## Poarta de putere (fixată înainte de MDE)
MDE săptămânal ≤ 2% (m = 2, putere 80%), din σ nesemnat al portofoliului. Săptămânile nu se suprapun, deci n = numărul de
săptămâni (fără deff). Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HQ.json`)
- 326 de săptămâni (prima: 24 aug. 2020, când există prima dată 30 de monede eligibile), σ săptămânal nesemnat 6,14%,
  **MDE 1,05%** pe săptămână (m = 2) → **H1 și H2 rulează**. Costul mediu (prudent, rotație completă) 0,17% pe săptămână.
- 2020 are doar 19 săptămâni, deci nu intră la criteriul anilor (≥ 20). Contorul urcă cu 2.

## Rezultat (etapa cu semn, `results_lotHQ.json`, `run_HQ.log`): RESPINS pe ambele
- **H1 REVERSAL:** −0,81% net pe săptămână (p 0,017), brut −0,65%; sub null-ul de permutare (pct 0,00); negativ pe ambele jumătăți.
  În top 30, câștigătorii săptămânii trecute **nu** revin.
- **H2 MOMENTUM:** +0,48% net pe săptămână (IC [−0,19%; +1,14%], p 0,16), brut +0,65%, cost 0,17%. Bate 99% din permutări,
  4 din 6 ani pozitivi, pozitiv pe 2020–2022 (+0,79%) și pe 2023–2026 (+0,29%). **Pică** Holm (p 0,16) și criteriul fără
  vârfuri: fără cele mai bune 5% din săptămâni media e −0,38%, mediana −0,06%, 49% săptămâni câștigătoare. Câștigul vine din
  câteva săptămâni cu rally-uri mari ale monedelor tari (2021, 2025). Nu e candidat; nu se face lane.
- Cele două ipoteze sunt oglindă (brut ±0,65%); diferența vine doar din cost.
