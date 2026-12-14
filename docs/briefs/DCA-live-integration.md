# Brief — integrare live DCA1H (scara DCA Fibonacci pe 1h) în lane-ul exploratoriu

**Data:** 14 decembrie 2026 · **Decizie:** Mihai a aprobat integrarea DCA-1H în lane-ul exploratoriu, cu alerte și grafice, după verdictul lotului 6.

## De ce

DCA-1H e primul câștigător al programului SEARCH (lotul 6): +0,120R net OOS (CI95 [0,030; 0,211], n=1002, brut +0,173R, toate fold-urile pozitive, Holm m=3 trecut; sensibilitatea cumulativă m=72 respinge — declarat). Regula programului: câștigătorul intră DOAR în lane exploratoriu (sizing 0); capitalul real cere confirmare forward (n≥50 + P(edge>0)≥0,90), pauză la P<0,6 (n≥30).

## Reguli înghețate (identice cu backtestul lotului 6)

- Univers: cele 12 monede din backtest (BTC, ETH, SOL, DOGE, XRP, ADA, LINK, AVAX, DOT, NEAR, ARB, LTC — USDT), date perp via data2 (MEXC, fallback înregistrat).
- Picior 4h: pivot low confirmat (k=3) → pivot high confirmat (k=3), înălțime ≥1,0×ATR14(4h) la confirmare; cunoscut la închiderea barei 4h de confirmare.
- Armare: retragerea 1h atinge 0,786. MSS 1h: primul close peste ultimul pivot high confirmat (k=2) format după minimul retragerii (oglindă short).
- Scară: limit 0,5 (1u), 0,618 (2u), 0,786 (3u); umplere pe trecere strictă (marketable dacă open-ul e dincolo). Fără expirare: valabilă până la TP, stop, invalidare sau înlocuire.
- Stop comun: originea piciorului ∓ 0,1×ATR14(1h). TP comun: extremul piciorului. Fără time-stop.
- Ieșiri (ordine conservatoare pe bară): TP (fără umpleri noi pe bara TP); umplerile barei înaintea stopului; STOP; INVALID (close dincolo de origine → ieșire la open-ul următor); SUPERSEDED (eveniment nou al builderului → închidere la close-ul barei-cap, după umpleri/stop).
- Porți jurnal: cost_gate (cost_R maker >0,25 pe geometria medie ponderată), stop_too_tight (sl_pct <0,15%), position_open (o scară cu umpleri deschisă pe simbol; înlocuirea nu e suprimată — convenția `i < open_until` din backtest). Rândurile suprimate se jurnalizează cu motiv (jurnal orb).
- Costuri în R: maker la umpleri/TP, taker+slippage la stop; funding real per umplere (formula journal2), ponderat pe risc: R = Σ w·risc·R / Σ w·risc.
- Detectorul live folosește ACELAȘI builder ca backtestul (`backtests.search.signals.mss_retrace`, parametri DCA-1H din registru) — paritate prin construcție; resolverul reia determinist umplerile din bare.

## Jurnal și măsurare

- Rânduri v2 `playbook=DCA1H`, band exploratory, sizing 0. Era începe la deploy, fără backfill. Catch-up max 48 de bare 1h.
- Posterior separat (measure.py); porți: promovare n≥50 + P≥0,90 + expectancy>0 → decizia lui Mihai; pauză P<0,6 la n≥30 (jurnalul continuă).
- Ritmul așteptat: ~35 trade-uri/lună → n=50 în ~6 săptămâni. Raport la n=30 și n=50.

## Alerte (informative, etichetate exploratoriu)

1. **Armat** (la MSS): nivelurile E1/E2/E3 cu prețuri și unități, SL, TP, statistica forward.
2. **Umplere** (per nivel): preț, unități umplute, preț mediu curent.
3. **Ieșire**: motiv, R pe hârtie, preț mediu → ieșire, statistica actualizată.
4. **Status**: tranziții pauză/candidat.
- Fiecare alertă cu grafic 1h (picior, niveluri, umpleri, SL/TP) când e posibil; eșecul graficului nu blochează alerta text.
- Blackout de știri: alertele de armare se amână; umplerile/ieșirile pleacă imediat. Dedupe după trimitere reușită; armările mai vechi de 8h se sar.
- Comutatoare: `V2_DCA`, `V2_DCA_ALERTS`, `V2_DCA_CHARTS`, `V2_DCA_SYMBOLS` (implicit pornite).

## Teste obligatorii

Paritate detector live↔backtest pe fixture; resolver (umpleri, TP fără umplere pe bara TP, stop după umplere pe aceeași bară, INVALID, SUPERSEDED, NO_FILL, R ponderat, funding); jurnalizare (suprimate logate, sizing 0); position_open (înlocuirea nu suprimă); alerte (dedupe, etichete, amânare blackout); suita completă verde; v1 neatins.
