# Preînregistrare — lot FR (31 dec. 2026): tonul știrilor despre bitcoin (GDELT) → BTC/ETH (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotfr.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- **Nou.** Nicio ipoteză nu folosește tonul sau sentimentul din textul știrilor.
- Sentimentul din piață a fost testat altfel:
  - F&G = duplicat de RSI;
  - EE = poziționarea conturilor Binance.
- Volumul de știri **nu** se testează aici: e același concept ca BY (atenția pe Wikipedia ≥ p90 → short, respins). Ar fi duplicat.

## Date
- GDELT DOC 2.0 API, gratuit: `query=bitcoin`, `mode=timelinetone`, rezoluție zilnică.
- Pentru fiecare zi UTC D, tonul mediu al articolelor din presa mondială care menționează „bitcoin” (2018 → 2026).
- Desezonalizare: procentila tonului din ziua D față de cele 90 de zile anterioare (minimum 60).

## Ipoteze (BTCUSDT + ETHUSDT, intrare D+1 01:00 UTC, primar 72h, 24h descriptiv, răcire 1 zi)
- **H1:** ton ≤ p10 (știri foarte negative) → **LONG**: contrarian, frica din presă e deja în preț.
- **H2:** ton ≥ p90 (știri foarte pozitive) → **SHORT**.
- Perioada: iunie 2020 – noiembrie 2026. Costuri: comision, slippage și funding real.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = 2) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FR.json`)
- Date: 3.239 de zile de ton (2018 – dec. 2026), descărcate încet din cauza limitei GDELT (429). 2024 și 2025 au venit pe jumătăți de an.
- Lipsesc 14 goluri mici în seria GDELT; cel mai mare e 14 iunie – 2 iulie 2025, o pană a GDELT.

| Ipoteză | Evenimente (BTC + ETH) | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 576 | 288 | 1,49% | 1,14% |
| H2 | 570 | 285 | 1,19% | 0,90% |

Ambele trec poarta → contor +2.
