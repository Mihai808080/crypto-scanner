# Loturile AY și AZ — piața coreeană (Upbit) ca semnal pentru perpetuele Binance (29 dec. 2026)

**Pe scurt:**
- **AY** (revenirea după listarea pe Upbit) e **SĂRIT fără putere**: 51 de evenimente.
- **AZ** (prima idiosincratică pe Upbit) e **RESPINS**: ambele direcții pierd după costuri și nu bat niciun null.
- **Contor 160 → 162.** Nimic nou pentru 4 ianuarie.

Toate cifrele sunt **în bani**: % din notional, net de comision, slippage și funding real. Fiecare tranzacție
are o singură intrare, toată umplută, fără stop, deci cifrele sunt deja pe riscul total alocat. Null-urile sunt
în aceeași unitate.

## Lot AY — listarea pe piața KRW a Upbit (preînregistrare: `backtests/lotAY_upbit_20261229/`)
- Ideea: short pe perpetua Binance la o oră după deschiderea pieței KRW-XXX pe Upbit, ca să prindă dezumflarea
  „pompei de listare”.
- Cum s-a ajuns la 51 de evenimente: au fost 247 de listări KRW în 2020–2026.
  - 83 nu au perpetuă Binance;
  - 71 aveau perpetua prea nouă;
  - 42 erau sub pragul de lichiditate.
- MDE 72h = **13,8%** (σ 18,5%), față de pragul preînregistrat de 3%. Etapa cu semn **nu s-a rulat**, iar
  contorul nu crește. Aceeași regulă s-a aplicat la loturile K, O, Q, U și AJ.

## Lot AZ — prima idiosincratică pe Upbit (preînregistrare: `backtests/lotAZ_prima_upbit_20261229/`)
- **Semnalul:**
  - Prima unei monede pe Upbit față de Binance, minus mediana pe toate monedele din aceeași zi. Mediana scoate
    cursul KRW/USD și prima comună „kimchi”.
  - Prima se standardizează față de propriile ultime 30 de zile.
  - Praguri: z ≥ 2,5 → **H1 SHORT** (euforie locală); z ≤ −2,5 → **H2 LONG** (panică locală).
  - ZT a fost coborât de la 3 la 2,5 doar pe numărători, conform regulii scrise.
- **Execuția:** intrare la 01:00 UTC, la o oră după închiderea zilei Upbit, pe 188 de monede.
- **Puterea:** MDE 24h = 1,23% (H1) și 1,62% (H2). Testul vede doar efecte de peste această mărime.

| ipoteza | n (zile) | net 24h | IC 95% | p | brut | − null B (regim) | − null C (aceeași mișcare) |
|---|---:|---:|---|---:|---:|---:|---:|
| H1 SHORT după prima mare | 1.030 (719) | **−0,41%** | [−1,01%; +0,20%] | 0,19 | −0,15% | −0,25% (p = 0,42) | −0,21% (p = 0,50) |
| H2 LONG după reducerea mare | 571 (432) | **−0,55%** | [−1,25%; +0,14%] | 0,12 | −0,28% | −0,24% (p = 0,51) | −0,37% (p = 0,35) |

- **Descriptiv la 72h:**
  - H1: −0,32% (p = 0,57);
  - H2: −0,29% (p = 0,72);
  - ambele sunt în interiorul null-urilor.
- **Pe ani**, la H1 24h, 2023, 2025 și 2026 sunt pozitivi, iar 2021, 2022 și 2024 negativi. Nu e un model
  stabil.
- Câștigă 49% (H1) și 41% (H2) din tranzacții. Fără primele 5% cele mai bune evenimente, media e −1,2% și −1,6%.
- **Verdict:** niciun criteriu din cele 6 nu e îndeplinit, pentru niciuna dintre ipoteze. **RESPINS.**
- **Ce înseamnă:** o primă locală mare pe Upbit nu anunță nici revenire, nici continuare utilizabilă pe Binance
  în 24–72h. Brutul de aproape zero arată că prețul global nu „simte” euforia coreeană într-un mod tranzacționabil.
  Un efect sub ~1,2% nu poate fi exclus, dar ar fi oricum la limita costului (0,26%) și a zgomotului.

## Limitări
- Doar piețele Upbit active azi (bias de supraviețuire) și doar perpetuele vii azi.
- Prima e calculată din lumânări zilnice. Prețul Binance e luat la aceeași oră (00:00 UTC), iar intrarea e o oră
  mai târziu, deci nu folosește nimic din viitor.

## Fișiere
- Colectare: `fetch_upbit.py` (ora listării), `fetch_upbit_days.py` (zile Upbit). Cache-ul e în
  `backtests/perp_univ/.cache/upbit/` și nu e comis.
- Motoare: `lotay.py` și `lotaz.py`, cu etapele `mde` și `run`.
- Rezultate: `mde.json` (AY), `mde_ZT3.json`, `mde_ZT2.5.json`, `results_lotAZ_ZT2.5.json`, `run_ZT2.5.log`.
