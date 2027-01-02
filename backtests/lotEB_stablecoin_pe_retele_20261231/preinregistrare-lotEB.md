# Lot EB — preînregistrare: stablecoin-ul care intră pe fiecare rețea → tokenul rețelei, transversal (31 dec. 2026) — SĂRIT fără putere

Regulile au fost fixate în cod (`loteb.py`, `fetch_chains.py`) înainte de orice calcul cu semn. S-a rulat doar etapa de
putere, fără semn (`mde_EB.json`).

## Verificarea registrului
- BW a folosit oferta totală de stablecoin, CH soldurile burselor, iar DV cota USDC. Fluxul de stablecoin **pe rețele**
  (capital adus într-un ecosistem) e nou.

## Regula
- Sursa e DeFiLlama `stablecoincharts/<rețea>` (peggedUSD circulant, zilnic).
- Potrivirea e mecanică: `v2/chains` dă `tokenSymbol`, iar tokenul trebuie să fie o perpetuă din cache-ul CS. Rezultă 71
  de rețele.
- g = log(S(F−2) / S(F−32)), cu S(F−32) ≥ 5 mil. $. Quintile, cu ≥ 15 rețele la o formare.
- **H1:** quintila de sus → LONG, 72h.

## Etapa MDE (nesemnat)
- Rețelele mari (Solana, Tron, BSC, Avalanche, Arbitrum, OP, Sui, Aptos, Near) au tokenuri „văzute”, excluse din
  universul nevăzut A + B. Rămân rețelele mici. Doar 69 de formări au ≥ 15 rețele (2024–2025): **207 evenimente**.
- σ 72h 12,7%, **MDE 4,30%** (deff 3) și 3,31% (pe clustere), ambele > 2%.
- **Sărit: nu se rulează cu semn și nu se socotește.** Contorul rămâne 302.
