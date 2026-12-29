# Pre-înregistrare — Lot AH: divergență de oscilator la extrem de lichiditate, pe 4h (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn și înainte de a citi
rezultatele lotului AG.** S-au calculat doar numărul de evenimente și dispersia
fără semn (`mde.json`). **Contor 132 → 134.**

## Sursa și raționamentul
Regulile (3) și (4) din transcrierile Jayson Casper (lista lui Mihai):
„divergență oscilator la nivel HTF” și „divergență RSI la extreme de
lichiditate”.
- **Ce susține teoria:** când prețul străpunge un extrem vechi, dar impulsul
  (oscilatorul) e mai slab decât la extremul vechi, străpungerea e epuizată.
  Prețul se întoarce.
- **Raționamentul economic:** stopurile de dincolo de extrem sunt luate cu un
  efort tot mai mic. Lichiditatea e absorbită de partea opusă.
- **Proxy declarat:** Market Cipher B e proprietar. Folosesc RSI(14) Wilder pe
  închiderile 4h.

## Definiții (jumătatea A, 1h Binance → 4h complete, până la 2026-12-01)
- **Extremul de lichiditate:** bara 4h *i* străpunge minimul (sau maximul)
  celor 30 de bare 4h anterioare (5 zile). Extremul vechi e cel stabilit la
  bara *k*.
- **Divergența regulată:**
  - la străpungerea minimului, RSI[*i*] > RSI[*k*] → long;
  - la străpungerea maximului, RSI[*i*] < RSI[*k*] → short.
- **AH1:** doar străpungere + divergență.
- **AH2:** AH1, plus bara *i* închide înapoi dincolo de nivelul vechi. Asta
  înseamnă respingere la nivel, ca un SFP.
- **Intrarea** e la open-ul barei 4h următoare, cu ieșire fixă după 24h.
- **Pauza:** aceeași monedă și direcție nu mai dau semnal timp de 24h după un
  eveniment.
- **Costuri și funding:** cele din `evkit`. Lichiditatea minimă e de $10 mil.

## Puterea (înainte de rezultate)
| | n | zile G | σ 24h | MDE lot m=2 (ICC 0,2) | MDE cumulat m=134 (ICC 0,2) | cost |
|---|---:|---:|---:|---:|---:|---:|
| AH1 | 31.176 | 2.300 | 8,3% | 0,27% | 0,39% | 0,27% |
| AH2 | 26.264 | 2.262 | 8,0% | 0,27% | 0,38% | 0,27% |

- **Puterea e la limită:** MDE ≈ costul.
- **Ce poate vedea testul:** un efect tranzacționabil (brut ≥ 0,3–0,5%) e la
  pragul de detecție. Un efect mai mic nu poate fi văzut și oricum n-ar fi
  tranzacționabil.

## Suprapunerea cu ce s-a testat
- **Studiul SFP din iulie 2026:** 12 monede, unde avantajul a apărut doar pe
  DOGE. AH2 seamănă cu un SFP, dar e pe un univers nou, de 320 de monede
  nevăzute, și are filtrul de divergență.
- **M1 / DCA:** nu se suprapun. Acelea intră pe retragere după ruperea
  structurii, nu pe epuizare la extrem.

## Criteriile
Aceleași patru, toate obligatorii:
1. Holm m=2 cu media > 0;
2. bate ≥ 95% din null-ul cu direcție aleatorie;
3. > 0 în ≥ 2/3 din ani;
4. > 0 fără top 5%.

Se raportează și Holm cumulat, cu m=134. Un câștigător se confirmă o singură
dată pe seiful B. Semnul opus nu se adoptă după rezultat.

**Descriptiv (fără vot):**
- brutul;
- long vs. short;
- RSI extrem (< 35 la long, > 65 la short);
- doar monedele lichide (≥ $50 mil).
