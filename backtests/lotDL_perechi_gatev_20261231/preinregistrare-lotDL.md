# Lot DL — preînregistrare: pairs trading prin metoda distanței (Gatev–Goetzmann–Rouwenhorst), orizont fix (31 dec. 2026)

**Unitatea:** bani, % din notionalul total al perechii (50% pe fiecare picior), net de comisioanele și slippage-ul ambelor
picioare și de funding. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- Nimic din program n-a testat arbitrajul statistic pe perechi (distanță sau cointegrare).
- Lead-lag-ul pe grupuri (BK) și pe beta sunt altceva: o monedă o urmează pe alta, nu se apropie din nou de pereche.
- DL e nou și se socotește.

## Regula (fără privire în viitor)
- Formările sunt la fiecare 3 zile F, pe grila CS.
- Eligibile: monedele cu perpetuu lichid la F și cu toate cele 120 de zile anterioare de randament zilnic (cache CS),
  ≥ 50 de monede.
- Prețul normalizat e p(i) = Σ log(1 + r(i, d)) pe fereastra de 120 de zile. Se aleg cele **20 de perechi cu suma minimă
  a diferențelor la pătrat** (SSD).
- s = p_a − p_b; z = (s la F − media lui s) / abaterea lui s, pe fereastră.
- **H1:** |z| ≥ 2 → **LONG** pe piciorul ieftin și **SHORT** pe cel scump, 50% / 50%, intrare la F 01:00 UTC, **ieșire după
  72h (primar)**; 24h și 168h sunt descriptive. Pauză de 3 zile pe pereche.

## Null-uri, criterii, contor, putere
- **Null B:** 100 de formări aleatoare ale aceleiași perechi, din același an, la > 14 zile, cu aceleași picioare.
- **Null C:** formări ale aceleiași perechi în același an în care perechea **nu era despărțită** (|z| < 1), cu aceleași
  picioare, până la 20. Separă despărțirea de diferența obișnuită dintre cele două monede.
- Câștigător = toate 6 (Holm m = 1). Holm cumulat pe **320** (contorul e 278 înainte de DL). Clusterele sunt formările.
- **Poarta:** MDE 72h ≤ 2% în ambele variante.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 689 de formări cu ≥ 50 de monede eligibile; **1.965 de semnale** pe 1.116 perechi distincte (2021: 275, 2022: 326,
  2023: 343, 2024: 380, 2025: 354, 2026: 287).
- σ 72h al perechii 5,95%, **MDE 0,65%** (deff 3) și **0,49%** (pe clustere-formări, 611). Rulează cu semn. Contorul urcă
  de la 278 la 279.

## Rezultat (rulare cu semn, după publicarea etapei de putere): RESPINS
| H1 pereche despărțită ≥ 2σ → long ieftin / short scump | 24h | **72h (primar)** | 168h (descriptiv) |
|---|---|---|---|
| net / semnal | −0,22% (p 0,043) | **−0,16%** (p 0,38) | +0,05% (p 0,86) |
| brut / cost (ambele picioare) | +0,06% / 0,28% | +0,12% / 0,28% | +0,33% / 0,28% |
| față de null B | +0,04% (p 0,73) | +0,09% (p 0,62) | +0,28% (p 0,32) |
| față de null C (pereche nedespărțită) | +0,09% (p 0,40) | +0,18% (p 0,38) | +0,48% (p 0,11) |
| fără primele 5% | −0,54% | −0,78% | −0,95% |

- Niciun criteriu de câștigător nu e îndeplinit.
- Concluzie: perechile se apropie din nou ușor (+0,33% brut într-o săptămână), dar mult prea încet față de costul a două
  picioare taker. Nu e o strategie cu acest cost.
