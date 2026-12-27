# M1 / MM / M2 (MSS 8h) — verificare 2026-12-24 (reproductibilitate)

`backtest_m1_mm_m2.py` — verificarea independentă a strategiilor M1/MM/M2
primite de la Mihai pe 24 decembrie 2026. Rezultat: PF 1,32 / 1,29 / 1,21
față de 1,63 / 1,64 / 1,55 declarat; context only, fără sizing/alerte.
Interpretările declarate sunt în docstring-ul scriptului și confirmate în
`docs/briefs/CRYPTO-INTEL-SYNC.md` (intrarea 2026-12-27).

## Cum se rulează

```
python3 backtests/m1mm2/backtest_m1_mm_m2.py
```

Date: lumânări 1h Binance spot (12 monede, 2020–2026-12-24), descărcate
public fără cheie API și cache-uite în `backtests/m1mm2/data/` (creat la
prima rulare, nu e în repo). Funding exclus. Dependență: `requests`.
