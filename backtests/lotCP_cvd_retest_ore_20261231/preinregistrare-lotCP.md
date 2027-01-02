# Lot CP (31 dec. 2026): divergență CVD spot, retest după spargere, sezonalitate orară — preînregistrare

Regulile sunt fixate în `lotcp.py` înainte de rularea cu semn; etapa de putere (fără semn) e în `mde_CP*.json`.
Rularea cu semn se face numai după ce acest fișier e publicat pe PR #119.

## Verificarea duplicatelor
| Ideea lui Mihai | Stare |
|---|---|
| 1. Divergență preț vs CVD spot pe 4h la extreme | **nouă**. PB2/PB2b foloseau CVD doar ca filtru de confirmare la continuarea trendului; AW a testat dezechilibrul taker zilnic fără preț. Divergența la extremă nu e în registru → H1, H2 |
| 2. Retest de nivel după spargere cu volum, univers larg | **nouă**. Spargerile (B1–B3, V1–V2, M11, PB6) intrau la spargere; DCA/MSS intră pe retragere Fibonacci din picior, nu la nivelul spart. Retestul nivelului nu e în registru → H3, H4 |
| 3. Sezonalitate orară pe BTC/ETH cu costuri maker | **nouă**. BZ = ziua săptămânii, S2/M11/M12 = sesiuni cu spargere, efectul de dimineață = volatilitate. Randamentul pe ora din zi nu e în registru → H5–H8 |

## Univers, date, costuri
- Perpetue Binance USDT-M, universul A ∪ seif (motorul evkit), 1h, 01.03.2020 – 23.11.2026; lichiditate ≥ 10 mil. $/zi
  (mediana pe 30 de zile); intrare la open-ul barei orare; costuri evkit (2×0,05% + alunecare după lichiditate) + funding.
- CVD spot: lumânări spot Binance 4h (data.binance.vision), aceeași pereche ca perpetuul; perpetuele cu prefix
  (1000PEPE etc.) nu au pereche spot cu același nume și sunt sărite la H1/H2. CVD = Σ(2 × cumpărări taker − volum).

## Ipoteze
- **H1 divergență bearish**: bara spot 4h închide peste toate cele 19 închideri anterioare (maxim pe 20 de bare)
  și fluxul taker net pe ultimele 20 de bare / volum < 0 → **short** perpetuul la open-ul barei următoare. Primar **24h**.
- **H2 divergență bullish**: închidere sub toate cele 19 anterioare și flux net > 0 → **long**, 24h.
- H1/H2: pauză 20 de bare (80h) pe monedă. Null C = extremele fără divergență (aceeași monedă, aceeași direcție,
  la peste 7 zile): arată dacă CVD-ul adaugă ceva peste „preț la extremă”.
- **H3 retest long**: bara 4h a perpetuului închide peste maximul ultimelor 20 de bare, cu volum ≥ 2× mediana lor;
  în următoarele ≤ 6 bare, prima bară care atinge nivelul spart (minim ≤ nivel) trebuie să închidă **peste** nivel
  (retest ținut) → **long** la open-ul barei următoare. Dacă închide sub, nu se intră. Primar **24h**.
- **H4 retest short**: oglinda, sub minimul pe 20 de bare → short.
- H3/H4: pauză 6 bare. Null C = spargerile cu volum ale aceleiași monede intrate imediat după spargere (fără să aștepte
  retestul): arată dacă așteptarea retestului adaugă ceva.
- **H5–H8 sezonalitate orară**: ora UTC cu cel mai mare și cu cel mai mic randament mediu pe 1h, aleasă **doar pe
  2020–2023** (antrenare); testată pe 01.01.2024 – 23.11.2026 (nevăzut), o tranzacție de 1h pe zi:
  - **H5** BTC long la ora 21 UTC; **H6** BTC short la ora 02 UTC;
  - **H7** ETH long la ora 13 UTC; **H8** ETH short la ora 02 UTC.
  - Cost **maker** 2 × 0,02%, fără alunecare, presupunând umplerea ordinului limită la open (optimist: selecția
    adversă a umplerilor nu e modelată). Null B = 100 de ore aleatoare din aceeași zi; null C = celelalte 23 de ore.
  - Mărimea pe antrenare: BTC +0,046% / −0,030% pe oră, ETH +0,051% / −0,050%, sub MDE-ul de pe nevăzut (vezi mai jos):
    testul are putere după poarta de 2%, dar nu pentru un efect atât de mic.
- Null B (H1–H4): 100 de intrări aleatoare la început de bară 4h, aceeași monedă, același an, aceeași parte a EMA200 orare.
- Holm în lot m = 8; contor cumulat M_CUM = 240. Câștigător = cele 6 criterii din motorul comun.
- Poartă de putere: MDE (deff3, Holm m = 8) ≤ 2% pe orizontul primar, altfel ipoteza e sărită și nu se numără.

## Etapa de putere (fără semn)
| Ipoteză | Evenimente | σ primar | MDE primar | Decizie |
|---|---|---|---|---|
| H5 BTC long 21 UTC, 1h | 1.057 zile | 0,47% | 0,09% | **rulează** |
| H6 BTC short 02 UTC, 1h | 1.057 | 0,49% | 0,09% | **rulează** |
| H7 ETH long 13 UTC, 1h | 1.057 | 0,82% | 0,16% | **rulează** |
| H8 ETH short 02 UTC, 1h | 1.057 | 0,65% | 0,12% | **rulează** |
| H1 divergență CVD bearish → short 24h | 22.651 (406 monede cu pereche spot din 613) | 6,85% | 0,28% | **rulează** |
| H2 divergență CVD bullish → long 24h | 10.638 (392 monede) | 6,82% | 0,41% | **rulează** |
| H3 retest long 24h | 8.980 (542 monede) | 9,25% | 0,60% | **rulează** |
| H4 retest short 24h | 5.179 (523 monede) | 7,89% | 0,68% | **rulează** |

Toate cele 8 ipoteze au putere → rulează toate cu semn, Holm m = 8 (contorul urcă de la 219 la 227).
Lumânări spot 4h: 638 de perechi descărcate (cele fără pereche spot cu același nume nu au CVD spot și lipsesc din H1/H2).
