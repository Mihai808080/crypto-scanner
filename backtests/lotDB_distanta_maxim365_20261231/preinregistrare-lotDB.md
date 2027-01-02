# Lot DB — preînregistrare: apropierea de maximul pe 365 de zile, transversal (George și Hwang, 2004) (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- **BO** (31 dec.) a testat *evenimentul* „primul record pe 365 de zile” (fără alt record în ultimele 30 de zile).
  A fost **sărit fără putere**, deci nu are un rezultat cu semn.
- Construcția originală George–Hwang nu e un eveniment. E un **clasament transversal** după PTH = preț / maximul pe 52 de
  săptămâni: cumperi monedele cele mai apropiate de maxim și vinzi pe cele mai îndepărtate. Asta n-a rulat niciodată în
  program.
- Momentumul săptămânal (BR), formările la 3 zile (CC, CS) și beta (CD) n-au folosit distanța față de maxim. DB se
  socotește în contor.

## Regula (fără privire în viitor)
- Formările sunt la fiecare 3 zile F, la 00:00 UTC, pe aceeași grilă ca CS (de la 1 iun. 2020). Randamentele de după
  formare vin din cache-ul lotului CS, cu aceeași mecanică.
- PTH(F) = închiderea zilei F−1 (open-ul de la F) / maximul închiderilor zilnice din F−364 … F. Se cer ≥ 330 de zile
  valide, deci primele formări cad în 2021. Monedele se sortează pe decile (≥ 50 de monede la formare).
- **H1:** decila de sus (cel mai aproape de maxim) → **LONG**.
- **H2:** decila de jos (cel mai departe de maxim) → **SHORT**.
- Intrarea e la F 01:00 UTC, **ieșirea după 72h (primar)**; 24h și 168h sunt descriptive. Lichiditate ≥ 10 mil. USDT/zi,
  costurile din evkit, fereastra până la 23 nov. 2026.

## Null-uri
- **Null B (regim):** 100 de formări aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200
  orare, același sens.
- **Null C (decilele de mijloc):** monedele din decilele 5–6 la aceeași formare, același sens. Separă efectul PTH de
  mișcarea pieței din acele 72 de ore.

## Criterii, contor, putere
- Câștigător = toate 6 (Holm m = 2 în lot, null B ≥ 95%, diferențele față de null B și față de null C pozitive cu
  p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%). Clusterele sunt formările.
- Holm cumulat pe **280** (contorul e 263 înainte de DB).
- **Poarta:** MDE 72h nesemnat ≤ 2% în ambele variante (deff 3 și pe clustere-formări).

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 613 monede, 559 de formări cu ≥ 50 de monede eligibile, 9.633 de evenimente.

| Ipoteza | evenimente | formări | σ 72h | MDE 72h deff 3 | MDE 72h clustere | decizie |
|---|---|---|---|---|---|---|
| H1 aproape de maxim → long | 4.567 | 559 | 12,5% | 0,99% | 1,01% | **rulează** |
| H2 departe de maxim → short | 5.066 | 559 | 12,3% | 0,92% | 1,15% | **rulează** |

- Evenimente pe ani (H1): 2021: 160, 2022: 918, 2023: 1.008, 2024: 1.234, 2025: 1.028, 2026: 219.
- De ce 2026 e mic: în 2026 doar ~46 de monede pe formare au atât perpetuu lichid (≥ 10 mil./zi), cât și 330 de zile de
  istoric. Multe formări cad sub pragul preînregistrat de 50 de monede (același ca la CS). Regula nu se schimbă.
- Ambele au putere, deci rulează cu semn (Holm m = 2). Contorul urcă de la 263 la 265.

## Rezultat (rulare cu semn, după publicarea etapei de putere): AMBELE RESPINSE
| Ipoteza | 72h net (primar) | p | față de null B | față de null C (decilele 5–6) | fără top 5% | 24h / 168h (descriptiv) |
|---|---|---|---|---|---|---|
| H1 aproape de maxim → long | **−0,48%** | 0,16 | −0,30% (p 0,38) | +0,11% (p 0,58) | −2,27% | −0,32% / **−1,22%** (p 0,011) |
| H2 departe de maxim → short | +0,12% | 0,76 | −0,23% (p 0,55) | +0,08% (p 0,62) | −1,08% | −0,34% / +0,71% |

- Costul e 0,24–0,28% pe tranzacție, iar brutul e −0,24% (H1) și +0,40% (H2) la 72h. Nicio condiție de câștigător nu e
  îndeplinită; Holm cumulat (280) nu trece.
- Pe cripto, efectul George–Hwang nu există. Dacă e ceva, e invers: monedele aproape de maximul anual pierd 1,2% în
  săptămâna următoare. Dar nici asta nu se deosebește de mijlocul clasamentului (null C, p 0,51), deci nu e un semnal
  separat.
