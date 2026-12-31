# Preînregistrare — lot FQ (31 dec. 2026): confirmarea semnului opus din FP-H1 (KOSPI → crypto se întoarce), pe perioada nevăzută 2016–2020

Scrisă și urcată **înainte** de orice calcul cu semn pe această perioadă.

## De ce
În lotul FP, H1 (soc KOSPI → BTC/ETH în aceeași direcție, de la D 07:00 UTC) a ieșit cu semnul opus:
- net −0,57% la 24h (p 0,002);
- față de null B: −0,40% (p 0,03).

Deci după o zi cu mișcare mare a KOSPI, crypto tinde să se întoarcă. Semnul e ales după date, așa că e nevoie de o confirmare pe date nevăzute, ca la FN și la BL → BJ-H3.

Notă: null C din FP era potrivit pe randamentul zilei D (00–24 UTC), care se suprapune cu fereastra tranzacției (de la 07:00). Comparația cu null C era deci contaminată. Aici folosesc doar null B.

## Date
- KOSPI (`^KS11`), Yahoo chart zilnic din 2015, datat în ora Seulului. Același prag: |r(D)| ≥ p80 pe 252 de zile (minimum 120).
- Prețuri: lumânări orare spot Coinbase BTC-USD și ETH-USD (cache-ul din lotul FN), iunie 2016 – mai 2020. Perioada e complet înaintea eșantionului FP.
- Cost: 0,14% dus-întors, fără funding.

## Ipoteză (BTC-USD + ETH-USD, intrare D 07:00 UTC, primar 24h, 72h descriptiv, răcire 1 zi)
- **H1:** soc KOSPI → crypto în **direcția opusă** mișcării KOSPI (contrarian).

## Testare și confirmare
- **Null B:** 100 de extrageri de zile de tranzacționare KOSPI aleatoare, din același sezon (iunie–mai), la peste 14 zile distanță, cu aceeași direcție.
- **Confirmare** = toate trei:
  1. media netă 24h > 0, cu p < 0,05 (interval grupat pe zi);
  2. diferența față de null B > 0, cu p < 0,05;
  3. cel puțin 3 din cei 4 sezoane pozitive.
- **Contor:** +1 dacă trece poarta de putere (MDE 24h ≤ 2%, deff 3).

## MDE
Etapa MDE a rulat fără semn (`lotfq.py mde`, `mde_FQ.json`).
- Rezultat: 442 de evenimente (221 de zile de soc: 109 KOSPI în sus, 112 în jos). MDE 24h (deff 3) = **1,54%**, iar la 72h = 2,59%. Trece poarta → contor 378 → 379.
- **Limita, spusă dinainte:** efectul din FP era de ~0,43% brut, sub MDE-ul de aici. O neconfirmare nu exclude un efect mic. O confirmare ar însemna însă un efect mai mare decât cel din FP.
