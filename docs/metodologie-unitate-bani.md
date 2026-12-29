# Unitatea de raportare: bani pe riscul total alocat (de la 29 dec. 2026)

**Regula lui Mihai, 29 dec. 2026:** toate rezultatele de strategie se raportează **în bani reali, pe riscul
total alocat**, nu în R pe partea umplută. Formula corectată se folosește peste tot în motoarele de test.

## Definiția
Scara de ordine limită e dimensionată **dinainte**, astfel încât o umplere completă, oprită la stop, să piardă
exact 1 unitate.

    risc_alocat = Σ pe TOATE nivelurile  w_k · |nivel_k − stop|
    R_bani      = Σ pe nivelurile umplute w_k · |p_k − stop| · R_k  /  risc_alocat

- La o intrare unică, R_bani = R. Nimic nu se schimbă pentru strategiile cu un singur ordin.
- Funcțiile sunt în `backtests/money.py`. Testele sunt în `tests/test_money_units.py`.

## De ce
Vechea unitate (R normalizat la riscul **umplut**) numără o umplere parțială la pondere întreagă. O
umplere parțială câștigă aproape mereu prin construcție: ca să atingă stopul, prețul ar trebui să umple
și restul nivelurilor. În bani, însă, e o poziție mică. Lotul AX (PR #113) a măsurat efectul:

| strategie | R pe partea umplută (cum s-a raportat) | în bani, pe riscul alocat |
|---|---:|---:|
| M1 (A + seif) | +0,183 | **+0,031** (p = 0,51) |
| DW3, A / seif | +0,127 / +0,116 | **−0,047 / −0,056** |
| DCA-1H, A / seif | +0,100 / +0,089 | **−0,046 / −0,055** |

## Ce s-a schimbat în cod
- **`backtests/search/engine.py`, `resolve_ladder`** (scările DCA: DCA-1H, DW3, DCAX…): `r_gross`,
  `fee_r`, `slip_r`, `funding_r` și `r_net` sunt acum în bani pe riscul alocat. Câmpuri noi:
  - `risk_filled_share` (riscul umplut / riscul alocat);
  - `r_net_filled` și `r_gross_filled` (vechea unitate, doar pentru comparație).
- **`backtests/m1mm2/backtest_m1_mm_m2.py`, `close_trade`** (M1/MM/M2): `R` e acum în bani. `R_filled`
  păstrează vechea unitate.
- **`backtests/exits20261226/backtest_trailing.py`, `combine`** și **`backtest_flip.py`**: aceeași
  unitate, pe toată scara.
- **Neatins:** `journal2.py`, jurnalul lane-urilor live, rămâne cum e până decide Mihai. Din motor,
  `journal2` folosește doar `entry_fill`, nu `resolve_ladder`, deci lane-urile live nu se schimbă.

## Rapoartele vechi
Rapoartele de dinainte de 29 dec. 2026 cu intrări în trepte (loturile A, Z, AO, AQ, AS pentru M1; AD, AP
pentru DW3/DCA-1H; registrul SEARCH pentru scările DCA) au cifrele în vechea unitate. Nu le-am rescris.
Cifrele corecte, în bani, sunt în lotul AX. Null-urile cu o singură intrare (null B din AO și AP) erau
deja în bani; comparația corectă e cu R_bani.
