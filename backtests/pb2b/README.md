# Backtest PB2b — PB2 înghețat pe 12 simboluri × 36 de luni

Brief: `docs/briefs/PB2b-backtest.md`. Rezultate: `docs/briefs/results/PB2b-backtest-results.md`.

## Rulare (o singură comandă per etapă)

```bash
# 1) descarcă datele (cache), simulează DOAR antrenarea (datele OOS sunt tăiate mecanic),
#    scrie PB2b-mde.json (σ, n necesar, proiecție OOS) — de comis ÎNAINTE de cifrele OOS
python3 -m backtests.pb2b.run --stage mde
# 2) OOS + raport + jurnal de semnale (refuză fără PB2b-mde.json; verifică amprenta datelor
#    și reproducerea n de antrenare)
python3 -m backtests.pb2b.run --stage oos
# rulare uscată fără rețea:
python3 -m backtests.pb2b.run --synthetic
```

Etapa `oos` citește `end_ms` din `PB2b-mde.json` (perioadă identică). Cache în
`backtests/pb2b/.cache/` (ignorat de git).

## Ce s-a schimbat față de PB2 (doar acestea)

- **Univers:** 12 simboluri (aceleași ca PB3–PB6) în loc de 4.
- **Perioadă:** 36 de luni până la data rulării (PB2: ~6 luni cu funding real).
- **Etapa MDE:** forma PB3–PB6 (`PB2b-mde.json` cu proiecție de eșantion, amprentă, verificare de reproducere).
- **Funding:** convenția PB3–PB6 (real unde istoricul MEXC acoperă intrarea, altfel estimat și marcat) — aplicată prin
  parametrul opțional `funding_fn` din `backtests/pb2/sim.py` (implicit: comportamentul PB2). Detectorul
  (`backtests/pb2/signals.py`) și regulile de ieșire/poartă sunt neatinse.

Date: reutilizează `backtests.pb3.data` (mirror Binance spot cu taker-buy real, fallback MEXC kline cu `tb=None`).
