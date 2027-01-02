# Lot DX — preînregistrare: prețul nominal mic („unit bias”), transversal (31 dec. 2026, idee proprie)

Regulile au fost fixate în cod (`lotdx.py`, copia mecanicii DQ / CS) înainte de orice rulare cu semn. S-a rulat doar etapa de
putere, fără semn (`mde_DX.json`). Pe lângă ea s-a verificat, tot fără randamente, compoziția decilei.

**Unitatea:** bani, % din notional, net de comision, slippage și funding real (cache-ul CS), o singură intrare. Null-urile
sunt în aceeași unitate.

## Verificarea registrului
- Niciun lot nu a folosit prețul unitar ca semnal. Căutare: „nominal”, „unit bias”, „preț mic”, „penny” — zero
  rezultate.
- Caracteristicile transversale testate până acum sunt mărimea tranzacției (BH), iliciditatea și asimetria (CS), IVOL
  (CC), beta (CD), George–Hwang (DB), vârsta și volumul (DE), frog-in-pan (DG), MAX (DJ), întârzierea (DN) și riscul de
  ordin superior (DQ). Niciuna nu e prețul unitar. DX e nou și se socotește (1 ipoteză).

## Mecanismul invocat
„Unit bias”: retailul preferă monedele cu preț unitar mic („pot avea un milion de monede”). E echivalentul acțiunilor
penny, care în literatură au randamente viitoare mai slabe (cerere de loterie, supraevaluare). Monedele cele mai ieftine
ar trebui deci să **rămână în urmă** în zilele următoare.

## Date
- Cache-ul CS: 613 perpetue din universul A + B, formări la 3 zile, aceleași randamente nete ca în CS/DQ.
- Prețul P(F) e deschiderea barei de 1h de la F a perpetuei, **împărțită la multiplicatorul din simbol** (`1000X`,
  `1000000X`, `1MX`). Așa se obține prețul unitar pe care îl vede retailul pe spot: de exemplu, 1000SHIB / 1000 = prețul
  SHIB.
- Simbolurile al căror nume începe cu cifre (`1INCH`, `0G`, `2Z`, `42`, `4`) nu sunt multiplicatori și nu se împart.

## Regula
- La fiecare formare F (≥ 50 de monede): decilele după log P(F).
- **H1:** decila cea mai ieftină → **SHORT**. Intrarea e la F 01:00, **ieșirea după 72h (primar)**; 24h și 168h sunt
  descriptive. E aceeași mecanică ca în DQ.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de formări aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200.
- **Null C (decilele 5–6):** aceeași formare, monedele cu preț mediu, același sens.
- Câștigător = toate cele 6 criterii (Holm m = 1). Holm cumulat pe 320 (contorul e 298 înainte de DX).

## Poarta de putere
MDE 72h ≤ 2% (deff 3 și pe clustere-formări), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 613 monede, 704 formări, **8.774 de evenimente**.
- Pe ani: 2021: 1.056, 2022: 1.319, 2023: 1.458, 2024: 2.062, 2025: 2.075, 2026: 804.
- σ 72h 14,3%, **MDE 0,74%** (deff 3) și **1,02%** (pe clustere-formări). Trece, deci **rulează**. Contorul urcă de la
  298 la 299.
- Compoziția decilei (fără randamente): cele mai dese sunt 1000SHIB, RSR, STMX, REEF, 1000BONK, LINA, HOT, 1000LUNC,
  DENT și 1000FLOKI. Prețul unitar e între 8·10⁻¹⁰ și 0,35 $, cu mediana 0,0029 $.
