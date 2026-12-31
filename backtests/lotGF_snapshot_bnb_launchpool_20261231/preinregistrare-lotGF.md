# Preînregistrare — lot GF (31 dec. 2026): snapshot de airdrop anunțat public → long înainte, short după (idee de la Mihai)

Cod: `lotgf.py` (motorul `sig2`). Nu există rulare cu semn: ideea nu trece testul de putere.

## Verificare în registru
- Airdrop/snapshot/Launchpool nu apar în registru (FJ = guvernanță Snapshot, altceva). Nu e duplicat.

## Operaționalizare (fixată înainte de MDE)
- Singura sursă gratuită și completă de snapshot-uri anunțate dinainte: programele Binance unde deținerea/blocarea de **BNB** într-o perioadă anunțată dă dreptul la tokenul nou (Launchpool, Megadrop, Launchpad cu sold mediu BNB). HODLer Airdrops sunt excluse (snapshot retroactiv, anunțat după).
- Sursa: Binance CMS, catalogul 48 (2.326 de anunțuri, 2017–2026): 79 de zile cu anunțuri „Introducing … on Binance Launchpool/Megadrop" și „Introducing the … Token Sale on Binance Launchpad" (octombrie 2020 – martie 2026).
- **H1:** LONG BNBUSDT la D+1 00:00 UTC după anunț, 72h. **H2:** SHORT BNB după sfârșitul perioadei de snapshot. H2 are cel mult același număr de evenimente, pe același instrument și orizont, deci MDE-ul lui nu poate fi mai mic. Nu l-am construit separat.

## MDE (`mde_GF.json`)
- H1: **76 de evenimente**, σ 72h = 8,1%, **MDE 72h (deff 3) = 4,93%**, pe clustere 2,85%.
- **H1 și H2 sărite fără putere, nenumărate.**
