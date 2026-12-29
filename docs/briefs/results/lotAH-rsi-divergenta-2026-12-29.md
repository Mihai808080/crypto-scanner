# Lot AH — divergență RSI la extrem de lichiditate, 4h (regulile 3/4 Casper) + trierea temelor Casper (2026-12-29)

**Contor 132 → 134.**

**Pre-înregistrare:** `backtests/lotAH_rsidiv_20261229/preinregistrare-lotAH.md`,
commit `badc685`.
- A fost publicată înainte de rulare și înainte de citirea lotului AG.
- Rezultatele brute sunt în `results_lotAH_A.json`.
- **Proxy declarat:** RSI(14) Wilder, în locul Market Cipher B (proprietar).

## Verdict: RESPINS (AH1 și AH2)

| | n | brut | net | CI net (G zile) | p | bate null-ul | ani + | fără top 5% | costuri ×2 |
|---|---:|---:|---:|---|---:|---|---|---:|---:|
| AH1 străpungere + divergență | 31.176 | +0,01% (p=0,92) | −0,26% | [−0,53%; +0,02%] (2.300) | 0,07 | nu (63%) | 1/7 | −1,14% | −0,53% |
| AH2 + închidere înapoi (respingere) | 26.264 | +0,04% (p=0,75) | −0,23% | [−0,48%; +0,03%] (2.262) | 0,08 | nu (81%) | 1/7 | −1,10% | −0,50% |

- **Divergența de impuls la un extrem nou nu prezice întoarcerea.** Brutul e
  zero, iar rezultatul e în mijlocul null-ului cu direcție aleatorie.
- **Nici combinațiile nu ajută:**
  - respingerea la nivel (închiderea înapoi, ca un SFP): +0,04% brut;
  - RSI extrem (< 35 / > 65): −0,30% net;
  - monedele lichide: −0,03% net.
- **Ani:** doar 2021 e pozitiv.

## Trierea temelor Casper (cele două mesaje ale lui Mihai)
**Testate în loturile de azi:**

| Temă | Lot | Rezultat |
|---|---|---|
| (1) Naked POC daily/weekly, reacție la prima atingere (+ magnet) | AF (PR #96) | RESPINS: reacția daily e reală, brut +0,19%, dar sub costul de 0,27%; magnetul nu există |
| (2) Reclaim VAL/VAH cu țintă POC | AG (PR #97) | RESPINS: POC atins în 74% din cazuri, dar brutul e +0,02% |
| (3)/(4) Divergență de oscilator / RSI la nivel HTF sau extrem de lichiditate | AH (acest PR) | RESPINS: brut ≈ 0 |

**Sărite, cu motivul:**

| Temă | De ce se sare |
|---|---|
| (5) Structură + retragere Fib 0,618–0,786 | E chiar **M1**: rupere de structură, apoi retragere în zona 0,5–0,786. M1 e confirmat pe seif (PR #71, #74). Mai e și DCA-1H/DW3 (lotul AD, PR #95). Un lot nou ar re-testa același lucru. |
| Flip S/R cu retest pe 4h | Tot structura M1/DCA: nivelul rupt, apoi retest. Breakout-ul cu retest pe daily a fost testat în lotul H (#78), neconcludent și picat la coadă. |
| Divergență CVD la extreme / CVD + OI absorbție la retrace | Lotul G (#77): absorbție flux taker contra prețului, RESPINS. Lotul AA (#91): OI în creștere pe 5m, semn opus. Lotul S (#90): OI în scădere + mișcare, respins. Pe Binance nu există istoric CVD tick ieftin; proxy-ul (volum taker din klines) a fost deja folosit în G. |
| (6) Nivel „sticking point” neatins | Nu are o definiție obiectivă separată. Ca idee, e același lucru cu naked POC-ul (nivel de acceptare încă neatins), testat în AF: reacția e sub cost. |
| (7) Management parțial ≥ 2R + break-even + runner pe DCA/DW3 | La DW3, TP-ul mediu e +1,47R, deci un parțial la ≥ 2R aproape nu s-ar declanșa. Variantele de ieșire pe DCA (trailing, flip la TP) au fost testate pe 26–27 dec. (PR #55, #57): trailing nedistinct, flip mai slab. Seiful B e consumat pentru DW3 de lotul AD, deci o variantă nouă de ieșire nu mai poate fi confirmată pe istoric, doar pe forward. |

**Lecția comună a temelor Casper:** reacțiile la nivelurile de volum (POC, VA)
există ca tendință, cu o rată mare de atingere și un brut mic pozitiv. Toate
sunt însă sub costul unei intrări taker. Nimic din curs nu trece testul pe 320
de monede nevăzute.

## Ce rămâne pentru 4 ianuarie
- **M1** (PR #71, confirmat pe seif în PR #74);
- **DW3** doar ca informație (lotul AD, PR #95): pozitiv pe seif, neconfirmat
  la coadă.
