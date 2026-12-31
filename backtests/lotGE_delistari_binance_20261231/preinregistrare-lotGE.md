# Preînregistrare — lot GE (31 dec. 2026): anunț de delistare pe Binance → short moneda delistată 72h (idee de la Mihai)

Cod: `lotge.py` (motorul `sig2`). Nu există rulare cu semn: ideea nu trece testul de putere.

## Verificare în registru
- Delistările nu apar în registru. Nu e duplicat.

## Sursă și design (fixat înainte de MDE)
- Binance CMS, catalogul 161 „Delisting": 458 de anunțuri, februarie 2022 – decembrie 2026 (API-ul public nu dă mai vechi).
- Evenimente: delistări spot („Binance Will Delist X, Y and Z on …", monedele din titlu) și delistări de perpetue („Binance Futures Will Delist …", simbolurile din corpul anunțului). O monedă o singură dată în 30 de zile. Total: 235 de perechi monedă–anunț (154 spot, 81 perp).
- Preț: perpetua Binance USDT-M a monedei (data.binance.vision, include delistatele). Intrare D+1 00:00 UTC, **short**, primar 72h.

## MDE (`mde_GE.json`, `mde_GE.log`)
- 78 de monede nu au avut niciodată perpetuă. Din rest, doar **18 evenimente** (15 zile-cluster) au bare complete și lichiditate la intrare și la +72h (perpetua e adesea închisă înainte sau e prea subțire).
- σ 72h = 21%, **MDE 72h (deff 3) = 24,1%**, pe clustere 13,4%. Chiar cu toate cele 157 de monede cu perpetuă, σ de ~21% ar da MDE ~8%.
- **Sărit fără putere, nenumărat.** Randamentele unor monede mici în curs de delistare sunt prea zgomotoase pentru pragul de 2%.
