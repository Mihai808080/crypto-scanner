# Lot EX — preînregistrare: migrarea open interest-ului spre Bybit și Hyperliquid față de Binance (31 dec. 2026)

Regulile au fost fixate în cod (`lotex.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_EX.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Volumul mutat spre o bursă de retail a fost testat de BC (Coreea; candidatul nostru), BD, BE, BF, BI (Bybit),
  CE, EG și EI. Toate au folosit **volumul** de tranzacționare.
- **Ponderea open interest-ului** pe burse, adică unde își țin pozițiile cu levier traderii, n-a fost testată niciodată.
  OI-ul pe o singură bursă a fost testat de S, AA, CQ și EW.
- EX e nou și se socotește: 2 ipoteze, contorul ajunge de la 335 la 337.
- **EX nu confirmă BC**: altă variabilă, alt mecanism (levier, nu volum spot).

## Mecanismul invocat
- Bybit și Hyperliquid au o clientelă mai speculativă decât Binance: levier mai mare, mai mult retail și „degen”.
- Când pozițiile pe o monedă se mută brusc acolo, intră levier speculativ. Ca la BC, presupun că urmează scăderea.
  Direcția e declarată dinainte: **mutare spre Bybit/HL → SHORT**, iar invers → LONG.

## Date
- Coinalyze, OI zilnic în USD la închiderea zilei: Binance (447 de monede), Bybit (394) și Hyperliquid (119), potrivit
  pe activul de bază al perpetuei Binance din universul CS (`fetch_cz.py oi`, `oi6`, `oiH`).
- Cont gratuit; cheia e locală.

## Regula
La fiecare formare F, D = ziua lui F − 1.
- Bursele folosite sunt cele care au OI și în D, și în D−7. Binance e obligatoriu, plus cel puțin una dintre Bybit și
  Hyperliquid. Astfel, apariția unei burse noi în date nu produce salturi.
- P(t) = (OI Bybit + OI HL) / (aceleași + OI Binance); x = P(D) − P(D−7).
- Monedele se împart în decile la fiecare formare (≥ 50 de monede).
- **H1:** decila de sus → **SHORT**. **H2:** decila de jos → **LONG**.
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200.
- **Null C:** decilele 4 și 5 la aceeași formare.
- Câștigător = toate cele 6 criterii (Holm m = 2), **plus Holm cumulat pe M_CUM = 400**.

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
397 de monede, 463 de formări, 9.149 de evenimente.

| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere | Pe ani |
|---|---|---|---|---|---|---|
| H1 OI spre Bybit/HL → short | 4.368 | 463 | 17,9% | **1,45%** | 1,34% | 2022: 52, 2023: 835, 2024: 1.336, 2025: 1.574, 2026: 571 |
| H2 OI spre Binance → long | 4.781 | 463 | 21,7% | **1,68%** | 1,30% | 2022: 60, 2023: 938, 2024: 1.446, 2025: 1.684, 2026: 653 |

Ambele trec, deci **rulează**.
