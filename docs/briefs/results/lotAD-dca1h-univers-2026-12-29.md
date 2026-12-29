# Lot AD — DCA-1H și DW3 (lane-urile live) pe universul nevăzut (2026-12-29)

**Contor 123 → 125.** Confirmarea pe seif și sensibilitățile nu au crescut
contorul, pentru că nu sunt variante noi.

**Pre-înregistrare:** `backtests/lotAD_dca1h_20261229/preinregistrare-lotAD.md`,
commit `90927e2`, publicată înainte de rulare.
- **Addendum pentru seif:** `preinregistrare-lotAD-confirmare-B.md`, commit
  `24bb684`. Conține rezultatul de pe A și codul sensibilităților. A fost
  publicat înainte de orice rulare pe seif.
- **Motorul:** cel din `backtests/search`, neschimbat. Ipotezele sunt cele
  înghețate:
  - DCA-1H: `BY_ID_LOT6`, scara 0,5 / 0,618 / 0,786, ponderi 1/2/3;
  - DW3: `BY_ID_LOT8`, aceeași scară, ponderi 1/2/5.
- **Datele:** 1h Binance, context 4h construit din bare 1h complete, funding
  real.
- **Costurile:** maker 0,02%, taker 0,05%. Slippage-ul taker e luat pe benzi
  de lichiditate (0,02 / 0,05 / 0,10 / 0,20%). Lichiditatea minimă la semnal
  e de $10 mil.

## Verdict

- **DW3:** câștigător pe jumătatea A, dar **NECONFIRMAT pe seif**. Media e
  > 0, însă unul din cele patru criterii (coada) pică. Regula din addendum
  spune în acest caz „neconfirmat”.
- **DCA-1H:** pică la coadă și pe A, și pe B. Rezultatul e descriptiv.

| | jumătate | n | brut | net (R) | CI net | p | null (95%) | ani + | fără top 5% | costuri ×2 |
|---|---|---:|---:|---:|---|---:|---|---|---:|---:|
| DW3 | A (320 monede) | 14.524 | +0,180 | **+0,127** | [+0,098; +0,157] | 8e-17 | bate (100%) | 7/7 | **+0,001** | +0,075 |
| DW3 | **B seif (293)** | 12.605 | +0,167 | **+0,116** | [+0,087; +0,145] | 4e-15 | bate (100%) | 7/7 | **−0,009** ✗ | +0,065 |
| DCA-1H | A | 14.526 | +0,151 | +0,100 | [+0,071; +0,129] | 1e-11 | bate (100%) | 7/7 | −0,017 ✗ | +0,049 |
| DCA-1H | B seif | 12.605 | +0,138 | +0,089 | [+0,061; +0,117] | 5e-10 | bate (100%) | 7/7 | −0,027 ✗ | +0,040 |

Pe ambele jumătăți și la ambele variante trec Holm în lot (m=2) și Holm
cumulat (m=125). G = numărul de zile distincte (2.212 pe A, 2.165 pe B).

### Ce s-a confirmat pe seif
Media pozitivă se repetă pe 293 de monede nevăzute, cu aceleași reguli. DW3
dă +0,116R pe B față de +0,127R pe A.
- **Ani:** toți cei 7 sunt pozitivi pe ambele jumătăți. Cel mai slab e 2023
  (+0,05R pe B).
- **Long și short:** câștigă amândouă, și pe A, și pe B. DW3 pe B dă +0,119R
  pe long și +0,113R pe short.
- **Costuri dublate:** rezultatul rămâne pozitiv (+0,065R pe B).
- **Null-ul cu direcție aleatorie:** dă −0,05R, adică cât costurile.
  Rezultatul real e departe de el.

### Ce nu s-a confirmat
Fără cele mai bune 5% din tranzacții, DW3 pe B ajunge la −0,009R. Pe A
trecuse la limită, cu +0,001R.
- **Observație post-hoc, care nu schimbă verdictul:** cele 5% nu sunt câteva
  tranzacții izolate, ci aproximativ 630 de tranzacții câștigătoare mari.
  Pentru o strategie cu TP fix (TP mediu +1,47R, stop −1,08R, TP-ul atins în
  30% din cazuri), criteriul de coadă e structural greu de trecut. Totuși, e
  criteriul pre-înregistrat, același care a fost aplicat la M1. Îl las cum e.

### Ieșiri (DW3 pe B)
| ieșire | n | R mediu |
|---|---:|---:|
| TP | 3.779 (30%) | +1,47 |
| stop | 4.337 (34%) | −1,08 |
| înlocuit de setup nou | 4.457 (35%) | +0,14 |
| invalidare | 32 | −1,04 |

