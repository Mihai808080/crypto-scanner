"""Teste pe jurnal sintetic pentru raportul săptămânal (P1a A7).

Verifică: bucket-uri [60,75)/[75,85)/[85,∞), R pe simbol (doar n≥5,
top/bottom), sesiune derivată din ora UTC a barTs (bună 08–22 UTC),
direcție, cost drag + nota explicită de funding neînregistrat în v1,
secțiunea de suprimări (absentă în jurnalul v1 / din fișier opțional),
nerezolvate pe vechime și deduplicarea pe id.

Rulare: python3 -m unittest discover -s tests -v
"""

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis import weekly_review as wr

NOW = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
NOW_MS = int(NOW.timestamp() * 1000)
DAY = 86_400_000


def _ts(days_ago=0, hour=12):
    dt = NOW.replace(hour=hour) - __import__("datetime").timedelta(days=days_ago)
    return int(dt.timestamp() * 1000)


def _row(sym, score, r, days_ago=1, hour=12, direction=1, cost=0.05, rid=None):
    bar = _ts(days_ago, hour)
    return {"id": rid or f"{sym}-{bar}-conf-{score}-{r}", "sym": sym, "strat": "conf",
            "barTs": bar, "scoreAdj": score, "rMultiple": r, "costR": cost,
            "dir": direction}


def _journal():
    rows = []
    # AAAUSDT: 6 rezolvate, bucket 85+, R mediu +1.0 (top)
    for i in range(6):
        rows.append(_row("AAAUSDT", 90.0, 1.0, days_ago=1 + i, rid=f"aaa-{i}"))
    # BBBUSDT: 5 rezolvate, bucket 60-74, R mediu -0.5 (bottom), SHORT, sesiune slabă (02 UTC)
    for i in range(5):
        rows.append(_row("BBBUSDT", 65.0, -0.5, days_ago=1 + i, hour=2,
                         direction=-1, cost=0.10, rid=f"bbb-{i}"))
    # CCCUSDT: 4 rezolvate (sub n≥5 → exclus din clasamentul pe simbol), bucket 75-84
    for i in range(4):
        rows.append(_row("CCCUSDT", 80.0, 2.0, days_ago=1 + i, rid=f"ccc-{i}"))
    # Duplicat pe id (livrare at-least-once) — trebuie eliminat, păstrat primul.
    rows.append(dict(rows[0]))
    # Alt strat — ignorat.
    rows.append({"id": "alt-1", "sym": "AAAUSDT", "strat": "sweep",
                 "barTs": _ts(1), "scoreAdj": 90.0, "rMultiple": 9.0})
    # Nerezolvate pe vechimi diferite.
    rows.append({"id": "u-0", "sym": "AAAUSDT", "strat": "conf", "barTs": _ts(0, 11), "scoreAdj": 80.0})
    rows.append({"id": "u-3", "sym": "AAAUSDT", "strat": "conf", "barTs": _ts(3), "scoreAdj": 80.0})
    rows.append({"id": "u-10", "sym": "AAAUSDT", "strat": "conf", "barTs": _ts(10), "scoreAdj": 80.0})
    rows.append({"id": "u-40", "sym": "AAAUSDT", "strat": "conf", "barTs": _ts(40), "scoreAdj": 80.0})
    return rows


