# Lot FD — preînregistrare: raportul de varianță ca regim pentru momentumul pe 7 zile (31 dec. 2026)

Regulile au fost fixate în cod (`lotfd.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_FD.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Momentumul transversal simplu a fost testat (P, xsmom 14→7, DJ momentum rezidual, DG frog-in-pan) și respins.
- **Autocorelația recentă a fiecărei monede** (raportul de varianță Lo–MacKinlay), ca filtru care separă monedele cu
  tendință de cele care oscilează, nu apare în registru. FD e nou și se socotește: 2 ipoteze, contorul ajunge de la 348
  la 350.

## Regula
- Închiderile zilnice vin din lumânările orare evkit (613 monede). La fiecare formare F a grilei CS, D = ziua lui F − 1.
- p7 = ln(închidere D / închidere D−7).
- VR = var(sumelor a câte 5 randamente zilnice consecutive, suprapuse) / (5 · var(randamentului zilnic)), pe D−59..D
  (≥ 55 de randamente).
- Monedele se împart în terțile pe fiecare (≥ 50 de monede).
- **H1:** p7 în terțila de sus **și** VR în terțila de sus → **LONG** (tendința persistentă continuă).
- **H2:** p7 în terțila de jos **și** VR în terțila de sus → **SHORT**.
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200.
- **Null C (testul regimului):** aceeași terțilă de preț, dar VR în terțila de **jos** (monede care oscilează).
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**.

## Etapa MDE (nesemnat), înainte de rularea cu semn
613 monede, 704 formări.

| Ipoteză | Evenimente | σ 72h | MDE deff 3 | MDE clustere |
|---|---|---|---|---|
| H1 urcă + VR sus → long | 8.368 | 15,7% | **0,92%** | 1,13% |
| H2 scade + VR sus → short | 9.648 | 16,4% | **0,89%** | 1,05% |

Ambele trec, deci **rulează**.
