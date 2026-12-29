"""Unitatea de raportare a programului de cercetare, de la 29 dec. 2026 (regula lui Mihai):
P&L în BANI pe riscul TOTAL alocat, nu R pe partea umplută.

De ce (lotul AX, PR #113): la o scară de ordine limită, R-ul normalizat la riscul UMPLUT numără o umplere
parțială (care câștigă aproape mereu, prin construcție: ca să atingă stopul trebuie să umple și restul) la
pondere întreagă, deși în bani e o poziție mică. M1 arăta +0,18R și făcea +0,03 în bani; DW3/DCA-1H arătau
+0,10..+0,13R și pierdeau −0,05.

Definiție: scara e dimensionată DINAINTE astfel încât umplerea completă oprită la stop să piardă 1 unitate.
    risc_alocat = Σ_{TOATE nivelurile} w_k · |nivel_k − stop|
    R_bani      = Σ_{umplute} w_k · |p_k − stop| · R_k / risc_alocat
                = R_umplut · risc_umplut / risc_alocat
La o intrare unică (un singur nivel, umplut) R_bani = R. O scară fără nicio umplere nu e tranzacție.
"""


def allocated_risk(levels, stop):
    """levels: iterabil de (pret, pondere) cu TOATE nivelurile scării (umplute sau nu)."""
    r = sum(w * abs(px - stop) for px, w in levels)
    if r <= 0:
        raise ValueError("risc alocat nul: niveluri la stop sau ponderi zero")
    return r


def filled_risk(fills, stop):
    """fills: iterabil de (pret_umplere, pondere)."""
    return sum(w * abs(px - stop) for px, w in fills)


def to_money(r_filled, risk_filled, risk_allocated):
    """R pe partea umplută -> P&L în unități de risc total alocat."""
    return r_filled * risk_filled / risk_allocated
