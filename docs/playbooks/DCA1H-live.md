# DCA1H — scara DCA Fibonacci pe 1h (lane exploratoriu, live)

Câștigătorul SEARCH lotului 6 (+0,120R OOS, n=1002) rulat forward pe hârtie: jurnal orb v2, sizing 0, alerte informative cu grafice. Promovarea la capital real cere n≥50 + P(edge>0)≥0,90 și decizia lui Mihai; pauză la P<0,6 (n≥30).

Regulile înghețate și designul de integrare: `docs/briefs/DCA-live-integration.md`. Rezultatele backtestului: `docs/briefs/results/SEARCH-lot6-results.md`.

## Alerte

- **Armat** la MSS 1h: E1 (0,5 · 1u), E2 (0,618 · 2u), E3 (0,786 · 3u) cu prețuri, SL dincolo de origine, TP la extremul piciorului 4h.
- **Umplere** la fiecare nivel atins: preț mediu curent și unități umplute.
- **Ieșire** la TP/STOP/INVALID/SUPERSEDED: R pe hârtie (ponderat pe risc, net de costuri și funding).
- Toate etichetate „DCA1H EXPLORATORIU — câștigător backtest, neconfirmat forward (sizing 0)".

## DCA1HX — lane-ul extins (38 de monede)

La cererea lui Mihai (15 decembrie 2026: „Vreau să fie aceleași monede ca pe
alertele PB"), scara DCA rulează și pe universul extins PB6X (38 de monede
lichide, `playbooks.DCA1HX_SYMBOLS` = `PB6X_SYMBOLS`), ca lane separat
**DCA1HX**:

- Aceleași reguli înghețate ca DCA1H (detector, porți, resolver, alerte cu
  grafice), dar rânduri `playbook=DCA1HX`, posterior separat și stare
  `dcax_*` proprie — verdictul DCA1H pe cele 12 monede de bază rămâne curat.
- **Onestitate:** scara a fost testată în backtest doar pe cele 12 monede de
  bază. Pe universul extins e netestată; alertele spun asta explicit
  („NETESTATĂ pe acest univers") și sizing-ul rămâne 0.
- **Absolvire per monedă:** n≥30 + P(edge>0)≥0,90 + expectancy>0 → raport
  unic pe Telegram; promovarea monedei cere decizia lui Mihai.
- Comutatoare: `V2_DCAX` (implicit 1), `V2_DCAX_SYMBOLS`, `V2_DCAX_ALERTS`,
  `V2_DCAX_CHARTS`. Era începe la deploy, fără backfill.
- Porțile lane-ului: promovare n≥50 + P≥0,90; pauză P<0,6 la n≥30.
