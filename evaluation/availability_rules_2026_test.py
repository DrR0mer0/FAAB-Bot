"""Tests for evaluation/availability_rules_2026.py (plan docs/availability_layer_step2_plan.md, section 9 step 2).

  * weeks 13-17 are refused outside --confirmation, and the --confirmation run refuses until weeks 13-17 are loaded;
  * the reserve override (every listed code, TR*, and what falls through);
  * clipping to [0.01, 0.99];
  * k fixed at 20 (T) and 10 (L), and the two shrinkage formulas;
  * the presumed-starter v2 tie-break (gsis id ascending) and the QB pass-attempt share;
  * S's pooling levels and S_marg's fallback; L's groups.

Run:  python evaluation/availability_rules_2026_test.py   (no DB or network needed)
"""
import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import availability_rules_2026 as ar  # noqa: E402


class TestConfirmationRefusal(unittest.TestCase):
    def test_week_13_refused_without_flag(self):
        with self.assertRaises(ar.ConfirmationSetRefused):
            ar.check_fit_weeks([12, 13])

    def test_weeks_5_to_12_allowed(self):
        ar.check_fit_weeks(range(5, 13))

    def test_cli_refuses_before_opening_the_db(self):
        with self.assertRaises(SystemExit) as cm:
            ar.main(["--max-week", "13", "--db", str(Path(__file__).parent / "no_such_db.db")])
        self.assertEqual(cm.exception.code, 2)

    def test_confirmation_refused_until_weeks_13_to_17_loaded(self):
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE player_week_stats (season INT, week INT)")
        con.executemany("INSERT INTO player_week_stats VALUES (2026, ?)", [(w,) for w in range(1, 15)])
        with self.assertRaises(ar.ConfirmationSetRefused):
            ar.run_confirmation(con)

    def test_confirmation_is_a_stub_once_loaded(self):
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE player_week_stats (season INT, week INT)")
        con.executemany("INSERT INTO player_week_stats VALUES (2026, ?)", [(w,) for w in range(1, 18)])
        with self.assertRaises(SystemExit) as cm:
            ar.run_confirmation(con)
        self.assertIn("STUB", str(cm.exception.code))

    def test_build_refuses_a_db_with_week_13_rows(self):
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE player_week_stats (season INT, week INT)")
        con.execute("INSERT INTO player_week_stats VALUES (2026, 13)")
        with self.assertRaises(ar.ConfirmationSetRefused):
            ar.build(con, fe=None)


class TestOverride(unittest.TestCase):
    def test_every_weekly_roster_code(self):
        for code in ("RES", "CUT", "RET", "RLS", "EXE", "E01", "E14", "PUP", "TRC", "TRD", "TRT"):
            self.assertTrue(ar.override_reasons(roster_status=code), code)

    def test_fall_through_codes(self):
        for code in ("ACT", "INA", "DEV", None, ""):
            self.assertEqual(ar.override_reasons(roster_status=code), [], code)

    def test_yahoo_and_espn_codes(self):
        for code in ("IR", "IR-R", "NA", "PUP-R", "NFI-R", "EX", "CEL", "SUSP"):
            self.assertTrue(ar.override_reasons(yahoo=code), code)
        for code in ("INJURY_RESERVE", "SUSPENSION"):
            self.assertTrue(ar.override_reasons(espn=code), code)
        for y, e in (("O", "OUT"), ("Q", "QUESTIONABLE"), ("", "ACTIVE"), (None, None)):
            self.assertEqual(ar.override_reasons(yahoo=y, espn=e), [])

    def test_override_is_reserve_level_in_listed_status(self):
        self.assertEqual(ar.worst(["Questionable", ar.yahoo_level("IR"), None]), "reserve")

    def test_severity_and_new_codes(self):
        self.assertEqual(ar.espn_level("DAY_TO_DAY"), "Questionable")
        self.assertEqual(ar.espn_level(None), None)                  # not captured
        self.assertEqual(ar.espn_level("SOMETHING_NEW"), "none")     # Amendment 2
        self.assertEqual(ar.yahoo_level("GTD"), "none")
        self.assertEqual(ar.worst([None, "none", "Doubtful", "Questionable"]), "Doubtful")
        self.assertEqual(ar.worst([None, None]), "none")
        self.assertEqual(ar.report_of("Note"), "none")
        self.assertEqual(ar.practice_of("\n    "), "none")


class TestClippingAndK(unittest.TestCase):
    def test_clip(self):
        self.assertEqual(ar.clip(1.0), 0.99)
        self.assertEqual(ar.clip(0.0), 0.01)
        self.assertEqual(ar.clip(0.4), 0.4)

    def test_k_fixed(self):
        self.assertEqual(ar.K_T, 20)
        self.assertEqual(ar.K_L, 10)

    def test_T_shrinkage(self):
        self.assertAlmostEqual(ar.shrink(5, 10, 0.2, ar.K_T), (5 + 20 * 0.2) / 30)
        self.assertEqual(ar.shrink(0, 0, 0.37, ar.K_T), 0.37)       # no data: stays at B_T

    def test_fit_T_clips_and_uses_B_T(self):
        S = ar.fit_S([{"report": "Out", "practice": "DNP", "role": "starter", "sat": True}] * 40
                     + [{"report": rep, "practice": "none", "role": "other", "sat": False}
                        for rep in ("Doubtful", "Questionable", "none") for _ in range(30)])
        self.assertEqual(S["cells"]["Out | DNP | starter"]["rate"], 0.99)
        T = ar.fit_T([{"listed": "Out", "practice": "DNP", "role": "starter", "sat": True}] * 5, S)
        self.assertEqual(T["cells"]["Out | DNP | starter"]["T"], 0.99)
        self.assertEqual(T["k"], 20)

    def test_L_multiplier(self):
        rows = ([{"group": "late", "sat": True, "S": 0.2}] * 3 + [{"group": "late", "sat": False, "S": 0.2}] * 7
                + [{"group": "carried", "sat": False, "S": 0.3}] * 10 + [{"group": "unknown", "sat": True, "S": 0.3}])
        L = ar.fit_L(rows)
        self.assertAlmostEqual(L["r_late"], round((3 + 10) / (2.0 + 10), 6))
        self.assertAlmostEqual(L["r_carried"], round((0 + 10) / (3.0 + 10), 6))
        self.assertNotIn("r", L["unknown"])
        self.assertEqual(L["k"], 10)


