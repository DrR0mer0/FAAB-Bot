#!/usr/bin/env python3
"""Tests for the baseline tracker. From the repo root:

    python -m unittest discover -s tracker -v

Stdlib unittest only; every test uses temp dirs / in-memory SQLite, never the
real DB or predictions/.
"""
import contextlib
import copy
import csv
import gzip
import hashlib
import io
import json
import shutil
import sqlite3
import sys
import tempfile
import threading
import unittest
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import numpy as np

import baselines
import model_roles
import injuries
import league_availability
import ledger
import ownership
import report
import scheduled_run
import scoring
import tracker
import trends
import yahoo_status
from score_week import (OFF_ROSTER_WARNING_TAG, UNAVAILABLE_STATUSES, classify_v4, load_roster_presence,  # noqa: E402
                        load_roster_season_teams, load_scheduled_teams, norm_team, off_roster_reason, render_markdown_report,
                        window_team_check)

CFG = scoring.load_config()
RULES = CFG["scoring"]
# nflverse's own fantasy_points_ppr formula: 4-pt passing TD, 1.0 PPR
NFLVERSE_PPR = dict({k: v for k, v in RULES.items() if k not in scoring.OPTIONAL_RULES}, pass_td=4, reception=1.0)


def mem_db():
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    ledger.init_schema(con)
    return con


def utc(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


# --------------------------------------------------------------- append-only

SAMPLE_ROWS = {
    "tr_runs": dict(run_id="r1", run_timestamp="2026-10-08T12:00:00+00:00", season=2026, week=5, run_slot="thu"),
    "tr_pool": dict(run_id="r1", player_id="p1", position="RB"),
    "tr_predictions": dict(run_id="r1", model_name="odds_prod", pick_set="all_k10", rank=1, player_id="p1", position="RB"),
    "tr_scorings": dict(season=2026, week=5, scored_at="x", hit_config_hash="h", hit_config_json="{}"),
    "tr_player_results": dict(scoring_id=1, player_id="p1", position="RB", points=10.0),
    "tr_run_results": dict(scoring_id=1, run_id="r1", model_name="odds_prod", pick_set="all_k10", n_picks=10),
    "tr_percentiles": dict(scoring_id=1, run_id="r1", model_name="odds_prod", pick_set="all_k10", metric="top24_hits"),
    "tr_crowd_results": dict(run_id="r1", model_name="odds_prod", pick_set="all_k10", player_id="p1", computed_at="x"),
    "tr_ownership_snapshots": dict(taken_at="x", source="espn", ok=1),
    "tr_ownership": dict(snapshot_id=1, source="espn", external_id="1"),
    "tr_league_snapshots": dict(run_id="r1", taken_at="x", source="yahoo", ok=1),
    "tr_league_availability": dict(snapshot_id=1, external_id="1", status="FA"),
}


class TestAppendOnly(unittest.TestCase):
    def setUp(self):
        self.con = mem_db()
        for table, row in SAMPLE_ROWS.items():
            ledger.insert_rows(self.con, table, [row])
        self.con.commit()

    def test_every_ledger_table_has_a_sample_row(self):
        self.assertEqual(set(SAMPLE_ROWS), set(ledger.APPEND_ONLY_TABLES))

    def test_update_is_blocked_on_every_table(self):
        for t in ledger.APPEND_ONLY_TABLES:
            with self.subTest(table=t):
                col = self.con.execute(f"PRAGMA table_info({t})").fetchall()[1]["name"]
                with self.assertRaises(sqlite3.DatabaseError) as cm:
                    self.con.execute(f"UPDATE {t} SET {col} = {col}")
                self.assertIn("append-only", str(cm.exception))

    def test_delete_is_blocked_on_every_table(self):
        for t in ledger.APPEND_ONLY_TABLES:
            with self.subTest(table=t):
                with self.assertRaises(sqlite3.DatabaseError) as cm:
                    self.con.execute(f"DELETE FROM {t}")
                self.assertIn("append-only", str(cm.exception))
                self.assertEqual(self.con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0], 1)

    def test_inserts_still_work_and_slot_is_unique(self):
        ledger.insert_rows(self.con, "tr_runs", [dict(SAMPLE_ROWS["tr_runs"], run_id="r2", week=6)])
        with self.assertRaises(sqlite3.IntegrityError):  # same (season, week, slot) twice
            ledger.insert_rows(self.con, "tr_runs", [dict(SAMPLE_ROWS["tr_runs"], run_id="r3")])

    def test_snap_counts_is_a_reloadable_data_table_not_ledger(self):
        self.con.execute("INSERT INTO tr_snap_counts (season, week, player_id, offense_pct) VALUES (2026, 1, 'p', 0.5)")
        self.con.execute("UPDATE tr_snap_counts SET offense_pct = 0.6")
        self.con.execute("DELETE FROM tr_snap_counts")

    def test_schema_init_is_idempotent(self):
        ledger.init_schema(self.con)
        ledger.init_schema(self.con)


# ---------------------------------------------------------------------- dart

def make_pool(n_per_pos=(("QB", 12), ("RB", 30), ("WR", 40), ("TE", 18))):
    pool = []
    for pos, n in n_per_pos:
        for i in range(n):
            pool.append({"player_id": f"{pos}{i:02d}", "position": pos})
    return pool


class TestDart(unittest.TestCase):
    def setUp(self):
        self.pool = make_pool()
        self.sets = {"all_k10": (self.pool, {"RB": 4, "WR": 4, "TE": 2}),
                     "all_k25": (self.pool, {"QB": 3, "RB": 9, "WR": 9, "TE": 4})}

    def test_same_seed_reproduces_every_draw(self):
        a = list(baselines.dart_draws(self.sets, 42, 200))
        b = list(baselines.dart_draws(self.sets, 42, 200))
        self.assertEqual(a, b)

    def test_different_seed_differs(self):
        self.assertNotEqual(list(baselines.dart_draws(self.sets, 1, 20)), list(baselines.dart_draws(self.sets, 2, 20)))

    def test_logged_draw_zero_is_stable_regardless_of_n(self):
        self.assertEqual(next(baselines.dart_draws(self.sets, 7, 1)), next(baselines.dart_draws(self.sets, 7, 1000)))

    def test_pool_order_does_not_change_the_draws(self):
        shuffled = {k: (list(reversed(p)), m) for k, (p, m) in self.sets.items()}
        self.assertEqual(list(baselines.dart_draws(self.sets, 9, 50)), list(baselines.dart_draws(shuffled, 9, 50)))

    def test_draws_match_mix_pool_and_have_no_duplicates(self):
        pos_of = {r["player_id"]: r["position"] for r in self.pool}
        for draw in baselines.dart_draws(self.sets, 3, 100):
            for ps, (_pool, mix) in self.sets.items():
                ids = draw[ps]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertEqual(baselines.position_mix([{"position": pos_of[i]} for i in ids]), mix)

    def test_selection_is_roughly_uniform(self):
        counts = {}
        for draw in baselines.dart_draws({"s": (self.pool, {"WR": 4})}, 11, 4000):
            for i in draw["s"]:
                counts[i] = counts.get(i, 0) + 1
        expected = 4000 * 4 / 40
        self.assertTrue(all(abs(c - expected) < 0.25 * expected for c in counts.values()), counts)

    def test_seed_derivation_is_deterministic_and_slot_sensitive(self):
        self.assertEqual(baselines.derive_seed(2026, 5, "thu"), baselines.derive_seed(2026, 5, "thu"))
        self.assertNotEqual(baselines.derive_seed(2026, 5, "thu"), baselines.derive_seed(2026, 5, "sun"))
        self.assertNotEqual(baselines.derive_seed(2026, 5, "thu"), baselines.derive_seed(2026, 6, "thu"))

    def test_short_position_pool_takes_everyone_available(self):
        sets = {"s": ([{"player_id": "a", "position": "TE"}], {"TE": 3})}
        self.assertEqual(list(baselines.dart_draws(sets, 1, 1))[0]["s"], ["a"])

    def test_round_trip_through_the_ledger_reproduces_logged_dart_picks(self):
        """The pool snapshot + O.D.D.S.'s logged picks are enough to regenerate
        the exact distribution at scoring time -- nothing else is stored."""
        con = mem_db()
        rng = np.random.default_rng(0)
        pool = []
        for r in make_pool():
            pool.append(dict(r, run_id="r1", name=r["player_id"], team="T", percent_owned=float(rng.integers(0, 100)),
                             odds_prod_score=float(rng.random()), odds_shadow_score=float(rng.random()),
                             snap_delta=float(rng.normal()), target_share=float(rng.random()),
                             last_week_points=float(rng.integers(0, 30))))
        for r in pool:
            r["in_u50"] = 1 if r["percent_owned"] < 50 else 0
        seed = baselines.derive_seed(2026, 5, "thu")
        preds, sets = tracker.make_predictions("r1", pool, CFG, seed, {})
        ledger.insert_rows(con, "tr_pool", [{k: v for k, v in r.items() if k not in ("snap_games", "snap_recent", "snap_prior",
                                                                                   "last_week_label")} for r in pool])
        ledger.insert_rows(con, "tr_predictions", preds)
        rebuilt = tracker.rebuild_dart_sets(con, "r1")
        self.assertEqual({k: v[1] for k, v in rebuilt.items()}, {k: v[1] for k, v in sets.items()})
        self.assertEqual(list(baselines.dart_draws(rebuilt, seed, 60)), list(baselines.dart_draws(sets, seed, 60)))
        logged = {}
        for p in preds:
            if p["model_name"] == "dart":
                logged.setdefault(p["pick_set"], []).append(p["player_id"])
        self.assertEqual(logged, next(baselines.dart_draws(rebuilt, seed, 1)))
        self.assertTrue(all(p["random_seed"] == seed for p in preds if p["model_name"] == "dart"))

    def test_percentile_midrank(self):
        self.assertEqual(baselines.percentile_midrank(5, [1, 2, 3, 4]), 100.0)
        self.assertEqual(baselines.percentile_midrank(0, [1, 2, 3, 4]), 0.0)
        self.assertEqual(baselines.percentile_midrank(2, [1, 2, 2, 3]), 50.0)  # 1 below + half of 2 ties = 2/4


# ------------------------------------------------------------------- scoring

class TestScoringMath(unittest.TestCase):
    def test_league_settings_full_stat_line(self):
        line = dict(passing_yards=300, passing_tds=3, passing_interceptions=1, rushing_yards=20, rushing_tds=1,
                    sack_fumbles_lost=1, passing_2pt_conversions=1)
        # 12 + 15 - 2 + 2 + 6 - 2 + 2
        self.assertAlmostEqual(scoring.fantasy_points(line, RULES), 33.0)

    def test_skill_player_line_half_ppr(self):
        line = dict(rushing_yards=100, rushing_tds=1, receptions=4, receiving_yards=40, receiving_tds=1)
        self.assertAlmostEqual(scoring.fantasy_points(line, RULES), 10 + 6 + 2 + 4 + 6)

    def test_pass_td_is_five_not_four(self):
        self.assertAlmostEqual(scoring.fantasy_points(dict(passing_tds=1), RULES), 5.0)

    def test_two_point_conversions_counted_across_all_three_columns(self):
        line = dict(passing_2pt_conversions=1, rushing_2pt_conversions=1, receiving_2pt_conversions=1)
        self.assertAlmostEqual(scoring.fantasy_points(line, RULES), 6.0)

    def test_fumbles_lost_sum_the_three_sources(self):
        line = dict(sack_fumbles_lost=1, rushing_fumbles_lost=1, receiving_fumbles_lost=1)
        self.assertAlmostEqual(scoring.fantasy_points(line, RULES), -6.0)

    def test_blank_csv_cells_are_zero(self):
        self.assertEqual(scoring.fantasy_points({"passing_yards": "", "receptions": None}, RULES), 0.0)

    # Real 2025 rows from nflverse's stats_player_week with their own
    # fantasy_points_ppr; our formula, run under nflverse's rules (4-pt pass TD,
    # full PPR), must reproduce it -- a check on the formula, fumbles and 2-pt
    # handling independent of the league rules. `league` is the hand-computed
    # value under this league's settings.
    REAL_ROWS = [
        (dict(passing_yards=150, sack_fumbles_lost=1, rushing_yards=14), 5.4, 5.4),
        (dict(rushing_yards=54, rushing_2pt_conversions=1, receptions=5, receiving_yards=88), 21.2, 18.7),
        (dict(receiving_2pt_conversions=1), 2.0, 2.0),
        (dict(rushing_yards=9, receptions=2, receiving_yards=17, receiving_fumbles_lost=1), 2.6, 1.6),
        (dict(receptions=7, receiving_yards=68, receiving_tds=1), 19.8, 16.3),
    ]

    def test_reproduces_nflverse_ppr_on_real_rows(self):
        for line, ppr, _league in self.REAL_ROWS:
            self.assertAlmostEqual(scoring.fantasy_points(line, NFLVERSE_PPR), ppr, places=3)

    def test_league_values_on_the_same_real_rows(self):
        for line, _ppr, league in self.REAL_ROWS:
            self.assertAlmostEqual(scoring.fantasy_points(line, RULES), league, places=3)

    def test_config_hash_tracks_the_hit_definition_but_not_run_knobs(self):
        base = scoring.config_hash(CFG)
        import copy
        c = copy.deepcopy(CFG)
        c["report"]["bootstrap_resamples"] = 5
        c["run"]["n_draws"] = 7
        self.assertEqual(scoring.config_hash(c), base)
        for section, edit in (("hit", lambda d: d["hit"].__setitem__("top_n_per_position", 12)),
                              ("scoring", lambda d: d["scoring"].__setitem__("pass_td", 4)),
                              ("crowd_hit", lambda d: d["crowd_hit"].__setitem__("owned_pct_threshold", 40))):
            c = copy.deepcopy(CFG)
            edit(c)
            self.assertNotEqual(scoring.config_hash(c), base, section)

    def test_default_hit_definition_is_what_was_asked_for(self):
        self.assertEqual(CFG["hit"]["top_n_per_position"], 24)
        self.assertEqual(CFG["crowd_hit"], {"owned_pct_threshold": 50, "window_days": 14})
        self.assertEqual(CFG["run"]["ks"], [10, 25])
        self.assertEqual(CFG["run"]["n_draws"], 1000)

    def test_position_ranks_use_competition_ranking_across_everyone(self):
        rows = {f"w{i}": {"position": "WR", "points": 30 - i} for i in range(30)}
        rows["tieA"] = {"position": "RB", "points": 10.0}
        rows["tieB"] = {"position": "RB", "points": 10.0}
        rows["tieC"] = {"position": "RB", "points": 9.0}
        ranks = scoring.position_ranks(rows, ("QB", "RB", "WR", "TE"), 24)
        self.assertEqual(ranks["w0"], ("WR", 1, True))
        self.assertTrue(ranks["w23"][2])      # 24th
        self.assertFalse(ranks["w24"][2])     # 25th
        self.assertEqual((ranks["tieA"][1], ranks["tieB"][1], ranks["tieC"][1]), (1, 1, 3))

    def test_tie_across_the_cutoff_is_included_by_competition_rank(self):
        rows = {f"p{i}": {"position": "TE", "points": 100 - i} for i in range(23)}
        rows["t1"] = {"position": "TE", "points": 50.0}
        rows["t2"] = {"position": "TE", "points": 50.0}
        ranks = scoring.position_ranks(rows, ("TE",), 24)
        self.assertEqual((ranks["t1"][1], ranks["t2"][1]), (24, 24))
        self.assertTrue(ranks["t1"][2] and ranks["t2"][2])

    def test_spike_rule_mirrors_the_label_pipeline(self):
        cfg = CFG["hit"]["spike"]
        self.assertEqual(scoring.spike_result([8, 8, 8], 12.0, cfg)[0], True)     # 12 >= max(12, 10)
        self.assertEqual(scoring.spike_result([8, 8, 8], 11.9, cfg)[0], False)
        self.assertEqual(scoring.spike_result([1, 1, 1], 5.0, cfg)[0], False)     # 3x baseline but under the 10-pt floor
        self.assertEqual(scoring.spike_result([1, 1, 1], 10.0, cfg)[0], True)
        self.assertEqual(scoring.spike_result([20, 8, 8, 8], 12.0, cfg)[0], True)  # only the last 3 games count
        self.assertEqual(scoring.spike_result([8, 8], 30.0, cfg), (None, None, None))  # not enough history


