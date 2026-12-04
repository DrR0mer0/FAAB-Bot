"""Tests for evaluation/availability_ps_rule_2026.py (plan docs/availability_layer_step2b_plan.md, section 6 step 2).

  * weeks 13-17 are refused outside --confirmation, and the --confirmation run refuses until weeks 13-17 are loaded;
  * k fixed at 20, the shrinkage toward p0(state), clipping, an empty cell staying at p0;
  * the PS definition (DEV + Yahoo NA and no other flag is a PS row; DEV plus any reserve flag is not);
  * the "used last game" rule;
  * week 12's thu run left out of the fit (week 12's sun run in);
  * the information-state routing (Amendments 1 and 2) and the Yahoo state;
  * active weeks (recorded only) and Test D's baseline.

Run:  python evaluation/availability_ps_rule_2026_test.py   (no DB or network needed)
"""
import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import availability_ps_rule_2026 as ps  # noqa: E402
import availability_rules_2026 as ar  # noqa: E402


def _con(weeks):
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE player_week_stats (season INT, week INT)")
    con.executemany("INSERT INTO player_week_stats VALUES (2026, ?)", [(w,) for w in weeks])
    return con


class TestConfirmationRefusal(unittest.TestCase):
    def test_week_13_refused_without_flag(self):
        with self.assertRaises(ps.ConfirmationSetRefused):
            ps.check_fit_weeks([12, 13])
        ps.check_fit_weeks(range(5, 13))

    def test_refusal_is_step_2s_exception_too(self):
        self.assertTrue(issubclass(ps.ConfirmationSetRefused, ar.ac.ConfirmationSetRefused))

    def test_cli_refuses_before_opening_the_db(self):
        with self.assertRaises(SystemExit) as cm:
            ps.main(["--max-week", "13", "--db", str(Path(__file__).parent / "no_such_db.db")])
        self.assertEqual(cm.exception.code, 2)

    def test_confirmation_refused_until_weeks_13_to_17_loaded(self):
        with self.assertRaises(ps.ConfirmationSetRefused):
            ps.run_confirmation(_con(range(1, 17)))

    def test_confirmation_is_a_stub_once_loaded(self):
        with self.assertRaises(SystemExit) as cm:
            ps.run_confirmation(_con(range(1, 18)))
        self.assertIn("STUB", str(cm.exception.code))

    def test_build_refuses_a_db_with_week_13_rows(self):
        with self.assertRaises(ps.ConfirmationSetRefused):
            ps.build(_con([13]), fe=None)


class TestPSDefinition(unittest.TestCase):
    def test_dev_with_yahoo_na_only_is_ps(self):
        self.assertTrue(ps.is_ps_row(True, "DEV", yahoo="NA", espn="ACTIVE"))

    def test_dev_without_na_is_ps(self):
        for y in ("", "O", "Q", None):
            self.assertTrue(ps.is_ps_row(True, "DEV", yahoo=y, espn=None), y)

    def test_dev_plus_any_reserve_flag_is_not_ps(self):
        for y in ("IR", "IR-R", "PUP-R", "NFI-R", "EX", "CEL", "SUSP"):
            self.assertFalse(ps.is_ps_row(True, "DEV", yahoo=y), y)
        for e in ("INJURY_RESERVE", "SUSPENSION"):
            self.assertFalse(ps.is_ps_row(True, "DEV", yahoo="NA", espn=e), e)
            self.assertFalse(ps.is_ps_row(True, "DEV", yahoo="", espn=e), e)

    def test_not_dev_or_not_contributor_is_not_ps(self):
        for status in ("ACT", "INA", "RES", "CUT", None):
            self.assertFalse(ps.is_ps_row(True, status, yahoo="NA"), status)
        self.assertFalse(ps.is_ps_row(False, "DEV", yahoo="NA"))


class TestUsedLastGame(unittest.TestCase):
    def data(self):
        d = ar.Data.__new__(ar.Data)
        d.team_games = {"AAA": [(2026, w) for w in (5, 6, 8, 9)]}              # bye in week 7
        d.stats = {("p1", 2026, 9): ("AAA", 0, 0, 0), ("p3", 2026, 9): ("BBB", 0, 2, 0)}
        d.snaps = {("p2", 2026, 9): ("AAA", 4), ("p4", 2026, 9): ("AAA", 0), ("p5", 2026, 8): ("AAA", 20),
                   ("p6", 2026, 6): ("AAA", 7)}
        return d

    def test_rule(self):
        d = self.data()
        self.assertTrue(ps.used_last_game(d, "p1", "AAA", 10))     # a stats row for his team
        self.assertTrue(ps.used_last_game(d, "p2", "AAA", 10))     # an offensive snap
        self.assertFalse(ps.used_last_game(d, "p3", "AAA", 10))    # a stats row for another team
        self.assertFalse(ps.used_last_game(d, "p4", "AAA", 10))    # 0 snaps, no stats row
        self.assertFalse(ps.used_last_game(d, "p5", "AAA", 10))    # played the game before, not the last one
        self.assertTrue(ps.used_last_game(d, "p6", "AAA", 7))      # bye week: the last game is week 6

    def test_run_week_itself_is_not_read(self):
        d = self.data()
        self.assertTrue(ps.used_last_game(d, "p5", "AAA", 9))      # week 9's own game isn't "before the week"


