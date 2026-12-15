# Brief — DCA1HX: lane extins pentru scara DCA

Decizie: Mihai, 15 decembrie 2026 — „Vreau să fie aceleași monede ca pe
alertele PB", cu lane separat aprobat (aceeași soluție ca PB6X).

- Univers: cele 38 de monede lichide PB6X (metodologia în
  `playbooks.PB6X_SYMBOLS`); cele 12 de bază rămân exclusiv în DCA1H.
- Reguli: identice cu DCA1H (lotul 6 înghețat) — detector, porți de jurnal
  (cost_gate/stop_too_tight/position_open), resolver cu replay, alerte
  armat/umplere/ieșire/status cu grafice 1h, sizing 0.
- Măsurare separată: rânduri `playbook=DCA1HX`, posterior propriu, stare
  `dcax_*`; absolvire per monedă la n≥30 + P(edge>0)≥0,90 (raport unic,
  promovarea = decizia lui Mihai); porți lane n≥50 + P≥0,90, pauză P<0,6
  la n≥30.
- Etichetare onestă: „NETESTATĂ pe acest univers" în fiecare alertă de
  armare — backtestul DCA-1H acoperă doar cele 12 monede de bază.
- Era începe la deploy, fără backfill. Comutatoare `V2_DCAX*`.
