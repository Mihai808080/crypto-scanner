# Preînregistrare — lot FV (31 dec. 2026): hack-urile crypto → short (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotfv.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- Nici „hack", nici „exploit", nici „furt" nu apar în registru. Nu e duplicat.

## Sursă
- DefiLlama, `api.llama.fi/hacks`: listă gratuită cu 1.479 de hack-uri, fiecare cu dată, sumă, rețea și tipul țintei.
- Ziua D este data hack-ului din listă (UTC).
- **Limită cunoscută:** unele hack-uri devin publice abia după data exploatării. Hack-urile mari se află de obicei în aceeași zi.

## Ipoteze (primar 72h, 24h descriptiv, răcire 2 zile pe monedă, iunie 2020 – noiembrie 2026)
- **H1:** hack ≥ 10 mil. USD pe orice rețea → **SHORT** BTCUSDT + ETHUSDT. Canalul: frică și ieșiri din crypto.
- **H2:** hack ≥ 5 mil. USD pe o rețea cu monedă proprie listată pe Binance futures → **SHORT** moneda acelei rețele.
  - Ethereum și Bitcoin sunt excluse: sunt deja în H1.
  - Exemple de rețele: BNB, SOL, ARB, TRX, AVAX, MATIC/POL, OP.
- **Intrare** la D+1 01:00 UTC.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile fără niciun hack ≥ 1 mil. USD (pentru H2: pe rețeaua respectivă), potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = numărul de ipoteze care trec poarta) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FV.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 316 (BTC + ETH) | 158 | 1,76% | 1,32% |
| H2 | 184 (25 de monede; BNB 48, SOL 25, ARB 24) | 122 | 2,80% | 2,02% |

- **H1** trece poarta → contor +1.
- **H2** nu trece poarta (altcoinii sunt prea volatili pentru 184 de evenimente), deci e **sărită, nenumărată**. Rulez doar H1 (m = 1 în lot).
