# Lot FA — preînregistrare: șocul de volatilitate intraday ca regim pentru revenire (idee Mihai, 31 dec. 2026)

Regulile au fost fixate în cod (`lotfa.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_FA.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului (cele 3 idei din 31 dec.)
- **(1) Listări cu volum anormal spot față de perp** → **sărit, fără putere**, nesocotit. CT (listările perp Binance)
  avea 574 de evenimente și MDE 9% pe 7 zile (σ 41%). AY (Upbit) avea 51 de evenimente. Filtrarea spot/perp micșorează
  eșantionul și mai mult. Chiar și scalat la 24h, MDE ar fi ≥ 3,4%. CV a testat separat raportul de volum perp/spot,
  fără listare, și a fost respins.
- **(3) Deblocări ca procent din oferta în circulație** → **duplicat** al DA (≥ 2%, MDE 4,32%) și BM (≥ 1%, MDE 3,23%),
  ambele sărite fără putere. Nesocotit.
- **(2) Șocul de volatilitate intraday ca regim pentru revenire:**
  - CZ a folosit dispersia dintre monede la nivelul pieței.
  - CU a folosit o singură lumânare orară de ±8% pe volum de 5×.
  - DH a folosit zilele de prăbușire ale pieței.
  - Șocul de volatilitate **propriu fiecărei monede** (RV din lumânări orare față de propria mediană), folosit ca
    filtru pentru revenire și comparat direct cu aceeași mișcare fără șoc, n-a fost testat.
  - FA e nou și se socotește: 2 ipoteze, contorul ajunge de la 343 la 345.

## Date
Lumânările orare ale perpetuelor din universul CS (evkit, 613 monede); intrările, costurile și randamentele vin din
cache-ul CS (formări din 3 în 3 zile, 00:00 UTC).

## Regula
- La fiecare formare F, D = ziua lui F − 1, cu 24 de lumânări orare complete.
- r = ln(închidere D / deschidere D).
- RV = √(Σ randamentelor log orare la pătrat pe D).
- șoc = RV / mediana RV pe D−30..D−1 (≥ 20 de zile).
- Transversal (≥ 50 de monede): monedele se împart în decile după r și în terțile după șoc.
- **H1:** r în decila de jos **și** șocul în terțila de sus → **LONG**.
- **H2:** r în decila de sus **și** șocul în terțila de sus → **SHORT**.
- Ieșirea e la **24h (primar)**; 72h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200.
- **Null C (testul central al regimului):** aceeași decilă de r, dar cu șocul în terțila de **jos**, adică aceeași
  mișcare fără șoc de volatilitate.
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 24h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
613 monede, 704 formări, 9.424 de evenimente.

| Ipoteză | Evenimente | Formări | σ 24h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|---|
| H1 cădere cu șoc → long | 3.436 | 691 | 12,1% | **1,10%** | 0,94% | 2021: 333 … 2025: 869, 2026: 382 |
| H2 urcare cu șoc → short | 5.988 | 699 | 11,0% | **0,76%** | 0,76% | 2021: 803 … 2025: 1.385, 2026: 464 |

Ambele trec, deci **rulează**.
