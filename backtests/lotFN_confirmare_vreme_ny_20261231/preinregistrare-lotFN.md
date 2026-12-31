# Preînregistrare — lot FN (31 dec. 2026): confirmarea semnului opus din FM (vremea din New York), pe perioada nevăzută 2016–2020

Scrisă și urcată **înainte** de orice calcul cu semn pe această perioadă.

## De ce
În lotul FM, ipotezele pe New York au ieșit cu **semnul opus** celui preînregistrat:
- după zilele înnorate, short-ul a pierdut −0,52% la 24h (p 0,0001);
- după zilele senine, long-ul a pierdut −0,27% la 24h și −0,48% la 72h.

Semnul a fost ales după date, deci nu valorează nimic până nu se confirmă pe date pe care nu le-am văzut. Aceeași regulă ca la BL → BJ-H3.

## Date
- Vremea: Open-Meteo archive, `cloud_cover_mean` pentru New York, aceeași desezonalizare (procentila față de cele 30 de zile anterioare, minimum 25).
- Prețurile: lumânări orare spot din API-ul public Coinbase Exchange (BTC-USD, ETH-USD). Perioada iunie 2016 – mai 2020 e complet înaintea eșantionului FM (care începe în iunie 2020).
- Cost: 0,14% dus-întors, media din FM. Fără funding (spot).

## Ipoteze (BTC-USD + ETH-USD, intrare D+1 05:00 UTC, primar 24h, 72h descriptiv, răcire 1 zi)
- **H1:** New York înnorat (p ≥ 0,8) → **LONG** (semnul observat în FM-H3).
- **H2:** New York senin (p ≤ 0,2) → **SHORT** (semnul observat în FM-H4).

## Testare
- Media netă, cu interval de încredere grupat pe zi.
- **Null B:** 100 de extrageri de zile aleatoare din același an, la peste 14 zile distanță, cu aceeași direcție.
- **Confirmare** = toate trei:
  1. media netă 24h > 0 și trece Holm (m = 2, α 0,05);
  2. diferența față de null B > 0, cu p < 0,05;
  3. cel puțin 3 din cei 4 ani (iunie–mai) pozitivi.
- Dacă nu se confirmă, efectul din FM e tratat ca zgomot.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 24h ≤ 2%, deff 3).

## MDE
Etapa MDE a rulat fără semn (`lotfn.py mde`, `mde_FN.json`). Prețuri: 36.106 ore BTC-USD și 35.543 ore ETH-USD de la Coinbase.
- **H1:** 635 de evenimente (318 zile); MDE 24h (deff 3) = **1,22%**, 72h = 1,83%.
- **H2:** 690 de evenimente (345 de zile); MDE 24h (deff 3) = **0,99%**, 72h = 1,84%.
- Ambele trec poarta de 2% → contor 370 → 372.
- **Limita, spusă dinainte:** efectul din FM era de ~0,4–0,5% la 24h, sub MDE-ul de aici. O neconfirmare nu exclude un efect mic. O confirmare ar însemna însă un efect de cel puțin ~1%.
