# Preînregistrare — lot GG (31 dec. 2026): mișcări mari ale cotelor Polymarket pe evenimente macro → direcția BTC în 24h (idee de la Mihai)

Cod: `lotgg.py` (motorul `sig2`). Nu există rulare cu semn: ideea nu trece testul de putere.

## Verificare în registru
- Polymarket nu apare în registru. CN (macro/VIX/Fed) a fost sărit fără putere, dar pe alte date (FOMC/VIX), nu pe cotele Polymarket. Nu e duplicat.

## Operaționalizare (fixată înainte de MDE)
- Singura familie macro cu o piață Polymarket pentru fiecare eveniment și un semn economic neambiguu: **probabilitatea unei tăieri de dobândă la următoarea ședință FOMC**. Piețele „Bitcoin peste X" sunt excluse (derivate din prețul BTC, circulare). Alegerile și piețele politice nu au semn clar pentru BTC.
- Sursa: gamma-api.polymarket.com (22 de ședințe, mai 2024 – decembrie 2026) + data-api.polymarket.com/v2/prices-history (bucket zilnic; valoarea la eticheta t = prețul la momentul t, verificat pe ședința din 18.09.2024).
- P(D) = suma prețurilor „Yes" ale piețelor de tăiere pentru cea mai apropiată ședință, la sfârșitul zilei D. dP = P(D) − P(D−1), aceeași ședință. Zilele de ședință nu intră.
- **H1:** dP ≥ +0,10 → LONG BTC/ETH. **H2:** dP ≤ −0,10 → SHORT. Intrare D+1 01:00 UTC, **primar 24h** (cum a cerut Mihai), răcire 1 zi.

## MDE (`mde_GG.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 24h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 16 | 8 | 5,03% | 4,03% |
| H2 | 20 | 10 | 4,22% | 3,29% |

- Salturi de 10 puncte procentuale într-o zi sunt rare: 8 și 10 zile în 2,5 ani. **Ambele sărite fără putere, nenumărate.** Pragul nu a fost coborât după MDE (ar fi fost schimbare de design).
