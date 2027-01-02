# Preînregistrare — lot GS (31 dec. 2026): turn-of-month pe BTC/ETH (ideea #3 a lui Mihai)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `fetch_bitstamp.py`, `lotgs.py`, `run_gs.py`.

## Verificare în registru
- **Ideea #1, gap-ul CME** = lotul **DW** (respins: se umple în ~2/3 din cazuri, dar pierde în bani). Duplicat, sărit, nenumărat.
- **Ideea #2, expirarea Deribit** = lotul **DO** (respins; 83 de expirări, MDE 1,5–1,9%). Varianta „pin vs vineri obișnuite” e aceeași fereastră, cu și mai puțină putere. Duplicat, sărit, nenumărat.
- **Ideea #3, turn-of-month:** pe crypto nu a fost testată.
  - „Efectul lunar” din 28 dec. era faza Lunii.
  - Filtrul „zile 1–12” era un filtru pe DCA, nu fluxul de la trecerea de lună.
  - GM-H3 a fost pe QQQ. **Nou → se numără.**

## Design
- **Date:** Bitstamp zilnic, BTC/USD (aug. 2011 – dec. 2026) și ETH/USD (aug. 2017 – dec. 2026), zile UTC, fără goluri.
- **Fereastra TOM:** ultimele 2 zile ale lunii + primele 3 ale lunii următoare. Long de la open-ul penultimei zile până la open-ul zilei 4.
- **Control explicit, pe aceeași lună:** zilele obișnuite (ziua 4 … antepenultima), randament mediu zilnic × 5.
- **Ipoteza:** TOM net − control > 0. Cost 0,14% pe eveniment.
- **Ipoteze:** H1 BTC, H2 ETH. Poarta: MDE ≤ 2% (m = 2).
- **Criterii de câștigător (toate):**
  - p ≤ 0,05 și medie > 0;
  - peste percentila 95 a null-ului: 1.000 × ferestre de 5 zile la întâmplare în aceeași lună, în afara TOM;
  - ≥ 2/3 dintre ani pozitivi;
  - fără cele mai bune 2 luni încă pozitiv;
  - ambele jumătăți pozitive.
- Holm cumulat cu M_CUM = 500.

## MDE (`mde_GS.json`)
| | Luni | rms | MDE | Decizie |
|---|---|---|---|---|
| H1 BTC | 183 | 8,7% | **1,98%** | rulează, contor +1 |
| H2 ETH | 111 | 9,8% | 2,87% | **sărit**, nenumărat |
