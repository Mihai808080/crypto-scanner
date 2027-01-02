# Preînregistrare — lot FL (31 dec. 2026): release-urile GitHub → LONG (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Codul: `fetch_rel.py` (date) și `lotfl.py` (test, motorul `sig2` din lotul DU).

## Verificare în registru
- Nou: niciun lot nu a folosit lansările de versiuni, upgrade-urile sau hard fork-urile.
- Lotul FI (activitatea de commit-uri) e altă variabilă: intensitatea muncii, nu evenimentul de lansare.

## Date
- Harta monedă → repo e cea din lotul FI (CoinGecko → GitHub), fixată înainte de orice randament.
- Un singur simbol per repo: primul alfabetic. Exemple de repo-uri cu două simboluri: LUNA/LUNC, NEO, VET/VTHO.
- Release-urile vin din `GET /repos/{o}/{r}/releases` (GitHub API, prin `gh api` local).
- Se folosesc doar release-urile ne-draft și ne-prerelease. Ziua D = data `published_at` (UTC).
- Prețurile: klines orare Binance pentru perpetue, net de comision, slippage (după lichiditate) și funding real. Minimum 10 mil. USD volum zilnic median.

## Ipoteze (LONG, intrare D+1 la 00:00 UTC, orizont primar 72h, 24h descriptiv)
- **H1:** release care deschide o linie nouă X.Y, adică o versiune major sau minor peste maximul anterior al repo-ului. Primul release din istoric nu contează.
- **H2:** orice release stabil.
- Răcire: 3 zile per monedă. Perioada: iunie 2020 – noiembrie 2026.

## Testare
- **Null B:** zile aleatoare ale aceleiași monede, din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile fără release, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = 2) și cumulat (M_CUM = 400).
- **Câștigător:** toate cele 6 criterii ale motorului (Holm în lot, bate null B 95%, diferențele față de null B și null C cu p < 0,05, 2/3 din ani pozitivi, pozitiv și fără top 5%).
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE
Etapa MDE a rulat fără semn (`lotfl.py mde`, `mde_FL.json`). Au fost descărcate 17.977 de release-uri din 356 de repo-uri.
- **H1:** 84 de monede, 816 evenimente, 640 de zile-cluster; MDE 72h (deff 3) = **1,81%**; pe clustere 1,19%.
- **H2:** 108 monede, 2.373 de evenimente, 1.255 de zile-cluster; MDE 72h (deff 3) = **1,18%**; pe clustere 0,90%.
- Ambele trec poarta de 2% → contor 364 → 366. Urmează rularea cu semn, fără nicio altă schimbare.
