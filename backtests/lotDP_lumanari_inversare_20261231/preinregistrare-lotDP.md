# Lot DP — preînregistrare: lumânări japoneze de inversare pe grafic zilnic (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- AV a testat figurile mari (cap-umeri, dublu vârf / fund), AT numerele rotunde, iar CY squeeze-ul.
- Nicio lumânare japoneză (engulfing, hammer, shooting star) n-a fost testată. DP e nou și se socotește (4 ipoteze).

## Regula (fără privire în viitor)
- Lumânarea zilei D = 00:00 → 24:00 UTC, construită din barele orare ale perpetuei: o = open 00:00, h / l = extremele
  celor 24 de bare, c = open-ul de a doua zi la 00:00.
- Universul e A ∪ seif, mar. 2020 – nov. 2026, cu lichiditatea din evkit.
- Trendul anterior: **T = close(D − 1) / open(D − 5) − 1**. Coborâre: T ≤ −5%. Urcare: T ≥ +5%.
- **H1 bullish engulfing** (D−1 roșie, D verde, o_D ≤ c_(D−1), c_D ≥ o_(D−1), corp D > corp D−1) în coborâre → **LONG**.
- **H2 bearish engulfing** (oglinda lui H1) în urcare → **SHORT**.
- **H3 hammer** (umbra de jos ≥ 2 × corpul, umbra de sus ≤ 10% din interval) în coborâre → **LONG**.
- **H4 shooting star** (oglinda lui H3) în urcare → **SHORT**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**; 24h e descriptiv. Pauză de 3 zile pe monedă și ipoteză.

## Null-uri, criterii, contor, putere
- **Null B:** 100 de zile aleatoare ale monedei, din același an, la > 14 zile, de aceeași parte a EMA200, același sens.
- **Null C:** până la 20 de zile ale monedei din același an, cu **același trend anterior** (T ≤ −5% sau T ≥ +5%), dar
  **fără tipar**. Separă lumânarea de simpla revenire după o mișcare de 5 zile.
- Câștigător = toate 6 (Holm m = 4). Holm cumulat pe 320 (contorul e 285 înainte de DP). Clusterele sunt zilele.
- **Poarta:** MDE 72h ≤ 2% în ambele variante (deff 3 și pe clustere-zile).

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | evenimente | zile | σ 72h | MDE deff 3 | MDE clustere | decizie |
|---|---|---|---|---|---|---|
| H1 bullish engulfing → long | 11.729 | 1.399 | 12,8% | 0,68% | 1,17% | **rulează** |
| H2 bearish engulfing → short | 11.157 | 1.541 | 14,3% | 0,79% | 1,15% | **rulează** |
| H3 hammer → long | 2.824 | 530 | 10,9% | 1,18% | 1,72% | **rulează** |
| H4 shooting star → short | 1.928 | 803 | 15,2% | 1,998% | 1,90% | **rulează** (la limită) |

- Toate patru trec poarta, deci rulează cu semn (Holm m = 4). Contorul urcă de la 285 la 289.
- Notă tehnică: în `mde_DP.json`, cheia `mde_24_clustere` conține MDE-ul pe clustere la **72h**. Numele e moștenit din
  DH; valoarea e corectă.
