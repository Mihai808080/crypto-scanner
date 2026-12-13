---
name: pbn-backtest
description: Generează scheletul și ghidează execuția unui backtest de playbook PBN (PB5, PB6, ...) în repo-ul crypto-scanner — cod în backtests/pbN/, teste, raport, etapele mde → oos, PR. Folosește când utilizatorul cere "execută brief-ul PBN", "schelet de backtest", "începe PB5" sau un nou playbook din docs/briefs/.
---

# Schelet backtest PBN

Pornește **doar** dintr-un brief din `docs/briefs/PBN-backtest.md` (+ `docs/playbooks/PBN.md`). Citește întâi
`CLAUDE.md` din rădăcină: regulile de acolo (nimic pe `main`, teste obligatorii, fără look-ahead, parametri SFP
înghețați, comentarii/commit-uri în română, fără secrete) se aplică integral. Referința de implementare
completă este PB4 (`backtests/pb4/`, `tests/test_pb4.py`, `docs/briefs/results/PB4-*`).

## 1. Generează scheletul

```bash
git checkout -b pbN-backtest-<data>      # niciodată pe main
python3 .claude/skills/pbn-backtest/scaffold.py N --title "nume scurt"
```

Creează `backtests/pbN/{__init__,signals,sim,run,report}.py`, `backtests/pbN/README.md`, `tests/test_pbN.py`
și adaugă `.cache/` + `out_dry/` în `.gitignore`. Refuză să suprascrie ceva existent și să genereze PB1–PB4.
Contorul cumulativ de variante implicit e 3·(N−1) — verifică-l cu brief-ul.
Scheletul rulează deja la sec (`--synthetic`) cu zero semnale; testele de infrastructură trec, cele de
detector/sim/anti-look-ahead sunt `skip` cu TODO și **trebuie** activate înainte de PR.

## 2. Completează (caută `TODO` în `backtests/pbN/` și `tests/test_pbN.py`)

- `signals.py` — regulile exacte din brief §3, cauzale, doar bare închise; interpretările alese le scrii în
  docstring **înainte** de rezultate. Reutilizează `features.py`; indicator nou ⇒ test de cauzalitate.
- `sim.py` — porți + motive de suprimare (jurnal orb: orice semnal se loghează, tranzacționat sau nu), entry =
  open-ul barei următoare, TP/time-stop din brief. `resolve_trade` vine din `backtests.pb3.sim` (nemodificat).
- `run.py` — `VARIANTS`: varianta principală + **maxim 2** iterații pre-declarate; `TOTAL_VARIANTS_PROJECT`.
- `report.py` — coloane de jurnal, lanțul de conversie, notele de limitări.
- Teste: scenarii făcute de mână pentru fiecare regulă, rezolvare trade, și **anti-look-ahead** (serie
  trunchiată la T = seria completă pentru i ≤ T−1, cu asertări anti-vacuitate; model: `tests/test_pb4.py`).

## 3. Etapele (ordinea e obligatorie)

```bash
python3 -m unittest discover -s tests                 # toată suita trece
python3 -m backtests.pbN.run --synthetic              # rulare uscată, fără rețea
python3 -m backtests.pbN.run --stage mde              # descarcă date, doar antrenarea -> PBN-mde.json
git add docs/briefs/results/PBN-mde.json && git commit && git push   # ÎNAINTE de cifrele OOS
python3 -m backtests.pbN.run --stage oos              # refuză fără MDE; verifică amprenta + n antrenare
```

- Nu te uita la cifre OOS înainte de commit-ul MDE; nu retuna nimic după ele.
- Verdictul se dă față de porțile din brief (`stats.decide`): ACCEPTAT / RESPINS / SUB-POWERED, fără reformulări.
- Rapoartele spun explicit: proiecția MDE vs n real, CI95 cluster-zi, MDE_R(n), contorul de variante, fapte
  verificate separate de presupuneri, fiecare 403/451 și fallback.

## 4. Livrare

Commit-uri în română, în ordinea: cod+teste → `PBN-mde.json` → raport/jurnal. Apoi PR către `main` (corp în
română: metodă, cifre-cheie, limitări, interpretări, ce are de revizuit Mihai; format în
`docs/briefs/results/README.md`). **Fără merge** — decizia e a lui Mihai. Dacă brief-ul cere un workflow
GitHub Actions, se livrează ca fișier + notă în PR (App-ul nu poate împinge `.github/workflows/`).
