# Lot FC — preînregistrare: cadranele preț × open interest pe 7 zile (31 dec. 2026)

Regulile au fost fixate în cod (`lotfc.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere, fără semn
(`mde_FC.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- CQ: divergența OI pe 4h, fără putere. EW: OI în creștere plus funding extrem, fără putere. S/AA: OI pe 5 minute
  pentru lichidări. FB: nivelul OI / volum.
- **Interacțiunea zilnică dintre mișcarea prețului și cea a OI** (regula traderilor „preț jos + OI sus = short-uri
  noi”), transversal, n-a fost testată. FC e nou. H1 e sărit fără putere, deci rulează 1 ipoteză, iar contorul ajunge
  de la 347 la 348.

## Regula
- La fiecare formare F a grilei CS, D = ziua lui F − 1.
- p7 = ln(închiderea zilei D / închiderea zilei D−7), din lumânările orare evkit.
- o7 = ln(OI Binance USD la închiderea D / la închiderea D−7), din Coinalyze.
- Monedele se împart în terțile pe fiecare (≥ 50 de monede).
- **H1:** p7 în terțila de jos **și** o7 în terțila de sus → **LONG** (combustibil pentru squeeze).
- **H2:** p7 în terțila de sus **și** o7 în terțila de sus → **SHORT** (long-uri întârziate).
- Ieșirea e la **72h (primar)**; 24h și 168h sunt descriptive.

## Null-uri, criterii
- **Null B:** formări aleatoare din același an pe aceeași monedă, de aceeași parte a EMA200.
- **Null C:** aceeași terțilă de preț, dar o7 în terțila de **jos**, adică aceeași mișcare fără poziții noi.
- Câștigător = toate cele 6 criterii, **Holm m = 2** (prudent, include H1 sărit), plus Holm cumulat pe **M_CUM = 400**.

## Etapa MDE (nesemnat), înainte de rularea cu semn
447 de monede, 475 de formări.

| Ipoteză | Evenimente | σ 72h | MDE deff 3 | MDE clustere | Decizie |
|---|---|---|---|---|---|
| H1 preț jos + OI sus → long | 2.183 | 26,7% | **3,05%** | 1,70% | **sărit** (> 2%) |
| H2 preț sus + OI sus → short | 10.341 | 19,1% | **1,00%** | 1,04% | rulează |
