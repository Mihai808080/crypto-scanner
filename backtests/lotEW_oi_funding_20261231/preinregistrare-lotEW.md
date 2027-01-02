# Lot EW — preînregistrare: OI în creștere + funding extrem → short (idee Muse, 31 dec. 2026) — SĂRIT fără putere

Regula a fost fixată în cod (`lotew.py`) înainte de orice calcul. S-a rulat doar etapa de putere, fără semn.

## Verificarea registrului
- Au fost testate separat: OI-ul (S, AA, CQ, pe 5 minute / 4h) și funding-ul extrem (F, F3, AK).
- **Combinația zilnică** (levier nou + funding extrem, pe o săptămână) nu apare în niciun lot. Ar fi fost nouă și
  socotită: 1 ipoteză.

## Regula
- La fiecare formare F a cache-ului CS, D = ziua lui F − 1.
- o = ln(OI Binance în USD la închiderea zilei D / la închiderea zilei D−7), din Coinalyze, zilnic (447 de monede).
- f = suma ratelor de funding Binance decontate în zilele D−2..D.
- Monedele se împart în quintile pe fiecare dintre cele două (≥ 50 de monede).
- **H1:** o în quintila de sus **și** f în quintila de sus → **SHORT**.
- Ieșirea e la 72h (cache-ul CS nu are 48h; 72h e cel mai apropiat orizont, fixat înainte). Funding-ul real e inclus
  în rezultat.
- Null C: o în quintila de sus și f în quintila din mijloc.
- M_CUM 400.

## Etapa MDE (nesemnat) — SĂRIT
- 2.337 de evenimente, 466 de formări.
- σ 72h **38,1%**: monedele aglomerate sunt extrem de volatile.
- **MDE 72h 3,82%** (deff 3) > 2%; pe clustere 1,85%, dar poarta folosește deff 3.
- **Nu se rulează și nu se socotește**; contorul rămâne 335.
