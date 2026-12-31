# Lot GZ — preînregistrare: gap-ul de deschidere la Tokyo și Frankfurt → BTC contra gap-ului, 4h (idee proprie, 31 dec. 2026)

## De ce
GX a găsit, în afara ipotezei preînregistrate, că BTC merge **contra** gap-ului SPY în primele 4h ale sesiunii SUA. GY a
arătat că SPY însuși nu face asta. Dacă tiparul e general („BTC inversează gap-ul bursei care tocmai se deschide”), ar
trebui să apară și la celelalte două deschideri mari. Dacă apare doar la New York, e un fenomen al sesiunii SUA.

**Direcția e fixată din GX, înainte de a vedea datele Tokyo/Frankfurt: FADE.** Gap > 0 → SHORT BTC; gap < 0 → LONG.

Registrul: nimic despre Nikkei sau DAX. FP (KOSPI, șocuri zilnice → crypto 24h, respins) e alt semnal: mișcări mari
de închidere, nu gap-ul de deschidere la 4h.

## Regula
- Date: Yahoo zilnic `^N225` și `^GDAXI` (open, close). BTC: perpetua Binance pe 5m, ca în GX (ian. 2020 – nov. 2026).
- gap(D) = open(D) / close(D−1) − 1. Zilele cu open = close anterior exact (date lipsă la Yahoo) se scot.
- **H1 Tokyo:** deschiderea la 9:00 JST = 00:00 UTC. Intrarea e la 00:05 UTC, ieșirea la 04:05 UTC.
- **H2 Frankfurt:** deschiderea Xetra la 9:00, ora Berlinului (07:00 UTC vara, 08:00 UTC iarna). Intrarea e la +5 minute,
  ieșirea la +4h.
- Cost: 0,14% dus-întors + funding real (evkit), bani pe risc total.

## Null-uri și criteriu (ca GX)
- Null A: permutarea direcțiilor între zile (200), media reală peste percentila 95.
- Null C: același fade, dar pe mișcarea lui BTC însuși, de la închiderea bursei din ziua precedentă până la deschidere
  (BTC a urcat peste noapte → SHORT). Arată dacă gap-ul bursei aduce ceva peste propria inversare a lui BTC. Diferența
  pereche trebuie să fie > 0, cu p < 0,05.
- Câștigător = Holm pe 2 respins cu medie netă > 0, peste null A p95, peste null C, ≥ 2/3 ani pozitivi, fără top 5% > 0.
- Holm cumulat M_CUM = 500.

## Poarta (fixată ACUM)
MDE (deff 3, lot, m = 2) ≤ **0,40%** pe 4h, ca la GV și GX. Dacă o ipoteză nu trece, nu rulează și nu se numără.

## Dacă iese
Ar fi tot în eșantion (2020–2026, aceleași zile ca GX). Ar arăta că tiparul nu e doar la New York, dar nu e o
confirmare pe perioadă nevăzută. Confirmarea propriu-zisă e GX2 (2015–2019).

## MDE (31 dec. 2026): ambele trec
H1 Nikkei: 1.674 de zile, σ 4h 1,32%, MDE **0,17%**. H2 DAX: 1.747 de zile (o zi fără open scoasă), σ 1,31%, MDE **0,17%**.
Contor: 421 → **423**.

## Rezultat: **RESPINS**, ambele
| Ipoteză | Net 4h | p | Brut | Permutări | − null C (p) | Ani pozitivi |
|---|---|---|---|---|---|---|
| H1 Tokyo, fade | −0,17% | 7·10⁻⁸ | −0,03% | pct 0,16 | −0,03% (0,34) | 0 din 7 |
| H2 Frankfurt, fade | −0,20% | 2·10⁻¹⁰ | −0,06% | pct 0,01 | −0,04% (0,32) | 0 din 7 |

- La Tokyo și la Frankfurt, BTC **nu** merge contra gap-ului. Brut e aproape zero (Frankfurt chiar ușor în sensul
  gap-ului), deci costul face totul negativ.
- **Ce înseamnă pentru GX:** inversarea e specifică deschiderii din New York; nu e un tipar general „BTC inversează
  orice gap de bursă”. Asta nu o confirmă și nici n-o infirmă; confirmarea rămâne GX2 (2015–2019).
