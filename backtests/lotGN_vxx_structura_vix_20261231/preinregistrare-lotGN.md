# Lot GN (31 dec. 2026): VXX după structura la termen a futures VIX (video Algovibes „Volatility Edge") — sărit, fără putere

Cod: `fetch_vx.py`, `lotgn.py`, `mde_gn.py`. Rulare cu semn: **nu**.

## Verificare în registru
- CK (contango CME pe BTC) și CB/CC (volatilitate crypto) sunt alte piețe. VXX și VIX nu apar în registru. **Nu e duplicat.**

## Date (gratuite)
- **Prețurile de decontare ale futures VIX de la CBOE**, mai 2004 – dec. 2026, 271 de contracte lunare. Lipsesc câteva luni din 2004–2005, când nu se lista fiecare lună; zilele acelea sunt excluse.
- **VXX real:** pe Yahoo există doar seria nouă, din ian. 2018. De aceea am construit **indicele pe care îl urmărește VXX**: luna 1 + luna 2, cu greutatea pe luna 1 scăzând liniar până la expirare, minus comisionul ETN de 0,89% pe an.
- **Validare:** corelația randamentelor zilnice cu VXX-ul real e **0,997** în 2021 și 2023–2026, 0,94 pe toată perioada 2018–2026.
  - Abaterile apar în februarie 2018 („Volmageddon": VXX închide la 16:00, decontarea e la 16:15).
  - Și în mai 2022, probabil o decontare greșită în fișierul CBOE.

## Design (fixat înainte de MDE)
- **Semnal:** contango dacă VX2 > VX1 la decontare. Este contango în 83% din zile.
- **Execuție:** semnalul din decontarea zilei i−2 se tranzacționează la decontarea zilei i−1 (fără privire în viitor).
- **Ipoteze:**
  - **H1:** short VXX în contango, plat în backwardation;
  - **H2:** short în contango, long în backwardation.
- **Costuri:** 3 bp la fiecare schimbare de poziție; împrumut 4% pe an pe short.
- **Poarta:** MDE (Holm m = 2) ≤ **0,15% pe zi**, declarată în `lotgn.py` înainte de calcul.

## MDE (`mde_GN.json`)
| Ipoteză | Zile | rms zilnic | MDE (m = 2) |
|---|---|---|---|
| H1 | 5.418 | 3,93% | **0,165%/zi** → sărit |
| H2 | 5.418 | 4,69% | **0,197%/zi** → sărit |

## Decizie
- **Sărit, nenumărat.** Futures-urile VIX se mișcă în medie cu ~4% pe zi. Nici 22 de ani de date nu ajung ca să deosebească de noroc un avantaj de 0,15% pe zi după corecția pentru teste multiple.
- **Nu cobor pragul după ce am văzut MDE-ul.**
- **Notă de risc**, cunoscută din istorie, nu din testul acesta: short pe volatilitate în contango câștigă des, puțin, și pierde rar, enorm. Pe 5 feb. 2018 indicele a urcat cu ~97% într-o zi (XIV s-a închis).
