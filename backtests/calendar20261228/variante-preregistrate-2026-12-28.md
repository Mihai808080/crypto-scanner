# Pre-înregistrare — filtru de calendar pe DCA bază (2026-12-28)

Aprobat de Mihai 2026-12-28. Sursa ideii: videoclipul Trade Travel Chill
„How I Catch the Biggest Crypto Trades Using This Simple Pattern"
(youtu.be/-vrJuGrcYUI): (a) maximul/minimul lunii în primele 12 zile;
(b) lună plină = bottom local, lună nouă = top local, toleranță ±3 zile.

Contor cumulat: 81 → 84 (exact 3 variante). Niciun parametru ajustat după rezultate.

## Baza
DCA-1H (lot 6), aceleași setup-uri OOS (n=1.002, +0,120R, 4,19 R/lună),
aceleași costuri (fee 0,05%/picior, slippage 0,02%/picior, funding),
aceleași fold-uri purge+embargo, CI95 cluster-robust pe zi UTC.
Filtrele se aplică pe declanșatorul MSS (sig_ts, UTC), direcția din setup.
Nu se re-simulează nimic: submulțimi ale trade-urilor bazei.

## Variante (exact 3)
- V1: doar setup-uri cu sig_ts în zilele 1–12 ale lunii (UTC).
- V2: doar setup-uri în fereastra ±3 zile de lună plină dacă long,
  ±3 zile de lună nouă dacă short. Faza lunii: vârstă = ((t − 2000-01-06T18:14Z)
  / 29,530588853 zile) mod 1; lună nouă la vârstă 0, plină la 0,5;
  distanța circulară în zile ≤ 3.
- V3: V1 ∩ V2.

## Baseline de întâmplare (declarat înainte)
- V1 păstrează ~40% din lună (12/30,44); P(maxim SAU minim în fereastră) ≈ 64%
  din pură întâmplare — afirmația din video (~76–80%) e doar modest peste.
- V2: două ferestre de 7 zile pe ciclu de 29,53 zile ≈ 47% din lună acoperită
  (dar direcția taie la ~23,7% per direcție).

## Statistică și verdict
- MDE înainte de cifrele OOS ale variantelor (σ din blocul de antrenare,
  efect țintă 0,15R, α=0,05, putere 0,80 — convenția loturilor).
- Pentru fiecare variantă: n, expectancy R, R/lună (aceeași perioadă OOS),
  CI95 cluster pe zi, p bilateral (H0: media=0), Holm m=3 și cumulat m=84.
- Comparație pereche vs bază pe aceleași setup-uri: diferența de expectancy
  variantă − complement (setup-urile excluse), CI cluster pe zi; plus
  expectancy pe submulțime vs bază întreagă.
- Câștigător DOAR dacă bate baza pe expectancy ȘI pe R/lună după Holm m=3.
  Altfel respins. Niciun lane nou fără decizia lui Mihai.
