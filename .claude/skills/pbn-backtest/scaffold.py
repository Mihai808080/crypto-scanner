#!/usr/bin/env python3
"""Generează scheletul unui backtest PBN din șabloanele derivate din PB4.

  python3 .claude/skills/pbn-backtest/scaffold.py 5 --title "nume scurt al playbook-ului"

Creează backtests/pb5/{__init__,signals,sim,run,report}.py + README.md, tests/test_pb5.py și adaugă
cache-ul/out_dry în .gitignore. Refuză să suprascrie ceva existent. Nu atinge PB2/PB3/PB4, modulele v2 sau SFP.
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, "templates")
DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

# (șablon, destinație relativă la rădăcina repo-ului)
FILES = [("signals.py.tmpl", "backtests/{pb}/signals.py"), ("sim.py.tmpl", "backtests/{pb}/sim.py"),
         ("run.py.tmpl", "backtests/{pb}/run.py"), ("report.py.tmpl", "backtests/{pb}/report.py"),
         ("README.md.tmpl", "backtests/{pb}/README.md"), ("test_pbn.py.tmpl", "tests/test_{pb}.py")]


def render(text, n, title, total):
    return (text.replace("@PB@", f"PB{n}").replace("@pb@", f"pb{n}")
            .replace("@TITLE@", title).replace("@TOTAL@", str(total)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("n", type=int, help="numărul playbook-ului (ex. 5 pentru PB5)")
    ap.add_argument("--title", default="TODO titlu playbook")
    ap.add_argument("--root", default=DEFAULT_ROOT, help="rădăcina repo-ului (implicit: cea curentă)")
    ap.add_argument("--total-variants", type=int, help="contor cumulativ de variante (implicit 3·(N−1))")
    a = ap.parse_args(argv)
    if a.n < 5:
        sys.exit("REFUZ: PB1–PB4 există deja; scheletul e pentru PB5 și următoarele.")
    pb = f"pb{a.n}"
    total = a.total_variants or 3 * (a.n - 1)
    targets = [(t, os.path.join(a.root, d.format(pb=pb))) for t, d in FILES]
    targets.append((None, os.path.join(a.root, "backtests", pb, "__init__.py")))
    existing = [p for _, p in targets if os.path.exists(p)]
    if existing:
        sys.exit("REFUZ: există deja: " + ", ".join(os.path.relpath(p, a.root) for p in existing))
    for tmpl, path in targets:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if tmpl is None:
            body = f'"""Backtest PB{a.n} — {a.title} (brief: docs/briefs/PB{a.n}-backtest.md)."""\n'
        else:
            with open(os.path.join(TEMPLATES, tmpl), encoding="utf-8") as f:
                body = render(f.read(), a.n, a.title, total)
        with open(path, "w", encoding="utf-8") as f:
            f.write(body)
        print("creat:", os.path.relpath(path, a.root))
    gi = os.path.join(a.root, ".gitignore")
    need = [f"backtests/{pb}/.cache/", f"backtests/{pb}/out_dry/"]
    cur = open(gi).read() if os.path.exists(gi) else ""
    add = [x for x in need if x not in cur.splitlines()]
    if add:
        with open(gi, "a") as f:
            f.write(("" if cur.endswith("\n") or not cur else "\n") + "\n".join(add) + "\n")
        print("actualizat: .gitignore")
    brief = os.path.join(a.root, "docs", "briefs", f"PB{a.n}-backtest.md")
    if not os.path.exists(brief):
        print(f"ATENȚIE: lipsește docs/briefs/PB{a.n}-backtest.md — lucrul pornește dintr-un brief (CLAUDE.md).")
    print(f"Următorii pași: completează TODO-urile din backtests/{pb}/ și tests/test_{pb}.py, apoi vezi SKILL.md.")


if __name__ == "__main__":
    main()
