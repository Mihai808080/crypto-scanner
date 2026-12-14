# PB6 live — lane exploratoriu v2

Data: 14 decembrie 2026. Stare: în integrare (brief
`docs/briefs/PB6-live-integration.md`).

PB6 (Donchian 20/10 pe 4h + filtru EMA200, stop 2×ATR) a fost
formal RESPINS în backtest (CI95 [−0,030; +0,394] atinge zero),
dar e cel mai puternic candidat testat (+0,182R, n=1441). La
decizia lui Mihai din 14 decembrie 2026, PB6 repornește în
lane-ul exploratoriu: jurnal forward v2, **sizing 0, fără
alerte**, promovare doar pe dovadă forward (n ≥ 50,
P(edge>0) ≥ 0,90, expectancy > 0 → decizia lui Mihai pentru
sizing confirmatoriu ≤ 0,5%). Pauză la P(edge>0) < 0,6 după
n ≥ 30.

Regulile sunt înghețate identic cu backtestul PB6
(`docs/playbooks/PB6.md`); orice schimbare de reguli = ipoteză
nouă, brief nou.
