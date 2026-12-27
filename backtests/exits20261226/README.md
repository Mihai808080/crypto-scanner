# Variante de ieșire DCA-1H — 2026-12-26 (reproductibilitate)

Scripturile și pre-înregistrările testelor din 26 decembrie 2026, pe aceleași
1.002 setup-uri OOS ca DCA-1H (lot 6). Rapoarte:
`docs/briefs/results/trailing-stop-2026-12-26.md` și
`docs/briefs/results/flip-tp-2026-12-26.md`.

- `variante-preregistrate-2026-12-26.md` — regulile A/B, scrise înainte de rulare.
- `backtest_trailing.py` — A: jumătate la țintă + trailing 1×ATR pe rest
  (+0,130R corectat 2026-12-27, 4,53 R/lună → lane DCA1HT; inițial +0,141R/4,92, greșit); B: trailing de la intrare, fără țintă
  (+0,078R, 2,70 R/lună, respins).
- `varianta-preregistrata-2026-12-26.md` — regula flip, scrisă înainte de rulare.
- `backtest_flip.py` — flip la TP (+0,090R corectat 2026-12-27, pierde față de bază → lane DCA1HF RETRAS; inițial +0,154R/5,36, greșit).

## Cum se rulează

Din rădăcina repo-ului (scripturile își găsesc singure repo-ul, cale relativă):

```
python3 backtests/exits20261226/backtest_trailing.py
python3 backtests/exits20261226/backtest_flip.py
```

Date necesare: cache-ul lotului 6 din `backtests/search/.cache` (setup-urile
OOS și barele/funding-ul asociate). Fără cache, scripturile nu reproduc
cifrele — cache-ul nu e în repo. Nicio cheie API nu e necesară.