class TestWeeklyPrepare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prep = wr.prepare(_journal(), now_ms=NOW_MS)

    def test_dedupe_and_filtering(self):
        self.assertEqual(self.prep["duplicates_removed"], 1)
        self.assertEqual(len(self.prep["resolved"]), 15)
        self.assertEqual(len(self.prep["unresolved"]), 4)

    def test_bucket_stats(self):
        by_bucket = wr.group_stats(self.prep["resolved"], lambda d: d["bucket"])
        self.assertEqual(by_bucket["85+"]["n"], 6)
        self.assertAlmostEqual(by_bucket["85+"]["mean_r"], 1.0)
        self.assertEqual(by_bucket["60-74"]["n"], 5)
        self.assertAlmostEqual(by_bucket["60-74"]["mean_r"], -0.5)
        self.assertEqual(by_bucket["75-84"]["n"], 4)
        self.assertAlmostEqual(by_bucket["75-84"]["mean_r"], 2.0)

    def test_symbol_ranking_min_n(self):
        top, bottom = wr.symbol_ranking(self.prep["resolved"])
        syms_top = [s for s, _ in top]
        self.assertIn("AAAUSDT", syms_top)
        self.assertNotIn("CCCUSDT", syms_top)   # n=4 < 5
        self.assertEqual(bottom[0][0], "BBBUSDT")

    def test_session_derivation(self):
        self.assertEqual(wr.session_of(_ts(1, 12)), "bună (08–22 UTC)")
        self.assertEqual(wr.session_of(_ts(1, 2)), "slabă (22–08 UTC)")
        by_session = wr.group_stats(self.prep["resolved"], lambda d: d["session"])
        self.assertEqual(by_session["slabă (22–08 UTC)"]["n"], 5)
        self.assertEqual(by_session["bună (08–22 UTC)"]["n"], 10)

    def test_direction_and_cost_drag(self):
        by_dir = wr.group_stats(self.prep["resolved"], lambda d: d["dir"])
        self.assertEqual(by_dir[-1]["n"], 5)
        self.assertEqual(by_dir[1]["n"], 10)
        cd = wr.cost_drag(self.prep["resolved"])
        self.assertAlmostEqual(cd["per_bucket"]["60-74"]["mean_cost_r"], 0.10)
        self.assertAlmostEqual(cd["per_bucket"]["85+"]["mean_cost_r"], 0.05)
        self.assertAlmostEqual(cd["net_r_total"], 6 * 1.0 + 5 * -0.5 + 4 * 2.0)

    def test_unresolved_by_age(self):
        ages = wr.unresolved_by_age(self.prep["unresolved"], NOW_MS)
        self.assertEqual(ages, {"<1d": 1, "1-7d": 1, "7-30d": 1, ">30d": 1})


class TestWeeklyReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prep = wr.prepare(_journal(), now_ms=NOW_MS)
        cls.report = wr.render_report(cls.prep)

    def test_sections_present(self):
        for needle in ("Raport săptămânal", "R pe bucket-uri de scor",
                       "R pe simbol", "Top 10", "Bottom 10",
                       "R pe sesiune", "is_good_session_at",
                       "R pe direcție", "LONG", "SHORT",
                       "Cost drag", "Nerezolvate pe vechime"):
            self.assertIn(needle, self.report)

    def test_funding_not_recorded_note(self):
        self.assertIn("funding: neînregistrat în v1", self.report)

    def test_suppressions_absent_note(self):
        self.assertIn("nu înregistrează suprimările", self.report)
        self.assertIn("--suppressions", self.report)

    def test_suppressions_from_file_rendered(self):
        supp = {"blackout": 3, "cost": 5, "dedupe": 2}
        report = wr.render_report(self.prep, suppressions=supp)
        self.assertIn("| blackout | 3 |", report)
        self.assertIn("| cost | 5 |", report)

    def test_load_suppressions_forms(self):
        with tempfile.TemporaryDirectory() as td:
            p1 = os.path.join(td, "s1.json")
            json.dump({"blackout": 3}, open(p1, "w"))
            self.assertEqual(wr.load_suppressions(p1), {"blackout": 3})
            p2 = os.path.join(td, "s2.json")
            json.dump([{"reason": "cost", "count": 4}, {"motiv": "cost", "n": 1}], open(p2, "w"))
            self.assertEqual(wr.load_suppressions(p2), {"cost": 5})
        self.assertIsNone(wr.load_suppressions(None))

    def test_main_with_input_and_out(self):
        with tempfile.TemporaryDirectory() as td:
            inp = os.path.join(td, "journal.json")
            out = os.path.join(td, "weekly.md")
            json.dump(_journal(), open(inp, "w"))
            self.assertEqual(wr.main(["--input", inp, "--out", out,
                                      "--now", str(NOW_MS)]), 0)
            text = open(out, encoding="utf-8").read()
            self.assertIn("Raport săptămânal", text)


if __name__ == "__main__":
    unittest.main()
