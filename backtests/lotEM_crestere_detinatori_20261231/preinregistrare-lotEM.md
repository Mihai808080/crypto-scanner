# Lot EM — preînregistrare: creșterea bazei de deținători on-chain (AdrBalCnt), transversal (31 dec. 2026)

Regulile au fost fixate în cod (`lotem.py`, mecanica EJ/EA pe cache-ul CS) înainte de orice rulare cu semn. S-a rulat doar
etapa de putere, fără semn (`mde_EM.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- BV a testat **adresele active** pe zi (activitatea rețelei).
- DC a testat inflația ofertei, iar EJ MVRV.
- **Numărul de adrese cu sold** (câți deținători are moneda) și creșterea lui nu au fost testate. EM e nou și se
  socotește (2 ipoteze).

## Mecanismul invocat
- Efectul de rețea și adoptarea (Liu–Tsyvinski, factorii de rețea): o bază de deținători în creștere arată cerere
  nouă, care ar trebui să susțină prețul în zilele următoare.
- O bază în scădere arată abandon.

## Date (gratuite)
- `community-api.coinmetrics.io`, `AdrBalCnt` zilnic (`fetch_holders.py`, `.cache/lotEM/`). Activele sunt cele din EJ
  validate pe preț (< 5%).
- Se păstrează **doar id-urile CoinMetrics fără sufix de lanț**, adică activul principal. Variantele `_eth` ale
  monedelor cu lanț propriu (ZIL, VET, MATIC, POL, QTUM, LRC, SHIB) numără doar deținătorii vechiului token ERC-20, deci
  nu măsoară baza reală. Regula e mecanică și fixată înainte de orice calcul. Rămân **30 de monede**.

## Regula
- La fiecare formare F a cache-ului CS: g = ln(AdrBalCnt(D0 − 2) / AdrBalCnt(D0 − 32)), creșterea pe 30 de zile cu o
  zi de rezervă pentru publicare.
- Quintile pe secțiune, cu ≥ 20 de monede.
- **H1:** quintila de sus (deținători în creștere) → **LONG**.
- **H2:** quintila de jos → **SHORT**.
- Intrarea e la deschiderea barei de 1h de la F, **ieșirea la 72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii, contor
- **Null B:** 100 de formări aleatoare ale aceleiași monede, din același an, la > 14 zile, de aceeași parte a EMA200.
- **Null C:** quintila din mijloc la aceeași formare.
- Câștigător = toate cele 6 criterii (Holm m = 2; ani pozitivi doar cei cu ≥ 20 de evenimente). Holm cumulat pe 320
  (contorul e 314 înainte de EM).

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteză | Evenimente | Formări | σ 72h | MDE deff 3 | MDE clustere | Pe ani (2021–2025) |
|---|---|---|---|---|---|---|
| H1 deținători ↑ → long | 1.224 | 304 | 12,3% | **1,88%** | 1,81% | 456, 360, 196, 200, 12 |
| H2 deținători ↓ → short | 1.455 | 304 | 13,2% | **1,85%** | 1,86% | 546, 440, 214, 243, 12 |

Ambele trec, la limită, deci **rulează**. Contorul urcă de la 314 la 316.
