# Lot DM — preînregistrare: momentumul intraday (prima jumătate de oră → ultima), perpetue lichide (31 dec. 2026)

**Unitatea:** bani, % din notional pe tranzacție, net de comision 2 × 0,05% și slippage după lichiditate (evkit). Funding:
nu există decontare în fereastra de tranzacționare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- AR (ORB) a cumpărat spargerea intervalului de deschidere și a ținut până la ieșirea din tranzacție.
- DF a comparat noaptea cu ziua (tug of war), CLV și ziua săptămânii, iar CU pump-ul orar.
- Nimic n-a testat ipoteza Gao–Han–Li–Zhou (2018): semnul primei jumătăți de oră a sesiunii prezice **ultima jumătate de
  oră**. Mecanismul propus e acoperirea gamma și traderii care amână informația până la închidere.
- DM e nou și se socotește (3 ipoteze).

## Regula (fără privire în viitor)
- Date: bare de 5 minute Binance USDT-M din cache (323 de monede, dec. 2021 – nov. 2026). Se cer zile complete pe ambele
  ferestre și o lichiditate mediană pe 30 de zile ≥ 10 mil. USDT/zi.
- **H1:** semnul r(00:00 → 00:30 UTC) → poziție în același sens **23:30 → 24:00 UTC**.
- **H2:** semnul r(00:00 → 23:30 UTC) → poziție în același sens 23:30 → 24:00 UTC.
- **H3:** sesiunea New York, doar luni–vineri, cu ora de vară a SUA: semnul r(09:30 → 10:00 ET) → poziție
  **15:30 → 16:00 ET**.
- Intrarea e la open-ul primei bare de 5 minute a ferestrei, ieșirea la close-ul ultimei bare. Zilele cu semnal exact 0 se
  sar.

## Null-uri, criterii, contor
- **Null B:** 100 de zile aleatoare ale aceleiași monede, din același an, același sens, aceeași fereastră. Separă semnalul
  de tendința medie a ferestrei.
- **Null C:** 20 de zile ale aceleiași monede, din același an, cu |semnal| în treimea de jos, același sens.
- Câștigător = toate cele 6 criterii din program (Holm m = 3, peste null B 95%, diferență față de B și C p < 0,05, 2/3 din
  ani pozitivi, pozitiv fără primele 5%).
- Holm cumulat pe **320** (contorul e 279 înainte de DM). Clusterele sunt zilele.

## Poarta de putere (fixată înainte de calcul)
- Ținerea durează doar 30 de minute, deci poarta de 2% a orizonturilor de 72h nu are sens aici.
- Poarta: **MDE ≤ 0,05% pe tranzacție**, în ambele variante (deff 3 și pe clustere-zile).

## Etapa MDE (nesemnat), înainte de rularea cu semn
| Ipoteza | tranzacții | monede | zile | σ 30 min | MDE deff 3 | MDE clustere | cost mediu | decizie |
|---|---|---|---|---|---|---|---|---|
| H1 prima ½ h UTC → ultima ½ h | 121.437 | 291 | 1.795 | 0,80% | 0,013% | 0,036% | 0,27% | **rulează** |
| H2 ziua până la 23:30 → ultima ½ h | 123.331 | 292 | 1.795 | 0,80% | 0,013% | 0,036% | 0,27% | **rulează** |
| H3 New York prima ½ h → ultima ½ h | 85.546 | 283 | 1.281 | 0,91% | 0,017% | **0,054%** | 0,27% | **sărită** (> 0,05%) |

- Rulează H1 și H2, cu Holm în lot tot pe m = 3. Contorul urcă de la 279 la 281, deci peste 280. Holm cumulat se face pe
  M_CUM = 320, cum s-a fixat dinainte.
- Datele încep în 2022: decembrie 2021 nu are cele 20 de zile anterioare de lichiditate.
