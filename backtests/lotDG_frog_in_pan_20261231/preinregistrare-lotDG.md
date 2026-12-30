# Lot DG — preînregistrare: „frog-in-the-pan”, momentumul cu mișcare lină (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- Momentumul simplu a fost respins: BR (săptămânal), CC/CS (formări la 3 zile, alte caracteristici), DB (distanța față de
  maxim).
- Nimic n-a condiționat momentumul de **cât de lină** a fost mișcarea („information discreteness”, Da–Gurun–Warachka 2014):
  pe acțiuni, câștigătoarele cu multe zile mici pozitive continuă, cele care au urcat din câteva salturi nu.
- DG e nou și se socotește.

## Regula (fără privire în viitor)
- Formările sunt la fiecare 3 zile F, pe grila CS. Randamentele, costurile și lichiditatea vin din cache-ul CS.
- R30 = open(F) / open(F − 30 de zile) − 1. Pe barele orare din F−30 … F−1 (doar zile complete, ≥ 25):
  ID = semn(R30) × (% ore negative − % ore pozitive). Un ID mic înseamnă mișcare lină, în multe ore mici în direcția
  trendului.
- Formările au ≥ 50 de monede. Câștigătoarele sunt decilele 8–10 după R30, perdantele decilele 1–3. În fiecare grup se
  sortează după ID.
- **H1:** treimea cu ID cel mai mic dintre câștigătoare (câștigătoare line) → **LONG**, 72h.
- **H2:** treimea cu ID cel mai mic dintre perdante (perdante line) → **SHORT**, 72h.

## Null-uri, criterii, contor, putere
- **Null B:** formări aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200, același sens.
- **Null C:** treimea cu ID cel mai mare din **același** grup (câștigătoare / perdante „în salturi”), la aceeași formare.
  Răspunde exact la întrebarea „contează cât de lină e mișcarea?”.
- Câștigător = toate 6 (Holm m = 2 în lot). Holm cumulat pe **280** (contorul e 271 înainte de DG).
- **Poarta:** MDE 72h ≤ 2% în ambele variante.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | formări | σ 72h | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 câștigătoare line → long | 7.964 | 704 | 19,7% | 1,18% | 1,11% | **rulează** |
| H2 perdante line → short | 8.187 | 704 | 12,1% | 0,71% | 1,03% | **rulează** |

- Ambele au putere, deci rulează cu semn (Holm m = 2). Contorul urcă de la 271 la 273.

## Rezultat (rulare cu semn, după publicarea etapei de putere): AMBELE RESPINSE
| Ipoteza | 72h net (primar) | p | față de null B | față de null C (în salturi) | fără top 5% | 168h (descriptiv) |
|---|---|---|---|---|---|---|
| H1 câștigătoare line → long | −0,06% | 0,87 | +0,12% (p 0,74) | +0,42% (p 0,094) | −2,48% | +0,27%; față de null C **+1,07% (p 0,004)** |
| H2 perdante line → short | −0,06% | 0,86 | +0,02% (p 0,97) | +0,15% (p 0,50) | −1,34% | +0,04% |

- Costul e 0,26%, brutul +0,19–0,20% la 72h. Niciun criteriu de câștigător nu e îndeplinit.
- Notă descriptivă, nepromovată: pe o săptămână, câștigătoarele line bat câștigătoarele „în salturi” (+1,07%). E din nou
  o diferență **relativă** (ca la iliciditate în CS și la volumul în creștere în DE): singure, în bani, nu câștigă.
  Cele trei note relative ar putea forma, *într-un lot nou și pe date de după 30 nov. 2026*, o pereche long-short.