class TestFitWeeksAndRouting(unittest.TestCase):
    def test_week_12_thu_left_out(self):
        self.assertFalse(ps.in_fit("thu", 12))
        self.assertTrue(ps.in_fit("thu", 11))
        self.assertTrue(ps.in_fit("sun", 12))
        self.assertFalse(ps.in_fit("thu", 4))
        self.assertFalse(ps.in_fit("sun", 13))

    def test_information_state_routing(self):
        self.assertEqual(ps.info_state("thu", True), "thursday")    # game after the run's day
        self.assertEqual(ps.info_state("thu", False), "sunday")     # Thursday-game player at a thu run
        self.assertEqual(ps.info_state("sun", False), "sunday")
        self.assertEqual(ps.info_state("sun", True), "thursday")    # Monday-night player at a sun run (Amendment 2)

    def test_monday_night_baseline_stays_S(self):
        row = {"slot": "sun", "game_after_run_day": True, "yahoo": "", "listed": "none", "report": "none",
               "practice": "none", "role": "other"}
        step2 = {"T": {"cells": {"none | none | other": {"T": 0.31}}},
                 "S": {"full": {"cells": {"none | none | other": {"rate": 0.22}}, "S_marg": {}}}}
        self.assertEqual(ps.baseline(row, step2), 0.22)            # step 2 gives every sun row S, never T

    def test_yahoo_state(self):
        self.assertEqual(ps.yahoo_state("NA"), "NA")
        for y in ("", "O", "Q", "D"):
            self.assertEqual(ps.yahoo_state(y), "no_NA", y)
        self.assertEqual(ps.yahoo_state(None), "not_captured")


class TestFit(unittest.TestCase):
    def rows(self, state, used, ystate, n, sat):
        return [{"state": state, "used_last": used, "ystate": ystate, "sat": i < sat} for i in range(n)]

    def test_k_fixed(self):
        self.assertEqual(ps.K_PS, 20)

    def test_shrinkage_priors_and_empty_cells(self):
        rows = (self.rows("thursday", True, None, 10, 5) + self.rows("thursday", False, None, 30, 27)
                + self.rows("sunday", False, "NA", 20, 20) + self.rows("sunday", True, "no_NA", 5, 1))
        f = ps.fit_ps(rows)
        self.assertEqual(f["k"], 20)
        self.assertAlmostEqual(f["p0"]["thursday"]["p0"], 32 / 40, places=6)
        self.assertAlmostEqual(f["p0"]["sunday"]["p0"], 21 / 25, places=6)
        self.assertAlmostEqual(f["cells"]["thursday | used last game yes"]["PS"], (5 + 20 * 0.8) / 30, places=6)
        self.assertAlmostEqual(ps.ps_value(f, "sunday", True, "no_NA"), (1 + 20 * 0.84) / 25, places=6)
        self.assertEqual(ps.ps_value(f, "sunday", True, "not_captured"), 0.84)     # no rows: stays at p0
        self.assertEqual(f["cells"]["sunday | Yahoo NA | used last game no"]["PS"], round((20 + 20 * 0.84) / 40, 6))
        self.assertEqual(len(f["cells"]), 8)

    def test_clipped(self):
        f = ps.fit_ps(self.rows("thursday", True, None, 50, 50) + self.rows("sunday", True, "NA", 50, 50))
        self.assertEqual(f["cells"]["thursday | used last game yes"]["PS"], 0.99)
        f = ps.fit_ps(self.rows("thursday", True, None, 50, 0) + self.rows("sunday", True, "NA", 50, 0))
        self.assertEqual(f["cells"]["thursday | used last game no"]["PS"], 0.01)


class TestActiveWeeks(unittest.TestCase):
    def test_back_to_back_elevations_counted(self):
        rows = {2: "DEV", 3: "DEV", 4: "DEV", 5: "DEV", 6: "DEV", 7: "ACT", 8: "ACT", 9: "ACT"}
        self.assertEqual(ps.active_weeks(rows, 9), 2)                  # weeks 7-8; week 9's own row is never read
        self.assertEqual(ps.active_weeks(rows, 10), 3)

    def test_act_before_the_first_dev_row_not_counted(self):
        self.assertEqual(ps.active_weeks({7: "ACT", 8: "ACT", 9: "ACT", 11: "DEV"}, 12), 0)
        self.assertEqual(ps.active_weeks({7: "ACT", 8: "ACT"}, 9), 0)  # no DEV row before the run's week
        self.assertEqual(ps.active_weeks({1: "ACT", 2: "DEV", 3: "ACT", 4: "INA", 5: "ACT"}, 6), 2)


class TestBaseline(unittest.TestCase):
    STEP2 = {"T": {"cells": {"none | none | other": {"T": 0.31}}},
             "S": {"full": {"cells": {"none | none | other": {"rate": 0.22}, "Out | DNP | other": {"rate": 0.99}},
                            "S_marg": {"none | other": {"rate": 0.2}}}}}

    def row(self, **kw):
        base = {"slot": "thu", "game_after_run_day": True, "yahoo": "", "listed": "none", "report": "none",
                "practice": "none", "role": "other"}
        return {**base, **kw}

    def test_baseline(self):
        self.assertEqual(ps.baseline(self.row(yahoo="NA"), self.STEP2), 0.99)
        self.assertEqual(ps.baseline(self.row(), self.STEP2), 0.31)                              # T
        self.assertEqual(ps.baseline(self.row(game_after_run_day=False), self.STEP2), 0.22)      # S
        self.assertEqual(ps.baseline(self.row(slot="sun", game_after_run_day=False), self.STEP2), 0.22)
        self.assertEqual(ps.baseline(self.row(slot="sun", game_after_run_day=False, practice=ar.NOT_CAPTURED),
                                     self.STEP2), 0.2)                                         # S_marg


if __name__ == "__main__":
    unittest.main()