## Sensibilități la presupunerile optimiste ale motorului (fără vot)
Ambele sensibilități au fost definite în addendum înainte de seif:
- **`fill`:** ordinul limită se umple doar dacă prețul trece de nivel cu
  ≥ 0,1%;
- **`bar`:** pe o bară care atinge și TP-ul, și stopul, se ia stopul.

| DW3 | net A | CI A | net B | CI B | fără top 5% (B) |
|---|---:|---|---:|---|---:|
| motorul de bază | +0,127 | [+0,098; +0,157] | +0,116 | [+0,087; +0,145] | −0,009 |
| `fill` | +0,100 | [+0,070; +0,130] | +0,090 | [+0,061; +0,118] | −0,036 |
| `bar` | +0,125 | [+0,095; +0,155] | +0,114 | [+0,085; +0,143] | −0,011 |
| `both` | +0,098 | [+0,068; +0,128] | +0,087 | [+0,059; +0,116] | −0,039 |

| DCA-1H | net A | net B |
|---|---:|---:|
| motorul de bază | +0,100 | +0,089 |
| `fill` | +0,075 | +0,065 |
| `bar` | +0,098 | +0,087 |
| `both` | +0,073 | +0,062 |

- **Umplerea pesimistă** costă cam 0,025R și are cel mai mare efect.
- **Regula TP/stop pe aceeași bară** costă doar 0,002R, pentru că acest caz e
  rar.
- **În scenariul cel mai pesimist (`both`),** DW3 rămâne la +0,087R pe seif,
  cu CI-ul strict pozitiv și p = 3e-9.
- **Coada** pică în toate variantele, cu excepția lui A cu motorul de bază.

## Poziții simultane (descriptiv, fără vot)
O poziție e deschisă de la prima umplere până la ieșire, pe tot universul.
Plafonul înseamnă că o tranzacție nouă se sare dacă sunt deja N deschise.

| DW3 | max. deschise | mediana | p95 | n plafon 10 | R mediu plafon 10 | n plafon 5 | R mediu plafon 5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 63 | 5 | 17 | 12.720 (88%) | +0,126 | 9.368 | +0,123 |
| B seif | 53 | 5 | 16 | 11.340 (90%) | +0,116 | 8.702 | +0,120 |

- **Plafonul de 10 poziții nu strică media.** Rămân 88–90% din tranzacții.
- **Anii:** cu plafon, toți anii rămân pozitivi.
- **Comparație cu M1:** acolo erau până la 169 de poziții simultane. DW3 e
  mult mai ușor de executat.

## Funding-ul ca filtru (descriptiv, fără vot, fără contor)
Mihai a cerut acest filtru „doar descriptiv pe jurnal forward”. Jurnalul e
blocat, pentru că cere cheia lui Mihai, pe care nu o ating. Aici e doar
substitutul: tranzacțiile DW3 din backtest (`funding_desc.py`).
- **Măsura:** ultima rată decontată înainte de semnal, înmulțită cu
  direcția.
- **Grupele** sunt fixate înainte de calcul.

| DW3 | contra (încasează) | normal (0–0,01%) | aglomerat (> 0,01%) |
|---|---:|---:|---:|
| A | +0,128R (52%) | +0,126R (36%) | +0,129R (12%) |
| B seif | +0,117R (52%) | +0,115R (36%) | +0,112R (12%) |

**Funding-ul nu separă nimic.** Un filtru de funding pe DW3 nu ar ajuta.

## Ce înseamnă
1. **DW3 și DCA-1H au medie pozitivă pe monede pe care nu au fost alese.**
   Media vine din aproape 27.000 de tranzacții pe 613 perpetue, cu costuri
   realiste, și rezistă la umplere pesimistă.
2. **Media depinde de tranzacțiile mari câștigătoare.** Fără ele, rezultatul
   e ≈ 0. Pragul pre-înregistrat nu e trecut, deci DW3 **nu e câștigător
   confirmat**.
3. **Pentru 4 ianuarie:**
   - **M1** rămâne singurul confirmat formal (PR #71, seif PR #74);
   - **DW3** intră doar ca informație de discutat: e lane-ul live al lui
     Mihai, are medie pozitivă pe tot universul, dar e neconfirmat la coadă.
   - Nu se pornesc lane-uri.

## Fișiere
În `backtests/lotAD_dca1h_20261229/`:
- `lotad.py` și `run_lot.py` (codul);
- `results_lotAD_{A,B}.json` (rezultatele principale);
- `results_lotAD_{A,B}_sens_{fill,bar,both}.json` (sensibilitățile);
- `concurenta.py` și `concurenta_DW3.json` (pozițiile simultane);
- `funding_desc.py` și `funding_desc_DW3.json` (funding-ul ca filtru);
- jurnalele `run_*.log`.
