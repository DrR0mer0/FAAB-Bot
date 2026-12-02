"""Tests for evaluation/availability_calibration_2026.py: the two guards the pre-registration requires.

  * the held-back confirmation set (week 13 on) is refused without --confirmation (plan section 3);
  * the as-of assertion stops on a snapshot taken at or after a run's kickoff cutoff (plan section 4).

Run:  python evaluation/availability_calibration_2026_test.py   (no DB or network needed)
"""
import json
import sqlite3
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import availability_calibration_2026 as ac  # noqa: E402


def _db_with_runs(weeks):
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE tr_runs (run_id TEXT, run_timestamp TEXT, season INT, week INT, run_slot TEXT, "
                "kickoff_cutoff_utc TEXT, prediction_file TEXT, ownership_snapshot_id INT, run_config_json TEXT)")
    for w in weeks:
        con.execute("INSERT INTO tr_runs VALUES (?,?,?,?,?,?,?,?,?)",
                    (f"2026w{w:02d}-sun-x", "2026-11-29T15:00:00+00:00", 2026, w, "sun", "2026-11-29T18:00:00+00:00",
                     f"2026_week{w:02d}_sunday.json", 1, json.dumps({"injury": {"nflverse_file": "f.csv.gz"}})))
    return con


class TestConfirmationSetRefusal(unittest.TestCase):
    def test_week_13_refused_without_flag(self):
        with self.assertRaises(ac.ConfirmationSetRefused):
            ac.check_weeks_allowed([12, 13], confirmation=False)

    def test_week_13_allowed_with_flag(self):
        ac.check_weeks_allowed([13, 17], confirmation=True)

    def test_weeks_5_to_12_allowed(self):
        ac.check_weeks_allowed(range(5, 13), confirmation=False)

    def test_select_runs_refuses_a_week_13_request(self):
        con = _db_with_runs([12, 13])
        with self.assertRaises(ac.ConfirmationSetRefused):
            ac.select_runs(con, max_week=13, confirmation=False)

    def test_select_runs_default_never_returns_week_13(self):
        con = _db_with_runs([11, 12, 13])
        self.assertEqual([r["week"] for r in ac.select_runs(con)], [11, 12])

    def test_cli_refuses_before_opening_the_db(self):
        # --max-week 13 without --confirmation must stop before anything is read: a DB path that doesn't exist
        # proves no connection was attempted.
        with self.assertRaises(SystemExit) as cm:
            ac.main(["--max-week", "13", "--db", str(Path(__file__).parent / "no_such_db.db")])
        self.assertEqual(cm.exception.code, 2)


class TestAsOfAssertion(unittest.TestCase):
    RUN = {"run_id": "2026w12-sun-x", "kickoff_cutoff_utc": "2026-11-29T18:00:00+00:00"}
    CUTOFF = datetime(2026, 11, 29, 18, 0, tzinfo=timezone.utc)

    def test_snapshot_before_cutoff_passes(self):
        ac.assert_as_of(self.RUN, "ESPN snapshot", self.CUTOFF - timedelta(hours=3))

    def test_snapshot_at_cutoff_fires(self):
        with self.assertRaises(ac.AsOfViolation):
            ac.assert_as_of(self.RUN, "ESPN snapshot", self.CUTOFF)

    def test_snapshot_after_cutoff_fires(self):
        with self.assertRaises(ac.AsOfViolation):
            ac.assert_as_of(self.RUN, "Yahoo rosters snapshot", self.CUTOFF + timedelta(minutes=1))

    def test_missing_timestamp_fires(self):
        with self.assertRaises(ac.AsOfViolation):
            ac.assert_as_of(self.RUN, "pinned injury file", None)


class TestWilson(unittest.TestCase):
    def test_known_value(self):
        lo, hi = ac.wilson(5, 10)
        self.assertAlmostEqual(lo, 0.2366, places=3)
        self.assertAlmostEqual(hi, 0.7634, places=3)

    def test_too_few_flag(self):
        self.assertTrue(ac.cell([True] * 9)["too_few"])
        self.assertFalse(ac.cell([True] * 10)["too_few"])


if __name__ == "__main__":
    unittest.main()
