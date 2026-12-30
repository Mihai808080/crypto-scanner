# Lot EJ — preînregistrare: MVRV on-chain (profitul nerealizat al deținătorilor), transversal (31 dec. 2026)

Regulile au fost fixate în cod (`lotej.py`, mecanica EA/DX pe cache-ul CS) înainte de orice rulare cu semn. Se rulează
întâi doar etapa de putere, fără semn (`mde_EJ.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- „MVRV”, „capitalizare realizată” și „SOPR” nu apar în niciun lot.
- CoinMetrics a fost folosit în BT, BV, BX și CL, dar pentru alte serii: fluxuri spre burse, adrese, dominanță.
- Cele mai apropiate loturi testează prețul față de propria istorie de preț, nu față de costul on-chain al deținătorilor:
  - DB (George–Hwang, apropierea de maximul pe 52 de săptămâni);
  - momentumul și inversarea pe termen lung (loturile vechi).
- EJ e nou și se socotește (2 ipoteze).

## Mecanismul invocat
- MVRV = capitalizarea de piață / capitalizarea realizată (fiecare monedă evaluată la prețul la care s-a mișcat ultima
  dată pe lanț).
- MVRV mare înseamnă că deținătorii stau pe un profit nerealizat mare, deci au motiv să vândă (efectul de dispoziție, în
  versiune on-chain).
- MVRV mic înseamnă că deținătorii sunt în pierdere și vânzătorii forțați au ieșit deja.
- Pe BTC, MVRV e un indicator de ciclu cunoscut, dar are prea puține cicluri pentru putere. Transversal, întrebarea e
  dacă monedele cu deținători cei mai „în profit” față de celelalte rămân în urmă în următoarele 72h.

## Date (gratuite)
- `community-api.coinmetrics.io`: `CapMVRVCur` și `PriceUSD` zilnic pentru activele cu MVRV gratuit care au perpetuă în
  universul CS (A + B, monedele majore „văzute” deja excluse). Sunt 50 de potriviri pe simbol (`fetch_mvrv.py`,
  `.cache/lotEJ/`).
- **Validarea potrivirii, doar pe prețuri:** un activ se păstrează numai dacă mediana |ln(PriceUSD × multiplicatorul
  simbolului / prețul Binance)| < 5%. Se încearcă ziua CM aliniată la deschiderea sau la închiderea zilei Binance.
  Rezultatul e în `validare_pret.json`.

## Regula
- La fiecare formare F a cache-ului CS (la 3 zile): m = ln(MVRV) din ziua D0 − 2, unde D0 e ziua lui F. O zi de rezervă
  pentru publicarea datelor.
- Quintile pe secțiune, cu ≥ 20 de monede.
- **H1:** quintila de sus (MVRV cel mai mare) → **SHORT**.
- **H2:** quintila de jos (MVRV cel mai mic) → **LONG**.
- Intrarea e la deschiderea barei de 1h de la F, **ieșirea la 72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii, contor
- **Null B:** 100 de formări aleatoare ale aceleiași monede, din același an, la > 14 zile, de aceeași parte a EMA200.
- **Null C:** quintila din mijloc la aceeași formare, în aceeași direcție.
- Câștigător = toate cele 6 criterii (Holm m = 2). Holm cumulat pe 320.

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- Descărcarea: 50 de potriviri pe simbol, 40 cu date gratuite. Restul activelor `_eth` întorc eroare pe API-ul community.
- Validarea pe preț a respins 3: BSV (fără preț comparabil), FTT (38%) și SNT (43%). **Rămân 37 de monede.**
- 425 de formări au ≥ 20 de monede.

| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere | Pe ani (2021–2025) |
|---|---|---|---|---|---|---|
| H1 MVRV sus → short | 2.045 | 425 | 11,4% | **1,35%** | 1,33% | 577, 580, 454, 366, 68 |
| H2 MVRV jos → long | 2.386 | 425 | 11,8% | **1,29%** | 1,40% | 670, 688, 528, 418, 82 |

- După începutul lui 2025 sunt rar ≥ 20 de monede cu MVRV gratuit la o formare, din cauza delistărilor și a seriilor
  oprite. Anii pozitivi se socotesc doar cu ≥ 20 de evenimente.
- Ambele trec, deci **rulează**. Contorul urcă de la 310 la 312.
