# Lot AV — figuri clasice de grafic (cap-umeri, dublu vârf/fund) — 2026-12-29

**Preînregistrare:** `backtests/lotAV_figuri_20261229/preinregistrare-lotAV.md`, commit `4977943`, urcată
înainte de rezultate. Cod: `lotav.py`. Rezultate: `results_lotAV_1h_A.json` (primar) și
`results_lotAV_4h_A.json` (descriptiv).
**Contor:** 155 → **157**. Seiful nu s-a atins.

## Verdict: RESPINS (H1 și H2)
**Figurile clasice nu au valoare peste regim pe perpetuele crypto.** Intrarea la ruperea gâtului dă
același rezultat ca o intrare aleatorie, în același regim, cu același stop și aceeași țintă.

| 1h (primar) | n | brut | **net** | p | null B (regim) | real − null B | fără top 5% |
|---|---:|---:|---|---:|---|---|---:|
| **H1 cap-umeri** (HS short + IHS long) | 11.021 | +0,014R | **−0,033R** [−0,069; +0,004] | 0,077 | −0,046R (percentila 93) | +0,014R, p=0,42 | −0,13R |
| **H2 dublu vârf/fund** | 20.805 | −0,007R | **−0,033R** [−0,055; −0,011] | 0,004 | −0,023R (percentila 4) | −0,010R, p=0,37 | −0,09R |

- **Pe figuri (1h):**
  - HS (short) +0,023R, IHS (long) −0,093R;
  - DTOP (short) −0,014R, DBOT (long) −0,053R.

  La ambele familii, partea short iese mai bine. Asta e deriva negativă generală a altcoin-urilor
  2022–2026, nu figura: null-ul B, care are aceeași direcție, o prinde la fel. Diferența pereche e
  nesemnificativă.
- **Ani:** H1 e pozitiv într-un singur an din 7 (2021), H2 în unul din 7 (2021, +0,002R).
- **4h (descriptiv):** aceeași imagine. H1 −0,015R (n=861), H2 −0,024R (n=3.768); real − null +0,02R și
  −0,015R, ambele nesemnificative.
- Puterea a fost bună: MDE 0,05–0,11R pentru H1 și 0,03–0,06R pentru H2. Un edge de mărimea lui M1 s-ar
  fi văzut clar.

## Ce înseamnă
Rezultatul lui Lo–Mamaysky–Wang (conținut informațional în figuri pe acțiunile din 1962–1996) nu se
transferă la perpetuele crypto din 2020–2026, nici ca edge net, nici ca informație brută peste regim.
Împreună cu AT (numere rotunde) și AU (FVG), toate trei „unelte clasice de chart” testate azi sunt
**zero peste null**. M1 rămâne singura regulă de chart care adaugă ceva peste regim.

## Pentru 4 ianuarie
Nimic de păstrat din acest lot.
