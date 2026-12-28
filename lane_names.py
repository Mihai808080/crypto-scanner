"""Nume clare pentru lane-urile active, afișate în alertele Telegram.

Cererea lui Mihai (2026-12-27): la primirea alarmei să înțeleagă imediat
ce face fiecare strategie. Codul tehnic rămâne în jurnal/rapoarte și apare
în paranteze lângă numele clar. Doar afișare — nicio regulă schimbată.
"""

LANE_DISPLAY = {
    "DCA1H": ("DCA bază (DCA1H)",
              "Strategia de bază: scară Fibonacci 1h, țintă la extremul piciorului."),
    "DCA1HX": ("DCA 38 monede (DCA1HX)",
               "Aceeași strategie de bază, pe 38 de monede — netestată pe universul extins."),
    "DW3": ("DCA ponderi mari (DW3)",
            "Aceeași scară, ponderi mari 1/2/5 pe niveluri."),
    "DCA1HT": ("DCA trailing (DCA1HT)",
               "Jumătate iese la țintă, restul rămâne cu trailing stop."),
    "DCA1HM": ("DCA lună (DCA1HM)",
               "Aceeași scară de bază, doar ±3 zile de lună plină (long) / lună nouă (short) — RETRAS 2026-12-28, nu s-a replicat pe istoric nevăzut."),
}


def lane_display_name(playbook):
    """Numele clar al lane-ului; coduri necunoscute/retrase rămân ca atare.

    Acceptă și forma „DCA1HX/BTCUSDT" (absolvire per monedă).
    """
    code, sep, rest = str(playbook).partition("/")
    name = LANE_DISPLAY.get(code, (code, ""))[0]
    return f"{name}{sep}{rest}" if sep else name


def lane_description(playbook):
    """Linia scurtă „ce face strategia"; gol pentru lane-uri fără nume clar."""
    return LANE_DISPLAY.get(str(playbook).partition("/")[0], ("", ""))[1]


def lane_desc_line(playbook):
    """Linia ℹ️ pentru mesaj, sau None dacă lane-ul nu are nume clar."""
    desc = lane_description(playbook)
    return f"ℹ️ {desc}" if desc else None
