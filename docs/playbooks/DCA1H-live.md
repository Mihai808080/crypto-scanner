# DCA1H — scara DCA Fibonacci pe 1h (lane exploratoriu, live)

Câștigătorul SEARCH lotului 6 (+0,120R OOS, n=1002) rulat forward pe hârtie: jurnal orb v2, sizing 0, alerte informative cu grafice. Promovarea la capital real cere n≥50 + P(edge>0)≥0,90 și decizia lui Mihai; pauză la P<0,6 (n≥30).

Regulile înghețate și designul de integrare: `docs/briefs/DCA-live-integration.md`. Rezultatele backtestului: `docs/briefs/results/SEARCH-lot6-results.md`.

## Alerte

- **Armat** la MSS 1h: E1 (0,5 · 1u), E2 (0,618 · 2u), E3 (0,786 · 3u) cu prețuri, SL dincolo de origine, TP la extremul piciorului 4h.
- **Umplere** la fiecare nivel atins: preț mediu curent și unități umplute.
- **Ieșire** la TP/STOP/INVALID/SUPERSEDED: R pe hârtie (ponderat pe risc, net de costuri și funding).
- Toate etichetate „DCA1H EXPLORATORIU — câștigător backtest, neconfirmat forward (sizing 0)".
