# Rezultate — lane DW3 exploratoriu (brief `docs/briefs/DW3-lane.md`)

Data: 16 decembrie 2026. Branch `claude/lucid-wozniak-u0xnge`, peste main
326c784 (după merge-ul PR #44). Livrare de cod, fără număr de performanță:
lane-ul începe măsurarea forward la deploy.

## Ce s-a implementat

- `playbooks.py`: `DW3_SYMBOLS = list(DCA_SYMBOLS)` (12 core),
  `DW3_WEIGHTS = (1, 2, 5)`, `DW3_LADDER_LEVELS`, `DW3_PARAMS` (= `DCA_PARAMS`
  + `ladder_levels`, identic cu DW3 din registrul lotului 8).
  `dca_signal_from_event(..., weights=None)`: ponderile înlocuiesc doar
  greutățile scării, pe aceleași prețuri; `None` = comportament neschimbat.
- `v2_scan.py`: `_scan_dca_lane(..., weights=None)` generalizat (detectorul
  nu e rescris); `_scan_dw3` = același lane cu `playbook="DW3"`, prefix de
  stare `dw3`, ponderi 1/2/5. Comutatoare `V2_DW3`, `V2_DW3_SYMBOLS`,
  `V2_DW3_ALERTS`, `V2_DW3_CHARTS` (implicit pornite). Alerta de armare DW3
  are eticheta din brief; alertele de ieșire DW3 trec prin bucla de
  rezolvare ca DCA1H/DCA1HX; linia de log a buclei listează DW3.
- Etichetele nivelurilor (mesaj + grafic) se citesc din ponderile rândului
  (`chart.dca_level_names`): DCA1H/DCA1HX dau exact textul vechi
  („E1 · 0,5 (1u)" …), DW3 dă 1u/2u/5u. Ieșirea: „din {Σ ponderi}u" — 6u
  pentru DCA1H/DCA1HX (neschimbat), 8u pentru DW3.
- `journal2.py`: `DCA_PLAYBOOKS = ("DCA1H", "DCA1HX", "DW3")` în dispatch-ul
  resolverului (bare 1h + context 4h, `resolve_dca_row` stateless, ponderile
  din `context.ladder`); `default_state` cu `dw3_seen/retry/status/alerted`.
- `docs/briefs/CRYPTO-INTEL-SYNC.md`: intrarea lane-ului DW3 (reguli,
  etichetă, porți, avertismentul că DW3 și DCA1H nu sunt dovezi independente).

## Decizie de interpretare (confirmată de Muse, 2026-12-16)

Brief-ul spune „singura diferență: ponderile în R". În codul live, poarta
de stop/cost (`stop_too_tight`, `cost_gate`) se calculează pe prețul mediu
ponderat al scării. Am păstrat-o pe media ponderată **1/2/5** pentru DW3 —
fidel regulii testate în lotul 8 (motorul SEARCH estimează intrarea pentru
porți tot pe media ponderată a scării declarate). Consecință posibilă: rar,
un setup nesuprimat în DCA1H poate fi suprimat (`cost_gate`) în DW3, pentru
că media 1/2/5 e mai aproape de stop. În backtest diferența a fost de 1
tranzacție din 250 (antrenare lot 8: DW3 249 vs DCA-1H 250). Pe cele 30 de
zile reale de mai jos: 0 suprimări în oricare lane, deci 0 diferențe.
**Decizie (Muse, 2026-12-16):** poarta de stop/cost rămâne pe media 1/2/5,
exact ca în lotul 8 — lane-ul testează forward regula câștigătoare, nu o
variantă netestată; suprimarea rară (1 din 250 în backtest) face parte din
regula testată. Alternativa (poarta pe media 1/2/3) e respinsă.

## Verificări

| Verificare | Rezultat |
|---|---|
| Regresie la octet DCA1H/DCA1HX (rând, rezolvare, mesaje armare/umplere/ieșire/status, etichete grafic) față de ieșirile codului de pe main 326c784 (`tests/data/dca_golden.json`) | identic |
| Paritate cu builderul de backtest: scara din `mss_retrace(DW3_PARAMS)` = semnalul cu ponderi suprascrise (prețuri, ponderi, stop, TP) | identic |
| R DW3 calculat de mână (scară LONG, E1+E2 marketable la 96,8, E3 maker la 93,994, TP 110,5) | +2,730089R = resolverul (DCA1H pe același setup: +2,510662R) |
| Paritate armări 30 de zile, **date reale**, 12 monede core, bucla de producție simulată orar (bare închise trunchiate la fiecare scanare), `docs/search/dw3-parity-30d.json` | 52 = 52 setup-uri, 0 doar-într-un-lane, 0 nepotriviri (direcție, stop, TP, prețuri scară, suprimări), 52 = 52 alerte de armare; R diferă doar pe cele 15 scări cu umplere la E3 (din 32 umplute) |
| Paritate armări 30 de zile, serii sintetice offline (test unitar) | aceleași setup-uri, 0 nepotriviri |
| Rulare uscată `v2_scan.py` (1 iterație, fără credențiale, jurnal local) | `DW3=12`, era la deploy (seen = ultima bară), 0 rânduri |
| Suita completă `python3 -m unittest discover -s tests` | 520 teste OK (20 noi în `tests/test_dw3_lane.py`) |

Fereastra reală: 2026-11-16 10:00 → 2026-12-16 10:00 UTC (ms 1794823200000 →
1797415200000), sursa data-api.binance.vision (spot). R-urile din JSON sunt
pe hârtie, pe o fereastră scurtă, cu setup-uri comune ambelor lane-uri — nu
sunt dovadă de performanță și nu au fost agregate.

## Ce nu s-a făcut (conform brief-ului)

- Fără sizing, fără atingerea parametrilor înghețați, fără modificarea
  lane-urilor PB6/PB6X/DCA1H/DCA1HX (dovedit prin testele de regresie).
- Fără pornire de workflow și fără merge: după merge, Mihai decide când
  pornește rularea v2. Workflow-ul `v2-scan.yml` nu are nevoie de modificări
  (comutatoarele DW3 sunt implicit pornite; starea `dw3_*` se adaugă singură
  la încărcarea stării existente).
- Raportările de la n=30 / n=50 și comparația forward DW3 vs DCA1H la n=50
  rămân pentru lane-ul forward.