class TestStatsStore(unittest.TestCase):
    def write_season(self, d, season, rows):
        cols = ["player_id", "season", "week", "season_type", "position", "team", "passing_yards", "receptions",
                "receiving_yards", "target_share"]
        with open(Path(d) / f"stats_player_week_{season}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({c: r.get(c, "") for c in cols} | {"season": season, "season_type": r.get("season_type", "REG")})

    def test_history_walks_back_across_seasons_and_stops_at_a_gap(self):
        with tempfile.TemporaryDirectory() as d:
            self.write_season(d, 2018, [dict(player_id="p", week=17, position="WR", team="X", receptions=10)])
            self.write_season(d, 2020, [dict(player_id="p", week=1, position="WR", team="X", receptions=2),
                                        dict(player_id="p", week=2, position="WR", team="X", receptions=4)])
            self.write_season(d, 2021, [dict(player_id="p", week=1, position="WR", team="X", receptions=6)])
            store = scoring.StatsStore(d, RULES)
            h = store.history_before("p", 2021, 2, 5)
            self.assertEqual([(s, w) for s, w, *_ in h], [(2020, 1), (2020, 2), (2021, 1)])  # 2019 missing: stop, don't bridge to 2018
            self.assertEqual([g[2] for g in h], [1.0, 2.0, 3.0])

    def test_only_regular_season_and_strictly_prior_weeks(self):
        with tempfile.TemporaryDirectory() as d:
            self.write_season(d, 2026, [dict(player_id="p", week=1, position="WR", team="X", receptions=2),
                                        dict(player_id="p", week=2, position="WR", team="X", receptions=2, season_type="POST"),
                                        dict(player_id="p", week=3, position="WR", team="X", receptions=2)])
            store = scoring.StatsStore(d, RULES)
            self.assertEqual([(s, w) for s, w, *_ in store.history_before("p", 2026, 3, 5)], [(2026, 1)])
            self.assertEqual(store.max_week(2026), 3)


# ---------------------------------------------------------------- slot guard

def kick(s):
    return tracker.parse_kickoff_utc(s)


WEEK4_2026 = [kick(s) for s in ("2026-10-01T20:15:00", "2026-10-04T09:30:00", "2026-10-04T13:00:00", "2026-10-04T16:25:00",
                                "2026-10-04T20:20:00", "2026-10-05T20:15:00")]


class TestSlotWindow(unittest.TestCase):
    def test_thu_closes_at_thursday_kickoff_converted_from_eastern(self):
        thu = utc("2026-10-02T00:15:00")  # 20:15 EDT = 00:15 UTC next day
        self.assertEqual(tracker.slot_cutoff(WEEK4_2026, "thu")[0], thu)
        self.assertTrue(tracker.check_slot_window(WEEK4_2026, "thu", thu - timedelta(seconds=1))[0])
        ok, _c, msg = tracker.check_slot_window(WEEK4_2026, "thu", thu)
        self.assertFalse(ok)
        self.assertIn("REFUSED", msg)

    def test_sun_closes_at_the_first_one_pm_kickoff_not_the_international_game(self):
        cutoff = utc("2026-10-04T17:00:00")  # 13:00 EDT; the 09:30 EDT (13:30 UTC) London game doesn't close it
        self.assertEqual(tracker.slot_cutoff(WEEK4_2026, "sun")[0], cutoff)
        self.assertTrue(tracker.check_slot_window(WEEK4_2026, "sun", utc("2026-10-04T13:31:00"))[0])  # London game under way
        self.assertTrue(tracker.check_slot_window(WEEK4_2026, "sun", cutoff - timedelta(minutes=1))[0])
        ok, _c, msg = tracker.check_slot_window(WEEK4_2026, "sun", cutoff)
        self.assertFalse(ok)
        self.assertIn("REFUSED", msg)

    def test_international_game_is_treated_like_a_thursday_game(self):
        """No Thursday game, but a 9:30am ET international game: it precedes the
        main slate, so the week HAS a thu slot (closing at that kickoff) and the
        sun slot still closes at 1 PM ET."""
        intl = [kick(s) for s in ("2026-10-18T09:30:00", "2026-10-18T13:00:00", "2026-10-18T16:25:00", "2026-10-19T20:15:00")]
        self.assertEqual(tracker.slot_cutoff(intl, "thu")[0], utc("2026-10-18T13:30:00"))
        self.assertEqual(tracker.slot_cutoff(intl, "sun")[0], utc("2026-10-18T17:00:00"))
        self.assertEqual(tracker.main_slate_start(intl), utc("2026-10-18T17:00:00"))

    def test_main_slate_is_defined_by_eastern_wall_clock_across_dst(self):
        nov = [kick(s) for s in ("2026-11-08T09:30:00", "2026-11-08T13:00:00")]  # EST: 1 PM ET = 18:00 UTC
        self.assertEqual(tracker.slot_cutoff(nov, "sun")[0], utc("2026-11-08T18:00:00"))
        self.assertEqual(tracker.slot_cutoff(nov, "thu")[0], utc("2026-11-08T14:30:00"))

    def test_sunday_with_no_one_pm_or_later_game_falls_back_to_its_first_kickoff(self):
        odd = [kick(s) for s in ("2026-10-15T20:15:00", "2026-10-18T09:30:00")]
        self.assertEqual(tracker.slot_cutoff(odd, "sun")[0], utc("2026-10-18T13:30:00"))
        self.assertEqual(tracker.slot_cutoff(odd, "thu")[0], utc("2026-10-16T00:15:00"))

    def test_sun_run_is_allowed_after_the_thursday_game_started(self):
        self.assertTrue(tracker.check_slot_window(WEEK4_2026, "sun", utc("2026-10-03T15:00:00"))[0])

    def test_week_without_a_thursday_game_has_no_thu_slot(self):
        no_thu = [kick(s) for s in ("2026-11-15T13:00:00", "2026-11-15T16:25:00", "2026-11-16T20:15:00")]
        ok, cutoff, msg = tracker.check_slot_window(no_thu, "thu", utc("2026-11-10T12:00:00"))
        self.assertFalse(ok)
        self.assertIsNone(cutoff)
        self.assertIn("no Thursday game", msg)
        self.assertTrue(tracker.check_slot_window(no_thu, "sun", utc("2026-11-10T12:00:00"))[0])

    def test_saturday_game_week_caught_by_timestamp_not_day_of_week(self):
        late = [kick(s) for s in ("2026-12-19T16:30:00", "2026-12-19T20:00:00", "2026-12-20T13:00:00", "2026-12-21T20:15:00")]
        self.assertEqual(tracker.slot_cutoff(late, "thu")[0], kick("2026-12-19T16:30:00"))  # EST: 21:30 UTC
        self.assertEqual(tracker.slot_cutoff(late, "thu")[0], utc("2026-12-19T21:30:00"))
        self.assertEqual(tracker.slot_cutoff(late, "sun")[0], utc("2026-12-20T18:00:00"))

    def test_thanksgiving_triple_header_uses_the_first_thursday_game(self):
        tg = [kick(s) for s in ("2026-11-26T12:30:00", "2026-11-26T16:30:00", "2026-11-26T20:20:00", "2026-11-29T13:00:00")]
        self.assertEqual(tracker.slot_cutoff(tg, "thu")[0], utc("2026-11-26T17:30:00"))

    def test_dst_boundary_uses_est_in_january(self):
        jan = [kick("2027-01-03T13:00:00")]
        self.assertEqual(tracker.slot_cutoff(jan, "sun")[0], utc("2027-01-03T18:00:00"))

    def test_prediction_path_never_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            self.assertEqual(tracker.choose_prediction_path(d, 2026, 5, "thu").name, "2026_week05.json")
            (d / "2026_week05.json").write_text("{}")
            self.assertEqual(tracker.choose_prediction_path(d, 2026, 5, "sun").name, "2026_week05_sunday.json")
            with self.assertRaises(tracker.Refused):
                tracker.choose_prediction_path(d, 2026, 5, "thu")
            (d / "2026_week05_sunday.json").write_text("{}")
            with self.assertRaises(tracker.Refused):
                tracker.choose_prediction_path(d, 2026, 5, "sun")
            # a week with no Thursday game: the sun run IS the first snapshot and keeps the bare name
            self.assertEqual(tracker.choose_prediction_path(d, 2026, 6, "sun").name, "2026_week06.json")


class TestLogRefusesAfterKickoff(unittest.TestCase):
    """CLI-level: a refused `log` must write NOTHING and never invoke O.D.D.S."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.db = self.dir / "t.db"
        con = ledger.connect(self.db)
        con.execute("CREATE TABLE nfl_games (season INTEGER, week INTEGER, game_id TEXT, kickoff_utc TEXT, home_team TEXT, "
                    "away_team TEXT, home_score INTEGER, away_score INTEGER, is_playoffs INTEGER DEFAULT 0)")
        games = [("2026_04_PIT_CLE", "2026-10-01T20:15:00"), ("2026_04_IND_WAS", "2026-10-04T09:30:00"),
                 ("2026_04_TEN_BAL", "2026-10-04T13:00:00")]
        con.executemany("INSERT INTO nfl_games (season, week, game_id, kickoff_utc, home_team, away_team) VALUES (2026, 4, ?, ?, 'A', 'B')", games)
        con.executemany("INSERT INTO nfl_games (season, week, game_id, kickoff_utc, home_team, away_team) VALUES (2026, 5, ?, ?, 'A', 'B')",
                        [("2026_05_X", "2026-10-11T13:00:00")])  # week 5: no Thursday game
        con.commit()
        con.close()

    def tearDown(self):
        self.tmp.cleanup()

    def run_log(self, week, slot, as_of):
        argv = ["log", "--season", "2026", "--week", str(week), "--slot", slot, "--as-of", as_of, "--db", str(self.db),
                "--predictions-dir", str(self.dir / "preds"), "--export-dir", str(self.dir / "export"),
                "--raw-dir", str(self.dir / "raw")]
        with mock.patch.object(tracker.subprocess, "run", side_effect=AssertionError("O.D.D.S. must not run on a refusal")):
            return tracker.main(argv)

    def count(self, table):
        con = sqlite3.connect(self.db)
        try:
            return con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        finally:
            con.close()

    def assert_nothing_written(self):
        for t in ("tr_runs", "tr_pool", "tr_predictions"):
            self.assertEqual(self.count(t), 0)
        self.assertFalse((self.dir / "preds").exists())
        self.assertFalse((self.dir / "export").exists())

    def test_thu_run_after_thursday_kickoff_is_refused(self):
        self.assertEqual(self.run_log(4, "thu", "2026-10-02T00:15:00+00:00"), 2)
        self.assert_nothing_written()

    def test_sun_run_after_the_one_pm_kickoff_is_refused(self):
        self.assertEqual(self.run_log(4, "sun", "2026-10-04T17:00:00+00:00"), 2)
        self.assert_nothing_written()

    def test_thu_run_in_a_week_with_no_thursday_game_is_refused(self):
        self.assertEqual(self.run_log(5, "thu", "2026-10-07T12:00:00+00:00"), 2)
        self.assert_nothing_written()

    def insert_run(self, week, slot):
        con = sqlite3.connect(self.db)
        con.execute("INSERT INTO tr_runs (run_id, run_timestamp, season, week, run_slot) VALUES ('x','t',2026,?,?)", (week, slot))
        con.commit()
        con.close()

    def test_run_already_in_the_ledger_is_refused(self):
        self.insert_run(4, "sun")
        self.assertEqual(self.run_log(4, "sun", "2026-10-03T15:00:00+00:00"), 2)
        self.assertEqual(self.count("tr_runs"), 1)

    # ---- `log --auto`, the scheduled-task form: "nothing to do" exits 0, a closed window still refuses

    def run_auto(self, slot, as_of):
        argv = ["log", "--auto", "--slot", slot, "--as-of", as_of, "--db", str(self.db),
                "--predictions-dir", str(self.dir / "preds"), "--export-dir", str(self.dir / "export"),
                "--raw-dir", str(self.dir / "raw")]
        out = io.StringIO()
        with mock.patch.object(tracker.subprocess, "run", side_effect=AssertionError("O.D.D.S. must not run")), \
                contextlib.redirect_stdout(out):
            return tracker.main(argv), out.getvalue()

    def test_current_week_is_the_earliest_week_with_a_game_still_to_play(self):
        con = ledger.connect(self.db)
        try:
            self.assertEqual(tracker.current_week(con, 2026, utc("2026-10-01T12:00:00")), 4)   # Thursday morning
            self.assertEqual(tracker.current_week(con, 2026, utc("2026-10-04T14:00:00")), 4)   # Sunday, 1 PM game to come
            self.assertEqual(tracker.current_week(con, 2026, utc("2026-10-04T17:00:00")), 5)   # week 4's last game kicked off
            self.assertIsNone(tracker.current_week(con, 2026, utc("2026-10-11T17:00:00")))
        finally:
            con.close()

    def test_auto_skips_quietly_when_the_week_has_no_such_slot(self):
        rc, out = self.run_auto("thu", "2026-10-08T14:00:00+00:00")  # week 5 here: one Sunday 1 PM game only
        self.assertEqual(rc, 0)
        self.assertIn("[SKIP] 2026 week 5 has no thu slot", out)
        self.assert_nothing_written()

    def test_auto_skips_quietly_when_the_slot_is_already_logged(self):
        self.insert_run(4, "sun")
        rc, out = self.run_auto("sun", "2026-10-04T14:00:00+00:00")
        self.assertEqual(rc, 0)
        self.assertIn("already in the ledger", out)
        self.assertEqual(self.count("tr_runs"), 1)

    def test_auto_still_refuses_loudly_once_the_window_has_closed(self):
        rc, _out = self.run_auto("thu", "2026-10-02T14:00:00+00:00")  # Friday: week 4's Thursday game has been played
        self.assertEqual(rc, 2)
        self.assert_nothing_written()

    def test_auto_never_logs_a_slot_more_than_a_week_out(self):
        rc, out = self.run_auto("sun", "2026-09-01T14:00:00+00:00")
        self.assertEqual(rc, 0)
        self.assertIn("too early to log", out)
        self.assert_nothing_written()

    def test_auto_with_no_games_left_is_a_quiet_skip(self):
        rc, out = self.run_auto("sun", "2027-02-01T14:00:00+00:00")
        self.assertEqual(rc, 0)
        self.assertIn("[SKIP] no upcoming", out)
        self.assert_nothing_written()


# ------------------------------------- prior weeks must be loaded in the DB

class TestPriorWeeksLoaded(unittest.TestCase):
    """`log` for week W refuses unless every already-played game of weeks < W
    is in the DB the model scores from (player_week_stats + labels)."""

    AS_OF = "2026-10-03T15:00:00+00:00"   # Saturday of week 4

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.db = self.dir / "t.db"
        (self.dir / "raw").mkdir()
        con = ledger.connect(self.db)
        con.execute("CREATE TABLE nfl_games (season INTEGER, week INTEGER, game_id TEXT, kickoff_utc TEXT, home_team TEXT, "
                    "away_team TEXT, home_score INTEGER, away_score INTEGER, is_playoffs INTEGER DEFAULT 0)")
        con.execute("CREATE TABLE player_week_stats (season INTEGER, week INTEGER, player_id TEXT, team TEXT)")
        con.execute("CREATE TABLE labels_player_week (season INTEGER, week INTEGER, player_id TEXT)")
        games = [(2, "w2a", "2026-09-20T13:00:00", "BAL", "TEN", 24, 10), (2, "w2b", "2026-09-21T20:15:00", "LV", "KC", 17, 27),
                 (3, "w3a", "2026-09-27T13:00:00", "TEN", "KC", 13, 30), (3, "w3b", "2026-09-28T20:15:00", "BAL", "LV", 20, 17),
                 (4, "w4a", "2026-10-01T20:15:00", "KC", "BAL", None, None), (4, "w4b", "2026-10-04T13:00:00", "LV", "TEN", None, None)]
        con.executemany("INSERT INTO nfl_games (season, week, game_id, kickoff_utc, home_team, away_team, home_score, away_score) "
                        "VALUES (2026, ?, ?, ?, ?, ?, ?, ?)", games)
        for wk in (2, 3):
            for team in ("BAL", "TEN", "KC", "LV"):
                self.add_player(con, wk, team)
        con.commit()
        con.close()
        with open(self.dir / "raw" / "stats_player_week_2026.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["player_id", "season", "week", "season_type", "position", "team"])
            w.writeheader()
            w.writerow(dict(player_id="x", season=2026, week=3, season_type="REG", position="WR", team="KC"))

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def add_player(con, week, team, label=True):
        pid = f"{team}-w{week}"
        con.execute("INSERT INTO player_week_stats VALUES (2026, ?, ?, ?)", (week, pid, team))
        if label:
            con.execute("INSERT INTO labels_player_week VALUES (2026, ?, ?)", (week, pid))

    def sql(self, *statements):
        con = sqlite3.connect(self.db)
        for s in statements:
            con.execute(s)
        con.commit()
        con.close()

    def problems(self, week=4, as_of=None):
        con = ledger.connect(self.db)
        try:
            return tracker.played_games_not_loaded(con, 2026, week, utc((as_of or self.AS_OF)[:19]))
        finally:
            con.close()

    def run_log(self):
        """-> (exit code, stderr, O.D.D.S. was started)."""
        started = []

        def fake_run(cmd, **_kw):
            started.append(cmd)
            return mock.Mock(returncode=1, stdout="", stderr="stub")  # never gets far enough to write anything
        argv = ["log", "--season", "2026", "--week", "4", "--slot", "sun", "--as-of", self.AS_OF, "--db", str(self.db),
                "--predictions-dir", str(self.dir / "preds"), "--export-dir", str(self.dir / "export"),
                "--raw-dir", str(self.dir / "raw"), "--roster-raw-dir", str(self.dir / "raw_rosters"), "--skip-ownership"]
        err = io.StringIO()
        with mock.patch.object(tracker.subprocess, "run", side_effect=fake_run), contextlib.redirect_stderr(err), \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                rc = tracker.main(argv)
            except RuntimeError:  # the stubbed score_week "failing" = the freshness checks all passed
                rc = "reached O.D.D.S."
        return rc, err.getvalue(), bool(started)

    def assert_refused_with_nothing_written(self, expect):
        rc, err, started = self.run_log()
        self.assertEqual(rc, 2)
        self.assertFalse(started)                      # refused BEFORE O.D.D.S. ran
        self.assertIn("[REFUSED] the DB is missing data", err)
        self.assertIn(expect, err)
        self.assert_points_at_the_capped_load(err)
        con = sqlite3.connect(self.db)
        try:
            self.assertEqual(con.execute("SELECT COUNT(*) FROM tr_runs").fetchone()[0], 0)
        finally:
            con.close()
        self.assertFalse((self.dir / "preds").exists())

    def assert_points_at_the_capped_load(self, err):
        """The fix a refusal recommends must not itself pull week 4 into the DB."""
        self.assertIn("load_nflverse_into_history_SAFE_v3.py --seasons 2026 --through-week 3", err)
        self.assertIn("generate_labels_and_breakouts.py --seasons <all loaded seasons incl. 2026> --through-week 3", err)

    def test_prior_week_not_final_in_nfl_games_points_at_the_capped_load(self):
        self.sql("UPDATE nfl_games SET home_score = NULL WHERE game_id = 'w3b'")
        rc, err, started = self.run_log()
        self.assertEqual((rc, started), (2, False))
        self.assertIn("week 3 isn't fully final in nfl_games", err)
        self.assert_points_at_the_capped_load(err)

    def test_complete_db_passes_the_check(self):
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.run_log()[0], "reached O.D.D.S.")

    def test_week_being_logged_is_not_required_even_though_its_thursday_game_was_played(self):
        self.assertEqual(self.problems(), [])          # w4a kicked off Thursday; no week-4 rows in the DB
        self.assertEqual(self.problems(week=5, as_of="2026-10-05T15:00:00+00:00"),
                         ["week 4 BAL@KC: no player stats for BAL/KC", "week 4 TEN@LV: no player stats for TEN/LV"])

    def test_prior_week_game_with_no_stats_is_refused(self):
        """The Monday-night game: its score is in nfl_games and the stats CSV
        reaches week 3, so the older guards pass -- but its players never got loaded."""
        self.sql("DELETE FROM player_week_stats WHERE week = 3 AND team IN ('BAL', 'LV')")
        self.assertEqual(self.problems(), ["week 3 LV@BAL: no player stats for LV/BAL"])
        self.assert_refused_with_nothing_written("week 3 LV@BAL: no player stats for LV/BAL")

    def test_hole_in_an_earlier_week_and_a_half_loaded_game_are_both_caught(self):
        self.sql("DELETE FROM player_week_stats WHERE week = 2 AND team = 'KC'")
        self.assertEqual(self.problems(), ["week 2 KC@LV: no player stats for KC"])
        self.assert_refused_with_nothing_written("week 2 KC@LV: no player stats for KC")

    def test_stats_loaded_without_labels_is_refused(self):
        self.sql("DELETE FROM labels_player_week WHERE week = 3")
        self.assertEqual(self.problems(), ["week 3: 4 loaded player-week(s) have no labels_player_week row"])
        self.assert_refused_with_nothing_written("have no labels_player_week row")

    # ---- and the DB must hold NOTHING for the week being logged

    def load_thursday_game(self, labels=True):
        """What the loader does when run after week 4's Thursday game (BAL@KC)."""
        con = sqlite3.connect(self.db)
        for team in ("KC", "BAL"):
            for i in range(2):
                con.execute("INSERT INTO player_week_stats VALUES (2026, 4, ?, ?)", (f"{team}-w4-{i}", team))
                if labels:
                    con.execute("INSERT INTO labels_player_week VALUES (2026, 4, ?)", (f"{team}-w4-{i}",))
        con.commit()
        con.close()

    def target_rows(self, week=4):
        con = ledger.connect(self.db)
        try:
            return tracker.target_week_rows_in_db(con, 2026, week)
        finally:
            con.close()

    def assert_target_week_refusal(self, expect):
        rc, err, started = self.run_log()
        self.assertEqual(rc, 2)
        self.assertFalse(started)                      # refused BEFORE O.D.D.S. ran
        self.assertIn("[REFUSED] the DB already holds rows for the week being logged (2026 week 4)", err)
        self.assertIn(expect, err)
        self.assertIn("load with --through-week 3", err)
        con = sqlite3.connect(self.db)
        try:
            self.assertEqual(con.execute("SELECT COUNT(*) FROM tr_runs").fetchone()[0], 0)
        finally:
            con.close()
        self.assertFalse((self.dir / "preds").exists())

    def test_clean_target_week_passes(self):
        self.assertEqual(self.target_rows(), [])

    def test_stats_and_labels_for_the_week_being_logged_are_refused_naming_the_game(self):
        self.load_thursday_game()
        expect = "week 4 BAL@KC: 4 player_week_stats row(s), 4 labels_player_week row(s)"
        self.assertEqual(self.target_rows(), [expect])   # only the played game is named, not TEN@LV
        self.assert_target_week_refusal(expect)

    def test_stats_without_labels_for_the_week_being_logged_are_refused(self):
        self.load_thursday_game(labels=False)
        self.assert_target_week_refusal("week 4 BAL@KC: 4 player_week_stats row(s), 0 labels_player_week row(s)")

    def test_labels_without_stats_for_the_week_being_logged_are_refused(self):
        self.sql("INSERT INTO labels_player_week VALUES (2026, 4, 'orphan')")
        self.assert_target_week_refusal("week 4, no matching game: 0 player_week_stats row(s), 1 labels_player_week row(s)")

    def test_week_one_is_guarded_too(self):
        self.sql("INSERT INTO nfl_games (season, week, game_id, kickoff_utc, home_team, away_team) "
                 "VALUES (2026, 1, 'w1', '2026-09-10T20:15:00', 'KC', 'BAL')",
                 "INSERT INTO player_week_stats VALUES (2026, 1, 'kc1', 'KC')")
        self.assertEqual(self.target_rows(week=1), ["week 1 BAL@KC: 1 player_week_stats row(s), 0 labels_player_week row(s)"])
        con = ledger.connect(self.db)
        try:
            with self.assertRaises(tracker.Refused):
                tracker.check_data_fresh(con, None, 2026, 1, utc("2026-09-09T12:00:00"))
        finally:
            con.close()

    def test_postponed_game_that_has_not_kicked_off_is_not_required(self):
        self.sql("DELETE FROM player_week_stats WHERE week = 3 AND team IN ('BAL', 'LV')",
                 "UPDATE nfl_games SET kickoff_utc = '2026-10-06T20:15:00', home_score = NULL, away_score = NULL WHERE game_id = 'w3b'")
        self.assertEqual(self.problems(), [])

    def test_historical_team_codes_are_normalized_on_both_sides(self):
        self.sql("UPDATE nfl_games SET home_team = 'OAK' WHERE home_team = 'LV'", "UPDATE nfl_games SET away_team = 'OAK' WHERE away_team = 'LV'")
        self.assertEqual(tracker.norm_team("OAK"), "LV")
        self.assertEqual(self.problems(), [])


# ------------------------------------------- international week: slot pool

class TestSlotPool(unittest.TestCase):
    """The sun pool only holds players whose game kicks off at or after the
    slot's cutoff -- Thursday AND international/early-Sunday players are out,
    whenever the run happens."""

    # 2026 week 4: Thursday PIT@CLE, 9:30am ET London IND@WAS, then the 1 PM slate; DEN is on a bye here
    KICKOFFS = {"PIT": (kick("2026-10-01T20:15:00"), "CLE"), "CLE": (kick("2026-10-01T20:15:00"), "PIT"),
                "IND": (kick("2026-10-04T09:30:00"), "WAS"), "WAS": (kick("2026-10-04T09:30:00"), "IND"),
                "TEN": (kick("2026-10-04T13:00:00"), "BAL"), "BAL": (kick("2026-10-04T13:00:00"), "TEN"),
                "KC": (kick("2026-10-04T16:25:00"), "LV"), "LV": (kick("2026-10-04T16:25:00"), "KC")}
    SUN = utc("2026-10-04T17:00:00")
    THU = utc("2026-10-02T00:15:00")

    def pool(self, *teams):
        return [{"player_id": f"{t}-{i}", "team": t} for t in teams for i in range(2)]

    def test_sun_pool_excludes_thursday_and_international_players(self):
        kept, out = tracker.split_pool_at_cutoff(self.pool("PIT", "CLE", "IND", "WAS", "TEN", "BAL", "KC", "DEN"),
                                                 self.KICKOFFS, {}, self.SUN)
        self.assertEqual({r["team"] for r in out}, {"PIT", "CLE", "IND", "WAS"})
        self.assertEqual({r["team"] for r in kept}, {"TEN", "BAL", "KC", "DEN"})  # 1 PM game itself is in; a bye team is untouched

    def test_players_whose_team_has_no_game_are_split_off_first(self):
        playing = set(self.KICKOFFS)
        pool = self.pool("PIT", "TEN", "DEN", "KC") + [{"player_id": "traded-off-the-bye-team", "team": "DEN"},
                                                        {"player_id": "traded-onto-the-bye-team", "team": "KC"}]
        kept, idle = tracker.split_pool_no_game(pool, playing, {"traded-off-the-bye-team": "TEN", "traded-onto-the-bye-team": "DEN"})
        self.assertEqual(sorted(r["player_id"] for r in idle), ["DEN-0", "DEN-1", "traded-onto-the-bye-team"])
        self.assertEqual(len(kept), 7)                             # Thursday players are still here: that's the cutoff's job
        self.assertEqual(tracker.split_pool_no_game(pool[:4], playing, {}), (pool[:4], []))

    def test_teams_with_a_game_does_not_depend_on_a_usable_kickoff_time(self):
        con = mem_db()
        con.execute("CREATE TABLE nfl_games (season INTEGER, week INTEGER, game_id TEXT, kickoff_utc TEXT, home_team TEXT, "
                    "away_team TEXT, is_playoffs INTEGER DEFAULT 0)")
        con.executemany("INSERT INTO nfl_games VALUES (2026, 5, ?, ?, ?, ?, 0)",
                        [("a", "2026-10-11T13:00:00", "TEN", "BAL"), ("b", "not a time", "OAK", "DEN"), ("c", "", "KC", "PIT")])
        con.execute("INSERT INTO nfl_games VALUES (2026, 6, 'd', '2026-10-18T13:00:00', 'CAR', 'NO', 0)")
        self.assertEqual(tracker.teams_with_a_game(con, 2026, 5), {"TEN", "BAL", "LV", "DEN", "KC", "PIT"})

    def test_thu_pool_excludes_nobody(self):
        pool = self.pool("PIT", "IND", "TEN", "KC")
        kept, out = tracker.split_pool_at_cutoff(pool, self.KICKOFFS, {}, self.THU)
        self.assertEqual((kept, out), (pool, []))

    def test_team_is_resolved_like_the_kickoff_guard_roster_team_first(self):
        pool = [{"player_id": "traded-to-london", "team": "TEN"}, {"player_id": "traded-away", "team": "IND"}]
        kept, out = tracker.split_pool_at_cutoff(pool, self.KICKOFFS, {"traded-to-london": "WAS", "traded-away": "BAL"}, self.SUN)
        self.assertEqual([r["player_id"] for r in out], ["traded-to-london"])
        self.assertEqual([r["player_id"] for r in kept], ["traded-away"])


class TestLogInternationalWeek(unittest.TestCase):
    """CLI-level `log` for a week with an international game, O.D.D.S. itself
    replaced by a stub that writes a scored pool covering EVERY team -- which is
    what score_week.py does on a run made before any of the week's games."""

    TEAMS = ("PIT", "CLE", "IND", "WAS", "TEN", "BAL", "KC", "LV")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.db = self.dir / "t.db"
        (self.dir / "raw").mkdir()
        con = ledger.connect(self.db)
        con.execute("CREATE TABLE nfl_games (season INTEGER, week INTEGER, game_id TEXT, kickoff_utc TEXT, home_team TEXT, "
                    "away_team TEXT, home_score INTEGER, away_score INTEGER, is_playoffs INTEGER DEFAULT 0)")
        con.execute("INSERT INTO nfl_games VALUES (2026, 3, 'w3', '2026-09-27T13:00:00', 'PIT', 'CLE', 20, 17, 0)")
        con.execute("CREATE TABLE player_week_stats (season INTEGER, week INTEGER, player_id TEXT, team TEXT)")
        con.execute("CREATE TABLE labels_player_week (season INTEGER, week INTEGER, player_id TEXT)")
        for pid, team in (("pit1", "PIT"), ("cle1", "CLE")):
            con.execute("INSERT INTO player_week_stats VALUES (2026, 3, ?, ?)", (pid, team))
            con.execute("INSERT INTO labels_player_week VALUES (2026, 3, ?)", (pid,))
        con.executemany("INSERT INTO nfl_games (season, week, game_id, kickoff_utc, home_team, away_team) VALUES (2026, 4, ?, ?, ?, ?)",
                        [("thu", "2026-10-01T20:15:00", "CLE", "PIT"), ("london", "2026-10-04T09:30:00", "WAS", "IND"),
                         ("early", "2026-10-04T13:00:00", "BAL", "TEN"), ("late", "2026-10-04T16:25:00", "LV", "KC")])
        con.commit()
        con.close()
        cols = ["player_id", "season", "week", "season_type", "position", "team", "receptions", "receiving_yards", "target_share"]
        self.scored_pool = []
        with open(self.dir / "raw" / "stats_player_week_2026.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for t in self.TEAMS:
                for i, pos in enumerate(("RB", "RB", "WR", "WR", "WR", "TE")):
                    pid = f"{t}-{pos}{i}"
                    w.writerow(dict(player_id=pid, season=2026, week=3, season_type="REG", position=pos, team=t,
                                    receptions=i, receiving_yards=10 * i, target_share=0.1))
                    self.scored_pool.append({"player_id": pid, "name": pid, "pos": pos, "team": t,
                                             "score": round(0.9 - 0.01 * len(self.scored_pool), 4)})

    def tearDown(self):
        self.tmp.cleanup()

    ROSTER_FIELDS = ["season", "week", "gsis_id", "team", "position", "status", "rookie_year", "draft_number", "full_name", "yahoo_id"]

    def write_weekly_roster(self, overrides=(), week=4, skip=()):
        """A weekly roster file as nflverse writes it: an ACT row in `week` for every scored player on his own team,
        except the ids in `skip`; `overrides` are (gsis_id, team, position, status, full_name, yahoo_id) rows that
        replace a player's row (or add one)."""
        rows = {r["player_id"]: dict(season=2026, week=week, gsis_id=r["player_id"], team=r["team"], position=r["pos"], status="ACT")
                for r in self.scored_pool if r["player_id"] not in skip}
        for pid, team, pos, status, name, yahoo in overrides:
            rows[pid] = dict(season=2026, week=week, gsis_id=pid, team=team, position=pos, status=status, full_name=name, yahoo_id=yahoo)
        with open(self.dir / "raw" / "roster_weekly_2026.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=self.ROSTER_FIELDS)
            w.writeheader()
            w.writerows(rows.values())

    def fake_run(self, cmd, **_kw):
        if "rev-parse" in cmd:
            return mock.Mock(returncode=0, stdout="deadbeef\n", stderr="")
        self.score_week_cmd = cmd
        out = Path(cmd[cmd.index("--json-out") + 1])
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps({"scored_pool": self.scored_pool, "top": [], "model": {"git_commit": "m1"}})
        out.write_text(payload, encoding="utf-8")
        out.with_name(out.stem + "_shadow.json").write_text(payload, encoding="utf-8")
        return mock.Mock(returncode=0, stdout="", stderr="")

    def log(self, slot, as_of):
        argv = ["log", "--season", "2026", "--week", "4", "--slot", slot, "--as-of", as_of, "--db", str(self.db),
                "--predictions-dir", str(self.dir / "preds"), "--export-dir", str(self.dir / "export"),
                "--raw-dir", str(self.dir / "raw"), "--roster-raw-dir", str(self.dir / "raw_rosters"), "--skip-ownership"]
        with mock.patch.object(tracker.subprocess, "run", side_effect=self.fake_run), \
                contextlib.redirect_stdout(io.StringIO()):
            return tracker.main(argv)

    def rows(self, sql):
        con = sqlite3.connect(self.db)
        con.row_factory = sqlite3.Row
        try:
            return con.execute(sql).fetchall()
        finally:
            con.close()

    def test_sun_run_made_before_any_game_still_leaves_out_thursday_and_international_players(self):
        self.assertEqual(self.log("sun", "2026-09-30T15:00:00+00:00"), 0)   # Wednesday: nothing has kicked off
        run = self.rows("SELECT * FROM tr_runs")[0]
        self.assertEqual(run["kickoff_cutoff_utc"], "2026-10-04T17:00:00+00:00")   # 1 PM ET, not the 9:30 London game
        self.assertEqual({r["team"] for r in self.rows("SELECT team FROM tr_pool")}, {"TEN", "BAL", "KC", "LV"})
        self.assertEqual(run["pool_size"], 24)
        early_teams = ("PIT-", "CLE-", "IND-", "WAS-")
        picked = [r["player_id"] for r in self.rows("SELECT player_id FROM tr_predictions")]
        self.assertTrue(picked)
        self.assertFalse([p for p in picked if p.startswith(early_teams)])  # no model, baseline or dart pick from those games
        cfg = json.loads(run["run_config_json"])
        self.assertEqual(cfg["slot_rule"], tracker.SLOT_RULE)
        self.assertEqual(len(cfg["excluded_before_cutoff"]), 24)
        self.assertTrue(all(p.startswith(early_teams) for p in cfg["excluded_before_cutoff"]))
        self.assertIn("--weekly-roster", self.score_week_cmd)

    def test_sun_run_is_accepted_between_the_international_kickoff_and_one_pm(self):
        self.assertEqual(self.log("sun", "2026-10-04T16:59:00+00:00"), 0)
        self.assertEqual(self.log("sun", "2026-10-04T16:59:30+00:00"), 2)   # and only once

    def test_thu_run_keeps_the_whole_pool_international_players_included(self):
        self.assertEqual(self.log("thu", "2026-09-30T15:00:00+00:00"), 0)
        self.assertEqual({r["team"] for r in self.rows("SELECT team FROM tr_pool")}, set(self.TEAMS))
        self.assertEqual(json.loads(self.rows("SELECT run_config_json FROM tr_runs")[0][0])["excluded_before_cutoff"], [])


# ------------------------------------------------- injury designations: pool rule

INJURY_COLS = ["season", "season_type", "game_type", "team", "week", "gsis_id", "position", "full_name", "report_status",
               "practice_status"]


def injury_csv(rows):
    """rows: (week, gsis_id, report_status[, game_type]) -> the nflverse file's bytes."""
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=INJURY_COLS)
    w.writeheader()
    for week, pid, status, *rest in rows:
        w.writerow(dict(season=2026, season_type="REG", game_type=rest[0] if rest else "REG", team="X", week=week, gsis_id=pid,
                        position="WR", full_name=pid, report_status=status, practice_status="Limited Participation in Practice"))
    return buf.getvalue().encode("utf-8")


NOW = utc("2026-10-11T14:00:00")   # a Sunday, 07:00 Pacific
WEEK5_REPORT = injury_csv([(5, "out1", "Out"), (5, "dbt1", "Doubtful"), (5, "q1", "Questionable"), (5, "practice_only", ""),
                           (4, "last_week_out", "Out"), (5, "playoff_row", "Out", "WC")])
EXCLUDE = ("Out", "Doubtful")


def fetched(raw=WEEK5_REPORT, age_hours=8, ok=True, error=None):
    return lambda season: {"ok": ok, "raw_bytes": raw if ok else None, "error": error, "url": "u",
                           "last_modified": (NOW - timedelta(hours=age_hours)) if (ok and age_hours is not None) else None}


# what score_week.py writes as JSON, cut down to what its markdown renderer reads
PREDICTION_OUTPUT = {"season": 2026, "week": 5, "generated_at": "t", "model": {"filename": "m.joblib", "git_commit": "abc"},
          "counts": dict(total_eligible=3, after_position_filter=3, stable_scored=3, released_from_offseason_suppression=0,
                         unavailable_suppressed=0, already_played=0, team_changed_suppressed=0, new_competitor_suppressed=0,
                         new_competitor_via_production_only=0, new_competitor_via_draft_only=0, new_competitor_via_both=0),
          "top": [{"rank": 1, "player_id": "a", "name": "Alpha One", "pos": "WR", "team": "MIN", "score": 0.6134},
                  {"rank": 2, "player_id": "b", "name": "Bravo Two", "pos": "RB", "team": "KC", "score": 0.5},
                  {"rank": 3, "player_id": "c", "name": "Charlie Three", "pos": "TE", "team": "TB", "score": 0.4}]}


class TestInjuryDesignations(unittest.TestCase):
    def resolve(self, fetch, espn=None):
        with mock.patch("sys.stderr"):
            return injuries.resolve(2026, 5, NOW, CFG["run"]["injury_report_max_age_hours"], espn, fetch=fetch)

    def test_rule_is_out_plus_doubtful_and_the_nightly_update_fits_the_age_limit(self):
        self.assertEqual(CFG["run"]["pool_exclude_injury_statuses"], ["Out", "Doubtful"])
        self.assertGreater(CFG["run"]["injury_report_max_age_hours"], 8)    # 06:00 UTC update, 14:00 UTC run
        self.assertLess(CFG["run"]["injury_report_max_age_hours"], 24)      # yesterday's file must count as missing

    def test_parse_week_keeps_only_this_weeks_regular_season_designations(self):
        status, n = injuries.parse_week(WEEK5_REPORT, 2026, 5)
        self.assertEqual(status, {"out1": "Out", "dbt1": "Doubtful", "q1": "Questionable"})
        self.assertEqual(n, 4)   # practice-only row is listed, has no designation; week 4 and the playoff row are not this report

    def test_fresh_official_report_decides_and_espn_is_only_a_cross_check(self):
        r = self.resolve(fetched(), espn={"out1": "OUT", "espn_only": "OUT", "q1": "QUESTIONABLE", "x": "ACTIVE", "ir": "INJURY_RESERVE"})
        self.assertEqual((r["source"], r["reason"]), ("nflverse", None))
        self.assertEqual(r["status"], {"out1": "Out", "dbt1": "Doubtful", "q1": "Questionable"})
        self.assertEqual(r["espn"], {"out1": "Out", "espn_only": "Out", "q1": "Questionable"})
        self.assertEqual(r["sha256"], hashlib.sha256(WEEK5_REPORT).hexdigest())

    def test_missing_nightly_update_falls_back_to_espn(self):
        for fetch, why in ((fetched(age_hours=26), "nightly update is missing"),
                           (fetched(ok=False, error="HTTP 503"), "fetch failed (HTTP 503)"),
                           (fetched(raw=injury_csv([(4, "a", "Out")])), "no rows for 2026 week 5"),
                           (fetched(age_hours=None), "age is unknown"),
                           (fetched(raw=b"\xff\xfe not a csv"), "could not be parsed")):
            with self.subTest(why=why):
                r = self.resolve(fetch, espn={"espn_only": "OUT", "d": "DOUBTFUL", "x": "ACTIVE"})
                self.assertEqual(r["source"], "espn-fallback")
                self.assertIn(why, r["reason"])
                self.assertEqual(r["status"], {"espn_only": "Out", "d": "Doubtful"})

    def test_no_source_at_all_is_recorded_as_unavailable_and_excludes_nobody(self):
        for espn in (None, {}):   # no snapshot / a snapshot from before the status was parsed
            r = self.resolve(fetched(ok=False, error="ConnectionError"), espn=espn)
            self.assertEqual((r["source"], r["status"]), ("unavailable", {}))

    def test_fetch_never_raises(self):
        session = mock.Mock()
        session.get.side_effect = ConnectionError("down")
        got = injuries.fetch_nflverse(2026, session=session)
        self.assertFalse(got["ok"])
        self.assertIn("ConnectionError", got["error"])
        session.get.side_effect = None
        session.get.return_value = mock.Mock(status_code=200, content=b"x", headers={"Last-Modified": "Sun, 04 Oct 2026 13:08:58 GMT"})
        self.assertEqual(injuries.fetch_nflverse(2026, session=session)["last_modified"], utc("2026-10-04T13:08:58"))

    def test_split_pool_and_disagreements(self):
        pool = [{"player_id": p, "name": p} for p in ("out1", "dbt1", "q1", "healthy", "espn_only")]
        kept, held = injuries.split_pool(pool, {"out1": "Out", "dbt1": "Doubtful", "q1": "Questionable"}, EXCLUDE)
        self.assertEqual([r["player_id"] for r in kept], ["q1", "healthy", "espn_only"])   # Questionable stays in
        self.assertEqual(held, {"out1": "Out", "dbt1": "Doubtful"})
        d = injuries.disagreements(pool, {"out1": "Out", "dbt1": "Doubtful", "q1": "Questionable"},
                                   {"out1": "Out", "espn_only": "Out", "q1": "Questionable"}, EXCLUDE)
        self.assertEqual(d, [{"player_id": "dbt1", "name": "dbt1", "nflverse": "Doubtful", "espn": None},
                             {"player_id": "espn_only", "name": "espn_only", "nflverse": None, "espn": "Out"}])
        self.assertEqual(injuries.disagreements(pool, None, {"out1": "Out"}, EXCLUDE), [])


class TestInjuryRuleShared(unittest.TestCase):
    """The one Out/Doubtful definition tracker.py and score_week.py both use (from 2026-10-18)."""

    def test_rule_comes_from_hit_config_and_questionable_stays_in(self):
        exclude, max_age, espn_age = injuries.rule()
        self.assertEqual((exclude, max_age, espn_age), (("Out", "Doubtful"), CFG["run"]["injury_report_max_age_hours"],
                                                        CFG["run"]["ownership_max_age_hours"]))
        self.assertEqual(injuries.rule(CFG), injuries.rule())
        self.assertEqual(injuries.excluded_ids({"a": "Out", "b": "Doubtful", "c": "Questionable", "d": ""}, exclude),
                         {"a": "Out", "b": "Doubtful"})
        kept, out = injuries.split_pool([{"player_id": p} for p in "abcz"], {"a": "Out", "b": "Doubtful", "c": "Questionable"}, exclude)
        self.assertEqual(([r["player_id"] for r in kept], out), (["c", "z"], {"a": "Out", "b": "Doubtful"}))

    def test_designations_travel_to_score_week_in_a_file_unchanged(self):
        with mock.patch("sys.stderr"):
            inj = injuries.resolve(2026, 5, NOW, 20, None, fetch=fetched())
        rec = injuries.designations_record(inj, ("Out", "Doubtful"), "tracker")
        self.assertEqual(rec["excluded"], {"out1": "Out", "dbt1": "Doubtful"})     # q1 (Questionable) isn't in it
        self.assertEqual((rec["source"], rec["provided_by"], rec["nflverse_sha256"]), ("nflverse", "tracker", inj["sha256"]))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "d.json"
            injuries.write_designations(path, rec)
            self.assertEqual(injuries.read_designations(path), json.loads(json.dumps(rec)))
            path.write_text(json.dumps({"source": "nflverse"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                injuries.read_designations(path)                                       # never a silent "nobody is out"

    def ownership_db(self, taken_at, statuses):
        con = ledger.connect(":memory:")
        sid = con.execute("INSERT INTO tr_ownership_snapshots (taken_at, source, ok) VALUES (?, 'espn', 1)", (taken_at,)).lastrowid
        for pid, st in statuses.items():
            con.execute("INSERT INTO tr_ownership (snapshot_id, source, external_id, player_id, percent_owned, injury_status) "
                        "VALUES (?, 'espn', ?, ?, 10.0, ?)", (sid, pid, pid, st))
        con.commit()
        self.addCleanup(con.close)
        return con

    def test_score_week_on_its_own_uses_the_same_sources_and_fallback(self):
        con = self.ownership_db("2026-10-11T13:30:00+00:00", {"out1": "ACTIVE", "espn_out": "OUT"})
        with mock.patch("sys.stderr"):
            rec = injuries.resolve_standalone(con, 2026, 5, NOW, fetch=fetched())
            self.assertEqual((rec["source"], rec["excluded"], rec["provided_by"]),
                             ("nflverse", {"out1": "Out", "dbt1": "Doubtful"}, "score_week"))
            down = injuries.resolve_standalone(con, 2026, 5, NOW, fetch=fetched(ok=False, error="HTTP 503"))
            self.assertEqual((down["source"], down["excluded"]), ("espn-fallback", {"espn_out": "Out"}))
            stale = self.ownership_db("2026-10-09T13:30:00+00:00", {"espn_out": "OUT"})          # 48h: past the 36h limit
            none = injuries.resolve_standalone(stale, 2026, 5, NOW, fetch=fetched(ok=False, error="HTTP 503"))
            self.assertEqual((none["source"], none["excluded"]), ("unavailable", {}))
            bare = sqlite3.connect(":memory:")                                                  # no snapshot tables at all
            self.assertEqual(injuries.resolve_standalone(bare, 2026, 5, NOW, fetch=fetched())["source"], "nflverse")
            bare.close()

    def test_full_designations_keep_questionable_and_the_standalone_rule_is_built_from_them(self):
        con = self.ownership_db("2026-10-11T13:30:00+00:00", {"espn_out": "OUT"})
        with mock.patch("sys.stderr"):
            full = injuries.resolve_designations(con, 2026, 5, NOW, fetch=fetched())
            rec = injuries.resolve_standalone(con, 2026, 5, NOW, fetch=fetched())
        self.assertEqual(full["status"], {"out1": "Out", "dbt1": "Doubtful", "q1": "Questionable"})
        self.assertEqual(rec, injuries.designations_record(full, ("Out", "Doubtful"), "score_week"))

    def test_markdown_lists_who_was_not_ranked_only_when_someone_was(self):
        plain = render_markdown_report(PREDICTION_OUTPUT)
        self.assertEqual(render_markdown_report(dict(PREDICTION_OUTPUT, injury_watch_list=[], injury_rule={"source": "nflverse"},
                                                     counts=dict(PREDICTION_OUTPUT["counts"], injury_out_doubtful=0))), plain)
        out = dict(PREDICTION_OUTPUT, injury_rule={"source": "nflverse"}, counts=dict(PREDICTION_OUTPUT["counts"], injury_out_doubtful=2),
                   injury_watch_list=[{"player_id": "x", "name": "Hurt Back", "pos": "RB", "team": "TEN", "status": "Out"},
                                      {"player_id": "y", "name": "Iffy End", "pos": "TE", "team": "KC", "status": "Doubtful"}])
        md = render_markdown_report(out)
        self.assertIn("- Out/Doubtful on the injury report, not ranked: 2", md)
        self.assertTrue(md.endswith("## Out/Doubtful (not ranked)\n\n_Designated on the NFL injury report (nflverse) when this "
                                    "was generated; Questionable players are ranked as usual._\n\n- Hurt Back (RB, TEN): Out\n"
                                    "- Iffy End (TE, KC): Doubtful\n"), md)
        self.assertIn("| 1 | Alpha One | WR | MIN | 0.6134 |", md)                # the ranking itself is untouched


class TestEspnInjuryStatus(unittest.TestCase):
    def test_status_is_parsed_stored_and_optional(self):
        payload = espn_payload()
        payload["players"][0]["player"]["injuryStatus"] = "OUT"
        payload["players"][1]["player"]["injuryStatus"] = "ACTIVE"
        ok, _reason, rows = ownership.validate_espn(payload)
        self.assertTrue(ok)                                      # players with no injuryStatus don't fail validation
        self.assertEqual([r["injury_status"] for r in rows[:3]], ["OUT", "ACTIVE", None])
        con = mem_db()
        fetch = lambda season: {"ok": True, "error": None, "http_status": 200, "url": "u", "raw_bytes": b"{}", "rows": rows}
        with tempfile.TemporaryDirectory() as d:
            s = ownership.take_snapshot(con, 2026, d, crosswalk={"1000": "g0", "1001": "g1", "1002": "g2"}, espn_fetch=fetch,
                                        include_sleeper=False)
        self.assertEqual(ownership.injury_status_by_player(con, s["espn_snapshot_id"]), {"g0": "OUT", "g1": "ACTIVE"})

    def test_existing_db_gets_the_column_and_old_snapshots_read_as_no_status(self):
        con = sqlite3.connect(":memory:")
        con.row_factory = sqlite3.Row
        con.execute("CREATE TABLE tr_ownership (snapshot_id INTEGER NOT NULL, source TEXT NOT NULL, external_id TEXT NOT NULL, "
                    "player_id TEXT, name TEXT, position TEXT, team TEXT, percent_owned REAL, percent_change REAL, "
                    "trending_count INTEGER, PRIMARY KEY (snapshot_id, source, external_id))")
        con.execute("INSERT INTO tr_ownership (snapshot_id, source, external_id, player_id, percent_owned) VALUES (7, 'espn', '1', 'g1', 99.0)")
        ledger.init_schema(con)
        self.assertIn("injury_status", ledger.table_columns(con, "tr_ownership"))
        self.assertEqual(ownership.injury_status_by_player(con, 7), {})
        self.assertEqual(ownership.ownership_by_player(con, 7), {"g1": 99.0})


class TestScoreWeekNoGame(unittest.TestCase):
    """model/score_week.py's own bye-week exclusion: the pieces that can be tested without a model file."""

    def test_scheduled_teams_come_from_the_schedule_not_from_kickoff_times(self):
        con = sqlite3.connect(":memory:")
        con.row_factory = sqlite3.Row
        con.execute("CREATE TABLE nfl_games (season INTEGER, week INTEGER, game_id TEXT, kickoff_utc TEXT, home_team TEXT, "
                    "away_team TEXT, is_playoffs INTEGER DEFAULT 0)")
        con.executemany("INSERT INTO nfl_games VALUES (2026, 5, ?, ?, ?, ?, ?)",
                        [("a", "2026-10-11T13:00:00", "TEN", "BAL", 0), ("b", "", "OAK", "DEN", 0), ("p", "2027-01-16T13:00:00", "SF", "GB", 1)])
        self.assertEqual(load_scheduled_teams(con, 2026, 5), {"TEN", "BAL", "LV", "DEN"})   # historical code normalized; playoff game ignored
        self.assertEqual(load_scheduled_teams(con, 2026, 6), set())                         # schedule not loaded: the check is skipped

    def test_markdown_gains_one_line_only_when_someone_was_left_out(self):
        plain = render_markdown_report(PREDICTION_OUTPUT)
        zero = dict(PREDICTION_OUTPUT, counts=dict(PREDICTION_OUTPUT["counts"], no_game=0))
        self.assertEqual(render_markdown_report(zero), plain)            # a week without byes reads exactly as before
        some = dict(PREDICTION_OUTPUT, counts=dict(PREDICTION_OUTPUT["counts"], no_game=40))
        md = render_markdown_report(some)
        self.assertIn("- No game this week (bye), not scored: 40", md)
        self.assertEqual(md.replace("- No game this week (bye), not scored: 40\n", ""), plain)


class TestScoreWeekOffRoster(unittest.TestCase):
    """score_week.py's off-roster check (from 2026-10-15), shared with the tracker's pool rule v3."""

    def roster(self, rows):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        path = Path(d.name) / "roster_weekly_2026.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["season", "week", "gsis_id", "team", "status"])
            w.writeheader()
            for season, week, pid, team, status in rows:
                w.writerow(dict(season=season, week=week, gsis_id=pid, team=team, status=status))
        return path

    def test_released_retired_unsigned_and_dropped_players_are_off_a_roster_bye_teams_are_not(self):
        path = self.roster([
            (2026, 5, "cut", "PHI", "ACT"), (2026, 6, "cut", "PHI", "CUT"),        # released this week
            (2026, 5, "released_earlier", "PHI", "CUT"),                             # released last week: no week-6 row at all
            (2026, 6, "ret", "DAL", "RET"),
            (2026, 1, "dropped", "LV", "DEV"),                                        # LV has week-6 rows, he doesn't
            (2026, 6, "lv_active", "LV", "ACT"),
            (2026, 5, "on_bye", "MIA", "ACT"),                                        # MIA on a bye: no week-6 rows for anyone
            (2026, 6, "practice", "JAX", "DEV"), (2026, 6, "inactive", "JAX", "INA"), (2026, 6, "exempt", "GB", "EXE"),
            (2026, 7, "next_week_cut", "JAX", "CUT"), (2026, 6, "next_week_cut", "JAX", "ACT"),   # a later week is ignored
            (2025, 17, "last_season_only", "NE", "ACT")])                            # other seasons are ignored
        latest, teams = load_roster_presence(path, 2026, 6)
        self.assertEqual(teams, {"PHI", "DAL", "LV", "JAX", "GB"})
        why = {pid: off_roster_reason(pid, latest, teams, 6) for pid in (
            "cut", "released_earlier", "ret", "dropped", "lv_active", "on_bye", "practice", "inactive", "exempt", "next_week_cut",
            "last_season_only", "never_heard_of")}
        self.assertEqual(why, {
            "cut": "CUT (week 6, PHI)", "released_earlier": "CUT (week 5, PHI)", "ret": "RET (week 6, DAL)",
            "dropped": "no week-6 row; last row week 1 DEV LV, which has week-6 rows",
            "lv_active": None, "on_bye": None, "practice": None, "inactive": None,
            "exempt": None,                                   # on a roster; the availability gate takes him (EXE)
            "next_week_cut": None, "last_season_only": "no roster row this season", "never_heard_of": "no roster row this season"})
        self.assertIn("EXE", UNAVAILABLE_STATUSES)

    def test_markdown_gains_one_line_only_when_someone_was_left_out(self):
        plain = render_markdown_report(PREDICTION_OUTPUT)
        self.assertEqual(render_markdown_report(dict(PREDICTION_OUTPUT, counts=dict(PREDICTION_OUTPUT["counts"], off_roster=0))), plain)
        md = render_markdown_report(dict(PREDICTION_OUTPUT, counts=dict(PREDICTION_OUTPUT["counts"], off_roster=20)))
        self.assertIn("- Not on an NFL roster (released, retired or unsigned), not scored: 20", md)
        self.assertEqual(md.replace("- Not on an NFL roster (released, retired or unsigned), not scored: 20\n", ""), plain)


class TestScoreWeekPoolRuleV4(unittest.TestCase):
    """score_week.py's pool rule v4 decisions (from 2026 week 8), on the week 7 cases that prompted them."""

    def test_jacobs_week_7_exempt_on_the_weekly_roster_but_no_yahoo_status_is_ranked(self):
        # nflverse kept him EXE in week 7 after his reinstatement; Yahoo showed no status. 5 games, all for GB.
        self.assertEqual(classify_v4("EXE", "", ["GB", "GB", "GB"], "GB", 5), ("released", True))
        self.assertEqual(classify_v4("EXE", "Q", ["GB", "GB", "GB"], "GB", 5), ("released", True))   # may play: in
        # Yahoo saying nothing about him (unmatched, or no Yahoo source) leaves the long-term status standing, as in v3
        self.assertEqual(classify_v4("EXE", None, ["GB", "GB", "GB"], "GB", 5), ("unavailable", False))

    def test_espn_day_to_day_but_yahoo_exempt_stays_out(self):
        # ESPN said DAY_TO_DAY through the weeks he really was exempt; ESPN is not an input here at all, Yahoo decides
        self.assertEqual(classify_v4("EXE", "CEL", ["GB", "GB", "GB"], "GB", 5), ("unavailable", False))
        for yahoo in ("O", "IR", "IR-R", "PUP-R", "NFI-R", "SUSP", "NA", "SOMETHING-NEW"):   # out, or unknown: no override
            self.assertEqual(classify_v4("RES", yahoo, ["GB"] * 3, "GB", 5), ("unavailable", False), yahoo)
        self.assertEqual(classify_v4("RSN", "", ["GB"] * 3, "GB", 5), ("unavailable", False))   # not overridable

    def test_reserve_and_yahoo_doubtful_stays_out(self):
        # the pool rule is yes/no and leaves Doubtful players out: Yahoo D never overrules (startsit differs on purpose)
        self.assertEqual(classify_v4("RES", "D", ["GB", "GB", "GB"], "GB", 5), ("unavailable", False))
        self.assertTrue(yahoo_status.known("D"))
        self.assertIn("D", yahoo_status.OUT)
        self.assertFalse(yahoo_status.overrides("CUT", ""))

    def test_marvin_harrison_jr_week_7_ari_ari_hou_is_team_changed(self):
        # traded to HOU, one game there: the recency release would have ranked him on two Arizona games
        self.assertEqual(window_team_check(["ARI", "ARI", "HOU"], "HOU"), "mixed_window")
        self.assertEqual(classify_v4("ACT", None, ["ARI", "ARI", "HOU"], "HOU", 5), ("mixed_window", False))

    def test_all_three_window_games_on_the_current_team_is_released(self):
        self.assertEqual(classify_v4("ACT", None, ["HOU", "HOU", "HOU"], "HOU", 5), ("released", False))
        self.assertEqual(classify_v4("ACT", "", ["HOU", "HOU", "HOU"], "HOU", 3), ("released", False))
        self.assertEqual(classify_v4("ACT", None, ["HOU", "HOU", "HOU"], "HOU", 2), (None, False))   # on to new-competitor
        self.assertIsNone(window_team_check(["OAK", "OAK", "OAK"], "LV"))       # one franchise, normalized codes

    def test_offseason_movers_with_few_games_and_players_traded_this_week(self):
        # week 7: Dameon Pierce (production #1) and Audric Estime (#25), windows reaching into last season's team
        self.assertEqual(classify_v4("ACT", None, ["KC", "PHI", "PHI"], "PHI", 2), ("mixed_window", False))
        self.assertEqual(classify_v4("ACT", None, ["NO", "NO", "CLE"], "CLE", 1), ("mixed_window", False))
        # most recent game for another team: the v3 test, now whatever the game count (Jared Wayne, HOU -> MIA)
        self.assertEqual(classify_v4("ACT", None, ["HOU", "HOU", "HOU"], "MIA", 5), ("team_changed", False))
        # a Yahoo override still goes through the team check
        self.assertEqual(classify_v4("SUS", "", ["NYJ", "NYJ", "GB"], "GB", 4), ("mixed_window", True))

    def test_without_a_roster_team_nothing_is_compared(self):
        self.assertEqual(classify_v4("ACT", None, ["ARI", "ARI", "HOU"], None, 5), ("released", False))
        self.assertEqual(classify_v4(None, None, ["ARI", "ARI", "HOU"], None, 1), (None, False))

    def test_markdown_gains_lines_only_for_a_v4_output(self):
        plain = render_markdown_report(PREDICTION_OUTPUT)          # an output without the v4 counts reads as before
        v4 = dict(PREDICTION_OUTPUT, counts=dict(PREDICTION_OUTPUT["counts"], mixed_window_suppressed=31,
                                                 yahoo_status_overrides=1))
        md = render_markdown_report(v4)
        lines = ["- Long-term roster status overruled by Yahoo's current status (scored): 1\n",
                 "- Mixed-team trailing window suppressed: 31\n"]
        for line in lines:
            self.assertIn(line, md)
        for line in lines:
            md = md.replace(line, "")
        self.assertEqual(md, plain)


class TestYahooStatusSources(unittest.TestCase):
    """yahoo_status.py: which Yahoo statuses a run may use (pool rule v4)."""

    AS_OF = utc("2026-10-29T14:00:00")

    def db(self, snapshots):
        con = mem_db()
        con.execute("CREATE TABLE lg_snapshots (snapshot_id INTEGER PRIMARY KEY, taken_at TEXT, resource TEXT, ok INTEGER)")
        con.execute("CREATE TABLE lg_rosters (snapshot_id INTEGER, player_id TEXT, status TEXT)")
        for sid, taken, ok, rows in snapshots:
            con.execute("INSERT INTO lg_snapshots VALUES (?, ?, 'rosters', ?)", (sid, taken, ok))
            con.executemany("INSERT INTO lg_rosters VALUES (?, ?, ?)", [(sid, p, s) for p, s in rows])
        return con

    def test_the_newest_good_snapshot_before_the_run_is_used(self):
        con = self.db([(1, "2026-10-28T13:35:00+00:00", 1, [("a", "Q")]),
                       (2, "2026-10-29T13:35:00+00:00", 1, [("a", ""), ("b", "IR"), ("c", None), (None, "Q")]),
                       (3, "2026-10-29T13:50:00+00:00", 0, [("a", "O")]),             # failed
                       (4, "2026-10-29T15:00:00+00:00", 1, [("a", "O")])])            # after the run
        by, rec = yahoo_status.roster_statuses(con, self.AS_OF)
        self.assertEqual(by, {"a": "", "b": "IR"})                                     # NULL status / no gsis id: unknown
        self.assertEqual((rec["snapshot_id"], rec["used"], rec["n"]), (2, True, 2))

    def test_a_stale_or_status_less_snapshot_says_nothing(self):
        by, rec = yahoo_status.roster_statuses(self.db([(1, "2026-10-27T13:35:00+00:00", 1, [("a", "")])]), self.AS_OF)
        self.assertEqual((by, rec["used"], rec["reason"]), ({}, False, "the newest roster snapshot is 48h old (limit 36h)"))
        by, rec = yahoo_status.roster_statuses(self.db([(1, "2026-10-29T13:35:00+00:00", 1, [("a", None)])]), self.AS_OF)
        self.assertEqual((by, rec["used"]), ({}, False))
        self.assertIn("no player statuses", rec["reason"])
        by, rec = yahoo_status.roster_statuses(mem_db(), self.AS_OF)                   # no league tables at all
        self.assertEqual((by, rec["used"]), ({}, False))

    def test_the_live_availability_fetch_wins_over_the_morning_snapshot(self):
        con = self.db([(1, "2026-10-29T13:35:00+00:00", 1, [("dropped", "IR"), ("kept", "Q")])])
        view = {"status": "ok", "by_player": {"dropped": {"player_status": None}, "fa": {"player_status": "NA"},
                                              "odd": {"player_status": "XX"}}}
        rec = yahoo_status.collect(con, self.AS_OF, view)
        self.assertEqual(rec["status_by_player"], {"dropped": "", "fa": "NA", "kept": "Q", "odd": "XX"})
        self.assertEqual((rec["available"], rec["unknown_codes"]), ({"status": "ok", "n": 3}, ["XX"]))
        failed = yahoo_status.collect(con, self.AS_OF, {"status": "unavailable", "by_player": {}})
        self.assertEqual(failed["status_by_player"], {"dropped": "IR", "kept": "Q"})

    def test_every_known_code_is_either_may_play_or_out(self):
        self.assertFalse(yahoo_status.MAY_PLAY & yahoo_status.OUT)
        self.assertTrue(yahoo_status.known("") and yahoo_status.known("CEL") and not yahoo_status.known("XX"))

    def test_an_older_availability_table_gains_the_status_column_and_stays_append_only(self):
        old = sqlite3.connect(":memory:")
        self.addCleanup(old.close)
        old.execute("CREATE TABLE tr_league_availability (snapshot_id INTEGER NOT NULL, external_id TEXT NOT NULL, player_id TEXT, "
                    "match_method TEXT, name TEXT, position TEXT, team TEXT, status TEXT NOT NULL, waiver_date TEXT, "
                    "PRIMARY KEY (snapshot_id, external_id))")
        old.execute("INSERT INTO tr_league_availability VALUES (1, 'x', NULL, NULL, 'n', 'RB', 'KC', 'FA', NULL)")
        ledger.init_schema(old)
        ledger.init_schema(old)                                                       # twice is harmless
        self.assertEqual(old.execute("SELECT player_status FROM tr_league_availability").fetchall(), [(None,)])
        with self.assertRaisesRegex(sqlite3.DatabaseError, "UPDATE on tr_league_availability is blocked"):
            old.execute("UPDATE tr_league_availability SET player_status=''")


class TestPoolRuleV5(unittest.TestCase):
    """yahoo_status.roster_conflict (pool rule v5, from 2026 week 10): Yahoo against an ACT row of the weekly roster,
    on the week 9 cases that prompted it. Teams are given in nflverse codes unless the test is about Yahoo's."""

    KNOWN = {"ARI", "BAL", "NO", "LV", "LA", "JAX", "WAS", "PHI", "HOU", "DEN"}

    def conflict(self, row, season_teams, yahoo, yahoo_team):
        return yahoo_status.roster_conflict(row, season_teams, yahoo, yahoo_team, self.KNOWN, norm_team)

    def test_kendre_miller_week_9_waived_still_act_on_the_weekly_roster_yahoo_na_is_off_roster(self):
        # Sunday 11-08: nflverse ACT NO week 9 (rewritten to CUT two days later), Yahoo NA, editorial team still NO
        got = self.conflict((9, "ACT", "NO"), {"NO"}, "NA", "NO")
        self.assertEqual(got[:2], ("off_roster", None))
        self.assertIn("Yahoo NA", got[2])
        self.assertIn("ACT (week 9, NO)", got[2])
        # Thursday 11-05, before the release: Yahoo had no status -- nothing changes (his thu ranking stands as logged)
        self.assertIsNone(self.conflict((9, "ACT", "NO"), {"NO"}, "", "NO"))

    def test_practice_squad_na_and_other_statuses_are_left_alone(self):
        # NA is routine for a practice-squad player (46 scored player-runs in weeks 6-9, 5 of them elevated and played)
        self.assertIsNone(self.conflict((9, "DEV", "PHI"), {"PHI"}, "NA", "PHI"))
        # a long-term status is the availability gate's business (v4), not v5's
        self.assertIsNone(self.conflict((9, "RES", "PHI"), {"PHI"}, "NA", "PHI"))
        # Yahoo saying nothing, or something other than NA, changes nothing
        for yahoo in (None, "", "Q", "O", "IR"):
            self.assertIsNone(self.conflict((9, "ACT", "NO"), {"NO"}, yahoo, "NO"), yahoo)
        self.assertIsNone(self.conflict(None, set(), "NA", "NO"))              # no weekly row: v3's check decides

    def test_jacoby_brissett_moved_to_a_team_nflverse_never_had_him_on_is_a_team_change_not_off_roster(self):
        # Sunday 11-08: nflverse ACT ARI week 9, Yahoo BAL (ESPN too); nflverse later wrote ARI CUT wk 9, BAL wk 10
        got = self.conflict((9, "ACT", "ARI"), {"ARI"}, "", "BAL")
        self.assertEqual(got[:2], ("team_changed", "BAL"))
        # through v4's team check with Yahoo's team as his roster team: team-change suppressed, whatever his game count
        self.assertEqual(classify_v4("ACT", "", ["ARI", "ARI", "ARI"], got[1], 9), ("team_changed", False))
        self.assertEqual(classify_v4("ACT", "", ["ARI", "ARI", "ARI"], got[1], 1), ("team_changed", False))

    def test_a_traded_player_nflverse_already_moved_is_not_touched(self):
        # traded ARI -> BAL and nflverse has caught up (a BAL row) while Yahoo still shows ARI: nflverse is newer
        self.assertIsNone(self.conflict((9, "ACT", "BAL"), {"ARI", "BAL"}, "", "ARI"))
        # both caught up: they agree
        self.assertIsNone(self.conflict((9, "ACT", "BAL"), {"ARI", "BAL"}, "", "BAL"))
        # traded and Yahoo NA for a day: NA wins only on an ACT row -- and he would be off this week's roster anyway
        self.assertEqual(self.conflict((9, "ACT", "BAL"), {"ARI", "BAL"}, "NA", "BAL")[0], "off_roster")

    def test_yahoo_team_codes_are_mapped_and_unknown_ones_never_decide(self):
        self.assertIsNone(self.conflict((9, "ACT", "LA"), {"LA"}, "", "LAR"))     # Yahoo's code for the Rams
        self.assertIsNone(self.conflict((9, "ACT", "JAX"), {"JAX"}, "", "Jac"))
        self.assertIsNone(self.conflict((9, "ACT", "WAS"), {"WAS"}, "", "WSH"))
        self.assertIsNone(self.conflict((9, "ACT", "LV"), {"OAK"}, "", "LV"))     # historical code crosswalked
        self.assertIsNone(self.conflict((9, "ACT", "LV"), {"LV"}, "", "XYZ"))     # not an nflverse team: ignored
        self.assertIsNone(self.conflict((9, "ACT", "LV"), {"LV"}, "", None))      # no team from Yahoo: nothing to compare
        self.assertIsNone(self.conflict((9, "ACT", "LV"), {"LV"}, "", ""))
        self.assertEqual(yahoo_status.nflverse_team_code("lar"), "LA")

    def test_the_tracker_split_applies_the_status_check_as_its_own_guarantee(self):
        latest = {"miller": (9, "ACT", "NO"), "squad": (9, "DEV", "PHI"), "fine": (9, "ACT", "DEN")}
        pool = [{"player_id": p} for p in latest]
        kept, off = tracker.split_pool_off_roster(pool, latest, {"NO", "PHI", "DEN"}, 9,
                                                  {"miller": "NA", "squad": "NA", "fine": ""})
        self.assertEqual([r["player_id"] for r in kept], ["squad", "fine"])
        self.assertEqual(list(off), ["miller"])
        self.assertIn("Yahoo NA", off["miller"])
        kept, off = tracker.split_pool_off_roster(pool, latest, {"NO", "PHI", "DEN"}, 9)   # no Yahoo statuses: v3 as before
        self.assertEqual((len(kept), off), (3, {}))

    def test_collect_carries_yahoo_teams_live_first_and_summary_leaves_the_maps_out(self):
        con = mem_db()
        con.execute("CREATE TABLE lg_snapshots (snapshot_id INTEGER PRIMARY KEY, taken_at TEXT, resource TEXT, ok INTEGER)")
        con.execute("CREATE TABLE lg_rosters (snapshot_id INTEGER, player_id TEXT, status TEXT, team TEXT)")
        con.execute("INSERT INTO lg_snapshots VALUES (1, '2026-11-08T14:35:00+00:00', 'rosters', 1)")
        con.executemany("INSERT INTO lg_rosters VALUES (1, ?, ?, ?)", [("a", "", "NO"), ("b", "Q", "ARI"), ("c", "", None)])
        view = {"status": "ok", "by_player": {"b": {"player_status": "", "team": "BAL"}, "d": {"player_status": "NA", "team": "NO"}}}
        rec = yahoo_status.collect(con, utc("2026-11-08T15:29:00"), view)
        self.assertEqual(rec["team_by_player"], {"a": "NO", "b": "BAL", "d": "NO"})   # live wins; no team says nothing
        s = yahoo_status.summary(rec)
        self.assertNotIn("team_by_player", s)
        self.assertEqual((s["n_players"], s["n_teams"]), (4, 3))
        old = mem_db()                                                                 # lg_rosters without a team column
        old.execute("CREATE TABLE lg_rosters (snapshot_id INTEGER, player_id TEXT, status TEXT)")
        self.assertEqual(yahoo_status.roster_teams(old, 1), {})

    def test_season_teams_come_from_this_seasons_rows_through_the_week(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "roster_weekly_2026.csv"
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["season", "week", "gsis_id", "team", "status"])
                w.writerows([(2025, 17, "p", "KC", "ACT"), (2026, 1, "p", "ARI", "ACT"), (2026, 9, "p", "ARI", "ACT"),
                             (2026, 10, "p", "BAL", "ACT"), (2026, 9, "q", "NO", "ACT"), (2026, 9, "", "DEN", "ACT")])
            teams, known = load_roster_season_teams(str(path), 2026, 9)
        self.assertEqual(teams, {"p": {"ARI"}, "q": {"NO"}})        # last season and later weeks left out
        self.assertEqual(known, {"ARI", "NO", "DEN"})

    def test_markdown_gains_lines_only_for_a_v5_output(self):
        plain = render_markdown_report(PREDICTION_OUTPUT)
        v5 = dict(PREDICTION_OUTPUT, counts=dict(PREDICTION_OUTPUT["counts"], off_roster=3, yahoo_off_roster=1,
                                                 yahoo_team_changed=1))
        md = render_markdown_report(v5)
        self.assertIn("  - of them, per Yahoo (NA) while the weekly roster still says active: 1\n", md)
        self.assertIn("  - of the team-changed, on a new team per Yahoo that the weekly roster doesn't show yet: 1\n", md)
        zero = dict(PREDICTION_OUTPUT, counts=dict(PREDICTION_OUTPUT["counts"], yahoo_off_roster=0, yahoo_team_changed=0))
        self.assertEqual(render_markdown_report(zero), plain)       # nothing to say, nothing added


class TestPredictionMarkdownFlags(unittest.TestCase):
    def test_flags_are_display_only(self):
        plain = render_markdown_report(PREDICTION_OUTPUT)
        self.assertEqual(render_markdown_report(PREDICTION_OUTPUT, None, None), plain)
        self.assertEqual(render_markdown_report(PREDICTION_OUTPUT, {}, None), plain)       # nobody flagged, no note: unchanged
        flagged = render_markdown_report(PREDICTION_OUTPUT, {"a": "OUT", "c": "DOUBTFUL", "not_in_top": "OUT"}, "Injury flags: note.")
        self.assertIn("| 1 | Alpha One **(OUT)** | WR | MIN | 0.6134 |", flagged)
        self.assertIn("| 2 | Bravo Two | RB | KC | 0.5000 |", flagged)
        self.assertIn("| 3 | Charlie Three **(DOUBTFUL)** | TE | TB | 0.4000 |", flagged)
        self.assertIn("Injury flags: note.", flagged)
        # taking the flags and the note back out gives the original report: same rows, order, ranks and scores
        undone = flagged.replace(" **(OUT)**", "").replace(" **(DOUBTFUL)**", "").replace("Injury flags: note.\n\n", "")
        self.assertEqual(undone, plain)


class TestLogInjuryPoolRule(TestLogInternationalWeek):
    """CLI-level `log` on a live (no --as-of) run with the injury report stubbed:
    Out/Doubtful players are out of the pool for every model, the run records
    what was excluded and why, and the prediction JSON is untouched."""

    # the parent's own tests run once, there
    test_sun_run_made_before_any_game_still_leaves_out_thursday_and_international_players = None
    test_sun_run_is_accepted_between_the_international_kickoff_and_one_pm = None
    test_thu_run_keeps_the_whole_pool_international_players_included = None

    NOW = utc("2026-10-04T14:00:00")   # Sunday 07:00 Pacific, before the 1 PM ET cutoff
    REPORT = injury_csv([(4, "TEN-RB0", "Out"), (4, "BAL-WR2", "Doubtful"), (4, "KC-TE5", "Questionable"),
                         (4, "IND-RB0", "Out"), (3, "LV-RB0", "Out")])

    def fake_run(self, cmd, **_kw):
        if "rev-parse" in cmd:
            return mock.Mock(returncode=0, stdout="deadbeef\n", stderr="")
        out = Path(cmd[cmd.index("--json-out") + 1])
        out.parent.mkdir(parents=True, exist_ok=True)
        self.designations = injuries.read_designations(cmd[cmd.index("--injury-designations") + 1])
        self.yahoo_passed = yahoo_status.read(cmd[cmd.index("--yahoo-status") + 1])
        getattr(self, "order", []).append("score_week")
        if getattr(self, "honor_designations", False):        # what the real score_week.py does with them
            withheld = self.designations["excluded"]
            self.unranked = [dict(r, status=withheld[r["player_id"]]) for r in self.scored_pool if r["player_id"] in withheld]
            self.scored_pool = [r for r in self.scored_pool if r["player_id"] not in withheld]
        top = [dict(r, rank=i) for i, r in enumerate(self.scored_pool, start=1)]
        payload = json.dumps(dict(PREDICTION_OUTPUT, week=4, scored_pool=self.scored_pool, top=top,
                                  injury_watch_list=getattr(self, "unranked", []),
                                  no_game_watch_list=getattr(self, "unscored", []),
                                  off_roster_watch_list=getattr(self, "unscored_off", []), **getattr(self, "v4_lists", {})))
        for path in (out, out.with_name(out.stem + "_shadow.json")):
            path.write_text(payload, encoding="utf-8")
            path.with_suffix(".md").write_text("as score_week.py wrote it", encoding="utf-8")
        self.json_as_written = payload
        return mock.Mock(returncode=0, stdout=getattr(self, "score_week_stdout", ""), stderr="")

    def add_espn_snapshot(self, statuses, owned=None, no_row=()):
        """One ESPN snapshot row per scored player: 10% owned unless `owned` says otherwise; none at all for `no_row`."""
        con = ledger.connect(self.db)
        sid = con.execute("INSERT INTO tr_ownership_snapshots (taken_at, source, ok) VALUES ('2026-10-04T13:30:00+00:00', 'espn', 1)").lastrowid
        for r in self.scored_pool:
            if r["player_id"] in no_row:
                continue
            con.execute("INSERT INTO tr_ownership (snapshot_id, source, external_id, player_id, percent_owned, injury_status) "
                        "VALUES (?, 'espn', ?, ?, ?, ?)", (sid, r["player_id"], r["player_id"], (owned or {}).get(r["player_id"], 10.0),
                                                           statuses.get(r["player_id"], "ACTIVE")))
        con.commit()
        con.close()

    # ---- bye weeks: a team with no game

    def add_bye_team(self):
        """Six CAR players near the top of what O.D.D.S. scored; CAR has no game in this fixture's week 4."""
        self.scored_pool[2:2] = [{"player_id": f"CAR-{pos}{i}", "name": f"CAR-{pos}{i}", "pos": pos, "team": "CAR", "score": 0.95}
                                 for i, pos in enumerate(("RB", "RB", "WR", "WR", "WR", "TE"))]

    def test_bye_week_players_are_out_of_the_pool_for_every_model_recorded_and_flagged(self):
        self.add_bye_team()
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("6 scored player(s) left out of the pool: their team has no game in week 4 -- teams ['CAR']", out)
        self.assertEqual({r["team"] for r in self.rows("SELECT team FROM tr_pool")}, {"TEN", "BAL", "KC", "LV"})
        picks = self.rows("SELECT DISTINCT model_name, player_id FROM tr_predictions")
        self.assertEqual({r["model_name"] for r in picks}, {"odds_prod", "odds_shadow", "heuristic", "last_week", "dart"})
        self.assertFalse([r for r in picks if r["player_id"].startswith("CAR-")])
        cfg = self.run_config()
        self.assertEqual(cfg["pool_rule"], tracker.POOL_RULE)
        self.assertEqual(cfg["excluded_no_game"], sorted(f"CAR-{pos}{i}" for i, pos in enumerate(("RB", "RB", "WR", "WR", "WR", "TE"))))
        self.assertEqual(cfg["injury"]["excluded"], {"TEN-RB0": "Out", "BAL-WR2": "Doubtful"})    # the injury rule still runs
        for stem in ("2026_week04", "2026_week04_shadow"):
            self.assertEqual((self.dir / "preds" / f"{stem}.json").read_text(encoding="utf-8"), self.json_as_written)   # JSON untouched
            md = (self.dir / "preds" / f"{stem}.md").read_text(encoding="utf-8")
            self.assertIn("| 3 | CAR-RB0 **(BYE)** | RB | CAR | 0.9500 |", md)    # rank and score exactly as scored
            self.assertIn("**(BYE)** = his team has no game this week.", md)
            self.assertIn("TEN-RB0 **(OUT)**", md)
            self.assertIn("Injury flags:", md)

    def test_players_score_week_left_unscored_for_a_bye_are_recorded_with_the_run_too(self):
        """Since 2026-10-08 score_week.py excludes bye-week players itself: they never reach the scored pool."""
        self.unscored = [{"player_id": "CAR-QB0", "name": "CAR-QB0", "pos": "QB", "team": "CAR", "reason": "bye"}]
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("1 player(s) not scored by O.D.D.S. at all: their team has no game in week 4", out)
        self.assertEqual(self.run_config()["excluded_no_game"], ["CAR-QB0"])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_pool")[0][0], 22)     # same pool as without him

    def test_bye_players_caught_by_either_side_end_up_in_one_recorded_list(self):
        self.unscored = [{"player_id": "CAR-QB0", "name": "CAR-QB0", "pos": "QB", "team": "CAR", "reason": "bye"}]
        self.add_bye_team()                    # six more that (as before the change) reached the scored pool
        self.assertEqual(self.log_live(self.fresh, "--skip-ownership")[0], 0)
        excluded = self.run_config()["excluded_no_game"]
        self.assertEqual(len(excluded), 7)
        self.assertIn("CAR-QB0", excluded)
        self.assertFalse([r for r in self.rows("SELECT player_id FROM tr_pool") if r["player_id"].startswith("CAR-")])

    def test_bye_flag_does_not_need_an_injury_report(self):
        """An --as-of run fetches no injury report, but the schedule alone says who is on a bye."""
        self.add_bye_team()
        self.assertEqual(self.log("sun", "2026-10-04T14:00:00+00:00"), 0)
        self.assertEqual(len(self.run_config()["excluded_no_game"]), 6)
        md = (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8")
        self.assertIn("CAR-TE5 **(BYE)**", md)
        self.assertNotIn("Injury flags:", md)
        self.assertNotIn("**(OUT)**", md)

    def test_roster_team_decides_who_is_on_a_bye(self):
        self.add_bye_team()
        self.write_weekly_roster([("CAR-RB0", "LV", "RB", "ACT", "", ""),     # traded to a team that plays
                                  ("KC-RB0", "CAR", "RB", "ACT", "", "")])    # traded onto the bye team
        self.assertEqual(self.log_live(self.fresh, "--skip-ownership")[0], 0)
        cfg = self.run_config()
        self.assertIn("KC-RB0", cfg["excluded_no_game"])
        self.assertNotIn("CAR-RB0", cfg["excluded_no_game"])
        pool = {r["player_id"] for r in self.rows("SELECT player_id FROM tr_pool")}
        self.assertIn("CAR-RB0", pool)
        self.assertNotIn("KC-RB0", pool)

    def test_pool_player_with_no_ownership_row_stays_in_the_sleeper_pool_flagged_as_unknown(self):
        """A player skipped by the ESPN parser, or simply absent from ESPN's list: not dropped, not treated as 0%."""
        self.add_espn_snapshot({}, owned={"KC-RB0": 80.0, "KC-RB1": 49.9, "KC-WR2": 50.0}, no_row=("LV-WR3", "TEN-TE5"))
        rc, out = self.log_live(self.fresh)
        self.assertEqual(rc, 0)
        pool = {r["player_id"]: (r["percent_owned"], r["in_u50"]) for r in self.rows("SELECT * FROM tr_pool")}
        self.assertEqual(pool["LV-WR3"], (None, 1))        # unknown: in, with NULL ownership as the flag
        self.assertEqual(pool["TEN-TE5"], (None, 1))
        self.assertEqual(pool["KC-RB1"], (49.9, 1))
        self.assertEqual(pool["KC-RB0"], (80.0, 0))        # known to be over the line: still out
        self.assertEqual(pool["KC-WR2"], (50.0, 0))        # the line itself is strict, as before
        cfg = self.run_config()
        self.assertEqual(cfg["sleeper_pool_rule"], tracker.SLEEPER_POOL_RULE)
        self.assertEqual(cfg["ownership_unknown_in_sleeper_pool"], ["LV-WR3", "TEN-TE5"])
        self.assertIn("2 of them ownership unknown", out)
        self.assertIn("TEN-TE5 (ownership unknown)", out)  # flagged where the picks are listed
        run = self.rows("SELECT * FROM tr_runs")[0]
        self.assertEqual((run["pool_size"], run["ownership_matched"]), (22, 20))
        u50_picks = {r["player_id"] for r in self.rows("SELECT player_id FROM tr_predictions WHERE pick_set LIKE 'u50%'")}
        self.assertTrue(u50_picks <= {p for p, (_o, in_u50) in pool.items() if in_u50})
        self.assertFalse(u50_picks & {"KC-RB0", "KC-WR2"})
        con = ledger.connect(self.db)
        try:
            lines = report.sleeper_pool_lines(con, [run])
            self.assertIn("week 4 `sun` run:** 20 players, 2 of them with **ownership unknown**", lines[0])
            self.assertEqual({r["player_id"] for r in tracker.rebuild_dart_sets(con, run["run_id"])["u50_k10"][0]},
                             {p for p, (_o, in_u50) in pool.items() if in_u50})   # dart draws see the same pool at scoring time
        finally:
            con.close()

    def test_no_snapshot_at_all_still_means_no_sleeper_pool_not_everyone_unknown(self):
        self.assertEqual(self.log_live(self.fresh, "--skip-ownership")[0], 0)
        self.assertEqual(self.rows("SELECT COALESCE(SUM(in_u50), 0) FROM tr_pool")[0][0], 0)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_predictions WHERE pick_set LIKE 'u50%'")[0][0], 0)
        self.assertEqual(self.run_config()["ownership_unknown_in_sleeper_pool"], [])

    league_fetch = None   # a test that wants the league view sets this to a stand-in for league_availability.fetch

    def log_live(self, fetch, *extra):
        argv = ["log", "--season", "2026", "--week", "4", "--slot", "sun", "--db", str(self.db),
                "--predictions-dir", str(self.dir / "preds"), "--export-dir", str(self.dir / "export"),
                "--raw-dir", str(self.dir / "raw"), "--injuries-raw-dir", str(self.dir / "raw_injuries"),
                "--roster-raw-dir", str(self.dir / "raw_rosters"),
                "--league-raw-dir", str(self.dir / "raw_league"), "--league-key", LEAGUE_KEY,
                *(() if self.league_fetch else ("--skip-league-availability",)), *extra]
        out = io.StringIO()
        with mock.patch.object(tracker.subprocess, "run", side_effect=self.fake_run), \
                mock.patch.object(tracker, "utcnow", return_value=self.NOW), \
                mock.patch.object(tracker.injuries, "fetch_nflverse", side_effect=fetch), \
                mock.patch.object(tracker.league_availability, "fetch",
                                  side_effect=self.league_fetch or AssertionError("a test must never reach Yahoo")), \
                mock.patch("sys.stderr"), contextlib.redirect_stdout(out):
            rc = tracker.main(argv)
        return rc, out.getvalue()

    def fresh(self, season):
        return {"ok": True, "raw_bytes": self.REPORT, "error": None, "url": "u", "last_modified": self.NOW - timedelta(hours=8)}

    def run_config(self):
        return json.loads(self.rows("SELECT run_config_json FROM tr_runs")[0][0])

    # ---- not on an NFL roster: pool rule v3

    def off_roster_fixture(self):
        """Four scored players who are not on a roster: released, retired, never on a 2026 roster, and dropped
        from a team that has week-4 rows."""
        self.write_weekly_roster([("TEN-RB1", "TEN", "RB", "CUT", "", ""), ("KC-WR2", "KC", "WR", "RET", "", "")],
                                 skip=("LV-WR3", "BAL-TE5"))
        with open(self.dir / "raw" / "roster_weekly_2026.csv", "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=self.ROSTER_FIELDS).writerow(
                dict(season=2026, week=3, gsis_id="BAL-TE5", team="BAL", position="TE", status="DEV"))
        return {"TEN-RB1": "CUT (week 4, TEN)", "KC-WR2": "RET (week 4, KC)", "LV-WR3": "no roster row this season",
                "BAL-TE5": "no week-4 row; last row week 3 DEV BAL, which has week-4 rows"}

    def test_players_not_on_a_roster_are_out_of_the_pool_for_every_model_recorded_and_flagged(self):
        off = self.off_roster_fixture()
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("4 scored player(s) left out of the pool: not on an NFL roster", out)
        pool = {r["player_id"] for r in self.rows("SELECT player_id FROM tr_pool")}
        self.assertFalse(pool & set(off))
        self.assertEqual(len(pool), 18)                                      # 24 after the cutoff, minus 4 off, minus Out/Doubtful
        self.assertFalse([r for r in self.rows("SELECT player_id FROM tr_predictions") if r["player_id"] in off])
        cfg = self.run_config()
        self.assertEqual(cfg["pool_rule"], "exclude-no-game-off-roster-out-doubtful-v5")
        self.assertEqual(cfg["excluded_off_roster"], off)
        roster_bytes = (self.dir / "raw" / "roster_weekly_2026.csv").read_bytes()
        self.assertTrue(cfg["off_roster"]["applied"])
        self.assertEqual(cfg["off_roster"]["weekly_roster_sha256"], hashlib.sha256(roster_bytes).hexdigest())
        kept = self.dir / "raw_rosters" / cfg["off_roster"]["weekly_roster_file"]
        self.assertEqual(gzip.decompress(kept.read_bytes()), roster_bytes)    # the exact file, kept beside the run
        self.assertEqual(cfg["off_roster"]["yahoo_crosscheck"], {"checked": False, "reason": "league availability skipped"})
        for stem in ("2026_week04", "2026_week04_shadow"):
            self.assertEqual((self.dir / "preds" / f"{stem}.json").read_text(encoding="utf-8"), self.json_as_written)   # JSON untouched
            md = (self.dir / "preds" / f"{stem}.md").read_text(encoding="utf-8")
            self.assertIn("TEN-RB1 **(FA)**", md)
            self.assertIn("**(FA)** = not on an NFL roster per nflverse's weekly roster", md)

    def test_fa_outranks_bye_and_injury_flags(self):
        self.write_weekly_roster([("TEN-RB0", "TEN", "RB", "CUT", "", "")])   # also Out on this fixture's injury report
        self.assertEqual(self.log_live(self.fresh, "--skip-ownership")[0], 0)
        md = (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8")
        self.assertIn("TEN-RB0 **(FA)**", md)
        self.assertNotIn("TEN-RB0 **(OUT)**", md)

    def test_players_score_week_left_unscored_as_off_roster_are_recorded_with_the_run(self):
        self.write_weekly_roster()
        self.unscored_off = [{"player_id": "PHI-QB9", "name": "Released QB", "pos": "QB", "team": "PHI",
                              "roster": "CUT (week 4, PHI)", "reason": "not on an NFL roster"}]
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("1 player(s) not scored by O.D.D.S. at all: not on an NFL roster", out)
        self.assertEqual(self.run_config()["excluded_off_roster"], {"PHI-QB9": "CUT (week 4, PHI)"})
        self.assertNotIn("**(FA)**", (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8"))   # nobody to flag

    def test_an_implausibly_incomplete_roster_file_refuses_the_run(self):
        self.write_weekly_roster(skip=[r["player_id"] for r in self.scored_pool[8:]])     # most players have no row
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 2)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_runs")[0][0], 0)
        self.assertFalse((self.dir / "preds" / "2026_week04.json").exists())

    def test_score_week_skipping_its_check_refuses_the_run(self):
        self.write_weekly_roster()
        self.score_week_stdout = f"{OFF_ROSTER_WARNING_TAG} would put 40 of 48 candidates off an NFL roster\n"
        self.assertEqual(self.log_live(self.fresh, "--skip-ownership")[0], 2)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_runs")[0][0], 0)

    def test_without_a_roster_file_the_run_is_logged_and_says_the_rule_was_not_applied(self):
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("the off-roster pool rule could not be applied", out)
        cfg = self.run_config()
        self.assertEqual((cfg["excluded_off_roster"], cfg["off_roster"]["applied"], cfg["off_roster"]["weekly_roster_sha256"]),
                         ({}, False, None))

    def test_yahoo_status_is_a_recorded_cross_check_that_decides_nothing(self):
        self.off_roster_fixture()
        self.write_weekly_roster([("TEN-RB1", "TEN", "RB", "CUT", "Cut Guy", "601"), ("KC-RB0", "KC", "RB", "DEV", "Squad Guy", "602")])

        def league(league_key):
            rows = [dict(external_id="601", name="Cut Guy", position="RB", team="MIA", status="FA", waiver_date=None, player_status=None),
                    dict(external_id="602", name="Squad Guy", position="RB", team="KC", status="FA", waiver_date=None, player_status="NA")]
            return {"ok": True, "http_status": 200, "raw_bytes": b"{}", "rows": rows, "n_pages": 1, "error": None, "url": "u"}
        self.league_fetch = league
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        cc = self.run_config()["off_roster"]["yahoo_crosscheck"]
        self.assertTrue(cc["checked"])
        self.assertEqual(cc["off_roster_but_yahoo_not_na"], [{"player_id": "TEN-RB1", "name": "Cut Guy", "nflverse": "CUT (week 4, TEN)",
                                                              "yahoo_status": None, "yahoo_team": "MIA"}])
        self.assertEqual(cc["yahoo_na_but_on_a_roster"], [{"player_id": "KC-RB0", "name": "KC-RB0", "nflverse": "DEV (week 4, KC)",
                                                           "yahoo_team": "KC"}])
        self.assertIn("[ROSTER] sources disagree on Cut Guy: nflverse CUT (week 4, TEN) vs Yahoo MIA status none -- nflverse decides", out)
        pool = {r["player_id"] for r in self.rows("SELECT player_id FROM tr_pool")}
        self.assertNotIn("TEN-RB1", pool)          # nflverse decides: out, whatever Yahoo says
        self.assertIn("KC-RB0", pool)              # a practice-squad player Yahoo marks NA stays in

    def test_pool_rule_v5_an_act_player_yahoo_marks_na_is_out_and_teams_reach_score_week(self):
        # Kendre Miller, week 9 sun: ACT on the weekly roster, NA in the league-availability fetch. score_week.py's
        # stand-in here doesn't apply v5, so this is the tracker's own guarantee catching him (FA) -- and the record.
        self.write_weekly_roster([("KC-RB0", "KC", "RB", "ACT", "Waived Back", "801"), ("KC-WR2", "KC", "WR", "DEV", "Squad Wideout", "802"),
                                  ("TEN-WR2", "TEN", "WR", "ACT", "Moved Wideout", "803")])

        def league(league_key):
            rows = [dict(external_id="801", name="Waived Back", position="RB", team="KC", status="FA", waiver_date=None, player_status="NA"),
                    dict(external_id="802", name="Squad Wideout", position="WR", team="KC", status="FA", waiver_date=None, player_status="NA"),
                    dict(external_id="803", name="Moved Wideout", position="WR", team="LAR", status="FA", waiver_date=None, player_status=None)]
            return {"ok": True, "http_status": 200, "raw_bytes": b"{}", "rows": rows, "n_pages": 1, "error": None, "url": "u"}
        self.league_fetch = league
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertEqual(self.yahoo_passed["team_by_player"], {"KC-RB0": "KC", "KC-WR2": "KC", "TEN-WR2": "LAR"})
        pool = {r["player_id"] for r in self.rows("SELECT player_id FROM tr_pool")}
        self.assertNotIn("KC-RB0", pool)
        self.assertIn("KC-WR2", pool)             # practice squad + NA: kept, as before
        self.assertIn("TEN-WR2", pool)             # the team check is score_week.py's; the tracker never re-decides it
        cfg = self.run_config()
        self.assertEqual(cfg["pool_rule"], "exclude-no-game-off-roster-out-doubtful-v5")
        self.assertIn("Yahoo NA", cfg["excluded_off_roster"]["KC-RB0"])
        self.assertEqual(cfg["yahoo_status"]["n_teams"], 3)
        self.assertNotIn("team_by_player", cfg["yahoo_status"])
        md = (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8")
        self.assertIn("KC-RB0 **(FA)**", md)

    def test_pool_rule_v5_conflicts_from_score_week_are_recorded_with_espn_beside_them(self):
        self.write_weekly_roster()
        self.add_espn_snapshot({"KC-RB0": "ACTIVE"})
        self.unscored_off = [{"player_id": "KC-RB0", "name": "Waived Back", "pos": "RB", "team": "KC",
                              "roster": "Yahoo NA (...) while the weekly roster says ACT (week 4, KC)", "source": "yahoo"}]
        self.scored_pool = [r for r in self.scored_pool if r["player_id"] != "KC-RB0"]
        self.v4_lists = {
            "yahoo_roster_rule": {"rule": yahoo_status.ROSTER_RULE, "status_check": True, "team_check": True, "reason": None},
            "yahoo_roster_conflicts": [
                {"player_id": "KC-RB0", "name": "Waived Back", "pos": "RB", "nflverse": "ACT KC (week 4)", "yahoo_status": "NA",
                 "yahoo_team": "KC", "outcome": "off_roster", "team": None, "why": "Yahoo NA ..."},
                {"player_id": "BAL-QB9", "name": "Moved Passer", "pos": "QB", "nflverse": "ACT ARI (week 4)", "yahoo_status": "",
                 "yahoo_team": "BAL", "outcome": "team_changed", "team": "BAL", "why": "Yahoo lists him on BAL ..."}]}
        rc, out = self.log_live(self.fresh)
        self.assertEqual(rc, 0)
        rec = self.run_config()["yahoo_roster"]
        self.assertEqual((rec["rule"], rec["team_check"]), (yahoo_status.ROSTER_RULE, True))
        self.assertEqual([(c["player_id"], c["outcome"], c["espn"]) for c in rec["conflicts"]],
                         [("KC-RB0", "off_roster", "ACTIVE"), ("BAL-QB9", "team_changed", None)])
        self.assertIn("[YAHOO] pool rule v5: Waived Back -- weekly roster ACT KC (week 4), Yahoo NA KC, ESPN ACTIVE -- not on a "
                      "roster, not scored", out)
        self.assertIn("[YAHOO] pool rule v5: Moved Passer -- weekly roster ACT ARI (week 4), Yahoo no status BAL -- on BAL per "
                      "Yahoo, team check: team_changed", out)
        self.assertIn("Yahoo NA", self.run_config()["excluded_off_roster"]["KC-RB0"])

    # ---- pool rule v4: Yahoo's status in score_week.py's availability gate, the team check (from 2026 week 8)

    def add_roster_snapshot(self, rows, taken_at="2026-10-04T13:35:00+00:00"):
        con = ledger.connect(self.db)
        con.execute("CREATE TABLE IF NOT EXISTS lg_snapshots (snapshot_id INTEGER PRIMARY KEY, taken_at TEXT, resource TEXT, ok INTEGER)")
        con.execute("CREATE TABLE IF NOT EXISTS lg_rosters (snapshot_id INTEGER, player_id TEXT, status TEXT)")
        sid = con.execute("INSERT INTO lg_snapshots (taken_at, resource, ok) VALUES (?, 'rosters', 1)", (taken_at,)).lastrowid
        con.executemany("INSERT INTO lg_rosters VALUES (?, ?, ?)", [(sid, p, s) for p, s in rows])
        con.commit()
        con.close()
        return sid

    def test_yahoo_statuses_are_collected_and_reach_score_week_before_it_runs(self):
        self.write_weekly_roster([("LV-TE5", "LV", "TE", "ACT", "Dropped End", "703"), ("PIT-WR3", "PIT", "WR", "DEV", "Squad Wideout", "704")])
        sid = self.add_roster_snapshot([("KC-RB0", "Q"), ("TEN-WR2", ""), ("LV-TE5", "IR"), ("BAL-RB1", None)])
        self.order = []

        def league(league_key):
            self.order.append("yahoo")
            rows = [dict(external_id="703", name="Dropped End", position="TE", team="LV", status="FA", waiver_date=None, player_status=None),
                    dict(external_id="704", name="Squad Wideout", position="WR", team="PIT", status="W", waiver_date="2026-10-06",
                         player_status="NA")]
            return {"ok": True, "http_status": 200, "raw_bytes": b"{}", "rows": rows, "n_pages": 1, "error": None, "url": "u"}
        self.league_fetch = league
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertEqual(self.order, ["yahoo", "score_week"])                     # fetched once, before O.D.D.S. runs
        self.assertEqual(self.yahoo_passed["status_by_player"],
                         {"KC-RB0": "Q", "TEN-WR2": "", "LV-TE5": "", "PIT-WR3": "NA"})   # live wins; NULL = unknown
        self.assertEqual((self.yahoo_passed["rostered"]["snapshot_id"], self.yahoo_passed["rostered"]["used"]), (sid, True))
        self.assertEqual(self.yahoo_passed["available"], {"status": "ok", "n": 2})
        self.assertIn("[YAHOO] statuses for 4 player(s): rostered from snapshot", out)
        cfg = self.run_config()
        self.assertEqual(cfg["pool_rule"], tracker.POOL_RULE)
        self.assertEqual((cfg["yahoo_status"]["n_players"], cfg["yahoo_status"]["rule"]), (4, yahoo_status.VERSION))
        self.assertNotIn("status_by_player", cfg["yahoo_status"])                   # the map stays out of the export
        self.assertEqual(sorted(r["player_status"] for r in self.rows("SELECT player_status FROM tr_league_availability")), ["", "NA"])

    def test_overruled_and_kept_out_long_term_statuses_are_recorded_with_espn_beside_them(self):
        self.write_weekly_roster()
        self.scored_pool = [r for r in self.scored_pool if r["player_id"] != "KC-WR2"]
        self.add_espn_snapshot({"KC-RB0": "ACTIVE"})
        con = ledger.connect(self.db)
        con.execute("INSERT INTO tr_ownership (snapshot_id, source, external_id, player_id, percent_owned, injury_status) "
                    "VALUES (1, 'espn', 'KC-WR2', 'KC-WR2', 5.0, 'DAY_TO_DAY')")
        con.commit()
        con.close()
        self.v4_lists = {
            "yahoo_status_override_list": [{"player_id": "KC-RB0", "name": "Reinstated Back", "pos": "RB", "team": "KC",
                                            "weekly_roster_status": "EXE", "yahoo_status": "", "reason": "overruled"}],
            "unavailable_watch_list": [
                {"player_id": "KC-WR2", "name": "Exempt Receiver", "pos": "WR", "team": "KC", "status": "EXE", "yahoo_status": "CEL"},
                {"player_id": "BAL-RB9", "name": "Hurt Back", "pos": "RB", "team": "BAL", "status": "RES", "yahoo_status": None},
                {"player_id": "TEN-TE9", "name": "Nfi End", "pos": "TE", "team": "TEN", "status": "RSN", "yahoo_status": ""}],
            "mixed_window_watch_list": [{"player_id": "LV-RB9", "name": "Moved Back", "pos": "RB", "old_team": "LV",
                                         "new_team": "LV", "window_teams": ["KC", "LV", "LV"]}],
            "team_changed_watch_list": [{"player_id": "BAL-WR9", "name": "Traded Receiver", "pos": "WR", "old_team": "KC",
                                         "new_team": "BAL", "window_teams": ["KC", "KC", "KC"]}],
            "new_competitor_watch_list": [{"player_id": "PIT-RB9", "name": "Crowded Back", "pos": "RB", "team": "PIT"}]}
        rc, out = self.log_live(self.fresh)
        self.assertEqual(rc, 0)
        cfg = self.run_config()
        self.assertEqual(cfg["yahoo_status"]["overrides"], [{"player_id": "KC-RB0", "name": "Reinstated Back", "weekly_roster": "EXE",
                                                             "yahoo": "", "espn": "ACTIVE"}])
        self.assertEqual(cfg["yahoo_status"]["kept_out"], {                                  # RSN is not overridable: not here
            "BAL-RB9": {"name": "Hurt Back", "weekly_roster": "RES", "yahoo": None, "espn": None},
            "KC-WR2": {"name": "Exempt Receiver", "weekly_roster": "EXE", "yahoo": "CEL", "espn": "DAY_TO_DAY"}})
        self.assertEqual(cfg["excluded_unavailable"], {"BAL-RB9": "RES", "KC-WR2": "EXE", "TEN-TE9": "RSN"})
        self.assertEqual(cfg["excluded_mixed_window"], {"LV-RB9": {"window_teams": ["KC", "LV", "LV"], "roster_team": "LV"}})
        self.assertEqual(cfg["excluded_team_changed"], {"BAL-WR9": {"window_teams": ["KC", "KC", "KC"], "roster_team": "BAL"}})
        self.assertEqual(cfg["excluded_new_competitor"], ["PIT-RB9"])
        self.assertIn("[YAHOO] long-term status overruled: Reinstated Back -- weekly roster EXE, Yahoo no status, ESPN ACTIVE "
                      "-- scored as available", out)
        self.assertIn("[YAHOO] ESPN says DAY_TO_DAY for Exempt Receiver, kept out: weekly roster EXE, Yahoo CEL -- ESPN is a "
                      "cross-check only", out)
        self.assertIn("1 player(s) whose most recent game was for another team, 1 with a mixed-team trailing window", out)
        pool = {r["player_id"] for r in self.rows("SELECT player_id FROM tr_pool")}
        self.assertIn("KC-RB0", pool)
        self.assertNotIn("KC-WR2", pool)

    def test_without_any_yahoo_source_the_run_says_so_and_nothing_is_overruled(self):
        self.write_weekly_roster()
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertEqual(self.yahoo_passed["status_by_player"], {})
        self.assertIn("rostered none (no league roster tables in this database); available players: league availability skipped", out)
        cfg = self.run_config()
        self.assertEqual((cfg["yahoo_status"]["overrides"], cfg["yahoo_status"]["available"]["status"]), ([], "skipped"))

    # ---- Out/Doubtful: decided once, applied by score_week.py too (from 2026-10-18)

    def test_score_week_gets_the_same_designations_the_pool_rule_uses(self):
        self.add_espn_snapshot({"TEN-RB0": "OUT"})
        self.assertEqual(self.log_live(self.fresh)[0], 0)
        d = self.designations
        self.assertEqual((d["source"], d["provided_by"], d["exclude"]), ("nflverse", "tracker", ["Out", "Doubtful"]))
        self.assertEqual(d["excluded"], {"TEN-RB0": "Out", "BAL-WR2": "Doubtful", "IND-RB0": "Out"})   # KC-TE5 is Questionable
        self.assertEqual(d["nflverse_sha256"], hashlib.sha256(self.REPORT).hexdigest())
        self.assertEqual(self.run_config()["injury"]["excluded"], {"TEN-RB0": "Out", "BAL-WR2": "Doubtful"})

    def test_players_score_week_left_unranked_are_this_runs_exclusions_by_slot_and_still_cross_checked(self):
        self.honor_designations = True
        self.add_espn_snapshot({"BAL-WR2": "ACTIVE", "TEN-RB0": "OUT"})
        rc, out = self.log_live(self.fresh)
        self.assertEqual(rc, 0)
        self.assertEqual({r["player_id"] for r in self.unranked}, {"TEN-RB0", "BAL-WR2", "IND-RB0"})
        inj = self.run_config()["injury"]
        self.assertEqual(inj["excluded"], {"BAL-WR2": "Doubtful", "TEN-RB0": "Out"})     # IND-RB0 plays before the sun cutoff
        self.assertEqual(inj["unranked_by_score_week"], ["BAL-WR2", "IND-RB0", "TEN-RB0"])
        self.assertEqual([d["player_id"] for d in inj["disagreements"]], ["BAL-WR2"])        # ESPN has him active
        self.assertIn("2 player(s) left out of the pool as Out/Doubtful (2 of them already unranked by O.D.D.S.)", out)
        pool = {r["player_id"] for r in self.rows("SELECT player_id FROM tr_pool")}
        self.assertEqual(len(pool), 22)
        self.assertFalse(pool & {"TEN-RB0", "BAL-WR2"})
        md = (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8")
        self.assertNotIn("**(OUT)**", md)                    # nobody left in the ranking to flag

    def test_an_as_of_run_hands_score_week_no_designations(self):
        self.assertEqual(self.log("sun", "2026-10-04T14:00:00+00:00"), 0)
        self.assertEqual((self.designations["source"], self.designations["excluded"]), ("skipped", {}))

    def test_out_and_doubtful_are_left_out_for_every_model_and_recorded(self):
        self.add_espn_snapshot({"TEN-RB0": "OUT", "KC-TE5": "QUESTIONABLE", "LV-WR3": "OUT"})
        rc, out = self.log_live(self.fresh)
        self.assertEqual(rc, 0)
        pool = {r["player_id"] for r in self.rows("SELECT player_id FROM tr_pool")}
        self.assertEqual(len(pool), 22)                                    # 24 after the slot cutoff, minus Out and Doubtful
        self.assertFalse(pool & {"TEN-RB0", "BAL-WR2"})
        self.assertTrue({"KC-TE5", "LV-WR3"} <= pool)                      # Questionable stays; ESPN alone doesn't exclude
        picks = self.rows("SELECT DISTINCT model_name, player_id FROM tr_predictions")
        self.assertEqual({r["model_name"] for r in picks}, {"odds_prod", "odds_shadow", "heuristic", "last_week", "dart"})
        self.assertFalse([r for r in picks if r["player_id"] in ("TEN-RB0", "BAL-WR2")])
        cfg = self.run_config()
        self.assertEqual(cfg["pool_rule"], tracker.POOL_RULE)
        self.assertEqual(cfg["excluded_no_game"], [])              # all eight teams in this fixture play
        inj = cfg["injury"]
        self.assertEqual((inj["source"], inj["reason"], inj["exclude_statuses"]), ("nflverse", None, ["Out", "Doubtful"]))
        self.assertEqual(inj["excluded"], {"TEN-RB0": "Out", "BAL-WR2": "Doubtful"})   # IND-RB0 was already out via the cutoff
        self.assertEqual(inj["nflverse_sha256"], hashlib.sha256(self.REPORT).hexdigest())
        self.assertEqual(sorted((d["player_id"], d["nflverse"], d["espn"]) for d in inj["disagreements"]),
                         [("BAL-WR2", "Doubtful", None), ("LV-WR3", None, "Out")])
        self.assertIn("sources disagree on LV-WR3", out)
        # the report that decided the pool is kept, outside the DB, under the recorded name
        self.assertEqual(gzip.decompress((self.dir / "raw_injuries" / inj["nflverse_file"]).read_bytes()), self.REPORT)

    def test_prediction_json_is_untouched_and_the_markdown_only_gains_flags(self):
        self.assertEqual(self.log_live(self.fresh, "--skip-ownership")[0], 0)
        for stem in ("2026_week04", "2026_week04_shadow"):
            self.assertEqual((self.dir / "preds" / f"{stem}.json").read_text(encoding="utf-8"), self.json_as_written)
            md = (self.dir / "preds" / f"{stem}.md").read_text(encoding="utf-8")
            self.assertIn("TEN-RB0 **(OUT)**", md)
            self.assertIn("BAL-WR2 **(DOUBTFUL)**", md)
            self.assertIn("IND-RB0 **(OUT)**", md)                 # flagged wherever he appears, in the pool or not
            self.assertNotIn("KC-TE5 **", md)
            self.assertIn("Injury flags:", md)
            self.assertIn("| 1 | PIT-RB0 | RB | PIT | 0.9000 |", md)   # rank and score exactly as scored

    def test_stale_report_falls_back_to_espn_and_says_so(self):
        self.add_espn_snapshot({"LV-WR3": "OUT", "KC-RB1": "DOUBTFUL", "TEN-RB0": "QUESTIONABLE"})
        stale = lambda season: dict(self.fresh(season), last_modified=self.NOW - timedelta(hours=26))
        self.assertEqual(self.log_live(stale)[0], 0)
        inj = self.run_config()["injury"]
        self.assertEqual(inj["source"], "espn-fallback")
        self.assertIn("nightly update is missing", inj["reason"])
        self.assertEqual(inj["excluded"], {"LV-WR3": "Out", "KC-RB1": "Doubtful"})
        self.assertEqual(inj["disagreements"], [])   # ESPN decided this pool; there is nothing to cross-check it against
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_pool")[0][0], 22)
        self.assertIn("ESPN's injury status", (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8"))

    def test_no_source_still_logs_with_the_rule_recorded_as_not_applied(self):
        down = lambda season: {"ok": False, "raw_bytes": None, "error": "ConnectionError", "url": "u", "last_modified": None}
        self.assertEqual(self.log_live(down, "--skip-ownership")[0], 0)
        inj = self.run_config()["injury"]
        self.assertEqual((inj["source"], inj["excluded"]), ("unavailable", {}))
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_pool")[0][0], 24)
        self.assertIn("NOBODY is flagged", (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8"))

    def test_as_of_run_never_fetches_and_leaves_the_markdown_alone(self):
        with mock.patch.object(tracker.injuries, "fetch_nflverse", side_effect=AssertionError("no live report on an --as-of run")), \
                mock.patch.object(tracker.league_availability, "fetch", side_effect=AssertionError("no live league view either")):
            self.assertEqual(self.log("sun", "2026-10-04T14:00:00+00:00"), 0)
        self.assertEqual(self.run_config()["injury"]["source"], "skipped")
        self.assertEqual(self.run_config()["league_availability"]["status"], "skipped")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_league_snapshots")[0][0], 0)
        self.assertEqual((self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8"), "as score_week.py wrote it")

    # ---- league availability: who can be picked up in the user's own Yahoo league (display only)

    LEAGUE_RAW = b'{"league_key": "470.l.999", "pages": []}'
    LEAGUE_ROWS = (("501", "TEN-RB1", "RB", "TEN", "FA", None),                 # matched by Yahoo id
                   ("502", "Casey Waiver Jr.", "WR", "KC", "W", "2026-10-07"),  # by name + position on the weekly roster
                   ("503", "TEN-RB0", "RB", "TEN", "FA", None),                 # available, but Out: not in the pool, not listed
                   ("504", "PIT-RB0", "RB", "PIT", "FA", None),                 # available, but his game is over: same
                   ("505", "Nobody Known", "TE", "LV", "FA", None))             # matches nothing: stored, never listed

    def league_ok(self, league_key):
        self.assertEqual(league_key, LEAGUE_KEY)
        rows = [dict(external_id=y, name=name, position=pos, team=team, status=status, waiver_date=date)
                for y, name, pos, team, status, date in self.LEAGUE_ROWS]
        return {"ok": True, "http_status": 200, "raw_bytes": self.LEAGUE_RAW, "rows": rows, "n_pages": 1, "error": None, "url": "u"}

    def league_down(self, league_key):
        return {"ok": False, "http_status": 401, "raw_bytes": None, "rows": [], "n_pages": 0, "error": "HTTP 401 on page 1", "url": "u"}

    def add_weekly_roster(self):
        self.write_weekly_roster([(pid, team, pos, "ACT", name, yahoo) for pid, team, pos, name, yahoo in (
            ("TEN-RB1", "TEN", "RB", "Somebody Else", "501"), ("KC-WR2", "KC", "WR", "Casey Waiver", ""),
            ("TEN-RB0", "TEN", "RB", "Out Guy", "503"), ("PIT-RB0", "PIT", "RB", "Thursday Guy", "504"))])

    def ledger_rows(self):
        return [[tuple(r) for r in self.rows(f"SELECT * FROM {t} ORDER BY 1, 2, 3, 4")] for t in ("tr_pool", "tr_predictions")]

    def test_league_section_lists_each_models_available_pool_players_and_the_snapshot_is_stored_with_the_run(self):
        self.add_weekly_roster()
        self.league_fetch = self.league_ok
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("[LEAGUE] availability ok: 5 available in the league (1 on waivers), 4 matched to a player id; "
                      "2 of 22 pool players available", out)
        for stem in ("2026_week04", "2026_week04_shadow"):
            self.assertEqual((self.dir / "preds" / f"{stem}.json").read_text(encoding="utf-8"), self.json_as_written)   # JSON untouched
            md = (self.dir / "preds" / f"{stem}.md").read_text(encoding="utf-8")
            head, section = md.split(league_availability.SECTION_TITLE)
            self.assertIn("TEN-RB0 **(OUT)**", head)                    # the flags and the ranking table are still there, first
            self.assertIn("| 1 | PIT-RB0 | RB | PIT | 0.9000 |", head)
            self.assertEqual([ln for ln in section.splitlines() if ln.startswith("| ")][1:],
                             ["| 26 | TEN-RB1 | RB | TEN | 0.6500 | Free agent |",          # the model's own rank and score
                              "| 39 | KC-WR2 | WR | KC | 0.5200 | Waivers (2026-10-07) |"])
            self.assertIn("(2 of the pool's 22 were)", section)
            self.assertIn("4 of the 5 players Yahoo lists as available could be matched", section)
            self.assertNotIn(LEAGUE_KEY, md)
        run = self.rows("SELECT * FROM tr_runs")[0]
        rec = json.loads(run["run_config_json"])["league_availability"]
        sha = hashlib.sha256(self.LEAGUE_RAW).hexdigest()
        self.assertEqual({k: rec[k] for k in ("status", "reason", "top_n", "n_available", "n_waivers", "n_matched", "n_pool",
                                              "n_pool_available", "raw_sha256")},
                         dict(status="ok", reason=None, top_n=25, n_available=5, n_waivers=1, n_matched=4, n_pool=22,
                              n_pool_available=2, raw_sha256=sha))
        snap = self.rows("SELECT * FROM tr_league_snapshots")
        self.assertEqual(len(snap), 1)
        self.assertEqual((snap[0]["run_id"], snap[0]["league_key"], snap[0]["ok"], snap[0]["n_rows"], snap[0]["n_matched"],
                          snap[0]["raw_sha256"], snap[0]["raw_file"]),
                         (run["run_id"], LEAGUE_KEY, 1, 5, 4, sha, rec["raw_file"]))
        self.assertEqual(gzip.decompress((self.dir / "raw_league" / rec["raw_file"]).read_bytes()), self.LEAGUE_RAW)
        self.assertEqual([tuple(r) for r in self.rows("SELECT external_id, player_id, match_method, status, waiver_date "
                                                      "FROM tr_league_availability ORDER BY external_id")],
                         [("501", "TEN-RB1", "yahoo_id", "FA", None), ("502", "KC-WR2", "roster_name", "W", "2026-10-07"),
                          ("503", "TEN-RB0", "yahoo_id", "FA", None), ("504", "PIT-RB0", "yahoo_id", "FA", None),
                          ("505", None, None, "FA", None)])
        export = (self.dir / "export" / "2026_week04_sun_log.jsonl").read_text(encoding="utf-8")
        self.assertIn(sha, export)                 # the committed record names the response it displayed...
        self.assertNotIn(LEAGUE_KEY, export)       # ...but not the league

    def test_league_view_changes_nothing_in_the_ledger(self):
        """The same run with and without the view: identical pool, picks and scores."""
        self.add_weekly_roster()
        plain_db = self.dir / "plain.db"
        shutil.copy(self.db, plain_db)
        self.league_fetch = self.league_ok
        self.assertEqual(self.log_live(self.fresh, "--skip-ownership")[0], 0)
        with_view = self.ledger_rows()
        shutil.rmtree(self.dir / "preds")
        self.db, self.league_fetch = plain_db, None
        self.assertEqual(self.log_live(self.fresh, "--skip-ownership")[0], 0)
        self.assertEqual(self.run_config()["league_availability"]["status"], "skipped")
        self.assertNotIn(league_availability.SECTION_TITLE, (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8"))
        self.assertEqual(self.ledger_rows(), with_view)
        self.assertEqual(len(with_view[0]), 22)

    def test_failed_yahoo_fetch_still_logs_and_the_section_says_so(self):
        self.league_fetch = self.league_down
        rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("[LOGGED]", out)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_pool")[0][0], 22)
        rec = self.run_config()["league_availability"]
        self.assertEqual((rec["status"], rec["reason"], rec["raw_sha256"]), ("unavailable", "the Yahoo fetch failed: HTTP 401 on page 1", None))
        snap = self.rows("SELECT * FROM tr_league_snapshots")[0]
        self.assertEqual((snap["ok"], snap["error"], snap["http_status"]), (0, rec["reason"], 401))   # the failure is on record
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_league_availability")[0][0], 0)
        for stem in ("2026_week04", "2026_week04_shadow"):
            md = (self.dir / "preds" / f"{stem}.md").read_text(encoding="utf-8")
            self.assertIn("League availability was unavailable when this was generated (the Yahoo fetch failed: HTTP 401 on page 1)", md)
            self.assertIn("TEN-RB0 **(OUT)**", md)

    def test_a_problem_storing_or_rendering_the_view_never_costs_the_run(self):
        self.add_weekly_roster()
        self.league_fetch = self.league_ok
        with mock.patch.object(tracker.league_availability, "store", side_effect=sqlite3.IntegrityError("boom")):
            rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("[LOGGED]", out)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_pool")[0][0], 22)        # the run's own rows were committed
        self.assertEqual(self.rows("SELECT COUNT(*) FROM tr_league_snapshots")[0][0], 0)
        # ...and the same for the section itself
        shutil.rmtree(self.dir / "preds")
        self.db = self.dir / "second.db"
        self.setUp_db_only()
        real = tracker.league_availability.render_section
        broken = lambda view, *a: real(view, *a) if view["status"] != "ok" else 1 / 0
        with mock.patch.object(tracker.league_availability, "render_section", side_effect=broken):
            rc, out = self.log_live(self.fresh, "--skip-ownership")
        self.assertEqual(rc, 0)
        self.assertIn("[LOGGED]", out)
        rec = self.run_config()["league_availability"]
        self.assertEqual(rec["status"], "unavailable")
        self.assertIn("could not be built (ZeroDivisionError", rec["reason"])
        self.assertIn("League availability was unavailable", (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8"))

    def setUp_db_only(self):
        """A second, empty copy of the fixture's DB (same schedule and week-3 rows) at self.db."""
        con = ledger.connect(self.db)
        src = sqlite3.connect(self.dir / "t.db")
        try:
            for table in ("nfl_games", "player_week_stats", "labels_player_week"):
                con.execute(src.execute("SELECT sql FROM sqlite_master WHERE name=?", (table,)).fetchone()[0])
                rows = src.execute(f"SELECT * FROM {table}").fetchall()
                if rows:
                    con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(rows[0]))})", rows)
            con.commit()
        finally:
            src.close()
            con.close()

    def test_no_league_configured_is_unavailable_not_a_crash(self):
        self.league_fetch = lambda key: self.fail("nothing to fetch without a league key")
        with mock.patch.object(tracker.league_availability, "configured_league_key", return_value=None):
            rc, _out = self.log_live(self.fresh, "--skip-ownership", "--league-key", "")
        self.assertEqual(rc, 0)
        self.assertIn("no league is configured", self.run_config()["league_availability"]["reason"])
        self.assertIn("League availability was unavailable", (self.dir / "preds" / "2026_week04.md").read_text(encoding="utf-8"))


# ------------------------------------------------ league availability (Yahoo)

LEAGUE_KEY = "470.l.999"


def yahoo_page(players):
    """players: (yahoo_id, name, position, team, ownership_type[, waiver_date]) -> one page of Yahoo's answer, in its own
    shape: numbered keys plus a count, a player as [list of one-key dicts, {ownership}], and [] for an empty page."""
    recs = {}
    for i, (yid, name, pos, team, kind, *date) in enumerate(players):
        own = dict({"ownership_type": kind}, **({"waiver_date": date[0], "display_date": date[0]} if date else {}))
        recs[str(i)] = {"player": [[{"player_key": f"470.p.{yid}"}, {"player_id": str(yid)}, {"name": {"full": name}},
                                    {"editorial_team_abbr": team}, {"display_position": pos}, {"primary_position": pos}, []],
                                   {"ownership": own}]}
    if recs:
        recs["count"] = len(players)
    return {"fantasy_content": {"league": [{"league_key": LEAGUE_KEY}, {"players": recs or []}]}}


class YahooSession:
    """Serves `players` 25 to a page, the way the real endpoint does."""

    def __init__(self, players, status=200):
        self.players, self.status, self.urls = players, status, []

    def get(self, url, timeout=None):
        self.urls.append(url)
        start = int(url.split(";start=")[1].split(";")[0])
        page = yahoo_page(self.players[start:start + 25])
        return mock.Mock(status_code=self.status, text=json.dumps(page), json=lambda: page)


def yahoo_players(n):
    return [(1000 + i, f"Player {i}", ("QB", "RB", "WR", "TE")[i % 4], "Was", "waivers" if i % 10 == 0 else "freeagents",
             *(["2026-10-14"] if i % 10 == 0 else [])) for i in range(n)]


class TestLeagueAvailability(unittest.TestCase):
    def fetch(self, session=None, **kw):
        return league_availability.fetch(LEAGUE_KEY, session=session, **kw)

    def test_fetch_reads_every_page_and_tells_free_agents_from_waivers(self):
        players = yahoo_players(230)
        players[3] = (1003, "Just Claimed", "TE", "Was", "team")      # rostered between two pages: not available
        players[30] = players[29]                                      # the list shifted under the paging: same player twice
        session = YahooSession(players)
        got = self.fetch(session)
        self.assertTrue(got["ok"], got["error"])
        self.assertEqual(got["n_pages"], 10)                           # 9 full pages and a last one of 5
        self.assertIn(f"/league/{LEAGUE_KEY}/players;status=A;position=QB,RB,WR,TE;start=225;count=25/ownership", session.urls[-1])
        self.assertEqual(len(got["rows"]), 228)
        self.assertEqual(got["rows"][0], dict(external_id="1000", name="Player 0", position="QB", team="WAS", status="W",
                                              waiver_date="2026-10-14", player_status=None))
        self.assertEqual(got["rows"][1], dict(external_id="1001", name="Player 1", position="RB", team="WAS", status="FA",
                                              waiver_date=None, player_status=None))
        raw = json.loads(got["raw_bytes"])                             # every page exactly as Yahoo sent it
        self.assertEqual((raw["league_key"], [p["start"] for p in raw["pages"]]), (LEAGUE_KEY, list(range(0, 250, 25))))
        self.assertEqual(json.loads(raw["pages"][9]["body"]), yahoo_page(players[225:]))

    def test_fetch_never_raises_and_keeps_the_league_key_out_of_the_error(self):
        boom = mock.Mock()
        boom.get.side_effect = ConnectionError(f"Max retries exceeded with url: /fantasy/v2/league/{LEAGUE_KEY}/players")
        odd = mock.Mock()
        odd.get.return_value = mock.Mock(status_code=200, text="{}", json=lambda: {"fantasy_content": {"league": "renamed"}})
        new_kind = YahooSession([(1, "A", "QB", "Was", "commissioner_hold")] * 25)

        def no_credentials():
            raise SystemExit("[ERROR] YAHOO_CLIENT_ID / YAHOO_CLIENT_SECRET not set")   # what league/yahoo_auth.py does

        for label, kw, why in (("network", dict(session=boom), "ConnectionError"),
                               ("http", dict(session=YahooSession(yahoo_players(230), status=401)), "HTTP 401 on page 1"),
                               ("shape", dict(session=odd), "Error"),
                               ("unknown ownership type", dict(session=new_kind), "KeyError"),
                               ("too few", dict(session=YahooSession(yahoo_players(40))), "only 40 available players"),
                               ("no credentials", dict(open_session=no_credentials), "SystemExit")):
            with self.subTest(label):
                got = self.fetch(**kw)
                self.assertFalse(got["ok"])
                self.assertEqual(got["rows"], [])
                self.assertIn(why, got["error"])
                self.assertNotIn(LEAGUE_KEY, got["error"])

    def test_fetch_gives_up_on_a_hang_instead_of_holding_the_run(self):
        release = threading.Event()
        try:
            with mock.patch.object(league_availability, "REQUEST_TIMEOUT_S", 0.05):
                got = self.fetch(open_session=lambda: release.wait(30), budget_s=0.05)
            self.assertFalse(got["ok"])
            self.assertIn("no answer from Yahoo", got["error"])
        finally:
            release.set()

    def test_players_are_matched_by_yahoo_id_then_unique_name_and_never_guessed(self):
        with tempfile.TemporaryDirectory() as d:
            roster = Path(d) / "roster_weekly_2026.csv"
            with open(roster, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["gsis_id", "full_name", "position", "yahoo_id", "week"])
                w.writeheader()
                for week in (3, 4):                                   # one row per player per week, as in the real file
                    w.writerow(dict(gsis_id="g-id", full_name="Renamed Since", position="WR", yahoo_id="31", week=week))
                    w.writerow(dict(gsis_id="g-name", full_name="D'Andre Swift Jr.", position="RB", yahoo_id="", week=week))
                    w.writerow(dict(gsis_id="g-twin1", full_name="Mike Williams", position="WR", yahoo_id="", week=week))
                    w.writerow(dict(gsis_id="g-twin2", full_name="Mike Williams", position="WR", yahoo_id="", week=week))
            yahoo_ids, names = league_availability.load_roster_index(roster)
            self.assertEqual(league_availability.load_roster_index(Path(d) / "missing.csv"), ({}, {}))
        self.assertEqual(yahoo_ids, {"31": "g-id"})
        rows = [dict(external_id=y, name=n, position=p) for y, n, p in (
            ("31", "Somebody Else", "WR"), ("32", "DAndre Swift", "RB"), ("33", "Mike Williams", "WR"),
            ("34", "Old Timer", "QB"), ("35", "D'Andre Swift", "WR"), ("36", "No One", "TE"))]
        ref = {("old timer", "QB"): "g-ref", ("mike williams", "WR"): "g-retired"}
        league_availability.map_players(rows, yahoo_ids, names, ref)
        self.assertEqual([(r["player_id"], r["match_method"]) for r in rows],
                         [("g-id", "yahoo_id"),            # the id decides, whatever the name says
                          ("g-name", "roster_name"),       # punctuation and suffix don't matter
                          ("g-retired", "ref_name"),       # two current players share the name: the roster can't say which
                          ("g-ref", "ref_name"),
                          (None, None),                    # right name, wrong position: not a match
                          (None, None)])
        twin = [dict(external_id="1", player_id="g", match_method="ref_name", status="FA"),
                dict(external_id="2", player_id="g", match_method="yahoo_id", status="W"),
                dict(external_id="3", player_id=None, match_method=None, status="FA")]
        self.assertEqual(league_availability.by_player(twin), {"g": twin[1]})

    def test_league_key_comes_from_the_env_file_and_a_malformed_one_is_never_sent(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(league_availability.os.environ, clear=False) as env:
            env.pop(league_availability.LEAGUE_KEY_VAR, None)
            path = Path(d) / ".env"
            self.assertIsNone(league_availability.configured_league_key(path))
            path.write_text("YAHOO_CLIENT_ID=abc\nYAHOO_LEAGUE_KEY = '470.l.999'\n", encoding="utf-8")
            self.assertEqual(league_availability.configured_league_key(path), LEAGUE_KEY)
            env[league_availability.LEAGUE_KEY_VAR] = "470.l.5"
            self.assertEqual(league_availability.configured_league_key(path), "470.l.5")      # the environment wins
        never = mock.Mock(side_effect=AssertionError("must not be fetched"))
        for key, why in ((None, "no league is configured"), ("470.1.123456", "not a Yahoo league key")):   # digit one, not an L
            with self.subTest(key=key), mock.patch("sys.stderr"):
                con = mem_db()
                self.addCleanup(con.close)
                view = league_availability.resolve(key, con, "missing.csv", fetch=never)
                self.assertEqual((view["status"], view["rows"], view["by_player"]), ("unavailable", [], {}))
                self.assertIn(why, view["reason"])

    def test_section_shows_the_top_n_available_in_the_models_own_order(self):
        ranked = [dict(rank=r, player_id=f"p{r}", name=f"Name {r}", pos="WR", team="KC", score=1 - r / 100) for r in range(1, 41)]
        rows = [dict(external_id=str(r), player_id=f"p{r}", match_method="yahoo_id", status="W" if r == 6 else "FA",
                     waiver_date="2026-10-14" if r == 6 else None) for r in range(40, 0, -2)]     # even ranks, in any order
        view = dict(status="ok", reason=None, rows=rows, by_player=league_availability.by_player(rows), n_available=30, n_matched=20)
        md = league_availability.render_section(view, ranked, 3, utc("2026-10-11T14:00:00"))
        self.assertTrue(md.startswith("\n## Available in my league\n"))
        self.assertEqual([ln for ln in md.splitlines() if ln.startswith("| ")][1:],
                         ["| 2 | Name 2 | WR | KC | 0.9800 | Free agent |", "| 4 | Name 4 | WR | KC | 0.9600 | Free agent |",
                          "| 6 | Name 6 | WR | KC | 0.9400 | Waivers (2026-10-14) |"])
        self.assertIn("The 3 highest-ranked players", md)
        self.assertIn("at 2026-10-11 14:00 UTC (20 of the pool's 40 were)", md)
        self.assertIn("Display only", md)
        nobody = league_availability.render_section(dict(view, by_player={}), ranked, 3, utc("2026-10-11T14:00:00"))
        self.assertIn("Nobody in this run's pool was available.", nobody)
        self.assertNotIn("| Rank |", nobody)
        down = league_availability.render_section(dict(status="unavailable", reason="the Yahoo fetch failed: HTTP 401 on page 1"),
                                                  ranked, 3, utc("2026-10-11T14:00:00"))
        self.assertIn("League availability was unavailable when this was generated (the Yahoo fetch failed: HTTP 401 on page 1)", down)
        self.assertNotIn("| Rank |", down)


# ----------------------------------------------------------------- baselines

class TestBaselines(unittest.TestCase):
    def test_heuristic_orders_by_delta_then_target_share_then_id_with_undefined_last(self):
        pool = [dict(player_id="d", snap_delta=None, target_share=0.9),
                dict(player_id="c", snap_delta=0.10, target_share=0.1),
                dict(player_id="b", snap_delta=0.10, target_share=0.3),
                dict(player_id="a", snap_delta=0.10, target_share=0.3),
                dict(player_id="e", snap_delta=0.30, target_share=0.0),
                dict(player_id="f", snap_delta=None, target_share=None)]
        self.assertEqual([r["player_id"] for r in baselines.rank_heuristic(pool)], ["e", "a", "b", "c", "d", "f"])

    def test_last_week_orders_by_points_with_no_game_last(self):
        pool = [dict(player_id="x", last_week_points=None), dict(player_id="y", last_week_points=12.0),
                dict(player_id="z", last_week_points=20.5), dict(player_id="w", last_week_points=12.0)]
        self.assertEqual([r["player_id"] for r in baselines.rank_last_week(pool)], ["z", "w", "y", "x"])

    def test_matched_selection_respects_mix_and_reports_shortfall(self):
        ranked = [dict(player_id=f"r{i}", position="RB") for i in range(5)] + [dict(player_id="t0", position="TE")]
        picks, short = baselines.select_matched(ranked, {"RB": 2, "TE": 1, "WR": 2})
        self.assertEqual([p["player_id"] for p in picks], ["r0", "r1", "t0"])
        self.assertEqual(short, {"WR": 2})

    def test_snap_delta_uses_last_four_games_strictly_before_the_week(self):
        con = mem_db()
        for wk, pct in ((1, 0.20), (2, 0.40), (3, 0.60), (4, 0.80), (5, 1.00)):
            con.execute("INSERT INTO tr_snap_counts (season, week, player_id, offense_pct) VALUES (2026, ?, 'p', ?)", (wk, pct))
        f = baselines.snap_features(con, ["p", "q"], 2026, 5)["p"]  # week 5 itself must be excluded
        self.assertAlmostEqual(f["snap_recent"], 0.70)
        self.assertAlmostEqual(f["snap_prior"], 0.30)
        self.assertAlmostEqual(f["snap_delta"], 0.40)
        self.assertEqual(f["snap_games"], 4)
        self.assertIsNone(baselines.snap_features(con, ["p"], 2026, 4)["p"]["snap_delta"])  # only 3 prior games
        self.assertIsNone(baselines.snap_features(con, ["q"], 2026, 5)["q"]["snap_delta"])  # unknown player
        self.assertEqual(baselines.latest_snap_week(con, 2026, 5), (2026, 4))

    def test_baselines_pick_the_same_count_and_mix_from_the_same_pool(self):
        pool = []
        for i, (pos, n) in enumerate((("QB", 8), ("RB", 20), ("WR", 30), ("TE", 12))):
            for j in range(n):
                pool.append(dict(player_id=f"{pos}{j:02d}", position=pos, odds_prod_score=1 - 0.001 * (len(pool)),
                                 odds_shadow_score=0.5, in_u50=j % 2, snap_delta=(j % 5) / 10.0, target_share=j / 100,
                                 last_week_points=float(j)))
        rows, _ = tracker.make_predictions("r", pool, CFG, 1, {})
        by = {}
        for r in rows:
            by.setdefault((r["pick_set"], r["model_name"]), []).append(r)
        pool_ids = {p["player_id"] for p in pool}
        for ps in ("all_k10", "all_k25", "u50_k10", "u50_k25"):
            mix = baselines.position_mix(by[(ps, "odds_prod")])
            for m in ("odds_shadow", "heuristic", "last_week", "dart"):
                if m == "odds_shadow":
                    continue  # shadow is its own model with its own picks, not a matched baseline
                self.assertEqual(len(by[(ps, m)]), len(by[(ps, "odds_prod")]), (ps, m))
                self.assertEqual(baselines.position_mix(by[(ps, m)]), mix, (ps, m))
            for m in ("odds_prod", "odds_shadow", "heuristic", "last_week", "dart"):
                self.assertTrue({r["player_id"] for r in by[(ps, m)]} <= pool_ids)
        u50 = {p["player_id"] for p in pool if p["in_u50"]}
        for m in ("odds_prod", "odds_shadow", "heuristic", "last_week", "dart"):
            self.assertTrue({r["player_id"] for r in by[("u50_k25", m)]} <= u50, m)  # sleeper scope never leaves the sleeper pool


# ----------------------------------------------------------------- ownership

def espn_payload(n=400, high=10):
    players = [{"player": {"id": 1000 + i, "fullName": f"P{i}", "defaultPositionId": 3,
                           "ownership": {"percentOwned": 99.0 if i < high else 5.0, "percentChange": 0.1}}} for i in range(n)]
    return {"players": players}


class TestOwnership(unittest.TestCase):
    def test_validation_accepts_a_healthy_payload(self):
        ok, reason, rows = ownership.validate_espn(espn_payload())
        self.assertTrue(ok, reason)
        self.assertEqual(len(rows), 400)

    def test_validation_rejects_shape_changes_and_garbage(self):
        bad = [{"players": "nope"}, {"data": []}, {"players": [{"player": {"id": 1}}]}, espn_payload(n=10),
               espn_payload(high=0)]
        out_of_range = espn_payload()
        out_of_range["players"][3]["player"]["ownership"]["percentOwned"] = 140
        bad.append(out_of_range)
        for payload in bad:
            ok, reason, rows = ownership.validate_espn(payload)
            self.assertFalse(ok)
            self.assertEqual(rows, [])

    @staticmethod
    def without_ownership(n_missing, n=400):
        """A healthy payload in which the last n_missing players are listed with no `ownership` block yet."""
        payload = espn_payload(n=n)
        for e in payload["players"][n - n_missing:]:
            del e["player"]["ownership"]
        return payload

    def test_record_without_ownership_is_skipped_and_counted_not_fatal(self):
        """2026-10-05: one newly added player (of 961) had no `ownership` block and the whole snapshot failed."""
        ok, reason, rows, skipped = ownership.parse_espn(self.without_ownership(1))
        self.assertTrue(ok, reason)
        self.assertEqual(len(rows), 399)
        self.assertEqual(skipped, [{"external_id": "1399", "name": "P399"}])
        self.assertNotIn("1399", {r["external_id"] for r in rows})
        null_block = espn_payload()
        null_block["players"][5]["player"]["ownership"] = None                 # present but empty: same thing
        null_block["players"][6]["player"]["ownership"] = {"percentChange": 0.1}
        self.assertEqual([s["name"] for s in ownership.parse_espn(null_block)[3]], ["P5", "P6"])

    def test_snapshot_fails_only_when_too_few_records_carry_ownership(self):
        self.assertEqual(ownership.MIN_ESPN_VALID_SHARE, 0.98)
        self.assertTrue(ownership.parse_espn(self.without_ownership(8))[0])    # 392/400 = 98.0%: still a snapshot
        ok, reason, rows, skipped = ownership.parse_espn(self.without_ownership(9))   # 97.75%
        self.assertFalse(ok)
        self.assertEqual(rows, [])
        self.assertEqual(len(skipped), 9)
        self.assertIn("only 391 of 400 player records carry ownership data", reason)
        ok, reason, rows, _ = ownership.parse_espn(self.without_ownership(400))       # the field moved for everyone
        self.assertFalse(ok)
        self.assertIn("only 0 of 400", reason)
        self.assertIn("the field has probably moved", reason)

    def test_skipped_records_are_stored_as_a_count_and_reported(self):
        con = mem_db()
        payload = self.without_ownership(2)

        def fetch(season):
            ok, reason, rows, skipped = ownership.parse_espn(payload)
            return {"ok": ok, "error": None if ok else reason, "http_status": 200, "url": "u", "raw_bytes": b"{}",
                    "rows": rows, "skipped": skipped}
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(out):
            s = ownership.take_snapshot(con, 2026, d, crosswalk={}, espn_fetch=fetch, include_sleeper=False)
        self.assertEqual((s["espn_ok"], s["espn_rows"], s["espn_skipped"]), (True, 398, 2))
        snap = con.execute("SELECT ok, n_rows, n_skipped FROM tr_ownership_snapshots").fetchone()
        self.assertEqual(tuple(snap), (1, 398, 2))
        self.assertEqual(con.execute("SELECT COUNT(*) FROM tr_ownership").fetchone()[0], 398)
        self.assertIn("[OWNERSHIP NOTE] ESPN: skipped 2 of 400 player record(s)", out.getvalue())
        self.assertIn("P398, P399", out.getvalue())
        self.assertIsNotNone(ownership.latest_ok_espn(con, datetime.now(timezone.utc) + timedelta(seconds=5), 36))  # usable by `log`

    def test_existing_snapshots_table_gets_the_skip_count_column(self):
        con = sqlite3.connect(":memory:")
        con.row_factory = sqlite3.Row
        con.execute("CREATE TABLE tr_ownership_snapshots (snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT, taken_at TEXT NOT NULL, "
                    "source TEXT NOT NULL, url TEXT, ok INTEGER NOT NULL, error TEXT, http_status INTEGER, n_rows INTEGER, "
                    "raw_sha256 TEXT, raw_file TEXT)")
        con.execute("INSERT INTO tr_ownership_snapshots (taken_at, source, ok, n_rows) VALUES ('t', 'espn', 1, 960)")
        ledger.init_schema(con)
        self.assertIsNone(con.execute("SELECT n_skipped FROM tr_ownership_snapshots").fetchone()[0])

    def test_failure_is_recorded_loudly_and_never_raises(self):
        con = mem_db()
        failing = lambda season: {"ok": False, "error": "HTTP 500", "rows": [], "raw_bytes": b"oops", "http_status": 500, "url": "u"}
        with mock.patch("sys.stderr"), tempfile.TemporaryDirectory() as d:
            s = ownership.take_snapshot(con, 2026, d, crosswalk={}, espn_fetch=failing, include_sleeper=False)
            row = con.execute("SELECT ok, error, http_status, raw_file FROM tr_ownership_snapshots").fetchone()
            self.assertEqual(gzip.decompress((Path(d) / row["raw_file"]).read_bytes()), b"oops")  # a failed response is kept too
        self.assertFalse(s["espn_ok"])
        self.assertTrue(s["errors"])
        self.assertEqual((row["ok"], row["error"], row["http_status"]), (0, "HTTP 500", 500))
        self.assertIsNone(ownership.latest_ok_espn(con, datetime.now(timezone.utc), 36))  # failed snapshots are never used

    def test_fetch_catches_network_errors(self):
        session = mock.Mock()
        session.get.side_effect = ConnectionError("down")
        out = ownership.fetch_espn(2026, session=session)
        self.assertFalse(out["ok"])
        self.assertIn("ConnectionError", out["error"])

    def test_success_stores_raw_and_parsed_rows_with_gsis_mapping(self):
        con = mem_db()
        ok_fetch = lambda season: {"ok": True, "error": None, "http_status": 200, "url": "u", "raw_bytes": b'{"x":1}',
                                   "rows": ownership.validate_espn(espn_payload())[2]}
        with tempfile.TemporaryDirectory() as d:
            s = ownership.take_snapshot(con, 2026, d, now=utc("2026-10-03T17:00:26"), crosswalk={"1000": "00-0000001"},
                                        espn_fetch=ok_fetch, include_sleeper=False)
            files = [f.name for f in Path(d).iterdir()]
            snap = con.execute("SELECT * FROM tr_ownership_snapshots").fetchone()
            raw = gzip.decompress((Path(d) / snap["raw_file"]).read_bytes())
        self.assertTrue(s["espn_ok"])
        self.assertEqual(s["espn_matched"], 1)
        # the raw response lives in a file OUTSIDE the DB; the DB keeps its SHA-256 and the file's name
        sha = hashlib.sha256(b'{"x":1}').hexdigest()
        self.assertEqual(raw, b'{"x":1}')
        self.assertEqual(snap["raw_sha256"], sha)
        self.assertEqual(files, [f"20261003T170026Z_espn_{sha[:12]}.json.gz"])
        self.assertEqual(snap["raw_file"], files[0])
        self.assertNotIn("raw_zlib", snap.keys())
        got = ownership.latest_ok_espn(con, utc("2026-10-03T17:00:31"), 36)
        self.assertEqual(ownership.ownership_by_player(con, got[0]), {"00-0000001": 99.0})
        parsed = con.execute("SELECT o.player_id, o.percent_owned, o.percent_change, s.taken_at FROM tr_ownership o "
                             "JOIN tr_ownership_snapshots s USING (snapshot_id) WHERE o.player_id IS NOT NULL").fetchone()
        self.assertEqual(tuple(parsed), ("00-0000001", 99.0, 0.1, "2026-10-03T17:00:26+00:00"))

    def test_unwritable_raw_dir_is_loud_but_keeps_the_snapshot(self):
        con = mem_db()
        ok_fetch = lambda season: {"ok": True, "error": None, "http_status": 200, "url": "u", "raw_bytes": b'{"x":1}',
                                   "rows": ownership.validate_espn(espn_payload())[2]}
        with tempfile.TemporaryDirectory() as d, mock.patch("sys.stderr") as err:
            blocker = Path(d) / "not_a_dir"
            blocker.write_text("x")
            s = ownership.take_snapshot(con, 2026, blocker, crosswalk={}, espn_fetch=ok_fetch, include_sleeper=False)
        self.assertTrue(s["espn_ok"])
        self.assertIn("could not write the raw", "".join(c.args[0] for c in err.write.call_args_list))
        snap = con.execute("SELECT raw_sha256, raw_file, n_rows FROM tr_ownership_snapshots").fetchone()
        self.assertEqual((snap["raw_sha256"], snap["raw_file"], snap["n_rows"]), (hashlib.sha256(b'{"x":1}').hexdigest(), None, 400))

    def test_raw_file_is_never_overwritten_with_different_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            name = ownership.write_raw(d, "2026-10-03T17:00:26+00:00", "espn", b"abc")
            self.assertEqual(ownership.write_raw(d, "2026-10-03T17:00:26+00:00", "espn", b"abc"), name)  # same bytes: fine
            (Path(d) / name).write_bytes(gzip.compress(b"tampered"))
            with self.assertRaises(FileExistsError):
                ownership.write_raw(d, "2026-10-03T17:00:26+00:00", "espn", b"abc")


    def test_name_fallback_is_unique_match_only(self):
        con = mem_db()
        con.execute("CREATE TABLE ref_players (player_id TEXT PRIMARY KEY, full_name TEXT, pos TEXT, first_season INTEGER, last_season INTEGER)")
        con.executemany("INSERT INTO ref_players VALUES (?,?,?,2020,2026)", [
            ("g1", "Marvin Harrison Jr.", "WR"), ("g2", "Josh Allen", "QB"), ("g3", "Josh Allen", "QB"), ("g4", "Josh Allen", "LB")])
        idx = ownership.build_name_index(con)
        self.assertEqual(idx[(ownership.norm_name("Marvin Harrison"), "WR")], "g1")   # suffix-insensitive
        self.assertNotIn((ownership.norm_name("Josh Allen"), "QB"), idx)              # two QBs share the name: no guess
        self.assertEqual(idx[(ownership.norm_name("Josh Allen"), "LB")], "g4")

    def test_snapshot_age_limit(self):
        con = mem_db()
        con.execute("INSERT INTO tr_ownership_snapshots (taken_at, source, ok) VALUES ('2026-10-01T00:00:00+00:00','espn',1)")
        self.assertIsNotNone(ownership.latest_ok_espn(con, utc("2026-10-02T00:00:00"), 36))
        self.assertIsNone(ownership.latest_ok_espn(con, utc("2026-10-04T00:00:00"), 36))


LEGACY_SNAPSHOTS_DDL = """CREATE TABLE tr_ownership_snapshots (
  snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT, taken_at TEXT NOT NULL, source TEXT NOT NULL, url TEXT,
  ok INTEGER NOT NULL, error TEXT, http_status INTEGER, n_rows INTEGER, raw_sha256 TEXT, raw_zlib BLOB)"""


class TestOwnershipRawMigration(unittest.TestCase):
    """A DB from before raw responses moved out to files: blobs in raw_zlib."""

    RAWS = {1: b'{"players": ["espn"]}', 2: b'[{"player_id": "1", "count": 2}]'}

    def setUp(self):
        self.con = sqlite3.connect(":memory:")
        self.con.row_factory = sqlite3.Row
        self.con.execute(LEGACY_SNAPSHOTS_DDL)
        ledger.init_schema(self.con)  # what any command does on connect: adds raw_file + the triggers, moves nothing
        for sid, source in ((1, "espn"), (2, "sleeper_trending_add")):
            raw = self.RAWS[sid]
            self.con.execute("INSERT INTO tr_ownership_snapshots (snapshot_id, taken_at, source, url, ok, http_status, n_rows, "
                             "raw_sha256, raw_zlib) VALUES (?, '2026-10-03T17:00:26.074714+00:00', ?, 'u', 1, 200, 1, ?, ?)",
                             (sid, source, hashlib.sha256(raw).hexdigest(), zlib.compress(raw, 6)))
        self.con.execute("INSERT INTO tr_ownership_snapshots (snapshot_id, taken_at, source, ok, error) "
                         "VALUES (3, '2026-10-03T18:00:00+00:00', 'espn', 0, 'ConnectionError')")  # failed fetch, no body
        self.con.execute("INSERT INTO tr_ownership (snapshot_id, source, external_id, player_id, percent_owned, percent_change) "
                         "VALUES (1, 'espn', '1000', '00-0000001', 42.5, -1.5)")
        self.con.commit()
        self.tmp = tempfile.TemporaryDirectory()
        self.raw_dir = Path(self.tmp.name) / "raw" / "ownership"

    def tearDown(self):
        self.con.close()
        self.tmp.cleanup()

    def snapshot_rows(self, cols):
        return [tuple(r) for r in self.con.execute(f"SELECT {cols} FROM tr_ownership_snapshots ORDER BY snapshot_id")]

    def test_blobs_move_to_verified_files_and_the_column_is_dropped(self):
        keep = "snapshot_id, taken_at, source, url, ok, error, http_status, n_rows, raw_sha256"
        before = self.snapshot_rows(keep)
        files = ownership.migrate_raw_to_files(self.con, self.raw_dir)
        self.assertEqual(len(files), 2)
        self.assertEqual(sorted(f.name for f in self.raw_dir.iterdir()), sorted(files))
        self.assertEqual(self.snapshot_rows(keep), before)                      # nothing else about the rows changed
        self.assertNotIn("raw_zlib", ledger.table_columns(self.con, "tr_ownership_snapshots"))
        for sid, sha, name in self.snapshot_rows("snapshot_id, raw_sha256, raw_file"):
            if sid == 3:
                self.assertIsNone(name)
                continue
            raw = gzip.decompress((self.raw_dir / name).read_bytes())
            self.assertEqual(raw, self.RAWS[sid])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), sha)
            self.assertIn(sha[:12], name)
        self.assertEqual(tuple(self.con.execute("SELECT player_id, percent_owned, percent_change FROM tr_ownership").fetchone()),
                         ("00-0000001", 42.5, -1.5))

    def test_table_is_append_only_again_afterwards_and_rerun_is_a_no_op(self):
        ownership.migrate_raw_to_files(self.con, self.raw_dir)
        for sql in ("UPDATE tr_ownership_snapshots SET ok = 0", "DELETE FROM tr_ownership_snapshots"):
            with self.assertRaises(sqlite3.DatabaseError) as cm:
                self.con.execute(sql)
            self.assertIn("append-only", str(cm.exception))
        self.assertEqual(ownership.migrate_raw_to_files(self.con, self.raw_dir), [])
        with tempfile.TemporaryDirectory() as d:  # and new snapshots land in the migrated table
            ok_fetch = lambda season: {"ok": True, "error": None, "http_status": 200, "url": "u", "raw_bytes": b"new",
                                       "rows": ownership.validate_espn(espn_payload())[2]}
            ownership.take_snapshot(self.con, 2026, d, crosswalk={}, espn_fetch=ok_fetch, include_sleeper=False)
        self.assertEqual(self.con.execute("SELECT COUNT(*) FROM tr_ownership_snapshots").fetchone()[0], 4)

    def test_blob_that_does_not_match_its_hash_aborts_before_anything_changes(self):
        self.con.execute("DROP TRIGGER tr_ownership_snapshots_no_update")
        self.con.execute("UPDATE tr_ownership_snapshots SET raw_sha256 = 'not-the-hash' WHERE snapshot_id = 2")
        ledger.init_schema(self.con)
        with self.assertRaises(RuntimeError):
            ownership.migrate_raw_to_files(self.con, self.raw_dir)
        self.assertIn("raw_zlib", ledger.table_columns(self.con, "tr_ownership_snapshots"))
        self.assertEqual(self.con.execute("SELECT COUNT(raw_zlib), COUNT(raw_file) FROM tr_ownership_snapshots").fetchone()[:], (2, 0))
        with self.assertRaises(sqlite3.DatabaseError):
            self.con.execute("DELETE FROM tr_ownership_snapshots")


# ----------------------------------------------------------- scheduled runner

class TestScheduledRun(unittest.TestCase):
    THURSDAY = datetime(2026, 10, 8, 7, 0, 5)
    SUNDAY = datetime(2026, 10, 11, 7, 0, 5)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.logs = Path(self.tmp.name) / "logs"
        self.alerts, self.calls = [], []

    def tearDown(self):
        self.tmp.cleanup()

    def run_job(self, job, now, results, **kw):
        """results: one (exit code, output) per step, in order."""
        it = iter(results)

        def fake(argv):
            self.calls.append(argv)
            return next(it)
        return scheduled_run.run_job(job, now=now, log_dir=self.logs, run=fake, alert=lambda *a: self.alerts.append(a), **kw)

    def summary(self):
        return (self.logs / scheduled_run.SUMMARY_LOG).read_text(encoding="utf-8").splitlines()

    # ---- the Thursday job's advisory check-stats step

    STATS_OK = (0, "[STATS] 2026 week 4 (scoring 2, scored 2026-10-06 14:46 UTC): stats unchanged\n")
    STATS_CHANGED = (1, "\n" + "!" * 78 + "\n[STATS CHANGED] 2026 week 4 (scoring 2, scored 2026-10-06 14:46 UTC): STATS CHANGED "
                        "SINCE IT WAS SCORED -- 3 of 358 week-4 player scores differ. Its results are from the earlier stats; "
                        "append a corrected scoring with: score --season 2026 --week 4 --force\n" + "!" * 78 + "\n")
    LOGGED = (0, "[LOGGED] 2026w05-thu-20261008T140003Z: pool 380 players\n")

    def test_thursday_job_runs_check_stats_after_the_log_step_and_sunday_does_not(self):
        self.assertEqual(self.run_job("log-thu", self.THURSDAY, [(0, ""), self.LOGGED, self.STATS_OK]), 0)
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.calls[1][-4:], ["log", "--auto", "--slot", "thu"])
        self.assertEqual(self.calls[2][-3:], ["check-stats", "--season", "2026"])
        self.assertEqual(self.alerts, [])
        self.assertNotIn("note:", self.summary()[-1])
        self.calls.clear()
        self.run_job("log-sun", self.SUNDAY, [(0, ""), (0, "[LOGGED] 2026w05-sun\n")])
        self.assertEqual(len(self.calls), 2)

    def test_changed_stats_raise_a_message_box_without_touching_the_log_result(self):
        rc = self.run_job("log-thu", self.THURSDAY, [(0, ""), self.LOGGED, self.STATS_CHANGED])
        self.assertEqual(rc, 0)                                     # the log run's own exit status
        line = self.summary()[-1]
        self.assertIn("OK", line)
        self.assertNotIn("FAILED", line)
        self.assertIn("[LOGGED] 2026w05-thu", line)                 # still the log step's headline
        self.assertIn("note: stats changed for an already-scored week", line)
        (title, text), = self.alerts
        self.assertEqual(title, "FAAB tracker: stats corrected for an already-scored week")
        self.assertIn("3 of 358 week-4 player scores differ", text)
        self.assertIn("score --season 2026 --week 4 --force", text)
        self.assertIn("did not affect today's log-thu run (OK)", text)
        self.assertNotIn("Nothing was written to the ledger", text)  # that's the failure box's wording, not this one's

    def test_changed_stats_do_not_hide_or_alter_a_refused_log(self):
        rc = self.run_job("log-thu", self.THURSDAY, [(0, ""), (2, "[REFUSED] REFUSED: the thu slot closed at ...\n"), self.STATS_CHANGED])
        self.assertEqual(rc, 2)
        self.assertIn("FAILED", self.summary()[-1])
        self.assertEqual([t for t, _ in self.alerts], ["FAAB tracker: log-thu FAILED", "FAAB tracker: stats corrected for an already-scored week"])

    def test_check_stats_that_cannot_run_is_only_a_note(self):
        crash = (1, "Traceback (most recent call last):\n  ...\nsqlite3.OperationalError: database is locked\n")   # exit 1, like "changed"
        rc = self.run_job("log-thu", self.THURSDAY, [(0, ""), self.LOGGED, crash])
        self.assertEqual((rc, self.alerts), (0, []))
        self.assertIn("OK", self.summary()[-1])
        self.assertIn("note: check-stats could not run (exit 1)", self.summary()[-1])

    def test_log_job_refreshes_then_logs_in_auto_mode_and_writes_both_logs(self):
        rc = self.run_job("log-sun", self.SUNDAY, [(0, "[DONE] refreshed\n"), (0, "noise\n[LOGGED] 2026w05-sun: pool 300\n  all_k10:\n")])
        self.assertEqual(rc, 0)
        self.assertEqual(self.alerts, [])
        self.assertIn("fetch_weekly_update.py", self.calls[0][1])
        self.assertEqual(self.calls[0][-2:], ["--season", "2026"])
        self.assertEqual(self.calls[1][-4:], ["log", "--auto", "--slot", "sun"])
        line = self.summary()[-1]
        self.assertIn("log-sun", line)
        self.assertIn("OK", line)
        self.assertIn("[LOGGED] 2026w05-sun", line)
        detail = (self.logs / "20261011_070005_log-sun.log").read_text(encoding="utf-8")
        self.assertIn("[DONE] refreshed", detail)
        self.assertIn("[exit 0]", detail)

    def test_quiet_skip_is_not_a_failure(self):
        rc = self.run_job("log-thu", self.THURSDAY, [(0, ""), (0, "[SKIP] 2026 week 18 has no thu slot: ...\n"), self.STATS_OK])
        self.assertEqual((rc, self.alerts), (0, []))
        self.assertIn("[SKIP]", self.summary()[-1])

    def test_closed_window_refusal_is_loud_and_says_nothing_was_written(self):
        rc = self.run_job("log-sun", self.SUNDAY, [(0, ""), (2, "[REFUSED] REFUSED: the sun slot closed at 2026-10-11T17:00:00+00:00\n")])
        self.assertEqual(rc, 2)
        self.assertIn("FAILED", self.summary()[-1])
        (title, text), = self.alerts
        self.assertIn("log-sun FAILED", title)
        self.assertIn("the sun slot closed", text)
        self.assertIn("Nothing was written to the ledger", text)

    def test_db_missing_prior_games_refusal_gets_the_failed_line_and_the_message_box(self):
        refusal = "[REFUSED] the DB is missing data for 1 already-played game(s)/week(s) before week 5, so O.D.D.S. would ...\n"
        rc = self.run_job("log-thu", self.THURSDAY, [(0, ""), (2, refusal), self.STATS_OK])
        self.assertEqual(rc, 2)
        self.assertIn("FAILED", self.summary()[-1])
        self.assertIn("the DB is missing data", self.summary()[-1])
        self.assertIn("the DB is missing data", self.alerts[0][1])

    def test_target_week_rows_refusal_gets_the_failed_line_and_the_message_box(self):
        refusal = ("[REFUSED] the DB already holds rows for the week being logged (2026 week 5): week 5 PHI@NYG: "
                   "41 player_week_stats row(s), 41 labels_player_week row(s). With week-5 stats loaded, ...\n")
        rc = self.run_job("log-sun", self.SUNDAY, [(0, ""), (2, refusal)])
        self.assertEqual(rc, 2)
        self.assertIn("FAILED", self.summary()[-1])
        self.assertIn("week 5 PHI@NYG", self.summary()[-1])
        (title, text), = self.alerts
        self.assertIn("log-sun FAILED", title)
        self.assertIn("already holds rows for the week being logged", text)
        self.assertIn("Nothing was written to the ledger", text)

    def test_log_job_woken_on_the_wrong_day_runs_nothing(self):
        """Missed on Sunday, PC back on Tuesday: --auto would now resolve to NEXT
        week and log its sun slot five days early. The job must not run at all."""
        rc = self.run_job("log-sun", datetime(2026, 10, 13, 9, 0, 0), [])
        self.assertEqual(rc, 3)
        self.assertEqual(self.calls, [])
        self.assertIn("MISSED", self.summary()[-1])
        self.assertIn("running on a Tuesday", self.alerts[0][1])

    def test_snapshot_runs_any_day_and_its_failure_is_loud(self):
        self.assertEqual(self.run_job("snapshot", datetime(2026, 10, 13, 9, 0, 0), [(0, "[OWNERSHIP] ESPN ok: 960 players\n")]), 0)
        self.assertEqual(self.calls[0][-1], "snapshot-ownership")
        self.assertEqual(self.run_job("snapshot", datetime(2026, 10, 14, 9, 0, 0), [(1, "[OWNERSHIP] ESPN FAILED: 0 players\n")]), 1)
        self.assertEqual(len(self.alerts), 1)
        self.assertEqual(len(self.summary()), 2)

    def test_league_job_snapshots_then_reports_any_day_and_fails_loudly_on_its_own(self):
        ok = (0, "[LEAGUE DATA] teams ok: 12 rows; transactions ok: 78 rows; rosters ok: 135 rows; scoreboard ok: 60 rows\n")
        self.assertEqual(self.run_job("league", datetime(2026, 10, 13, 6, 35, 0), [ok, (0, "[SAVED] league_activity_week06.md\n")]), 0)
        self.assertEqual([c[-1] for c in self.calls], ["snapshot", "report"])
        self.assertTrue(all(c[-2].endswith("league_data.py") for c in self.calls))
        self.assertIn("[LEAGUE DATA] teams ok: 12 rows", self.summary()[-1])     # the snapshot's line, not the report's
        self.assertEqual(self.alerts, [])
        bad = (1, "[LEAGUE DATA] teams ok: 12 rows; transactions ok: 78 rows; rosters FAILED: 0 rows; scoreboard ok: 60 rows\n")
        self.assertEqual(self.run_job("league", datetime(2026, 10, 14, 6, 35, 0), [bad, (0, "[SAVED] x\n")]), 1)
        (title, text), = self.alerts
        self.assertIn("league FAILED", title)
        self.assertIn("rosters FAILED", text)
        self.assertIn("No prediction run depends on this job", text)
        self.assertNotIn("Nothing was written to the ledger", text)              # that wording is the tracker jobs'
        # a report that can't be written is a note, not a failure of the snapshot
        self.alerts.clear()
        self.assertEqual(self.run_job("league", datetime(2026, 10, 15, 6, 35, 0), [ok, (2, "nothing to report yet\n")]), 0)
        self.assertEqual(self.alerts, [])
        self.assertIn("note: league report FAILED (exit 2)", self.summary()[-1])

    def test_failed_refresh_is_noted_but_the_log_step_still_decides(self):
        rc = self.run_job("log-thu", self.THURSDAY, [(1, "[WARN] 1 file(s) failed to refresh\n"), (0, "[LOGGED] 2026w05-thu\n"),
                                                     self.STATS_OK])
        self.assertEqual((rc, self.alerts), (0, []))
        self.assertIn("refresh nflverse files FAILED (exit 1)", self.summary()[-1])

    def test_step_that_cannot_start_is_reported_not_raised(self):
        code, out = scheduled_run.run_step([str(Path(self.tmp.name) / "no_such_python.exe")])
        self.assertEqual(code, 127)
        self.assertIn("could not start", out)

    # ---- scheduled runs: the time trigger, a missed start caught up, or a sign-in

    def test_due_instant_is_the_latest_scheduled_time_with_a_minute_of_tolerance(self):
        due = scheduled_run.due_instant
        wed = datetime(2026, 10, 14, 8, 49, 44)                                        # today's sign-in after the update restart
        self.assertEqual(due("snapshot", wed), datetime(2026, 10, 14, 6, 30))
        self.assertEqual(due("snapshot", datetime(2026, 10, 14, 6, 0)), datetime(2026, 10, 13, 6, 30))   # before today's time
        self.assertEqual(due("snapshot", datetime(2026, 10, 14, 6, 29, 30)), datetime(2026, 10, 14, 6, 30))   # a trigger a moment early
        self.assertEqual(due("log-thu", wed), datetime(2026, 10, 8, 7, 0))            # last Thursday's
        self.assertEqual(due("log-thu", datetime(2026, 10, 15, 6, 50)), datetime(2026, 10, 8, 7, 0))
        self.assertEqual(due("log-thu", datetime(2026, 10, 15, 13, 0)), datetime(2026, 10, 15, 7, 0))
        self.assertEqual(due("log-sun", wed), datetime(2026, 10, 11, 7, 0))

    def write_summary(self, *lines):
        self.logs.mkdir(parents=True, exist_ok=True)
        (self.logs / scheduled_run.SUMMARY_LOG).write_text("".join(ln + "\n" for ln in lines), encoding="utf-8")

    def test_a_sign_in_after_the_job_ran_does_nothing(self):
        self.write_summary("2026-10-14 06:30:02  snapshot  OK     exit=0  [OWNERSHIP] ESPN ok  | x.log",
                           "2026-10-14 06:35:01  league    FAILED exit=1  [LEAGUE DATA] rosters FAILED  | y.log")
        at_sign_in = datetime(2026, 10, 14, 8, 51, 44)
        self.assertTrue(scheduled_run.already_handled("snapshot", at_sign_in, self.logs))
        self.assertTrue(scheduled_run.already_handled("league", at_sign_in, self.logs))       # a failure was already shown: not again
        self.assertFalse(scheduled_run.already_handled("snapshot", datetime(2026, 10, 15, 6, 30, 1), self.logs))   # next day's run

    def test_a_sign_in_after_the_update_restart_catches_up_the_missed_daily_jobs(self):
        """2026-10-14: restart at 04:09, nobody signed in until 08:49, both 06:30 / 06:35 runs missed."""
        self.write_summary("2026-10-13 06:30:02  snapshot  OK     exit=0  [OWNERSHIP] ESPN ok  | x.log",
                           "2026-10-13 06:35:01  league    OK     exit=0  [LEAGUE DATA] ok  | y.log")
        at_sign_in = datetime(2026, 10, 14, 8, 51, 44)
        self.assertFalse(scheduled_run.already_handled("snapshot", at_sign_in, self.logs))
        self.assertFalse(scheduled_run.already_handled("league", at_sign_in, self.logs))
        self.assertTrue(scheduled_run.already_handled("snapshot", datetime(2026, 10, 14, 6, 0), self.logs))   # signed in early: wait for 06:30

    def test_a_late_thursday_sign_in_runs_the_log_and_a_friday_one_reports_a_missed_slot_once(self):
        self.write_summary("2026-10-08 07:00:00  log-thu   OK     exit=0  [LOGGED] 2026w05-thu  | a.log")
        self.assertFalse(scheduled_run.already_handled("log-thu", datetime(2026, 10, 15, 8, 51), self.logs))   # Thursday, missed 07:00
        self.assertTrue(scheduled_run.already_handled("log-thu", datetime(2026, 10, 14, 8, 51), self.logs))    # a Wednesday sign-in
        # Thursday never ran; the first sign-in on Friday gets the MISSED box, later ones nothing
        friday = datetime(2026, 10, 16, 9, 0)
        self.assertFalse(scheduled_run.already_handled("log-thu", friday, self.logs))
        self.assertEqual(self.run_job("log-thu", friday, []), 3)
        self.assertIn("MISSED", self.summary()[-1])
        self.assertTrue(scheduled_run.already_handled("log-thu", friday.replace(hour=13), self.logs))

    def test_no_summary_log_means_nothing_handled(self):
        self.assertFalse(scheduled_run.already_handled("snapshot", datetime(2026, 10, 14, 9, 0), self.logs))

    def test_cli_scheduled_run_that_is_already_handled_runs_no_step(self):
        self.write_summary(f"{datetime.now():%Y-%m-%d %H:%M:%S}  snapshot  OK     exit=0  [OWNERSHIP] ESPN ok  | x.log")
        with mock.patch.object(scheduled_run, "LOG_DIR", self.logs), mock.patch.object(scheduled_run, "run_job") as run_job,                 mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(scheduled_run.main(["run", "snapshot", "--scheduled"]), 0)
        run_job.assert_not_called()
        self.assertIn("[SKIP] snapshot", out.getvalue())

    def test_task_definitions_catch_up_at_sign_in_wake_from_hibernate_and_never_wait_for_network(self):
        now = datetime(2026, 10, 3, 10, 0, 0)  # a Saturday
        starts = {}
        for job in scheduled_run.JOBS:
            xml = scheduled_run.task_xml(job, "PC\\me", now)
            self.assertIn("<StartWhenAvailable>true</StartWhenAvailable>", xml)
            self.assertIn("<WakeToRun>true</WakeToRun>", xml)
            self.assertIn("<RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>", xml)   # a silent skip; a run fails loudly
            self.assertIn("<DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>", xml)
            self.assertIn("<LogonType>InteractiveToken</LogonType>", xml)                        # no stored password
            self.assertIn("<LogonTrigger>\n      <Enabled>true</Enabled>\n      <UserId>PC\\me</UserId>\n      <Delay>PT2M</Delay>", xml)
            self.assertEqual(xml.count("<CalendarTrigger>"), 1)
            self.assertIn(f'scheduled_run.py" run {job} --scheduled', xml)
            starts[job] = xml.split("<StartBoundary>")[1].split("<")[0]
        self.assertEqual(starts, {"snapshot": "2026-10-04T06:30:00", "log-thu": "2026-10-08T07:00:00",
                                  "log-sun": "2026-10-04T07:00:00", "league": "2026-10-04T06:35:00"})
        self.assertIn("<ScheduleByDay>", scheduled_run.task_xml("league", "u", now))
        self.assertIn("<Thursday />", scheduled_run.task_xml("log-thu", "u", now))
        self.assertIn("<Sunday />", scheduled_run.task_xml("log-sun", "u", now))
        self.assertIn("<ScheduleByDay>", scheduled_run.task_xml("snapshot", "u", now))


# -------------------------------------------------------------- crowd + score

class TestCrowd(unittest.TestCase):
    def test_crowd_hit_rules(self):
        con = mem_db()
        run_ts = "2026-10-01T12:00:00+00:00"
        ledger.insert_rows(con, "tr_runs", [dict(run_id="r1", run_timestamp=run_ts, season=2026, week=4, run_slot="sun")])
        for pid, own in (("rise", 20.0), ("flat", 20.0), ("star", 80.0), ("unknown", None), ("nosnap", 10.0)):
            ledger.insert_rows(con, "tr_pool", [dict(run_id="r1", player_id=pid, position="WR", percent_owned=own)])
            ledger.insert_rows(con, "tr_predictions", [dict(run_id="r1", model_name="odds_prod", pick_set="all_k10",
                                                            rank=len(con.execute("SELECT * FROM tr_predictions").fetchall()) + 1,
                                                            player_id=pid, position="WR")])
        for taken, rows in (("2026-10-05T00:00:00+00:00", {"rise": 40.0, "flat": 30.0, "star": 85.0}),
                            ("2026-10-10T00:00:00+00:00", {"rise": 61.0, "flat": 35.0, "star": 90.0}),
                            ("2026-09-30T00:00:00+00:00", {"flat": 99.0})):  # before the pick: ignored
            sid = con.execute("INSERT INTO tr_ownership_snapshots (taken_at, source, ok) VALUES (?, 'espn', 1)", (taken,)).lastrowid
            for pid, pct in rows.items():
                con.execute("INSERT INTO tr_ownership (snapshot_id, source, external_id, player_id, percent_owned) VALUES (?, 'espn', ?, ?, ?)",
                            (sid, pid, pid, pct))
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(tracker.compute_crowd(con, CFG, utc("2026-10-10T00:00:00"), export_dir=d), 0)  # window (14d) still open
            n = tracker.compute_crowd(con, CFG, utc("2026-10-20T00:00:00"), export_dir=d)
            self.assertEqual(n, 5)
            self.assertEqual(tracker.compute_crowd(con, CFG, utc("2026-10-21T00:00:00"), export_dir=d), 0)  # never recomputed
        got = {r["player_id"]: dict(r) for r in con.execute("SELECT * FROM tr_crowd_results")}
        self.assertEqual(got["rise"]["crowd_hit"], 1)
        self.assertEqual(got["rise"]["max_owned_in_window"], 61.0)
        self.assertEqual(got["flat"]["crowd_hit"], 0)
        self.assertEqual(got["flat"]["max_owned_in_window"], 35.0)  # the pre-pick 99% snapshot is not in the window
        self.assertIsNone(got["star"]["crowd_hit"])                 # already over 50% at pick time: can't "rise"
        self.assertIsNone(got["unknown"]["crowd_hit"])
        self.assertIsNone(got["nosnap"]["crowd_hit"])
        self.assertEqual(got["nosnap"]["snapshots_in_window"], 0)


class TestTrends(unittest.TestCase):
    """Breakout-trend observations (trends.py; pre-registered 2026-10-20): a made-up season in memory."""

    NOW = datetime(2026, 10, 20, 14, 0, tzinfo=timezone.utc)
    SWAP_WEEK_5 = False      # TestTrendsAcrossRoleSwap: week 5's run has the two O.D.D.S. models in each other's role

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raw = Path(self.tmp.name)
        self.con = mem_db()
        c = self.con
        c.execute("CREATE TABLE nfl_games (season INTEGER, week INTEGER, game_id TEXT, kickoff_utc TEXT, home_team TEXT, "
                  "away_team TEXT, home_score INTEGER, away_score INTEGER, is_playoffs INTEGER DEFAULT 0)")
        for wk in range(1, 10):                     # AAA plays every week; BBB is on a bye in week 6
            c.execute("INSERT INTO nfl_games VALUES (2026, ?, 'g', 't', 'AAA', ?, 20, 17, 0)", (wk, "CCC" if wk == 6 else "BBB"))
        # 40 players: p30-p39 break out in week 4 (snap share 0.2 -> 0.7, 8 -> 20 points, target share 0.1 -> 0.3); p39 misses
        # week 5; the rest stay at 0.4 / 8 points / 0.15. Odd players are on BBB.
        rows, self.pool = [], []
        for i in range(40):
            pid, pos, team = f"p{i:02d}", ("WR" if i % 2 == 0 else "RB"), ("AAA" if i % 2 == 0 else "BBB")
            hot = i >= 30
            for wk in range(1, 8):
                if (team, wk) == ("BBB", 6) or (pid, wk) == ("p39", 5):
                    continue
                late = hot and wk >= 4
                rows.append(dict(player_id=pid, season=2026, week=wk, season_type="REG", position=pos, team=team, receptions=0,
                                 receiving_yards=200 if late else 80, target_share=0.3 if late else 0.15))
                if wk <= 6:
                    c.execute("INSERT INTO tr_snap_counts (season, week, player_id, position, team, offense_snaps, offense_pct) "
                              "VALUES (2026, ?, ?, ?, ?, 30, ?)", (wk, pid, pos, team, (0.7 if late else 0.2) if hot else 0.4))
            self.pool.append(dict(run_id="r4", player_id=pid, name=pid, position=pos, team=team, percent_owned=float(i * 2),
                                  in_u50=1 if i * 2 < 50 else 0, odds_prod_score=i / 40, odds_shadow_score=(40 - i) / 40,
                                  snap_delta=(i % 7) / 10, target_share=0.1, last_week_points=8.0, last_week_label="w",
                                  snap_recent=None, snap_prior=None, snap_games=4))
        with open(self.raw / "stats_player_week_2026.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["player_id", "season", "week", "season_type", "position", "team", "receptions",
                                              "receiving_yards", "target_share"])
            w.writeheader()
            w.writerows(rows)
        v13, v10 = (model_roles.model_commits()[r] for r in model_roles.ROLES)
        for run_id, week, ts in (("r4", 4, "2026-10-01T14:00:00+00:00"), ("r5", 5, "2026-10-08T14:00:00+00:00")):
            swap = self.SWAP_WEEK_5 and run_id == "r5"
            pool = [dict(r, run_id=run_id, **({"odds_prod_score": r["odds_shadow_score"], "odds_shadow_score": r["odds_prod_score"]}
                                              if swap else {})) for r in self.pool]
            versions = ({"odds_prod": v10, "odds_shadow": v13} if swap else {"odds_prod": v13, "odds_shadow": v10}) if self.SWAP_WEEK_5 else {}
            preds, _ = tracker.make_predictions(run_id, pool, CFG, 5, versions)
            ledger.insert_rows(c, "tr_runs", [dict(run_id=run_id, run_timestamp=ts, season=2026, week=week, run_slot="thu",
                                                   n_draws=200, dart_seed=5, pool_size=40)])
            ledger.insert_rows(c, "tr_pool", pool)
            ledger.insert_rows(c, "tr_predictions", preds)
        # a later sun run of week 4: never an official run
        ledger.insert_rows(c, "tr_runs", [dict(run_id="r4sun", run_timestamp="2026-10-04T14:00:00+00:00", season=2026, week=4,
                                               run_slot="sun", n_draws=200, dart_seed=5, pool_size=40)])
        sid = c.execute("INSERT INTO tr_ownership_snapshots (taken_at, source, ok) VALUES ('2026-10-05T13:30:00+00:00', 'espn', 1)").lastrowid
        c.execute("INSERT INTO tr_ownership (snapshot_id, source, external_id, player_id, percent_owned) VALUES (?, 'espn', 'x', 'p00', 60.0)", (sid,))
        c.execute("INSERT INTO tr_ownership (snapshot_id, source, external_id, player_id, percent_owned) VALUES (?, 'espn', 'y', 'p02', 30.0)", (sid,))
        lsid = c.execute("INSERT INTO tr_league_snapshots (run_id, taken_at, source, ok) VALUES ('r4', 't', 'yahoo', 1)").lastrowid
        for pid in ("p01", "p03"):
            c.execute("INSERT INTO tr_league_availability (snapshot_id, external_id, player_id, status) VALUES (?, ?, ?, 'FA')", (lsid, pid, pid))
        c.execute("CREATE TABLE lg_snapshots (snapshot_id INTEGER PRIMARY KEY, batch_id TEXT, taken_at TEXT, resource TEXT, ok INTEGER)")
        c.execute("CREATE TABLE lg_transactions (snapshot_id INTEGER, transaction_id INTEGER, happened_at TEXT)")
        c.execute("CREATE TABLE lg_transaction_players (snapshot_id INTEGER, transaction_id INTEGER, player_id TEXT, action TEXT, source_type TEXT)")
        c.execute("INSERT INTO lg_snapshots VALUES (1, 'b', '2026-10-20T13:35:00+00:00', 'transactions', 1)")
        c.execute("INSERT INTO lg_transactions VALUES (1, 7, '2026-10-03T07:35:00+00:00')")
        c.execute("INSERT INTO lg_transaction_players VALUES (1, 7, 'p01', 'add', 'waivers')")
        c.commit()
        self.store = scoring.StatsStore(self.raw, RULES)

    def tearDown(self):
        self.tmp.cleanup()

    def compute(self, now=None):
        return trends.compute_trends(self.con, CFG, self.store, now or self.NOW)

    def out(self, run_id, metric):
        return {r["player_id"]: dict(r) for r in self.con.execute(
            "SELECT * FROM tr_trend_outcomes WHERE run_id=? AND metric=?", (run_id, metric))}

    def test_only_closed_windows_of_official_runs_are_recorded_once(self):
        written = self.compute()
        self.assertEqual(sorted(written), sorted([("r4", m) for m in trends.METRICS] + [("r5", "target_growth")]))
        self.assertTrue(all(n == 40 for n in written.values()))              # every pool player, not only the picks
        self.assertEqual(self.compute(), {})                                # nothing twice
        self.assertFalse(self.con.execute("SELECT 1 FROM tr_trend_outcomes WHERE run_id='r4sun'").fetchone())
        pend = {(w, m): why for w, _s, m, why in trends.pending(self.con, self.store, CFG, self.NOW)}
        self.assertEqual(pend[(5, "league_add")], "not evaluable: no league-availability snapshot with this run")
        self.assertIn("needs week 8 final and loaded", pend[(5, "payoff")])
        self.assertIn("window closes 10-22", pend[(5, "crowd")])
        with self.assertRaises(Exception):
            self.con.execute("DELETE FROM tr_trend_outcomes")                # append-only

    def why(self, week, metric, finals=frozenset(range(1, 19))):
        run = {"run_id": "x", "season": 2026, "week": week, "run_timestamp": "2026-10-01T14:00:00+00:00"}
        snap_weeks = {2026: list(range(1, 7))}                               # the fixture's snap counts: weeks 1-6
        return trends.resolvable(self.con, self.store, run, metric, CFG, self.NOW, set(finals), snap_weeks)

    def test_payoff_is_evaluated_for_picks_of_weeks_4_to_14_only(self):
        self.assertEqual(self.why(15, "payoff"), (False, "picks after week 14 are not evaluated on payoff"))
        self.assertEqual(self.why(14, "payoff"), (False, "needs week 17 final and loaded"))      # in range: waits for data
        self.assertEqual(self.why(3, "payoff"), (False, "picks before week 4 are not evaluated on payoff"))
        self.assertTrue(self.why(4, "payoff")[0])                                                   # weeks 4-7 are in the fixture
        self.assertEqual(14 + CFG["trend"]["payoff"]["weeks"] - 1, CFG["trend"]["last_week"])         # its window ends by week 17

    def test_role_growth_is_evaluated_for_picks_of_weeks_4_to_15_only(self):
        for metric in ("snap_growth", "target_growth"):
            self.assertEqual(self.why(16, metric), (False, "picks after week 15 are not evaluated on role growth"))
            self.assertEqual(self.why(15, metric), (False, "needs week 17 final and loaded"))
            self.assertEqual(self.why(3, metric), (False, "picks before week 4 are not evaluated on role growth"))
        self.assertEqual(15 + CFG["trend"]["role"]["after_weeks"] - 1, CFG["trend"]["last_week"])
        self.assertTrue(self.why(3, "crowd")[0])                    # the 14-day windows have no week bound

    def test_a_week_3_run_records_no_payoff_or_role_outcome(self):
        ledger.insert_rows(self.con, "tr_runs", [dict(run_id="r3", run_timestamp="2026-09-24T14:00:00+00:00", season=2026, week=3,
                                                      run_slot="thu", n_draws=200, dart_seed=5, pool_size=40)])
        ledger.insert_rows(self.con, "tr_pool", [dict(r, run_id="r3") for r in self.pool])
        self.con.commit()
        written = self.compute()
        self.assertEqual(sorted(m for (r, m) in written if r == "r3"), ["crowd"])     # no league snapshot: league add not evaluable
        self.assertEqual({k: v for k, v in written.items() if k[0] != "r3"},
                         {k: 40 for k in [("r4", m) for m in trends.METRICS] + [("r5", "target_growth")]})   # the rest as before

    def test_league_add_outcomes_stay_in_the_db_and_never_reach_the_committed_export(self):
        path = self.raw / "export" / "trends_x.jsonl"
        trends.compute_trends(self.con, CFG, self.store, self.NOW, export_path=path)
        exported = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines()]
        self.assertTrue(exported)
        self.assertEqual({e["row"]["metric"] for e in exported}, {"payoff", "snap_growth", "target_growth", "crowd"})
        self.assertNotIn("league_add", path.read_text(encoding="utf-8"))
        self.assertEqual(self.con.execute("SELECT COUNT(*) FROM tr_trend_outcomes WHERE metric='league_add'").fetchone()[0], 40)

    def test_an_export_of_league_add_rows_alone_writes_no_file(self):
        path = self.raw / "export" / "trends_y.jsonl"
        with mock.patch.object(trends, "METRICS", ("league_add",)):
            written = trends.compute_trends(self.con, CFG, self.store, self.NOW, export_path=path)
        self.assertEqual(list(written), [("r4", "league_add")])
        self.assertFalse(path.exists())

    def test_stats_outcomes_store_a_fingerprint_of_exactly_the_inputs_they_read(self):
        before = trends.trend_hash(CFG)
        self.compute()
        rows = {(r["metric"], r["player_id"]): r["inputs_fingerprint"] for r in self.con.execute(
            "SELECT metric, player_id, inputs_fingerprint FROM tr_trend_outcomes WHERE run_id='r4'")}
        for metric in trends.METRICS:
            fps = [fp for (m, _p), fp in rows.items() if m == metric]
            if metric in trends.STATS_METRICS:
                self.assertTrue(all(fp and fp.startswith("tf1:") for fp in fps), metric)   # ineligible rows too
            else:
                self.assertTrue(all(fp is None for fp in fps), metric)                     # crowd / league add read no stats
        self.assertEqual(trends.trend_hash(CFG), before)                                     # the definitions' hash is untouched
        # a correction to p30's week-5 points moves his payoff fingerprint only; nobody else's, and not his role inputs
        stats = (self.raw / "stats_player_week_2026.csv").read_text(encoding="utf-8").splitlines()
        edited = [ln.replace(",200,0.3", ",210,0.3", 1) if ln.startswith("p30,2026,5,") else ln for ln in stats]
        corrected = Path(self.tmp.name) / "corrected"
        corrected.mkdir()
        (corrected / "stats_player_week_2026.csv").write_text("\n".join(edited) + "\n", encoding="utf-8")
        store2 = scoring.StatsStore(corrected, RULES)
        run = self.con.execute("SELECT * FROM tr_runs WHERE run_id='r4'").fetchone()
        again = {(m, r["player_id"]): r["inputs_fingerprint"] for m in ("payoff", "target_growth")
                 for r in trends.run_outcomes(self.con, store2, run, m, CFG, trends.Season(self.con, store2, 2026))}
        changed = sorted(k for k, fp in again.items() if fp != rows[k])
        self.assertEqual(changed, [("payoff", "p30")])
        same = {k: fp for k, fp in again.items() if k != ("payoff", "p30")}
        self.assertEqual(same, {k: rows[k] for k in same})                                   # deterministic for the rest

    def test_an_older_trend_table_gains_the_fingerprint_column_and_stays_append_only(self):
        old = sqlite3.connect(":memory:")
        self.addCleanup(old.close)
        old.execute("CREATE TABLE tr_trend_outcomes (run_id TEXT NOT NULL, metric TEXT NOT NULL, player_id TEXT NOT NULL, position TEXT, "
                    "eligible INTEGER NOT NULL, hit INTEGER, value REAL, detail TEXT, trend_hash TEXT NOT NULL, computed_at TEXT NOT NULL, "
                    "PRIMARY KEY (run_id, metric, player_id, trend_hash))")
        ledger.create_append_only_triggers(old, "tr_trend_outcomes")
        old.execute("INSERT INTO tr_trend_outcomes VALUES ('r', 'payoff', 'p', 'WR', 1, 0, 0.0, NULL, 'h', 't')")
        trends.init_schema(old)
        trends.init_schema(old)                                                              # twice is harmless
        self.assertIn("inputs_fingerprint", ledger.table_columns(old, "tr_trend_outcomes"))
        self.assertEqual(old.execute("SELECT inputs_fingerprint FROM tr_trend_outcomes").fetchall(), [(None,)])
        with self.assertRaisesRegex(sqlite3.DatabaseError, "UPDATE on tr_trend_outcomes is blocked"):
            old.execute("UPDATE tr_trend_outcomes SET hit=1")

    def test_stored_outcomes_cannot_be_updated(self):
        self.compute()
        with self.assertRaisesRegex(sqlite3.DatabaseError, "UPDATE on tr_trend_outcomes is blocked"):
            self.con.execute("UPDATE tr_trend_outcomes SET hit=1 WHERE metric='payoff'")
        with self.assertRaisesRegex(sqlite3.DatabaseError, "DELETE on tr_trend_outcomes is blocked"):
            self.con.execute("DELETE FROM tr_trend_outcomes WHERE metric='payoff'")

    def test_payoff_uses_the_spike_baseline_skips_byes_and_counts_a_missed_game_as_zero(self):
        self.compute()
        o = self.out("r4", "payoff")
        d = json.loads(o["p30"]["detail"])
        self.assertEqual((o["p30"]["eligible"], o["p30"]["hit"], d["baseline"], d["payoff"], d["games"]), (1, 1, 8.0, 20.0, 4))
        self.assertEqual(json.loads(o["p31"]["detail"])["games"], 3)         # BBB's week-6 bye is skipped
        d39 = json.loads(o["p39"]["detail"])
        self.assertEqual((d39["payoff"], d39["games"], o["p39"]["hit"]), (13.33, 3, 1))  # BBB: weeks 4, 5 (missed = 0), 7; bye skipped
        self.assertEqual((o["p00"]["hit"], o["p00"]["value"]), (0, 0.0))
        self.assertAlmostEqual(o["p30"]["value"], 12.0)

    def test_role_growth_against_the_history_cutoffs(self):
        self.compute()
        snap, tgt = self.out("r4", "snap_growth"), self.out("r4", "target_growth")
        self.assertAlmostEqual(snap["p30"]["value"], 0.5)
        self.assertEqual((snap["p30"]["hit"], snap["p00"]["hit"]), (1, 0))
        self.assertEqual(json.loads(snap["p30"]["detail"])["cutoff"], CFG["trend"]["role"]["snap_cutoff"]["WR"])
        self.assertAlmostEqual(tgt["p30"]["value"], 0.15)
        self.assertEqual(tgt["p30"]["hit"], 1)

    def test_crowd_and_league_add(self):
        self.compute()
        crowd, add = self.out("r4", "crowd"), self.out("r4", "league_add")
        self.assertEqual((crowd["p00"]["eligible"], crowd["p00"]["hit"]), (1, 1))          # 0% at pick, 60% four days later
        self.assertEqual((crowd["p02"]["eligible"], crowd["p02"]["hit"]), (1, 0))
        self.assertEqual(crowd["p30"]["eligible"], 0)                                     # 60% owned at pick: can't cross
        self.assertEqual({p: (r["eligible"], r["hit"]) for p, r in add.items() if r["eligible"]}, {"p01": (1, 1), "p03": (1, 0)})

    def test_season_table_dedupes_consecutive_weeks_and_ranks_against_the_dart_draws(self):
        self.compute()
        table, weeks = trends.season_table(self.con, 2026, "target_growth", CFG)
        self.assertEqual(weeks, [4, 5])
        prod = table[("odds_prod", "all_k10")]
        self.assertEqual([x[0] for x in prod["per_week"]], [4, 5])
        self.assertEqual(prod["per_week"][1][1], 0)          # week 5 picked the same ten again: they count once
        self.assertEqual(prod["n"], prod["per_week"][0][1])
        self.assertGreater(prod["percentile"], 90)           # the breakout players beat nearly every dart draw
        no_dedupe, _ = trends.season_table(self.con, 2026, "target_growth", CFG, dedupe=False)
        self.assertGreater(no_dedupe[("odds_prod", "all_k10")]["n"], prod["n"])

    def test_no_interval_before_eight_weeks_and_the_section_is_marked_observation_only(self):
        self.compute()
        md = "\n".join(report.build_trend_section(self.con, 2026, CFG, trends.pending(self.con, self.store, CFG, self.NOW)))
        self.assertIn("## Observation only: breakout trends", md)
        self.assertIn("NOT part of the official record", md)
        self.assertIn("_Resolved: week 4. Pending: week 5 `thu` (needs week 8 final and loaded)._", md)
        self.assertNotIn("95% interval", md)
        self.assertIsNone(trends.moving_block_ci([(4, 10, 3, 0.0)], 4))
        lo, hi = trends.moving_block_ci([(w, 10, 3 + (w % 2), 0.0) for w in range(1, 10)], 3)
        self.assertLessEqual(lo, 0.35)
        self.assertGreaterEqual(hi, 0.3)

    def test_the_trend_definitions_are_hashed_apart_from_the_official_record(self):
        changed = copy.deepcopy(CFG)
        changed["trend"]["payoff"]["multiplier"] = 2.0
        self.assertEqual(scoring.config_hash(changed), scoring.config_hash(CFG))
        self.assertNotEqual(trends.trend_hash(changed), trends.trend_hash(CFG))
        unset = copy.deepcopy(CFG)
        unset["trend"]["role"]["snap_cutoff"] = None
        with self.assertRaisesRegex(ValueError, "trend-cutoffs"):
            trends.compute_trends(self.con, unset, self.store, self.NOW)

    def test_cutoffs_come_from_the_history_seasons_with_the_same_rules(self):
        cut = trends.cutoffs_from_history(self.con, self.store, CFG, seasons=[2026])
        self.assertEqual(set(cut["snap"]), {"RB", "WR"})
        self.assertGreater(cut["n"]["snap"]["WR"], 0)
        self.assertGreaterEqual(cut["snap"]["WR"], 0.0)



class TestTrendsAcrossRoleSwap(TestTrends):
    """Every trend test again, with week 5 run under decision 17's swap: the 13-feature model as the shadow and the
    10-feature model as production, each picking what it picked as itself. Keyed by model, nothing changes."""

    SWAP_WEEK_5 = True

    def test_week_5_is_swapped_and_each_model_keeps_its_own_row_and_dedupe(self):
        self.compute()
        self.assertEqual((model_roles.run_swapped(self.con, "r4"), model_roles.run_swapped(self.con, "r5")), (False, True))
        table, _ = trends.season_table(self.con, 2026, "target_growth", CFG)
        for key in model_roles.ROLES:      # each model picked the same ten in both weeks: week 5 counts none of them again
            self.assertEqual(table[(key, "all_k10")]["per_week"][1][1], 0, key)
        self.assertGreater(table[("odds_prod", "all_k10")]["hits"], table[("odds_shadow", "all_k10")]["hits"])

class TestScoreEndToEnd(unittest.TestCase):
    """A full synthetic week through make_predictions -> score_one_week -> report."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.raw, self.export = d / "raw", d / "export"
        self.raw.mkdir()
        self.con = mem_db()
        self.con.execute("CREATE TABLE nfl_games (season INTEGER, week INTEGER, game_id TEXT, kickoff_utc TEXT, home_team TEXT, "
                         "away_team TEXT, home_score INTEGER, away_score INTEGER, is_playoffs INTEGER DEFAULT 0)")
        self.con.execute("INSERT INTO nfl_games VALUES (2026, 5, 'g', '2026-10-11T13:00:00', 'AAA', 'BBB', 20, 17, 0)")
        # 40 WRs/RBs; player i scores i points in week 5 and 8 points in each of weeks 2-4 (so spike needs >= 12)
        cols = ["player_id", "season", "week", "season_type", "position", "team", "receptions", "receiving_yards", "target_share"]
        rows = []
        self.pool = []
        for i in range(40):
            pos = "WR" if i % 2 == 0 else "RB"
            pid = f"p{i:02d}"
            for wk in (2, 3, 4):
                rows.append(dict(player_id=pid, season=2026, week=wk, season_type="REG", position=pos, team="AAA", receptions=0, receiving_yards=80, target_share=0.2))
            if i != 39:  # p39 DNPs
                rows.append(dict(player_id=pid, season=2026, week=5, season_type="REG", position=pos, team="AAA" if i % 2 else "BBB",
                                 receptions=0, receiving_yards=10 * i, target_share=0.2))  # i points
            self.pool.append(dict(run_id="r1", player_id=pid, name=pid, position=pos, team="AAA", percent_owned=float(i * 2),
                                  in_u50=1 if i * 2 < 50 else 0, odds_prod_score=i / 40, odds_shadow_score=(40 - i) / 40,
                                  snap_delta=(i % 7) / 10, target_share=0.1, last_week_points=8.0,
                                  last_week_label="2026w04", snap_recent=None, snap_prior=None, snap_games=4))
        with open(self.raw / "stats_player_week_2026.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow(r)
        self.seed = 5
        preds, _ = tracker.make_predictions("r1", self.pool, CFG, self.seed, {})
        ledger.insert_rows(self.con, "tr_runs", [dict(run_id="r1", run_timestamp="2026-10-08T12:00:00+00:00", season=2026, week=5,
                                                      run_slot="thu", n_draws=300, dart_seed=self.seed, pool_size=40)])
        ledger.insert_rows(self.con, "tr_pool", [{k: v for k, v in r.items()} for r in self.pool])
        ledger.insert_rows(self.con, "tr_predictions", preds)
        self.con.commit()
        self.store = scoring.StatsStore(self.raw, RULES)

    def tearDown(self):
        self.tmp.cleanup()

    def score(self, **kw):
        return tracker.score_one_week(self.con, CFG, self.store, 2026, 5, datetime(2026, 10, 13, tzinfo=timezone.utc),
                                      export_dir=self.export, **kw)

    def test_scoring_hits_percentiles_and_dnp_handling(self):
        out = self.score()
        rr = {(r["model_name"], r["pick_set"]): r for r in out["run_results"]}
        prod = rr[("odds_prod", "all_k10")]
        # top-10 by score are p30..p39; p39 DNPs (0 pts, a miss); the rest score 30..38 -> the 24 best per position are everyone here (20 each)
        self.assertEqual(prod["n_picks"], 10)
        self.assertEqual(prod["n_played"], 9)
        self.assertAlmostEqual(prod["total_points"], sum(range(30, 39)))
        self.assertEqual(prod["top24_hits"], 9)  # 20 players per position < 24, so every player who played is "top-24"
        # spike: baseline 8 -> threshold 12; all of p30..p38 clear it
        self.assertEqual(prod["spike_hits"], 9)
        self.assertEqual(rr[("dart", "all_k10")]["n_draws"], 300)
        pct = {(p["model_name"], p["pick_set"], p["metric"]): p for p in out["percentiles"]}
        top_pts = pct[("odds_prod", "all_k10", "total_points")]
        self.assertGreater(top_pts["percentile"], 95)  # picked the highest scorers: beats nearly every random draw
        self.assertEqual(top_pts["n_draws"], 300)
        self.assertLessEqual(top_pts["dart_p05"], top_pts["dart_mean"])
        shadow_pts = pct[("odds_shadow", "all_k10", "total_points")]
        self.assertLess(shadow_pts["percentile"], 10)  # shadow picked the lowest scorers
        self.assertIn(("odds_prod", "u50_k10"), rr)    # the sleeper scoreboard exists as its own pick set

    def test_hit_definition_hash_is_stored_and_rescoring_needs_force(self):
        first = self.score()
        row = self.con.execute("SELECT * FROM tr_scorings").fetchone()
        self.assertEqual(row["hit_config_hash"], scoring.config_hash(CFG))
        self.assertEqual(row["scoring_id"], first["scoring_id"])
        self.assertIsNone(self.score())                      # same definition: skipped
        self.assertIsNotNone(self.score(force=True))        # appended, never overwritten
        self.assertEqual(self.con.execute("SELECT COUNT(*) FROM tr_scorings").fetchone()[0], 2)
        self.assertEqual(self.con.execute("SELECT COUNT(*) FROM tr_run_results WHERE scoring_id=?", (first["scoring_id"],)).fetchone()[0] > 0, True)

    # ---- stat corrections after a week was scored

    COLS = ["player_id", "season", "week", "season_type", "position", "team", "receptions", "receiving_yards", "target_share"]

    def rewrite_stats(self, change):
        """Rewrite the season file as nflverse would after a correction; `change(row)` edits or drops (returns None) each row."""
        path = self.raw / "stats_player_week_2026.csv"
        with open(path, encoding="utf-8", newline="") as f:
            rows = [r for r in (change(dict(r)) for r in csv.DictReader(f)) if r is not None]
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=self.COLS)
            w.writeheader()
            w.writerows(rows)
        return scoring.StatsStore(self.raw, RULES)   # a fresh reader, as every command gets

    def fingerprint(self, store, pool=None):
        ids = {r["player_id"] for r in self.pool} if pool is None else pool
        return scoring.stats_fingerprint(store, 2026, 5, CFG["hit"]["positions"], ids)

    def test_fingerprint_only_covers_players_scoring_can_see(self):
        """2026-10-08: the check's first alarm was nflverse re-labelling a guard as a center and a DE as an LB."""
        def with_linemen(pos):
            store = self.rewrite_stats(lambda r: r)
            with open(self.raw / "stats_player_week_2026.csv", "a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=self.COLS)
                w.writerow(dict(player_id="lineman", season=2026, week=3, season_type="REG", position=pos, team="AAA"))
                w.writerow(dict(player_id="edge", season=2026, week=5, season_type="REG", position="DE" if pos == "G" else "LB", team="BBB"))
            return scoring.StatsStore(self.raw, RULES)
        base = self.fingerprint(self.store)
        self.assertEqual(self.fingerprint(with_linemen("G")), base)       # players at positions scoring never ranks: invisible
        self.assertEqual(self.fingerprint(with_linemen("C")), base)       # ...so re-labelling them changes nothing
        # but a skill player leaving the hit positions is visible, and so is anything about a pool player
        self.assertNotEqual(self.fingerprint(self.rewrite_stats(lambda r: dict(r, position="DB") if r["player_id"] == "p05" else r)), base)
        g = with_linemen("G")
        self.assertNotEqual(self.fingerprint(g, pool={"lineman"}), self.fingerprint(g, pool=set()))

    def test_fingerprint_from_an_earlier_version_is_unknown_not_changed(self):
        self.con.execute("INSERT INTO tr_scorings (season, week, scored_at, hit_config_hash, hit_config_json, stats_fingerprint) "
                         "VALUES (2026, 5, 't', 'h', ?, 'c97a470dbd8c0000')", (scoring.hash_input(CFG),))
        (c,) = tracker.stats_changes(self.con, self.store, 2026)
        self.assertEqual(c["status"], "unknown")
        self.assertIn("its fingerprint is from an earlier version of this check; re-score once", c["message"])

    def test_scoring_stores_the_file_hash_and_a_fingerprint_of_what_it_read(self):
        self.score()
        row = self.con.execute("SELECT stats_sha256, stats_fingerprint FROM tr_scorings").fetchone()
        self.assertEqual(row["stats_sha256"], hashlib.sha256((self.raw / "stats_player_week_2026.csv").read_bytes()).hexdigest())
        self.assertEqual(row["stats_fingerprint"], self.fingerprint(self.store))
        self.assertTrue(row["stats_fingerprint"].startswith("v2:"))
        self.assertEqual([c["status"] for c in tracker.stats_changes(self.con, self.store, 2026)], ["unchanged"])

    def test_fingerprint_ignores_what_scoring_never_reads_and_catches_what_it_does(self):
        base = self.fingerprint(self.store)

        def fp(change):
            return self.fingerprint(self.rewrite_stats(change))
        # next Tuesday the file gains a week: must NOT look like a correction to week 5
        self.rewrite_stats(lambda r: r)
        with open(self.raw / "stats_player_week_2026.csv", "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=self.COLS).writerow(dict(player_id="p00", season=2026, week=6, season_type="REG",
                                                                  position="WR", team="AAA", receptions=9, receiving_yards=90))
        self.assertEqual(self.fingerprint(scoring.StatsStore(self.raw, RULES)), base)
        self.assertEqual(fp(lambda r: dict(r, target_share=0.99)), base)              # a column scoring doesn't use
        self.assertNotEqual(fp(lambda r: dict(r, receiving_yards=11) if (r["player_id"], r["week"]) == ("p07", "5") else r), base)
        self.assertNotEqual(fp(lambda r: dict(r, position="TE") if (r["player_id"], r["week"]) == ("p07", "5") else r), base)
        self.assertNotEqual(fp(lambda r: dict(r, receiving_yards=81) if (r["player_id"], r["week"]) == ("p07", "3") else r), base)
        self.assertNotEqual(fp(lambda r: None if (r["player_id"], r["week"]) == ("p07", "5") else r), base)   # a row withdrawn

    def test_correction_to_the_scored_week_is_noticed_counted_and_fixed_by_a_forced_rescore(self):
        first = self.score()
        store = self.rewrite_stats(lambda r: dict(r, receiving_yards=int(r["receiving_yards"]) + 30)
                                   if r["week"] == "5" and r["player_id"] in ("p30", "p31") else r)
        (c,) = tracker.stats_changes(self.con, store, 2026)
        self.assertEqual((c["status"], c["n_differ"], c["scoring_id"]), ("changed", 2, first["scoring_id"]))
        self.assertIn("STATS CHANGED SINCE IT WAS SCORED -- 2 of 39 week-5 player scores differ", c["message"])
        self.assertIn("score --season 2026 --week 5 --force", c["message"])
        # the old scoring is left exactly as it was; a forced re-score appends the corrected one, and the check clears
        before = self.con.execute("SELECT * FROM tr_run_results WHERE scoring_id=? ORDER BY model_name, pick_set", (first["scoring_id"],)).fetchall()
        again = tracker.score_one_week(self.con, CFG, store, 2026, 5, datetime(2026, 10, 15, tzinfo=timezone.utc), force=True,
                                       export_dir=self.export)
        self.assertEqual(self.con.execute("SELECT * FROM tr_run_results WHERE scoring_id=? ORDER BY model_name, pick_set",
                                          (first["scoring_id"],)).fetchall(), before)
        rr = {(r["model_name"], r["pick_set"]): r for r in again["run_results"]}
        self.assertAlmostEqual(rr[("odds_prod", "all_k10")]["total_points"], sum(range(30, 39)) + 6.0)   # +30 yds each = +3.0 pts each
        (c,) = tracker.stats_changes(self.con, store, 2026)
        self.assertEqual((c["status"], c["scoring_id"]), ("unchanged", again["scoring_id"]))

    def test_correction_to_an_earlier_week_is_noticed_as_a_baseline_change(self):
        self.score()
        store = self.rewrite_stats(lambda r: dict(r, receiving_yards=120) if (r["player_id"], r["week"]) == ("p10", "3") else r)
        (c,) = tracker.stats_changes(self.con, store, 2026)
        self.assertEqual((c["status"], c["n_differ"]), ("changed", 0))
        self.assertIn("the correction is in an earlier week, which feeds the spike baselines", c["message"])

    def test_a_change_to_the_scoring_rules_is_not_mistaken_for_a_stat_correction(self):
        """2026-10-13: the league scoring gained sacks and returns. A week scored under the old rules must be
        checked under the old rules -- its stats did not change -- and still notice a real correction."""
        self.score()
        new_rules = dict(RULES, rec_yd=0.2)                                  # today's hit_config.json scores differently
        (c,) = tracker.stats_changes(self.con, scoring.StatsStore(self.raw, new_rules), 2026)
        self.assertEqual(c["status"], "unchanged")
        self.rewrite_stats(lambda r: dict(r, receiving_yards=400) if (r["player_id"], r["week"]) == ("p30", "5") else r)
        (c,) = tracker.stats_changes(self.con, scoring.StatsStore(self.raw, new_rules), 2026)
        self.assertEqual((c["status"], c["n_differ"]), ("changed", 1))       # one player, not everyone the new rule touches
        # scoring it again under the new rules is a new definition: appended without --force, and it becomes the one checked
        again = tracker.score_one_week(self.con, dict(CFG, scoring=new_rules), scoring.StatsStore(self.raw, new_rules), 2026, 5,
                                       datetime(2026, 10, 14, tzinfo=timezone.utc), export_dir=self.export)
        self.assertIsNotNone(again)
        self.assertEqual(self.con.execute("SELECT COUNT(DISTINCT hit_config_hash) FROM tr_scorings").fetchone()[0], 2)
        (c,) = tracker.stats_changes(self.con, scoring.StatsStore(self.raw, RULES), 2026)     # even from an old-rules store
        self.assertEqual((c["status"], c["scoring_id"]), ("unchanged", again["scoring_id"]))

    def test_optional_scoring_categories_count_only_when_the_rule_set_has_them(self):
        line = dict(passing_yards=250, passing_tds=2, sacks_suffered=3, punt_return_yards=40, kickoff_return_yards=60,
                    special_teams_tds=1, fumble_recovery_tds=1)
        base = 250 * 0.04 + 2 * 5
        old = {k: v for k, v in RULES.items() if k not in scoring.OPTIONAL_RULES}
        self.assertAlmostEqual(scoring.fantasy_points(line, old), base)       # a definition stored before 2026-10-13 reproduces itself
        v2 = dict(old, sack=-0.5, return_yd=0.02, return_td=6, fumble_recovery_td=6)
        self.assertAlmostEqual(scoring.fantasy_points(line, v2), base - 1.5 + 2.0 + 6 + 6)

    def test_scoring_from_before_fingerprints_is_unknown_not_unchanged(self):
        self.con.execute("INSERT INTO tr_scorings (season, week, scored_at, hit_config_hash, hit_config_json) VALUES (2026, 5, 't', 'h', ?)",
                         (scoring.hash_input(CFG),))
        (c,) = tracker.stats_changes(self.con, self.store, 2026)
        self.assertEqual(c["status"], "unknown")
        self.assertIn("re-score once to set a baseline", c["message"])

    def test_report_carries_the_warning_and_a_clean_report_does_not(self):
        self.score()
        self.assertNotIn("stats corrected after scoring", report.build_weekly_report(self.con, 2026, 5))
        note = "2026 week 5 (scoring 1, ...): STATS CHANGED SINCE IT WAS SCORED -- 2 of 39 week-5 player scores differ."
        for md in (report.build_weekly_report(self.con, 2026, 5, stats_notes=[note]),
                   report.build_season_report(self.con, 2026, CFG["report"], stats_notes=[note])):
            self.assertIn("> **Warning -- stats corrected after scoring.** 2026 week 5", md)
            self.assertLess(md.index("stats corrected after scoring"), md.index("## All eligible players"))   # above the numbers

    def test_score_report_and_check_stats_commands_all_raise_the_flag(self):
        db = Path(self.tmp.name) / "cli.db"
        disk = sqlite3.connect(db)
        self.con.backup(disk)
        disk.close()
        common = ["--db", str(db), "--raw-dir", str(self.raw), "--export-dir", str(self.export)]

        def run(*argv):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = tracker.main(list(argv) + common)
            return rc, out.getvalue(), err.getvalue()
        self.assertEqual(run("score", "--season", "2026", "--week", "5")[0], 0)
        rc, out, err = run("check-stats", "--season", "2026")
        self.assertEqual((rc, err), (0, ""))
        self.assertIn("stats unchanged", out)
        self.rewrite_stats(lambda r: dict(r, receiving_yards=400) if (r["player_id"], r["week"]) == ("p30", "5") else r)
        rc, _out, err = run("check-stats", "--season", "2026")
        self.assertEqual(rc, 1)                                            # non-zero, so a script or task notices
        self.assertIn("[STATS CHANGED] 2026 week 5", err)
        rc, out, err = run("score", "--season", "2026", "--week", "5")     # same hit definition: skipped, but not silently
        self.assertEqual(rc, 0)
        self.assertIn("[SKIP]", out)
        self.assertIn("[STATS CHANGED] 2026 week 5", err)
        rc, out, err = run("report", "--season", "2026", "--week", "5", "--out-dir", str(Path(self.tmp.name) / "reports"))
        self.assertIn("[STATS CHANGED]", err)
        self.assertIn("> **Warning -- stats corrected after scoring.**", out)
        rc, out, err = run("score", "--season", "2026", "--week", "5", "--force")
        self.assertIn("[SCORED]", out)
        self.assertNotIn("[STATS CHANGED]", err)
        self.assertEqual(run("check-stats", "--season", "2026")[0], 0)

    def test_incomplete_week_and_stale_stats_are_refused(self):
        self.con.execute("UPDATE nfl_games SET home_score = NULL")
        with self.assertRaises(tracker.Refused):
            self.score()
        self.con.execute("UPDATE nfl_games SET home_score = 20, home_team = 'ZZZ'")  # a team with no stat rows
        with self.assertRaises(tracker.Refused):
            self.score()

    def test_run_logged_before_the_pool_rule_is_footnoted_and_a_run_under_it_is_not(self):
        self.score()
        legacy = "was logged before the Out/Doubtful pool rule existed"
        self.assertIn(legacy, report.build_weekly_report(self.con, 2026, 5))
        self.assertIn(legacy, report.build_season_report(self.con, 2026, CFG["report"]))
        row = {k: self.con.execute("SELECT * FROM tr_runs").fetchone()[k] for k in ("run_id", "week", "run_slot")}
        for source, expect in (("nflverse", None), ("espn-fallback", "using ESPN's injury status instead"),
                               ("unavailable", "exclusion was NOT applied")):
            cfg = json.dumps({"pool_rule": tracker.POOL_RULE, "injury": {"source": source}})
            notes = report.pool_rule_notes([dict(row, run_config_json=cfg)])
            self.assertEqual(len(notes), 0 if expect is None else 1)
            if expect:
                self.assertIn(expect, notes[0])
                self.assertIn("week 5 `thu` run", notes[0])

    def test_run_logged_with_bye_week_players_in_its_pool_is_footnoted_from_the_ledger(self):
        run = dict(self.con.execute("SELECT * FROM tr_runs").fetchone())
        self.assertEqual(report.no_game_notes(self.con, [run]), [])          # everyone in this pool plays (AAA vs BBB)
        for i, model in enumerate(("odds_prod", "last_week", "last_week")):   # three bye-week players, three top-10 picks among them
            ledger.insert_rows(self.con, "tr_pool", [dict(run_id="r1", player_id=f"bye{i}", position="WR", team="ZZZ" if i else "YYY")])
            ledger.insert_rows(self.con, "tr_predictions", [dict(run_id="r1", model_name=model, pick_set="all_k10", rank=90 + i,
                                                                 player_id=f"bye{i}", position="WR")])
        (note,) = report.no_game_notes(self.con, [run])
        self.assertIn("week 5 `thu` run was logged before players whose team has no game that week were excluded", note)
        self.assertIn("3 of its 43 pool players were on a bye (YYY, ZZZ)", note)
        self.assertIn("O.D.D.S. 1, shadow 0, snap-share heuristic 0, last week's points 2", note)
        self.assertIn("about 7% of every dart draw", note)
        with contextlib.redirect_stderr(io.StringIO()):   # the pool was edited after logging, so the dart self-check complains
            self.score()
        self.assertIn("were on a bye (YYY, ZZZ)", report.build_weekly_report(self.con, 2026, 5))
        self.assertIn("were on a bye (YYY, ZZZ)", report.build_season_report(self.con, 2026, CFG["report"]))
        v2 = dict(run, run_config_json=json.dumps({"pool_rule": tracker.POOL_RULE, "excluded_no_game": []}))
        self.assertEqual(report.no_game_notes(self.con, [v2]), [])            # a run under the rule can't have any

    def test_report_shows_the_unknown_ownership_count_and_says_when_an_old_run_dropped_them(self):
        self.con.execute("INSERT INTO tr_ownership_snapshots (snapshot_id, taken_at, source, ok) VALUES (1, '2026-10-08T11:30:00+00:00', 'espn', 1)")
        run = dict(self.con.execute("SELECT * FROM tr_runs").fetchone(), ownership_snapshot_id=1)
        v2 = dict(run, run_config_json=json.dumps({"sleeper_pool_rule": tracker.SLEEPER_POOL_RULE}))
        # the fixture pool: 40 players, the 25 under 50% in the sleeper pool, everyone's ownership known
        self.assertIn("25 players, 0 of them with **ownership unknown**", report.sleeper_pool_lines(self.con, [v2])[0])
        self.assertEqual(report.sleeper_pool_lines(self.con, [v2], only_if_unknown=True), [])
        self.assertIn("0 pool player(s) with unknown ownership were left OUT", report.sleeper_pool_lines(self.con, [run])[0])
        for pid, in_u50 in (("kept_unknown", 1), ("dropped_unknown", 0)):
            ledger.insert_rows(self.con, "tr_pool", [dict(run_id="r1", player_id=pid, position="WR", percent_owned=None, in_u50=in_u50)])
        self.assertIn("26 players, 1 of them with **ownership unknown**", report.sleeper_pool_lines(self.con, [v2], only_if_unknown=True)[0])
        legacy = report.sleeper_pool_lines(self.con, [run], only_if_unknown=True)[0]
        self.assertIn("1 pool player(s) with unknown ownership were left OUT of it", legacy)
        self.assertEqual(report.sleeper_pool_lines(self.con, [dict(v2, ownership_snapshot_id=None)]), [])   # no snapshot, no sleeper pool

    def test_run_on_a_roster_snapshot_older_than_twelve_hours_is_footnoted(self):
        self.assertEqual(CFG["run"]["ownership_stale_note_hours"], 12)
        self.assertLess(CFG["run"]["ownership_stale_note_hours"], CFG["run"]["ownership_max_age_hours"])
        run = dict(self.con.execute("SELECT * FROM tr_runs").fetchone())      # logged 2026-10-08T12:00 UTC
        for sid, taken in ((1, "2026-10-08T11:30:00+00:00"), (2, "2026-10-07T11:30:00+00:00")):
            self.con.execute("INSERT INTO tr_ownership_snapshots (snapshot_id, taken_at, source, ok) VALUES (?, ?, 'espn', 1)", (sid, taken))
        self.assertEqual(report.ownership_notes(self.con, [dict(run, ownership_snapshot_id=None)]), [])   # no snapshot: nothing to say here
        self.assertEqual(report.ownership_notes(self.con, [dict(run, ownership_snapshot_id=1)]), [])      # that morning's
        notes = report.ownership_notes(self.con, [dict(run, ownership_snapshot_id=2)])                    # yesterday's
        self.assertEqual(len(notes), 1)
        self.assertIn("week 5 `thu` run used a roster-% snapshot that was 24 hours old", notes[0])
        self.assertIn("taken 2026-10-07 11:30 UTC", notes[0])
        # a run's own limit, stored with it at log time, wins over today's default
        strict = dict(run, ownership_snapshot_id=1, run_config_json=json.dumps({"run": {"ownership_stale_note_hours": 0.25}}))
        self.assertEqual(len(report.ownership_notes(self.con, [strict])), 1)

    def test_exports_are_written_and_report_renders(self):
        self.score()
        self.assertTrue(list(self.export.glob("2026_week05_scoring_*.jsonl")))
        md = report.build_weekly_report(self.con, 2026, 5)
        self.assertIn("Sleeper pool", md)
        self.assertIn("Known leak", md)
        self.assertIn("Dart pctile", md)
        season = report.build_season_report(self.con, 2026, CFG["report"])
        self.assertIn("Too early to call a winner", season)
        self.assertIn("CI needs 3+ weeks", season)        # one week must not show a fake zero-width interval
        self.assertNotIn("(50.0-50.0)", season)


class TestSeasonSummary(unittest.TestCase):
    """The season summary keeps two records: the official one (each week's first
    snapshot) and, for observation only, the same numbers from each week's sun
    run. Built from hand-made scorings: a model's top-10 spike hits per run."""

    MODELS = ("odds_prod", "odds_shadow", "dart", "heuristic", "last_week")

    def setUp(self):
        self.con = mem_db()
        self.addCleanup(self.con.close)
        self.con.execute("CREATE TABLE nfl_games (season INTEGER, week INTEGER, home_team TEXT, away_team TEXT, is_playoffs INTEGER DEFAULT 0)")
        self.cfg = dict(CFG["report"], bootstrap_resamples=300)

    def add_week(self, week, **slots):
        """slots: thu=/sun= one number per model in MODELS order -- its spike hits out of 10 picks (top-24 hits are one more)."""
        sid = self.con.execute("INSERT INTO tr_scorings (season, week, scored_at, hit_config_hash, hit_config_json) "
                               "VALUES (2026, ?, 't', 'h', '{}')", (week,)).lastrowid
        run_cfg = json.dumps({"pool_rule": tracker.POOL_RULE, "excluded_no_game": [], "injury": {"source": "nflverse"}})
        for slot, spikes in slots.items():
            run_id = f"2026w{week:02d}-{slot}"
            ledger.insert_rows(self.con, "tr_runs", [dict(run_id=run_id, run_timestamp=f"2026-10-{week:02d}T14:00:00+00:00", season=2026,
                                                          week=week, run_slot=slot, run_config_json=run_cfg)])
            for model, hits in zip(self.MODELS, spikes):
                ledger.insert_rows(self.con, "tr_run_results", [dict(
                    scoring_id=sid, run_id=run_id, model_name=model, pick_set="all_k10", n_picks=10, n_played=10, top24_hits=hits + 1,
                    spike_hits=hits, total_points=10.0 * hits, n_draws=1000 if model == "dart" else None)])
                if model != "dart":
                    ledger.insert_rows(self.con, "tr_percentiles", [dict(
                        scoring_id=sid, run_id=run_id, model_name=model, pick_set="all_k10", metric=metric, percentile=50 + 10 * hits)
                        for metric in ("top24_hits", "spike_hits")])
        self.con.commit()

    def summary(self):
        md = report.build_season_report(self.con, 2026, self.cfg)
        official, sunday = md.split(report.SUNDAY_TITLE)       # the title appears exactly once
        return md, official, sunday.split("## Crowd hits")[0]

    @staticmethod
    def row(section, label):
        return [c.strip() for c in next(ln for ln in section.splitlines() if ln.startswith(f"| {label} |")).split("|")[1:-1]]

    def test_official_record_takes_first_snapshots_and_the_sunday_section_takes_each_weeks_sun_run(self):
        self.add_week(4, sun=(4, 1, 1.5, 2, 1))                             # no Thursday run: the sun run IS the first snapshot
        self.add_week(5, thu=(3, 2, 1.0, 2, 2), sun=(1, 3, 1.5, 3, 1))
        self.add_week(6, thu=(2, 2, 1.0, 1, 0))                             # no Sunday run
        md, official, sunday = self.summary()
        self.assertIn("official season record: week 4 `sun`, week 5 `thu`, week 6 `thu`.", official)
        self.assertIn("### Top 10 (3 week(s))", official)
        prod = self.row(official, "O.D.D.S. (13-feature)")
        self.assertTrue(prod[1].startswith("40.0% (") and prod[2].startswith("30.0% ("), prod)      # (5+4+3)/30 and (4+3+2)/30
        self.assertNotIn("CI needs", prod[2])                                                       # three weeks: a real interval
        self.assertTrue(self.row(official, "O.D.D.S. shadow (10-feature)")[2].startswith("16.7% ("))
        # the Sunday section: weeks 4 and 5 only, from their sun runs, and it says which week it left out
        self.assertIn("_Not the official record.", sunday)
        self.assertIn("2 week(s): 4, 5; no `sun` run, left out: 6.", sunday)
        self.assertIn("### All eligible players -- Sunday runs", sunday)
        self.assertIn("#### Top 10 (2 week(s))", sunday)
        self.assertEqual(self.row(sunday, "O.D.D.S. (13-feature)")[1:3], ["35.0% (CI needs 3+ weeks)", "25.0% (CI needs 3+ weeks)"])
        self.assertEqual(self.row(sunday, "O.D.D.S. shadow (10-feature)")[2], "20.0% (CI needs 3+ weeks)")
        # here Sunday looks worse for production and better for shadow: both are printed either way, the record first
        self.assertLess(md.index("## Plain-English read"), md.index(report.SUNDAY_TITLE))
        self.assertLess(md.index(report.SUNDAY_TITLE), md.index("## Crowd hits"))
        self.assertEqual(md.count(report.SUNDAY_TITLE), 1)

    def test_thu_vs_sun_is_the_difference_in_top_ten_spike_hits_over_the_weeks_with_both_slots(self):
        self.add_week(4, sun=(4, 1, 1.5, 2, 1))
        self.add_week(5, thu=(3, 2, 1.0, 2, 2), sun=(1, 3, 1.5, 3, 1))
        self.add_week(6, thu=(2, 2, 1.0, 1, 0))
        _md, _official, sunday = self.summary()
        self.assertIn("### Thu vs Sun: the value of Friday/Saturday information", sunday)
        self.assertIn("over the 1 week(s) that have both a `thu` and a `sun` run (5).", sunday)
        self.assertIn("The difference is Sunday minus Thursday", sunday)
        lines = [ln for ln in sunday.split("### Thu vs Sun")[1].splitlines() if ln.startswith("- ")]
        self.assertEqual(lines, ["- O.D.D.S. (13-feature): thu 3/10, sun 1/10 -- **-2**",
                                 "- O.D.D.S. shadow (10-feature): thu 2/10, sun 3/10 -- **+1**",
                                 "- Dart (avg of random draws): thu 1/10, sun 1.5/10 -- **+0.5**",     # the pool alone moved this much
                                 "- Snap-share heuristic: thu 2/10, sun 3/10 -- **+1**",
                                 "- Last week's points: thu 2/10, sun 1/10 -- **-1**"])
        self.add_week(7, thu=(1, 2, 1.0, 0, 3), sun=(3, 1, 1.0, 0, 3))      # a second week with both: season to date, summed
        lines = [ln for ln in self.summary()[2].split("### Thu vs Sun")[1].splitlines() if ln.startswith("- ")]
        self.assertIn("(5, 7)", self.summary()[2])
        self.assertEqual(lines, ["- O.D.D.S. (13-feature): thu 4/20, sun 4/20 -- **0**",
                                 "- O.D.D.S. shadow (10-feature): thu 4/20, sun 4/20 -- **0**",
                                 "- Dart (avg of random draws): thu 2/20, sun 2.5/20 -- **+0.5**",
                                 "- Snap-share heuristic: thu 2/20, sun 3/20 -- **+1**",
                                 "- Last week's points: thu 5/20, sun 4/20 -- **-1**"])

    def test_both_sections_are_printed_even_when_one_has_nothing_to_show(self):
        self.add_week(5, thu=(3, 2, 1.0, 2, 2))
        self.add_week(6, thu=(2, 2, 1.0, 1, 0))
        md, official, sunday = self.summary()                              # a season of Thursday runs only
        self.assertIn("### Top 10 (2 week(s))", official)
        self.assertIn("_No scored week has a `sun` run yet._", sunday)
        self.assertIn("_No scored week has both a `thu` and a `sun` run yet, so there is nothing to compare._", sunday)
        self.assertNotIn("| O.D.D.S.", sunday)
        self.add_week(7, sun=(4, 1, 1.5, 2, 1))                             # and a sun-only week is in both, with the same numbers
        md, official, sunday = self.summary()
        self.assertIn("1 week(s): 7; no `sun` run, left out: 5, 6.", sunday)
        self.assertEqual(self.row(sunday, "O.D.D.S. (13-feature)")[2], "40.0% (CI needs 3+ weeks)")
        self.assertIn("nothing to compare", sunday)

    def test_no_interval_or_verdict_is_printed_until_there_are_three_weeks(self):
        verdicts = ("ahead of chance", "behind chance", "not distinguishable from chance")

        def plain():
            return self.summary()[1].split("## Plain-English read")[1]
        self.add_week(4, sun=(4, 1, 1.5, 2, 1))
        self.add_week(5, thu=(3, 2, 1.0, 2, 2), sun=(1, 3, 1.5, 3, 1))
        two = plain()
        self.assertIn("- All eligible players, top 10, spike week: O.D.D.S. minus dart = +22.5 points over 2 week(s) "
                      "(no interval or verdict until 3+ weeks).", two)     # (4+3)/20 - (1.5+1.0)/20
        self.assertNotIn("95% CI", two)
        self.assertFalse([v for v in verdicts if v in two])
        self.assertIn("no confidence intervals are shown yet -- they need at least 3 weeks", two)
        self.assertNotIn("the confidence intervals above are wide", two)
        self.add_week(6, thu=(2, 2, 1.0, 1, 0))
        three = plain()
        self.assertRegex(three, r"top 10, spike week: O\.D\.D\.S\. minus dart = \+18\.3 points \(95% CI \+\d+\.\d to \+\d+\.\d\) over 3 week\(s\) "
                                r"-- ahead of chance \(but see the small-sample note\)\.")
        self.assertIn("the confidence intervals above are wide because they're built from 3 data point(s)", three)
        self.assertNotIn("no interval or verdict", three)
        # each section goes by its own number of weeks: the Sunday tables still have only two
        self.assertIn("(CI needs 3+ weeks)", self.summary()[2])
        self.assertNotIn("(CI needs 3+ weeks)", self.summary()[1])

    # Decision 17: from 2026 week 15 the two O.D.D.S. models swap roles. The reports key rows by MODEL (model_roles).
    def set_versions(self, week, slots, swapped=False):
        v13, v10 = (model_roles.model_commits()[r] for r in model_roles.ROLES)
        prod, shadow = (v10, v13) if swapped else (v13, v10)
        for slot in slots:
            ledger.insert_rows(self.con, "tr_predictions", [
                dict(run_id=f"2026w{week:02d}-{slot}", model_name=m, model_version=v, pick_set="all_k10", rank=1,
                     player_id="p1", position="WR") for m, v in (("odds_prod", prod), ("odds_shadow", shadow))])
        self.con.commit()

    def two_weeks_then_a_swap(self):
        # MODELS order: odds_prod, odds_shadow, dart, heuristic, last_week -- spike hits per ROLE, as the ledger stores them
        for w in (13, 14):
            self.add_week(w, thu=(2, 3, 1.0, 1, 0), sun=(1, 2, 1.5, 3, 1))
            self.set_versions(w, ("thu", "sun"))
        self.add_week(15, thu=(4, 1, 1.0, 2, 2), sun=(3, 0, 1.5, 1, 1))  # production = the 10-feature model now
        self.set_versions(15, ("thu", "sun"), swapped=True)

    L13 = "O.D.D.S. 13-feature (production weeks 13-14; shadow week 15)"
    L10 = "O.D.D.S. 10-feature (shadow weeks 13-14; production week 15)"

    def test_the_two_role_sidecars_are_two_distinct_models(self):
        c = model_roles.model_commits()
        self.assertTrue(all(c.values()) and c["odds_prod"] != c["odds_shadow"])
        self.assertEqual(sorted(model_roles.feature_words().values()), ["10-feature", "13-feature"])

    def test_with_no_swap_recorded_versions_change_nothing(self):
        self.add_week(4, sun=(4, 1, 1.5, 2, 1))
        self.add_week(5, thu=(3, 2, 1.0, 2, 2), sun=(1, 3, 1.5, 3, 1))
        before = self.summary()[0]
        self.set_versions(4, ("sun",))
        self.set_versions(5, ("thu", "sun"))
        self.assertEqual(self.summary()[0], before)
        self.assertNotIn(report.ROLE_SWAP_CAVEAT, before)

    def test_after_a_swap_each_models_rows_add_up_its_own_picks(self):
        self.two_weeks_then_a_swap()
        md, official, sunday = self.summary()
        # official (thu runs): 13-feature 2 + 2 + 1 (as shadow) = 5 of 30; 10-feature 3 + 3 + 4 (as production) = 10 of 30
        self.assertTrue(self.row(official, self.L13)[2].startswith("16.7% ("), self.row(official, self.L13))
        self.assertTrue(self.row(official, self.L10)[2].startswith("33.3% ("), self.row(official, self.L10))
        # Sunday runs: 13-feature 1 + 1 + 0 = 2 of 30; 10-feature 2 + 2 + 3 = 7 of 30
        self.assertTrue(self.row(sunday, self.L13)[2].startswith("6.7% ("))
        self.assertTrue(self.row(sunday, self.L10)[2].startswith("23.3% ("))
        # spike percentile (50 + 10 x hits) follows the model too: 13-feature (70 + 70 + 60) / 3
        self.assertTrue(self.row(official, self.L13)[4].startswith("67% ("), self.row(official, self.L13))
        # Thu vs Sun per model: 13-feature thu 5, sun 2; 10-feature thu 10, sun 7
        self.assertIn(f"- {self.L13}: thu 5/30, sun 2/30", md)
        self.assertIn(f"- {self.L10}: thu 10/30, sun 7/30", md)
        for role_label in ("| O.D.D.S. (13-feature) |", "| O.D.D.S. shadow (10-feature) |"):
            self.assertNotIn(role_label, md)
        self.assertIn("spike week: O.D.D.S. 13-feature minus dart", md)
        self.assertIn("spike week: O.D.D.S. 10-feature minus dart", md)
        self.assertIn(report.ROLE_SWAP_CAVEAT, md)

    def test_a_swapped_weeks_scoreboard_rows_are_keyed_and_labelled_by_model(self):
        self.two_weeks_then_a_swap()
        sid = report.latest_scoring_id(self.con, 2026, 15)
        res, pct = report.run_results(self.con, sid, "2026w15-thu")
        self.assertEqual((res[("odds_prod", "all_k10")]["spike_hits"], res[("odds_shadow", "all_k10")]["spike_hits"]), (1, 4))
        self.assertEqual((pct[("odds_prod", "all_k10", "spike_hits")], pct[("odds_shadow", "all_k10", "spike_hits")]), (60, 90))
        runs = self.con.execute("SELECT * FROM tr_runs WHERE week=15").fetchall()
        labels = report.model_labels(self.con, runs)
        self.assertEqual((labels["odds_prod"], labels["odds_shadow"]),
                         ("O.D.D.S. 13-feature (shadow week 15)", "O.D.D.S. 10-feature (production week 15)"))
        lines = report._scoreboard_table(res, pct, "all", 10, labels)
        self.assertTrue(lines[2].startswith("| O.D.D.S. 13-feature (shadow week 15) | 2/10 (20%) | 1/10 (10%) "), lines[2])

    def test_verify_week_tallies_each_model_by_commit(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evaluation"))
        import verify_week
        v13, v10 = (model_roles.model_commits()[r] for r in model_roles.ROLES)

        def entry(commit, h10, h25):
            return {"model": {"git_commit": commit}, "precision_at_10": {"hits": h10, "n": 10}, "precision_at_25": {"hits": h25, "n": 25}}
        weeks = [{"season": 2026, "week": 14, **entry(v13, 2, 5), "shadow": entry(v10, 3, 6), "candidate": entry("cand", 1, 2)},
                 {"season": 2026, "week": 15, **entry(v10, 4, 7), "shadow": entry(v13, 1, 3), "candidate": entry("cand", 2, 4)}]
        con, md = verify_week.cumulative_lines(weeks)
        text = "\n".join(con)
        self.assertIn(f"13-feature model ({v13[:7]}), production 2026 week 14; shadow 2026 week 15: precision@10 3/20 = 0.1500, "
                      f"precision@25 8/50 = 0.1600", text)
        self.assertIn(f"10-feature model ({v10[:7]}), shadow 2026 week 14; production 2026 week 15: precision@10 7/20 = 0.3500", text)
        self.assertIn(f"  13-feature model ({v13[:7]}): 3/20 = 0.1500\n  10-feature model ({v10[:7]}): 7/20 = 0.3500", text)
        self.assertIn("v3 candidate (cand): 3/20", text)
        self.assertIn(f"- Cumulative head-to-head (precision@10, 2 week(s) with both): 13-feature model ({v13[:7]}) 3/20 = 0.1500, "
                      f"10-feature model ({v10[:7]}) 7/20 = 0.3500", md)


class TestReportScoringWords(unittest.TestCase):
    def test_a_report_describes_the_rules_its_own_scoring_was_made_under(self):
        v1 = {k: v for k, v in RULES.items() if k not in scoring.OPTIONAL_RULES}
        old = "0.5 PPR, 5-pt passing TDs, 6-pt rushing/receiving TDs, -2 INT, -2 fumbles lost, +2 per 2-pt conversion"
        self.assertEqual(report._scoring_words(v1), old)                     # a week scored before version 2 reads as it always did
        self.assertEqual(report._scoring_words({}), old)
        self.assertEqual(report._scoring_words(RULES), old + ", -0.5 per sack taken, 0.02 per return yard, 6-pt return and fumble-return TDs")
        block = report._hit_defs_block({"scoring": RULES, "hit": CFG["hit"]})
        self.assertIn("-0.5 per sack taken", block[0])
        self.assertEqual(set(scoring.OPTIONAL_RULES) - set(RULES), set())    # today's hit_config.json is version 2


class TestScoringNotes(unittest.TestCase):
    """Hand-written footnotes from tracker/scoring_notes.json ride alongside a week's numbers and never change them (2026-11-03)."""

    NOTES = {"notes": [{"season": 2026, "week": 8, "id": "b", "text": "note 8b"}, {"season": 2026, "week": 6, "id": "a", "text": "note 6"},
                       {"season": 2026, "week": 8, "id": "a", "text": "note 8a"}, {"season": 2025, "week": 8, "id": "x", "text": "old"}]}

    def notes(self, weeks, data=NOTES, season=2026):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "notes.json"
            if data is not None:
                path.write_text(json.dumps(data), encoding="utf-8")
            return report.scoring_notes(season, weeks, path)

    def test_only_the_weeks_asked_for_in_week_order(self):
        self.assertEqual(self.notes([8]), ["note 8a", "note 8b"])
        self.assertEqual(self.notes({6, 8, 9}), ["note 6", "note 8a", "note 8b"])
        self.assertEqual(self.notes([7]), [])
        self.assertEqual(self.notes([8], season=2025), ["old"])
        self.assertEqual(self.notes([8], data=None), [])                       # no file: no notes
        self.assertEqual(self.notes([8], data={"x": 1}), [])                   # unreadable: no notes

    def test_the_committed_file_carries_the_week_8_lateral_fumble_note(self):
        texts = report.scoring_notes(2026, [8])
        self.assertEqual(len(texts), 1)
        self.assertIn("Jalen Coker", texts[0])
        self.assertIn("Yahoo scores him 8.6", texts[0])
        self.assertIn("Decision 17's week 8 count stays as logged (production 3, shadow 4", texts[0])
        self.assertEqual(report.scoring_notes(2026, [7]), [])


class TestOffRosterNotes(unittest.TestCase):
    AUDIT = {"runs": {
        "old-run": {"week": 4, "slot": "sun", "pool_size": 100, "roster_file_later_than_run": True,
                    "off_roster": {"p1": {"name": "Cut Player", "reason": "CUT (week 3, SF)"}, "p2": {"name": "Gone", "reason": "x"}},
                    "exempt": {"p3": {"name": "Exempt Back", "status": "EXE (week 4, GB)"}},
                    "picks": [{"model": "heuristic", "pick_set": "all_k10", "rank": 1, "player_id": "p1", "name": "Cut Player", "exempt": False},
                              {"model": "odds_prod", "pick_set": "u50_k25", "rank": 20, "player_id": "p2", "name": "Gone", "exempt": False},
                              {"model": "dart", "pick_set": "all_k10", "rank": 3, "player_id": "p1", "name": "Cut Player", "exempt": False}]},
        "same-file-run": {"week": 6, "slot": "thu", "pool_size": 50, "roster_file_later_than_run": False,
                          "off_roster": {"p1": {"name": "Cut Player", "reason": "CUT"}}, "exempt": {}, "picks": []}}}

    def notes(self, runs, audit=AUDIT):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "audit.json"
            if audit is not None:
                path.write_text(json.dumps(audit), encoding="utf-8")
            return report.off_roster_notes(runs, path)

    def make_run(self, run_id, week, slot, cfg=None):
        return {"run_id": run_id, "week": week, "run_slot": slot, "run_config_json": json.dumps(cfg or {})}

    def test_runs_before_the_rule_are_footnoted_from_the_committed_audit(self):
        old, same = self.notes([self.make_run("old-run", 4, "sun"), self.make_run("same-file-run", 6, "thu")])
        self.assertIn("the week 4 `sun` run was logged before players not on an NFL roster were excluded. 2 of its 100 pool players", old)
        self.assertIn("and 1 more (Exempt Back) was on the exempt list", old)
        self.assertIn("O.D.D.S. (13-feature): under-50% top 25 #20 Gone; O.D.D.S. shadow (10-feature): none; "
                      "Snap-share heuristic: all top 10 #1 Cut Player; Last week's points: none", old)
        self.assertIn("about 3% of the pool, so of every dart draw. Its numbers are left as logged.", old)
        self.assertIn("later than the one this run used", old)
        self.assertNotIn("later than the one this run used", same)

    def test_a_run_under_the_rule_or_missing_from_the_audit_gets_no_note(self):
        v3 = self.make_run("old-run", 4, "sun", {"excluded_off_roster": {}})
        self.assertEqual(self.notes([v3, self.make_run("not-audited", 7, "sun")]), [])
        self.assertEqual(self.notes([self.make_run("old-run", 4, "sun")], audit=None), [])     # no audit file: no claim

    def test_the_committed_audit_covers_the_four_runs_logged_before_the_rule(self):
        audit = json.loads(report.OFF_ROSTER_AUDIT.read_text(encoding="utf-8"))
        self.assertEqual(sorted(audit["runs"]), ["2026w04-sun-20261004T140004Z", "2026w05-sun-20261011T140005Z",
                                                 "2026w05-thu-20261008T140007Z", "2026w06-thu-20261015T140007Z"])
        w6 = audit["runs"]["2026w06-thu-20261015T140007Z"]
        self.assertEqual(len(w6["off_roster"]), 20)
        self.assertIn("00-0027973", w6["off_roster"])                                  # Andy Dalton
        self.assertFalse(w6["roster_file_later_than_run"])
        self.assertTrue(all(audit["runs"][r]["roster_file_later_than_run"] for r in audit["runs"] if not r.startswith("2026w06")))


class TestReportMath(unittest.TestCase):
    def test_bootstrap_ci_is_deterministic_and_brackets_the_estimate(self):
        a = report.bootstrap_ratio_ci([3, 2, 4, 1, 3], [10] * 5, 2000, 1)
        b = report.bootstrap_ratio_ci([3, 2, 4, 1, 3], [10] * 5, 2000, 1)
        self.assertEqual(a, b)
        est, lo, hi = a
        self.assertAlmostEqual(est, 0.26)
        self.assertLessEqual(lo, est)
        self.assertGreaterEqual(hi, est)

    def test_constant_results_have_a_degenerate_interval(self):
        est, lo, hi = report.bootstrap_ratio_ci([2, 2, 2], [10, 10, 10], 500, 1)
        self.assertEqual((est, lo, hi), (0.2, 0.2, 0.2))

    def test_more_weeks_narrow_the_interval(self):
        few = report.bootstrap_ratio_ci([3, 1, 2], [10] * 3, 3000, 1)
        many = report.bootstrap_ratio_ci([3, 1, 2] * 8, [10] * 24, 3000, 1)
        self.assertLess(many[2] - many[1], few[2] - few[1])

    def test_paired_difference_and_mean_ci(self):
        est, lo, hi = report.bootstrap_diff_ci([5, 5, 5], [10] * 3, [2, 2, 2], [10] * 3, 500, 1)
        self.assertAlmostEqual(est, 0.3)
        self.assertEqual((round(lo, 6), round(hi, 6)), (0.3, 0.3))
        m, lo, hi = report.bootstrap_mean_ci([60.0, 80.0, None], 500, 1)
        self.assertAlmostEqual(m, 70.0)

    def test_hit_formatting(self):
        self.assertEqual(report.fmt_hits(3, 10), "3/10 (30%)")
        self.assertEqual(report.fmt_hits(2.14, 10), "2.1/10 (21%)")
        self.assertEqual(report.fmt_hits(None, 0), "-")


class TestStartsitTasksInTheRunner(unittest.TestCase):
    """scheduled_run.py's install / status / uninstall know the two start/sit tasks (registered by startsit/autorun.py)."""

    def test_names_match_what_autorun_registers(self):
        import sys
        sys.path.insert(0, str(scheduled_run.REPO_ROOT / "startsit"))
        import autorun
        self.assertEqual(scheduled_run.STARTSIT_TASKS, tuple(t["task"] for t in autorun.TASKS.values()))
        self.assertEqual([scheduled_run.startsit_task_name(t) for t in scheduled_run.STARTSIT_TASKS],
                         [autorun.task_path(j) for j in autorun.TASKS])

    def test_install_job_startsit_registers_only_the_start_sit_tasks(self):
        calls = []
        with mock.patch.object(scheduled_run.subprocess, "run",
                               side_effect=lambda argv, **k: calls.append(argv) or mock.Mock(returncode=0, stdout="pc-user\n", stderr="")), \
                mock.patch.object(scheduled_run, "install_startsit", return_value=0) as inst:
            self.assertEqual(scheduled_run.main(["install", "--job", "startsit"]), 0)
        inst.assert_called_once()
        self.assertEqual(calls, [["whoami"]])                     # no schtasks /Create for the four fixed tasks

    def test_status_and_uninstall_cover_them(self):
        seen = []
        fake = lambda argv, **k: seen.append(argv) or mock.Mock(returncode=1, stdout="", stderr="not found")
        with mock.patch.object(scheduled_run.subprocess, "run", side_effect=fake), \
                mock.patch.object(scheduled_run, "LOG_DIR", Path(tempfile.mkdtemp())), contextlib.redirect_stdout(io.StringIO()):
            scheduled_run.main(["status"])
            scheduled_run.main(["uninstall"])
        names = [a[a.index("/TN") + 1] for a in seen if "/TN" in a]
        for t in (r"\FAAB\startsit-plan", r"\FAAB\startsit-run"):
            self.assertEqual(names.count(t), 2)                   # queried once, deleted once


class TestDatabaseLocks(unittest.TestCase):
    """A start/sit pre-lock run writes a league snapshot, and a log job doesn't wait for it: the tracker's connection
    waits up to 30 s for a lock (Python's default is 5 s) rather than fail the run."""

    def test_the_tracker_connection_has_a_30_second_busy_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            con = ledger.connect(Path(d) / "t.db")
            try:
                self.assertEqual(con.execute("PRAGMA busy_timeout").fetchone()[0], 30000)
            finally:
                con.close()

    def test_a_write_waits_for_another_writer_instead_of_failing(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "t.db"
            con = ledger.connect(db)
            other = sqlite3.connect(db, check_same_thread=False)
            try:
                con.execute("PRAGMA journal_mode=WAL")
                con.execute("CREATE TABLE probe (x INTEGER)")
                con.commit()
                other.execute("BEGIN IMMEDIATE")                  # the other writer (a league snapshot) holds the lock ...
                other.execute("INSERT INTO probe VALUES (1)")
                release = threading.Timer(1.5, other.commit)       # ... for 1.5 s
                release.start()
                with con:
                    con.execute("INSERT INTO probe VALUES (2)")    # waits, then goes through
                release.join()
                self.assertEqual(sorted(r[0] for r in con.execute("SELECT x FROM probe")), [1, 2])
            finally:
                other.close()
                con.close()


if __name__ == "__main__":
    unittest.main()
