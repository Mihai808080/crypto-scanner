# Lot ES — preînregistrare: efectul de mărime (capitalizarea de piață), transversal pe altcoin-uri (31 dec. 2026)

Regulile au fost fixate în cod (`lotes.py`, motorul transversal din EJ / ER) înainte de orice rulare cu semn. S-a rulat
doar etapa de putere, fără semn (`mde_ES.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Liu, Tsyvinski și Wu (2022, *Journal of Finance*, „Common Risk Factors in Cryptocurrency”) găsesc trei factori pe
  cripto: piața, **mărimea** și momentumul. Momentumul pe 1–4 săptămâni a fost testat (BR și loturile vechi). Mărimea,
  adică sortarea după capitalizare, **nu apare în niciun lot**.
- DX a sortat după prețul nominal pe unitate, nu după capitalizare. CS (Amihud) și ER (rulaj) au folosit volumul. ER a
  folosit capitalizarea doar ca numitor. ES e nou și se socotește: 2 ipoteze, contorul ajunge de la 326 la 328.

## Mecanismul invocat
Prima de mărime: monedele mici sunt mai puțin lichide, mai riscante și mai puțin urmărite, deci cer un randament mai
mare. LTW o găsesc pe portofolii săptămânale. Aici direcția e declarată dinainte: **mici → LONG, mari → SHORT**.

## Date (gratuite)
- CoinMetrics community: CapMrktCurUSD și PriceUSD zilnic pentru cele 69 de active din catalog care se potrivesc pe
  simbol cu universul CS (A + B, majorele deja excluse acolo). Sursa e `fetch_size.py`.
  - 44 au date gratuite; restul dau 403.
  - Validarea pe preț e cea din EJ (mediana |ln(preț CM × multiplicator / preț Binance)| < 5%): **41 de active trec**,
    iar BSV, FTT și SNT sunt respinse (`validare_pret.json`).
  - FLOW apare de două ori (flow / flow_native), deci rămâne o singură serie, cea cu eroarea mai mică. Rezultă **40 de
    monede**.
- Formările, intrările, costurile și randamentele vin din cache-ul transversal CS (ca EJ).

## Regula
- La fiecare formare F: s = ln(capitalizarea) din ziua lui F − 2 zile (o zi de rezervă pentru publicare).
- Monedele se împart în quintile la fiecare formare (≥ 20 de monede).
- **H1:** quintila cea mai mică → **LONG**. **H2:** quintila cea mai mare → **SHORT**.
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200, aceeași direcție.
- **Null C:** quintila din mijloc la aceeași formare, aceeași direcție.
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
40 de monede, 469 de formări, 5.156 de evenimente.

| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|---|
| H1 mici → long | 2.745 | 469 | 11,7% | **1,19%** | 1,31% | 2021: 707, 2022: 739, 2023: 649, 2024: 502, 2025: 148 |
| H2 mari → short | 2.411 | 469 | 10,6% | **1,15%** | 1,12% | 2021: 636, 2022: 647, 2023: 560, 2024: 434, 2025: 134 |

Ambele trec, deci **rulează**.

**Limită declarată:** cele 40 de monede sunt altcoin-uri vechi (DeFi 2020, ERC-20), fără majore și fără monedele
listate după 2023. Rezultatul spune ceva doar despre acest univers.