class TestStarterV2(unittest.TestCase):
    def test_tie_broken_by_gsis_ascending(self):
        cands = [("00-0000300", 0.4), ("00-0000100", 0.4), ("00-0000200", 0.4)]
        self.assertEqual(ar.rank_starters(cands, 1), ["00-0000100"])
        self.assertEqual(ar.rank_starters(cands, 2), ["00-0000100", "00-0000200"])

    def test_higher_share_wins_and_none_is_not_ranked(self):
        cands = [("00-0000100", None), ("00-0000200", 0.1), ("00-0000300", 0.3)]
        self.assertEqual(ar.rank_starters(cands, 1), ["00-0000300"])

    def test_qb_pass_attempt_share(self):
        d = ar.Data.__new__(ar.Data)
        d.team_games = {"AAA": [(2026, w) for w in range(1, 6)]}
        d.stats = {("qb1", 2026, 3): ("AAA", 30, 2, 0), ("qb1", 2026, 4): ("AAA", 20, 1, 0),
                   ("qb2", 2026, 4): ("AAA", 10, 0, 0), ("qb2", 2026, 2): ("BBB", 40, 0, 0)}
        d.team_att = {(2026, 3, "AAA"): 30, (2026, 4, "AAA"): 30}
        d.player_games = {"qb1": [(2026, 3, "AAA"), (2026, 4, "AAA")],
                          "qb2": [(2026, 2, "BBB"), (2026, 4, "AAA")]}
        self.assertAlmostEqual(d.qb_share("qb1", "AAA", 2026, 5), 50 / 60)
        self.assertAlmostEqual(d.qb_share("qb2", "AAA", 2026, 5), 10 / 30)   # BBB game not counted
        self.assertIsNone(d.qb_share("qb3", "AAA", 2026, 5))


class TestPoolingAndGroups(unittest.TestCase):
    def rows(self, rep, prac, role, n, sat):
        return [{"report": rep, "practice": prac, "role": role, "sat": i < sat} for i in range(n)]

    def test_pooling_levels(self):
        rows = (self.rows("Questionable", "DNP", "other", 40, 20) + self.rows("Questionable", "DNP", "starter", 10, 2)
                + self.rows("Questionable", "Full", "starter", 5, 0) + self.rows("Questionable", "Full", "other", 5, 1))
        S = ar.fit_S(rows)
        c = S["cells"]
        self.assertEqual(c["Questionable | DNP | other"]["pooled"], "cell")
        self.assertAlmostEqual(c["Questionable | DNP | other"]["rate"], 0.5, places=5)
        self.assertTrue(c["Questionable | DNP | starter"]["pooled"].startswith("level 1"))
        self.assertAlmostEqual(c["Questionable | DNP | starter"]["rate"], 22 / 50, places=5)
        self.assertTrue(c["Questionable | Full | starter"]["pooled"].startswith("level 2"))
        self.assertAlmostEqual(c["Questionable | Full | starter"]["rate"], 23 / 60, places=5)
        # S_marg: Questionable/starter has 15 rows -> level 2; Questionable/other has 45 -> its own rate
        self.assertAlmostEqual(S["S_marg"]["Questionable | starter"]["rate"], 23 / 60, places=5)
        self.assertAlmostEqual(S["S_marg"]["Questionable | other"]["rate"], 21 / 45, places=5)
        self.assertAlmostEqual(ar.B_T_value(S, "Questionable", ar.NOT_CAPTURED, "starter"), 23 / 60, places=5)

    def test_late_groups(self):
        base = {"nfl_report": "none", "espn_level": "none", "yahoo_level": "none", "practice": "none"}
        self.assertEqual(ar.late_group(base), "late")
        self.assertEqual(ar.late_group({**base, "practice": "Full"}), "late")
        self.assertEqual(ar.late_group({**base, "yahoo_level": None}), "late")          # not captured: ignored
        self.assertEqual(ar.late_group({**base, "practice": "Limited"}), "carried")
        self.assertEqual(ar.late_group({**base, "espn_level": "Questionable"}), "carried")
        self.assertEqual(ar.late_group({**base, "nfl_report": "Questionable"}), "carried")
        self.assertEqual(ar.late_group({**base, "practice": ar.NOT_CAPTURED}), "unknown")
        self.assertEqual(ar.late_group({**base, "practice": ar.NOT_CAPTURED, "yahoo_level": "Questionable"}),
                         "carried")


if __name__ == "__main__":
    unittest.main()
