# Lot V — mișcări împinse de levier vs. de spot (2026-12-28)

**Contor 111 → 113.**

**Pre-înregistrare:** `backtests/lotV_spot_perp_20261228/preinregistrare-lotV.md`,
publicată în commit `f74eb92`, înainte de rulare.
- Rezultatele brute sunt în `results_lotV_A.json`.

## Verdict: RESPINS (V1 și V2)

| | n | brut | net | CI net (zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| V1 levier → contra | 13.242 | +0,18% (p=0,07) | **−0,10%** | [−0,29%; +0,10%] (G=2.187) | 0,33 | da (99%) | 3/7 | −1,02% | −0,38% |
| V2 spot → în direcție | 22.890 | −0,14% (p=0,08) | **−0,42%** | [−0,58%; −0,26%] (G=2.310) | < 0,0001 | nu (0%) | 1/7 | −1,41% | −0,69% |

- **V1:** după o oră mare împinsă de levier, prețul revine puțin (+0,18% brut în
  24h), dar sub costul de 0,28%. E aceeași mărime ca la lotul J (cascade văzute
  în open interest).
- **V2:** mișcările purtate de spot **nu** continuă: urmarea lor pierde
  −0,14% brut, adică și ele revin ușor.
- **Lecția comună cu loturile J și L:** după orice oră mare pe altcoin-uri
  prețul revine cu ~0,1–0,2% în 24h, indiferent de cine a împins mișcarea.
  Revenirea e reală, dar mai mică decât costul unei tranzacții (~0,27%).

**Concluzie:** compoziția volumului (perpetuu vs. spot) nu separă mișcările
care continuă de cele care revin. Nu se păstrează.

## Lot U — revenirea mișcărilor mari din weekend pe altcoin-uri: sare peste (fără putere)
Nerulat; contorul nu crește. Regula pregătită: mișcare vineri 22:00 → duminică
22:00 UTC ≥ 2σ (σ zilnic × √2) → contra, ieșire după 24h / 72h.
- Cu pragul inițial: **955** evenimente în 220 de weekenduri, MDE 1,5–2,0% pe
  24h.
- Relaxat doar după numărul de evenimente: la 1,5σ, MDE 1,2–1,5%; la 1σ
  (3.494 de evenimente), MDE ~0,94%.
- Mișcările de weekend sunt de piață (toate monedele împreună), deci numărul
  efectiv de evenimente e cel al weekendurilor (~320), prea mic. Testul nu
  poate decide.
