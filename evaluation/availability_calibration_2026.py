#!/usr/bin/env python3
"""Availability layer, step 1: how often each pre-game status really meant "sat" (2026 weeks 5-12).

Implements the pre-registration in docs/availability_layer_plan.md (sections 1-10 and Amendment 1) and nothing
else: it measures, it decides nothing, and it fits nothing a model reads.

Read-only by construction:
  * the history DB is opened with ?mode=ro (a write raises);
  * the only files written are evaluation/results/availability_calibration_2026.json and .md;
  * nothing under predictions/, tracker/, model/ or the DB is written.
Inputs it reads: tr_runs (+ run_config_json), each run's prediction JSON (population), the pinned nflverse injury
file in raw/injuries/, tr_ownership (ESPN), tr_league_availability / lg_rosters (Yahoo; where a stored status is
NULL the run's own raw response in raw/league/ is parsed instead -- plan section 4), tr_snap_counts,
player_week_stats, nfl_games and nflverse_raw/roster_weekly_2026.csv.

Confirmation set: runs from week 13 on are held back (plan section 3). The script refuses to read one unless
--confirmation is passed, and this step never passes it.

As-of rule (plan section 4): every snapshot a row uses must have been taken before that run's kickoff cutoff
(tr_runs.kickoff_cutoff_utc); the script stops on the first one that wasn't.

Usage:  python evaluation/availability_calibration_2026.py
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "model"))
sys.path.insert(0, str(REPO_ROOT / "data"))

DB_PATH = REPO_ROOT / "faab_history_core_v0_1.db"
RESULTS_DIR = REPO_ROOT / "evaluation" / "results"
OUT_STEM = "availability_calibration_2026"
INJURY_DIR = REPO_ROOT / "raw" / "injuries"
LEAGUE_RAW_DIR = REPO_ROOT / "raw" / "league"
PREDICTIONS_DIR = REPO_ROOT / "predictions"
ROSTER_WEEKLY = REPO_ROOT / "nflverse_raw" / "roster_weekly_2026.csv"

SEASON = 2026
FIRST_WEEK = 5                    # week 5 thu: first run with a pinned injury file
LAST_CALIBRATION_WEEK = 12
CONFIRMATION_FIRST_WEEK = 13      # weeks 13-17: held back for step 2's single check
POSITIONS = ("QB", "RB", "WR", "TE")
STARTERS_PER_POSITION = {"QB": 1, "RB": 1, "WR": 2, "TE": 1}
HISTORY_POSITIONS = ("RB", "WR", "TE")   # section 8's population
MIN_N = 10                        # cells below this are shown but flagged "too few"
Z = 1.96                          # Wilson 95%
MATCH_MIN = 0.90                  # section 8 check: list unmatched players below this
KICKOFF_TZ = ZoneInfo("America/New_York")   # nfl_games.kickoff_utc is US/Eastern despite its name (CLAUDE.md)

# Section 8's 2022-2024 presumed-starter rates (docs/starter_absent_asof_plan.md). "Out is close to 100%" is taken
# as 1.00. Doubtful and "no status" have no published history rate.
HISTORY_RATES = {"Out": 1.00, "Questionable / DNP": 0.42, "Questionable / Limited": 0.25,
                 "Questionable / Full": 0.09}
HISTORY_ORDER = ["Out", "Doubtful", "Questionable / DNP", "Questionable / Limited", "Questionable / Full",
                 "Questionable / none", "none"]

PRACTICE_MAP = {"Did Not Participate In Practice": "DNP", "Limited Participation in Practice": "Limited",
                "Full Participation in Practice": "Full"}
NFL_REPORTS = ("Out", "Doubtful", "Questionable")
ESPN_BUCKETS = ("OUT", "DOUBTFUL", "QUESTIONABLE", "DAY_TO_DAY", "ACTIVE")
YAHOO_BUCKETS = ("O", "D", "Q", "IR", "NA")
# Output 4's comparison key: which raw values of the three sources say the same thing. A pair is a disagreement
# when the classes differ. It is a lookup for the table, not a combining rule.
CLASS_OF = {
    "nfl": {"Out": "out", "Doubtful": "doubtful", "Questionable": "questionable", "none": "none"},
    "espn": {"OUT": "out", "DOUBTFUL": "doubtful", "QUESTIONABLE": "questionable", "ACTIVE": "none",
             "INJURY_RESERVE": "reserve"},
    "yahoo": {"O": "out", "D": "doubtful", "Q": "questionable", "none": "none", "IR": "reserve"},
}
OUT_OR_DOUBTFUL = {"nfl": {"Out", "Doubtful"}, "espn": {"OUT", "DOUBTFUL"}, "yahoo": {"O", "D"}}

NOT_CAPTURED, NO_STATUS, VALUE = "not_captured", "no_status", "value"


class ConfirmationSetRefused(Exception):
    """A run from week 13 on was asked for without --confirmation."""


class AsOfViolation(Exception):
    """A snapshot used for a run was taken at or after that run's kickoff cutoff."""


# ----------------------------------------------------------------------------------------------- small helpers

def connect_ro(db_path):
    return sqlite3.connect(f"file:{Path(db_path).as_posix()}?mode=ro", uri=True)


def parse_dt(s):
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def file_ts(name):
    """'20261008T140007Z_...' -> aware UTC datetime (the moment the run pinned the file)."""
    return datetime.strptime(name[:16], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)


def kickoff_utc(s):
    return datetime.fromisoformat(s).replace(tzinfo=KICKOFF_TZ).astimezone(timezone.utc)


def wilson(k, n):
    if n == 0:
        return None, None
    p = k / n
    den = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / den
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def cell(values):
    """values: list of booleans (None = not evaluable, left out) -> n, count, rate, Wilson interval, too_few."""
    vals = [v for v in values if v is not None]
    n, k = len(vals), sum(1 for v in vals if v)
    lo, hi = wilson(k, n)
    return {"n": n, "count": k, "rate": round(k / n, 4) if n else None, "ci95": [lo, hi], "too_few": n < MIN_N}


def norm_team(code):
    from team_crosswalk import norm_team as _norm
    return _norm(code) if code else code


# ------------------------------------------------------------------------------- confirmation-set guard + as-of

def check_weeks_allowed(weeks, confirmation):
    """Plan section 3: nothing in this step reads a run from week 13 on, unless --confirmation is passed."""
    held = sorted({w for w in weeks if w >= CONFIRMATION_FIRST_WEEK})
    if held and not confirmation:
        raise ConfirmationSetRefused(
            f"refusing to read the held-back confirmation set (week(s) {held}); it is only read once, by step 2, "
            f"with --confirmation")


def assert_as_of(run, what, taken_at):
    """Plan section 4: every snapshot used for a run was taken before that run's kickoff cutoff."""
    cutoff = parse_dt(run["kickoff_cutoff_utc"])
    if taken_at is None or taken_at >= cutoff:
        raise AsOfViolation(f"{run['run_id']}: {what} taken {taken_at} is not before the kickoff cutoff {cutoff}")


def select_runs(con, max_week=LAST_CALIBRATION_WEEK, confirmation=False):
    check_weeks_allowed(range(FIRST_WEEK, max_week + 1), confirmation)
    runs = []
    for (run_id, ts, week, slot, cutoff, pred, own_id, cfg) in con.execute(
            "SELECT run_id, run_timestamp, week, run_slot, kickoff_cutoff_utc, prediction_file, ownership_snapshot_id,"
            " run_config_json FROM tr_runs WHERE season=? AND week BETWEEN ? AND ? ORDER BY week, run_timestamp",
            (SEASON, FIRST_WEEK, max_week)):
        cfg = json.loads(cfg or "{}")
        injury = cfg.get("injury") or {}
        if not injury.get("nflverse_file"):
            continue
        runs.append({"run_id": run_id, "run_timestamp": ts, "week": week, "slot": slot, "kickoff_cutoff_utc": cutoff,
                     "prediction_file": pred, "ownership_snapshot_id": own_id,
                     "injury_file": injury["nflverse_file"], "injury_sha256": injury.get("nflverse_sha256")})
    check_weeks_allowed([r["week"] for r in runs], confirmation)
    if not confirmation:
        runs = [r for r in runs if r["week"] <= LAST_CALIBRATION_WEEK]
    return runs


# ---------------------------------------------------------------------------------------------- source readers

def sha256(b):
    return hashlib.sha256(b).hexdigest()


def read_injury_file(run, as_of_log):
    path = INJURY_DIR / run["injury_file"]
    raw = path.read_bytes()
    text = gzip.decompress(raw)
    sha_ok = run["injury_sha256"] in (None, sha256(raw), sha256(text))
    taken = file_ts(run["injury_file"])
    assert_as_of(run, "pinned injury file", taken)
    as_of_log.append((run["run_id"], "injury", taken.isoformat()))
    rows = {}
    for r in csv.DictReader(text.decode("utf-8").splitlines()):
        if r.get("season") == str(SEASON) and r.get("week") == str(run["week"]) and r.get("gsis_id"):
            rows[r["gsis_id"]] = r          # one row per player-week (checked: no duplicates); last wins if not
    return rows, {"sha256_matches_run_config": sha_ok, "pinned_at": taken.isoformat(), "rows_for_week": len(rows)}


def read_espn(con, run, as_of_log):
    sid = run["ownership_snapshot_id"]
    if sid is None:
        return None, {"snapshot_id": None}
    taken, source, ok = con.execute("SELECT taken_at, source, ok FROM tr_ownership_snapshots WHERE snapshot_id=?",
                                    (sid,)).fetchone()
    taken = parse_dt(taken)
    assert_as_of(run, "ESPN snapshot", taken)
    as_of_log.append((run["run_id"], "espn", taken.isoformat()))
    rows = {}
    for pid, status in con.execute("SELECT player_id, injury_status FROM tr_ownership WHERE snapshot_id=? AND "
                                   "player_id IS NOT NULL ORDER BY player_id, external_id", (sid,)):
        rows.setdefault(pid, status)
    return rows, {"snapshot_id": sid, "taken_at": taken.isoformat(), "source": source, "ok": ok}


def _flat(parts):
    out = {}
    for p in parts if isinstance(parts, list) else [parts]:
        if isinstance(p, dict):
            out.update(p)
        elif isinstance(p, list):
            out.update(_flat(p))
    return out


def _numbered(collection):
    if not collection:
        return []
    return [collection[str(i)] for i in range(int(collection["count"]))]


def _raw_pages(raw_file, expected_sha):
    raw = gzip.decompress((LEAGUE_RAW_DIR / raw_file).read_bytes())
    doc = json.loads(raw)
    pages = [json.loads(p["body"]) if isinstance(p, dict) and isinstance(p.get("body"), str) else p
             for p in doc["pages"]]
    return pages, (expected_sha is None or sha256(raw) == expected_sha)


def raw_free_agent_statuses(raw_file, expected_sha):
    """external_id -> Yahoo player status ('' = none) from a run's own league-availability response. Same walk as
    tracker/league_availability.parse_page (rostered-between-pages players skipped)."""
    pages, sha_ok = _raw_pages(raw_file, expected_sha)
    out = {}
    for payload in pages:
        players = payload["fantasy_content"]["league"][1]["players"]
        if not players:
            continue
        for i in range(int(players["count"])):
            parts = players[str(i)]["player"]
            info = _flat(parts[0])
            own = next(p["ownership"] for p in parts[1:] if isinstance(p, dict) and "ownership" in p)
            if own["ownership_type"] == "team":
                continue
            out[str(info["player_id"])] = info.get("status") or ""
    return out, sha_ok


def raw_roster_statuses(raw_file, expected_sha):
    """external_id -> Yahoo player status ('' = none) from a daily league rosters response (as league_data.parse_rosters)."""
    pages, sha_ok = _raw_pages(raw_file, expected_sha)
    out = {}
    for t in _numbered(pages[0]["fantasy_content"]["league"][1]["teams"]):
        roster = next(p["roster"] for p in t["team"][1:] if isinstance(p, dict) and "roster" in p)
        for p in _numbered(roster["0"]["players"]):
            info = _flat(p["player"][0])
            out[str(info["player_id"])] = info.get("status") or ""
    return out, sha_ok


def read_yahoo(con, run, as_of_log, yahoo_checks):
    """player_id -> Yahoo status ('' = none), or None when either half (free agents, rostered) wasn't captured
    for the run (plan section 4: Yahoo tables use only runs with both halves)."""
    info = {"free_agents": None, "rostered": None}
    fa = con.execute("SELECT snapshot_id, taken_at, ok, raw_file, raw_sha256 FROM tr_league_snapshots WHERE run_id=? "
                     "ORDER BY snapshot_id", (run["run_id"],)).fetchall()
    fa = [r for r in fa if r[2] == 1]
    fa_status = None
    if fa:
        sid, taken, _ok, raw_file, raw_sha = fa[-1]
        taken = parse_dt(taken)
        assert_as_of(run, "Yahoo league-availability read", taken)
        as_of_log.append((run["run_id"], "yahoo_free_agents", taken.isoformat()))
        db_rows = con.execute("SELECT player_id, external_id, player_status FROM tr_league_availability WHERE "
                              "snapshot_id=? AND player_id IS NOT NULL ORDER BY player_id, external_id", (sid,)).fetchall()
        raw_map, sha_ok = raw_free_agent_statuses(raw_file, raw_sha) if raw_file else ({}, False)
        db_filled = all(r[2] is not None for r in db_rows)
        mismatches = sum(1 for _p, ext, st in db_rows if st is not None and raw_map.get(str(ext), None) != st)
        yahoo_checks.append({"run_id": run["run_id"], "half": "free_agents", "raw_sha256_ok": sha_ok,
                             "db_status_filled": db_filled, "rows": len(db_rows),
                             "raw_vs_db_mismatches": mismatches if db_filled else None})
        fa_status = {}
        for pid, ext, st in db_rows:
            val = st if db_filled else raw_map.get(str(ext))
            if val is not None:
                fa_status.setdefault(pid, val)
        info["free_agents"] = {"snapshot_id": sid, "taken_at": taken.isoformat(),
                               "status_from": "db" if db_filled else "raw response", "rows": len(db_rows)}
    rs = None
    run_ts = parse_dt(run["run_timestamp"])
    for sid, taken, raw_file, raw_sha in con.execute(
            "SELECT snapshot_id, taken_at, raw_file, raw_sha256 FROM lg_snapshots WHERE resource='rosters' AND ok=1 "
            "ORDER BY taken_at"):
        if parse_dt(taken) < run_ts:
            rs = (sid, parse_dt(taken), raw_file, raw_sha)
    ro_status = None
    if rs:
        sid, taken, raw_file, raw_sha = rs
        assert_as_of(run, "Yahoo rosters snapshot", taken)
        as_of_log.append((run["run_id"], "yahoo_rostered", taken.isoformat()))
        db_rows = con.execute("SELECT player_id, external_id, status FROM lg_rosters WHERE snapshot_id=? AND "
                              "player_id IS NOT NULL ORDER BY player_id, external_id", (sid,)).fetchall()
        raw_map, sha_ok = raw_roster_statuses(raw_file, raw_sha) if raw_file else ({}, False)
        db_filled = all(r[2] is not None for r in db_rows)
        mismatches = sum(1 for _p, ext, st in db_rows if st is not None and raw_map.get(str(ext), None) != st)
        yahoo_checks.append({"run_id": run["run_id"], "half": "rostered", "raw_sha256_ok": sha_ok,
                             "db_status_filled": db_filled, "rows": len(db_rows),
                             "raw_vs_db_mismatches": mismatches if db_filled else None})
        ro_status = {}
        for pid, ext, st in db_rows:
            val = st if db_filled else raw_map.get(str(ext))
            if val is not None:
                ro_status.setdefault(pid, val)
        info["rostered"] = {"snapshot_id": sid, "taken_at": taken.isoformat(),
                            "status_from": "db" if db_filled else "raw response", "rows": len(db_rows)}
    if fa_status is None or ro_status is None:
        return None, info
    merged = dict(ro_status)
    merged.update(fa_status)          # the run's own read wins for a player in both (as yahoo_status.collect)
    return merged, info


# ------------------------------------------------------------------------------------------------- population

def load_population(run, games, roster_weekly):
    """Plan section 5: the run's prediction JSON, scored_pool + every watch list, QB/RB/WR/TE, one row per player;
    minus bye, already played and off-roster (rebuilt where the run predates that list)."""
    pred = json.loads((PREDICTIONS_DIR / Path(run["prediction_file"]).name).read_text(encoding="utf-8"))
    lists = ["scored_pool"] + sorted(k for k in pred if k.endswith("_watch_list"))
    players = {}
    for key in lists:
        for rec in pred.get(key) or []:
            if rec.get("pos") not in POSITIONS or rec["player_id"] in players:
                continue
            players[rec["player_id"]] = {"player_id": rec["player_id"], "name": rec.get("name"), "pos": rec["pos"],
                                         "team": norm_team(rec.get("new_team") or rec.get("team")), "list": key}
    ids = lambda k: {r["player_id"] for r in pred.get(k) or []}
    notes, week = [], run["week"]
    week_games = games.get(week, {})
    run_ts = parse_dt(run["run_timestamp"])
    if "no_game_watch_list" in pred:
        bye = ids("no_game_watch_list")
    else:
        bye = {p for p, r in players.items() if r["team"] not in week_games}
        notes.append(f"no_game_watch_list missing: {len(bye)} bye players rebuilt from nfl_games")
    if "off_roster_watch_list" in pred:
        off = ids("off_roster_watch_list")
    else:
        off = set()
        for p in players:
            newest = roster_weekly["newest_before"](p, week)
            if newest is None or newest in ("CUT", "RET"):
                off.add(p)
        notes.append(f"off_roster_watch_list missing: {len(off)} off-roster players rebuilt from "
                     f"roster_weekly_2026.csv rows before week {week}")
    played = ids("already_played_watch_list")
    # The kickoff guard, re-applied from the schedule as a check on the list.
    started = {p for p, r in players.items() if r["team"] in week_games and week_games[r["team"]] <= run_ts}
    no_team_game = {p for p, r in players.items() if r["team"] not in week_games} - bye
    out = {p: r for p, r in players.items()
           if p not in bye and p not in off and p not in played and p not in started and p not in no_team_game}
    counts = {"listed": len(players), "bye": len(bye & players.keys()), "off_roster": len(off & players.keys()),
              "already_played": len(played & players.keys()), "started_not_on_list": len(started - played),
              "no_game_not_on_bye_list": len(no_team_game), "population": len(out)}
    return out, counts, notes


# --------------------------------------------------------------------------------------------- main computation

def build(con, fe, max_week=LAST_CALIBRATION_WEEK, confirmation=False):
    runs = select_runs(con, max_week, confirmation)
    weeks = sorted({r["week"] for r in runs})
    check_weeks_allowed(weeks, confirmation)
    if not confirmation:
        # FeatureEngine reads every loaded stat row (its whole-season roster), so a DB loaded past week 12 would
        # put confirmation-set weeks into the starter rule. Point --db at a copy loaded through week 12 instead.
        later = con.execute("SELECT COUNT(*) FROM player_week_stats WHERE season=? AND week>=?",
                            (SEASON, CONFIRMATION_FIRST_WEEK)).fetchone()[0]
        if later:
            raise ConfirmationSetRefused(
                f"the DB holds {later} player_week_stats rows from week {CONFIRMATION_FIRST_WEEK} on; rerun with --db "
                f"pointing at a copy loaded through week {LAST_CALIBRATION_WEEK} (e.g. the pre-week-13 load backup)")

    games = defaultdict(dict)          # week -> team -> kickoff (UTC)
    team_weeks = defaultdict(set)      # team -> weeks played (2026, regular season)
    for week, home, away, ko in con.execute("SELECT week, home_team, away_team, kickoff_utc FROM nfl_games WHERE "
                                            "season=? AND is_playoffs=0", (SEASON,)):
        for t in (home, away):
            t = norm_team(t)
            games[week][t] = kickoff_utc(ko)
            team_weeks[t].add(week)
    max_outcome_week = max(weeks)

    rw_rows = defaultdict(dict)        # gsis -> week -> status (only weeks <= max_outcome_week are ever read)
    with open(ROSTER_WEEKLY, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("season") != str(SEASON) or not r.get("gsis_id"):
                continue
            w = int(r["week"])
            if w > max_outcome_week:
                continue
            rw_rows[r["gsis_id"]][w] = r["status"]

    def newest_before(pid, week):
        ws = [w for w in rw_rows.get(pid, {}) if w < week]
        return rw_rows[pid][max(ws)] if ws else None
    roster_weekly = {"newest_before": newest_before}

    snaps = {}                         # (pid, week) -> (team, offense_snaps, offense_pct)
    snap_teams = defaultdict(set)
    for pid, week, team, osn, opct in con.execute(
            "SELECT player_id, week, team, offense_snaps, offense_pct FROM tr_snap_counts WHERE season=? AND week<=? "
            "ORDER BY player_id, week, team", (SEASON, max_outcome_week)):
        snap_teams[week].add(norm_team(team))
        if pid is None:
            continue
        prev = snaps.get((pid, week))
        if prev is None or (osn or 0) > (prev[1] or 0):
            snaps[(pid, week)] = (norm_team(team), osn or 0, opct or 0.0)
    prior_snaps = defaultdict(list)    # pid -> [(season, week, offense_pct)] with offense snaps, 2024-2026
    for pid, season, week, osn, opct in con.execute(
            "SELECT player_id, season, week, offense_snaps, offense_pct FROM tr_snap_counts WHERE player_id IS NOT NULL "
            "AND offense_snaps > 0 AND (season < ? OR week <= ?) ORDER BY player_id, season, week", (SEASON, max_outcome_week)):
        prior_snaps[pid].append((season, week, opct))

    stats = {}                         # (pid, week) -> (team, pass att, rush att, targets)
    for pid, week, team, att, ratt, tgt in con.execute(
            "SELECT player_id, week, team, attempts, rush_att, rec_tgt FROM player_week_stats WHERE season=? AND week<=?",
            (SEASON, max_outcome_week)):
        stats[(pid, week)] = (norm_team(team), att or 0, ratt or 0, tgt or 0)

    def played_for_team(pid, week, team):
        s, n = stats.get((pid, week)), snaps.get((pid, week))
        return bool((s and s[0] == team) or (n and n[0] == team and n[1] > 0))

    def outcome(pid, week):
        n = snaps.get((pid, week))
        if n and n[1] > 0:
            return False, False
        s = stats.get((pid, week))
        if s and (s[1] > 0 or s[2] > 0 or s[3] > 0):
            return False, True          # played, decided by the player_week_stats guard
        return True, False

    def inactive(pid, week):
        st = rw_rows.get(pid, {}).get(week)
        return (st != "ACT"), (st if st is not None else "no row")

    def reduced_role(pid, week):
        n = snaps.get((pid, week))
        if not n or n[1] <= 0:
            return None
        prior = [x for x in prior_snaps.get(pid, []) if (x[0], x[1]) < (SEASON, week)][-3:]
        if len(prior) < 3:
            return None
        mean = sum(x[2] for x in prior) / 3
        return n[2] < 0.5 * mean

    as_of_log, yahoo_checks, rows, coverage, notes_by_run, injury_checks = [], [], [], [], {}, []
    snap_coverage = {}
    guard_count, recency_dropped, starter_ties = 0, 0, 0
    population_by_run = {}

    for run in runs:
        week = run["week"]
        injury, inj_info = read_injury_file(run, as_of_log)
        injury_checks.append({"run_id": run["run_id"], **inj_info})
        espn, espn_info = read_espn(con, run, as_of_log)
        yahoo, yahoo_info = read_yahoo(con, run, as_of_log, yahoo_checks)
        pop, counts, notes = load_population(run, games, roster_weekly)
        notes_by_run[run["run_id"]] = notes
        population_by_run[run["run_id"]] = pop

        # Presumed starters (plan section 5): top trailing touch share at the position on the team, only players
        # who played in one of the team's last 3 games; WR top two.
        starters = set()
        by_tp = defaultdict(list)
        for pid, r in pop.items():
            by_tp[(r["team"], r["pos"])].append(pid)
        for (team, pos), pids in by_tp.items():
            last3 = sorted(w for w in team_weeks.get(team, ()) if w < week)[-3:]
            ranked = []
            for pid in pids:
                share, _window = fe._trailing_touch_share(pid, SEASON, week)
                if share is None:
                    continue
                if not any(played_for_team(pid, w, team) for w in last3):
                    recency_dropped += 1
                    continue
                ranked.append((-share, pid))
            ranked.sort()
            starters.update(pid for _s, pid in ranked[:STARTERS_PER_POSITION[pos]])

        cov = {"run_id": run["run_id"], "week": week, "slot": run["slot"], **counts, "starters": len(starters),
               "notes": notes, "yahoo": yahoo_info, "espn": espn_info,
               "sources": {s: Counter() for s in ("nflverse", "espn", "yahoo")}}
        for pid, r in sorted(pop.items()):
            inj = injury.get(pid)
            if inj is None:
                nfl = (NO_STATUS, "none", "none")
            else:
                rep = inj.get("report_status") or ""
                rep = rep if rep in NFL_REPORTS else ("none" if rep == "" else "other:" + rep)
                prac = PRACTICE_MAP.get(inj.get("practice_status") or "", "none")
                nfl = (VALUE if (rep != "none" or prac != "none") else NO_STATUS, rep, prac)
            if espn is None or pid not in espn or espn[pid] is None:
                es = (NOT_CAPTURED, None)
            else:
                es = (NO_STATUS if espn[pid] == "ACTIVE" else VALUE, espn[pid])
            if yahoo is None or pid not in yahoo:
                ya = (NOT_CAPTURED, None)
            else:
                ya = (NO_STATUS if yahoo[pid] == "" else VALUE, yahoo[pid] or "none")
            sat, by_guard = outcome(pid, week)
            guard_count += int(by_guard)
            inact, wstatus = inactive(pid, week)
            row = {"run_id": run["run_id"], "week": week, "slot": run["slot"], "player_id": pid, "name": r["name"],
                   "pos": r["pos"], "team": r["team"], "starter": pid in starters,
                   "nfl_state": nfl[0], "nfl_report": nfl[1], "nfl_practice": nfl[2],
                   "espn_state": es[0], "espn": es[1], "yahoo_state": ya[0], "yahoo": ya[1],
                   "sat": sat, "decided_by_stats_guard": by_guard, "inactive": inact, "weekly_status": wstatus,
                   "reduced_role": (None if sat else reduced_role(pid, week)) if pid in starters else None,
                   "flagged_rebuilt_lists": bool(notes)}
            rows.append(row)
            cov["sources"]["nflverse"][nfl[0]] += 1
            cov["sources"]["espn"][es[0]] += 1
            cov["sources"]["yahoo"][ya[0]] += 1
        for s in cov["sources"]:
            cov["sources"][s] = {k: cov["sources"][s].get(k, 0) for k in (VALUE, NO_STATUS, NOT_CAPTURED)}
        coverage.append(cov)

        played_teams = {t for t, ko in games[week].items()}
        snap_coverage[week] = {"teams_played": len(played_teams),
                               "teams_with_snap_rows": len(played_teams & snap_teams.get(week, set())),
                               "missing": sorted(played_teams - snap_teams.get(week, set()))}

    # --- section 8 checks: match rates
    match = []
    for cov in coverage:
        run_rows = [r for r in rows if r["run_id"] == cov["run_id"]]
        entry = {"run_id": cov["run_id"], "population": len(run_rows)}
        for src in ("espn", "yahoo"):
            matched = [r for r in run_rows if r[src + "_state"] != NOT_CAPTURED]
            whole_run_missing = (src == "espn" and cov["espn"].get("snapshot_id") is None) or \
                                (src == "yahoo" and (cov["yahoo"]["free_agents"] is None or cov["yahoo"]["rostered"] is None))
            rate = round(len(matched) / len(run_rows), 4) if run_rows else None
            e = {"matched": len(matched), "rate": rate, "source_missing_for_run": whole_run_missing}
            if not whole_run_missing and rate is not None and rate < MATCH_MIN:
                e["unmatched"] = [{"name": r["name"], "pos": r["pos"], "team": r["team"]}
                                  for r in run_rows if r[src + "_state"] == NOT_CAPTURED]
            entry[src] = e
        with_row = sum(1 for r in run_rows if r["nfl_report"] != "none" or r["nfl_practice"] != "none")
        entry["nflverse"] = {"players_on_report": with_row,
                             "note": "absence from a pinned file that was read means 'no status', so no match rate applies"}
        match.append(entry)

    # --- output 3, section 8's own definitions (copied from model/features_lib.py: _presumed_starter and
    # played_this_week, as they stood in commit 312734a)
    hist_rows = []
    for run in runs:
        if run["slot"] != "sun":
            continue
        week, run_ts = run["week"], parse_dt(run["run_timestamp"])
        injury, _ = read_injury_file(run, [])
        played_wk = fe.played_this_week.get((SEASON, week), set())
        for team, ko in sorted(games[week].items()):
            if ko <= run_ts:
                continue
            for pos in HISTORY_POSITIONS:
                best, best_share, shares = None, -1.0, []
                for pid in sorted(fe.roster.get((SEASON, team, pos), set())):
                    share, _ = fe._trailing_touch_share(pid, SEASON, week)
                    if share is not None:
                        shares.append(share)
                        if share > best_share:
                            best_share, best = share, pid
                if best is None:
                    continue
                if shares.count(best_share) > 1:
                    starter_ties += 1
                inj = injury.get(best)
                rep = (inj.get("report_status") or "") if inj else ""
                prac = PRACTICE_MAP.get((inj.get("practice_status") or "") if inj else "", "none")
                hist_rows.append({"week": week, "team": team, "pos": pos, "player_id": best,
                                  "label": status_label(rep, prac), "sat": best not in played_wk})

    own_rows = [r for r in rows if r["slot"] == "sun" and r["starter"]]
    history = []
    for label in HISTORY_ORDER:
        h = cell([r["sat"] for r in hist_rows if r["label"] == label])
        o = cell([r["sat"] for r in own_rows if status_label(r["nfl_report"], r["nfl_practice"]) == label])
        hr = HISTORY_RATES.get(label)
        contains = (None if hr is None or h["n"] == 0 else (h["ci95"][0] <= hr <= h["ci95"][1]))
        history.append({"status": label, "history_rate_2022_2024": hr, "section8_definitions_2026": h,
                        "history_rate_in_interval": contains, "this_plan_definitions_2026": o})

    result = {
        "plan": "docs/availability_layer_plan.md (pre-registered 2026-12-02, Amendment 1)",
        "season": SEASON, "runs": [r["run_id"] for r in runs],
        "checks": {
            "as_of": {"snapshots_checked": len(as_of_log), "rows_checked": len(rows), "violations": 0,
                      "rule": "every snapshot used was taken before the run's kickoff_cutoff_utc"},
            "match_rates": match,
            "snap_coverage": {str(w): v for w, v in sorted(snap_coverage.items())},
            "stats_guard_decided_played": guard_count,
            "injury_files": injury_checks,
            "yahoo_raw_checks": yahoo_checks,
            "presumed_starter_recency_dropped": recency_dropped,
            "section8_copy_tie_cases": starter_ties,
            "db_opened": "read-only (?mode=ro)",
        },
        "output1_coverage": coverage,
        "output2_sit_rates": sit_rate_tables(rows),
        "output3_history_check": {
            "table": history,
            "not_reproducible_for_2026": [
                "The script behind section 8's 42%/25%/9% was never committed (commit 312734a has the starter and "
                "'played' code, not the rate calculation); the population is rebuilt from the prose: every RB/WR/TE "
                "team-position's presumed starter in a team-week, with that week's report status and last practice "
                "status.",
                "Starter rule copied from FeatureEngine._presumed_starter: candidates are every player with a "
                "player_week_stats row for that team and position this season. History used the whole season; 2026 "
                "only reaches week 12 (the DB is loaded through week 12).",
                "Ties: _presumed_starter keeps the first of equal shares in set order, which varies between Python "
                "runs; here candidates are visited in player_id order so a rerun is identical. Tie cases seen: see "
                "checks.section8_copy_tie_cases.",
                "'Sat' copied from played_this_week: no player_week_stats row that week.",
                "Status: history used each player-week's FINAL designation; 2026 uses the sun run's pinned file "
                "(what a live run sees). That difference is the train/serve question this output asks.",
                "Only teams whose game had not kicked off at the sun run are counted (Thursday/Friday games are "
                "not a sun-run pre-game status).",
                "'Out is close to 100%' is compared as 1.00.",
            ],
        },
        "output4_disagreements": disagreement_tables(rows),
        "output5_thu_vs_sun": thu_vs_sun(rows),
        "output6_late_downgrades": late_downgrades(rows),
    }
    return result


def status_label(report, practice):
    if report in ("Out", "Doubtful"):
        return report
    if report == "Questionable":
        return f"Questionable / {practice}"
    if report in ("", "none"):
        return "none"
    return "other"


def bucket(source, value):
    if source == "espn":
        return value if value in ESPN_BUCKETS else "others"
    if source == "yahoo":
        return value if value in YAHOO_BUCKETS or value == "none" else "others"
    return value


def _views(rows):
    return {"all": rows, "presumed_starters": [r for r in rows if r["starter"]]}


def _cell_full(rs, starters):
    out = {"sat": cell([r["sat"] for r in rs]), "inactive": cell([r["inactive"] for r in rs])}
    if starters:
        out["reduced_role"] = cell([r["reduced_role"] for r in rs])
    return out


def sit_rate_tables(rows):
    out = {}
    for slot in ("thu", "sun"):
        for view, vr in _views([r for r in rows if r["slot"] == slot]).items():
            st = view == "presumed_starters"
            t = {"nflverse": {}, "nflverse_report": {}, "espn": {}, "yahoo": {}}
            nfl = [r for r in vr if r["nfl_state"] != NOT_CAPTURED]
            for rep in ("Out", "Doubtful", "Questionable", "none"):
                for prac in ("DNP", "Limited", "Full", "none"):
                    rs = [r for r in nfl if r["nfl_report"] == rep and r["nfl_practice"] == prac]
                    if rs:
                        t["nflverse"][f"{rep} / {prac}"] = _cell_full(rs, st)
                rs = [r for r in nfl if r["nfl_report"] == rep]
                if rs:
                    t["nflverse_report"][rep] = _cell_full(rs, st)
            others = [r for r in nfl if r["nfl_report"].startswith("other:")]
            if others:
                t["nflverse_report"]["other"] = _cell_full(others, st)
            for src in ("espn", "yahoo"):
                cap = [r for r in vr if r[src + "_state"] != NOT_CAPTURED]
                for b in sorted({bucket(src, r[src]) for r in cap}):
                    t[src][b] = _cell_full([r for r in cap if bucket(src, r[src]) == b], st)
                t[src]["_raw_values"] = dict(sorted(Counter(r[src] for r in cap).items()))
            out[f"{slot}/{view}"] = t
    return out


def _class(src, row):
    if src == "nfl":
        v = row["nfl_report"]
    else:
        v = row[src]
    return CLASS_OF[src].get(v, "other:" + str(v)), v


def disagreement_tables(rows):
    out = {}
    pairs = (("nfl", "espn"), ("nfl", "yahoo"), ("espn", "yahoo"))
    for slot in ("thu", "sun"):
        for view, vr in _views([r for r in rows if r["slot"] == slot]).items():
            tabs = {}
            for a, b in pairs:
                both = [r for r in vr if (a == "nfl" or r[a + "_state"] != NOT_CAPTURED)
                        and r[b + "_state"] != NOT_CAPTURED]
                cells = defaultdict(list)
                for r in both:
                    (ca, va), (cb, vb) = _class(a, r), _class(b, r)
                    cells[(va, vb, ca == cb)].append(r)
                tabs[f"{a}_vs_{b}"] = [
                    {a: va, b: vb, "agree": agree, **cell([r["sat"] for r in rs])}
                    for (va, vb, agree), rs in sorted(cells.items(), key=lambda kv: (kv[0][2], str(kv[0][0]), str(kv[0][1])))]
            out[f"{slot}/{view}"] = tabs
    return out


def thu_vs_sun(rows):
    by = defaultdict(dict)
    for r in rows:
        by[(r["week"], r["player_id"])][r["slot"]] = r
    pairs = [(v["thu"], v["sun"]) for v in by.values() if "thu" in v and "sun" in v]
    out = {"players_in_both_runs": len(pairs), "weeks": sorted({t["week"] for t, _ in pairs})}
    getters = {"nfl_report": lambda r: r["nfl_report"] if r["nfl_state"] != NOT_CAPTURED else None,
               "nfl_practice": lambda r: r["nfl_practice"] if r["nfl_state"] != NOT_CAPTURED else None,
               "espn": lambda r: bucket("espn", r["espn"]) if r["espn_state"] != NOT_CAPTURED else None,
               "yahoo": lambda r: bucket("yahoo", r["yahoo"]) if r["yahoo_state"] != NOT_CAPTURED else None}
    for view in ("all", "presumed_starters"):
        vp = pairs if view == "all" else [(t, s) for t, s in pairs if s["starter"]]
        v = {}
        for name, g in getters.items():
            both = [(g(t), g(s), s["sat"]) for t, s in vp if g(t) is not None and g(s) is not None]
            v[name] = {
                "changed": cell([a != b for a, b, _ in both]),
                "transitions": [{"thu": a, "sun": b, "n": n} for (a, b), n in
                                sorted(Counter((a, b) for a, b, _ in both if a != b).items())],
                "sit_rate_by_thu_status": {k: cell([sat for a, _b, sat in both if a == k])
                                           for k in sorted({a for a, _b, _s in both})},
                "sit_rate_by_sun_status": {k: cell([sat for _a, b, sat in both if b == k])
                                           for k in sorted({b for _a, b, _s in both})},
            }
        out[view] = v
    return out


def late_downgrades(rows):
    reserve_like = {"espn": {"INJURY_RESERVE", "SUSPENSION"}, "yahoo": {"IR", "IR-R", "PUP-R", "NFI-R", "NA", "EX", "SUSP"}}
    out = {}
    for view, vr in _views([r for r in rows if r["slot"] == "sun"]).items():
        hits = []
        for r in vr:
            if not r["sat"]:
                continue
            if r["nfl_report"] in OUT_OR_DOUBTFUL["nfl"]:
                continue
            if r["espn_state"] != NOT_CAPTURED and r["espn"] in OUT_OR_DOUBTFUL["espn"]:
                continue
            if r["yahoo_state"] != NOT_CAPTURED and r["yahoo"] in OUT_OR_DOUBTFUL["yahoo"]:
                continue
            reserve = (r["espn"] in reserve_like["espn"]) or (r["yahoo"] in reserve_like["yahoo"])
            questionable = r["nfl_report"] == "Questionable" or r["espn"] in ("QUESTIONABLE", "DAY_TO_DAY") or r["yahoo"] == "Q"
            clean = (r["nfl_state"] == NO_STATUS and r["espn_state"] in (NO_STATUS, NOT_CAPTURED)
                     and r["yahoo_state"] in (NO_STATUS, NOT_CAPTURED))
            hits.append({"week": r["week"], "name": r["name"], "pos": r["pos"], "team": r["team"],
                         "nflverse": f"{r['nfl_report']} / practice {r['nfl_practice']}",
                         "espn": r["espn"] if r["espn_state"] != NOT_CAPTURED else "not captured",
                         "yahoo": r["yahoo"] if r["yahoo_state"] != NOT_CAPTURED else "not captured",
                         "weekly_status": r["weekly_status"],
                         "kind": "reserve/NA somewhere" if reserve else ("questionable somewhere" if questionable
                                                                        else ("no status anywhere" if clean else "other"))})
        hits.sort(key=lambda h: (h["week"], h["team"], h["pos"], h["name"] or ""))
        out[view] = {"count": len(hits), "of_population": len(vr),
                     "by_kind": dict(sorted(Counter(h["kind"] for h in hits).items())), "players": hits}
    return out


# ----------------------------------------------------------------------------------------------------- markdown

def _fmt(c):
    if not c or c["n"] == 0:
        return "-"
    lo, hi = c["ci95"]
    s = f"{c['count']}/{c['n']} = {c['rate']:.0%} [{lo:.0%}, {hi:.0%}]"
    return s + " (too few)" if c["too_few"] else s


def render_md(res):
    L = ["# Availability calibration, 2026 weeks 5-12 (availability layer step 1)", "",
         "_Pre-registered in `docs/availability_layer_plan.md` (2026-12-02, Amendment 1). Measurement only: nothing "
         "here picks a combining rule or fits anything a model reads. Rates are count/n = rate [Wilson 95%]; "
         f"cells with n < {MIN_N} are flagged \"too few\" and support no conclusion. Generated by "
         "`evaluation/availability_calibration_2026.py`; the JSON beside this file has every table in full._", ""]
    ch = res["checks"]
    L += ["## Checks (plan section 8)", "",
          f"- **As-of rule:** {ch['as_of']['snapshots_checked']} snapshot uses over {ch['as_of']['rows_checked']} "
          f"player-run rows, every one taken before its run's kickoff cutoff (0 violations).",
          f"- **DB:** opened {ch['db_opened']}; only the two result files are written.",
          f"- **Stats guard:** {ch['stats_guard_decided_played']} player-runs counted as played because "
          "`player_week_stats` showed a pass attempt, rush attempt or target with no matched offensive snap.",
          f"- **Presumed-starter recency limit** dropped {ch['presumed_starter_recency_dropped']} candidate(s) "
          "who hadn't played in any of their team's last 3 games.",
          f"- **Injury files:** {sum(1 for x in ch['injury_files'] if x['sha256_matches_run_config'])} of "
          f"{len(ch['injury_files'])} match the SHA-256 their run recorded.",
          ]
    yc = ch["yahoo_raw_checks"]
    raw_used = sorted({x["run_id"][:11] + " " + x["half"] for x in yc if not x["db_status_filled"]})
    L.append(f"- **Yahoo raw responses:** {sum(1 for x in yc if x['raw_sha256_ok'])} of {len(yc)} match their "
             f"stored SHA-256. Where the DB holds the status, the raw parse agrees on "
             f"{sum(x['rows'] for x in yc if x['db_status_filled'] and x['raw_vs_db_mismatches'] == 0)} rows "
             f"({sum(x['raw_vs_db_mismatches'] or 0 for x in yc)} mismatches). Statuses parsed from raw: "
             f"{', '.join(raw_used) if raw_used else 'none'}.")
    L += ["", "**Snap-count coverage** (teams that played vs teams with snap rows):", ""]
    L.append(" · ".join(f"wk {w}: {v['teams_with_snap_rows']}/{v['teams_played']}" for w, v in ch["snap_coverage"].items()))
    L += ["", "**Match rates by gsis id** (share of the population each source captured):", "",
          "| Run | Population | ESPN | Yahoo | On nflverse report |", "|---|---:|---:|---:|---:|"]
    for m in ch["match_rates"]:
        def r(e):
            return "not captured (whole run)" if e["source_missing_for_run"] else f"{e['matched']} ({e['rate']:.1%})"
        L.append(f"| {m['run_id'][:11]} | {m['population']} | {r(m['espn'])} | {r(m['yahoo'])} | "
                 f"{m['nflverse']['players_on_report']} |")
    low = [(m["run_id"][:11], s, m[s]["unmatched"]) for m in ch["match_rates"] for s in ("espn", "yahoo")
           if m[s].get("unmatched")]
    if low:
        L += ["", f"Runs under {MATCH_MIN:.0%} (unmatched players, for a manual look):", ""]
        for run, s, um in low:
            L.append(f"- {run} {s}: " + ", ".join(f"{u['name']} ({u['pos']}, {u['team']})" for u in um))
    L += ["", "## 1. Coverage", "",
          "| Run | Pop. | Starters | nflverse value / none | ESPN value / none / not captured | "
          "Yahoo value / none / not captured | Notes |", "|---|---:|---:|---|---|---|---|"]
    for c in res["output1_coverage"]:
        s = c["sources"]
        f = lambda d: " / ".join(str(d[k]) for k in (VALUE, NO_STATUS, NOT_CAPTURED))
        notes = "; ".join(c["notes"]) or ""
        L.append(f"| {c['run_id'][:11]} | {c['population']} | {c['starters']} | {s['nflverse'][VALUE]} / "
                 f"{s['nflverse'][NO_STATUS]} | {f(s['espn'])} | {f(s['yahoo'])} | {notes} |")
    L += ["", "## 2. Sit rate by single source", ""]
    for key, t in res["output2_sit_rates"].items():
        st = key.endswith("presumed_starters")
        L += [f"### {key}", ""]
        hdr = "| Status | Sat | Inactive |" + (" Reduced role (if played) |" if st else "")
        sep = "|---|---|---|" + ("---|" if st else "")
        for src, title in (("nflverse", "nflverse report / last practice"), ("espn", "ESPN injuryStatus"),
                           ("yahoo", "Yahoo status")):
            L += [f"**{title}**", "", hdr, sep]
            for k, c in t[src].items():
                if k.startswith("_"):
                    continue
                L.append(f"| {k} | {_fmt(c['sat'])} | {_fmt(c['inactive'])} |" +
                         (f" {_fmt(c.get('reduced_role'))} |" if st else ""))
            L.append("")
    h = res["output3_history_check"]
    L += ["## 3. History check (sun runs, presumed starters)", "",
          "| Status | 2022-2024 (section 8) | 2026, section 8's definitions | History rate inside? | "
          "2026, this plan's definitions |", "|---|---:|---|---|---|"]
    for r in h["table"]:
        hr = "-" if r["history_rate_2022_2024"] is None else f"{r['history_rate_2022_2024']:.0%}"
        inside = "-" if r["history_rate_in_interval"] is None else (
            ("yes" if r["history_rate_in_interval"] else "**no**") +
            (" (too few)" if r["section8_definitions_2026"]["too_few"] else ""))
        L.append(f"| {r['status']} | {hr} | {_fmt(r['section8_definitions_2026'])} | {inside} | "
                 f"{_fmt(r['this_plan_definitions_2026'])} |")
    L += ["", "What couldn't be reproduced exactly:", ""] + [f"- {x}" for x in h["not_reproducible_for_2026"]]
    L += ["", f"Tie cases in the section-8 copy: {ch['section8_copy_tie_cases']}.", "",
          "## 4. Disagreements between sources", "",
          "_Cells where the sources' classes differ (Out/OUT/O, Doubtful/DOUBTFUL/D, Questionable/QUESTIONABLE/Q, "
          "none/ACTIVE/'' and ESPN INJURY_RESERVE/Yahoo IR count as the same); agreeing cells are in the JSON._", ""]
    for key, tabs in res["output4_disagreements"].items():
        L += [f"### {key}", ""]
        for pair, cells in tabs.items():
            a, b = pair.split("_vs_")
            dis = [c for c in cells if not c["agree"]]
            L += [f"**{a} vs {b}** ({len(dis)} disagreeing cells)", "", f"| {a} | {b} | Sat |", "|---|---|---|"]
            for c in dis:
                L.append(f"| {c[a]} | {c[b]} | {_fmt(c)} |")
            L.append("")
    t = res["output5_thu_vs_sun"]
    L += ["## 5. Thursday vs Sunday", "", f"{t['players_in_both_runs']} player-weeks in both runs of a week "
          f"(weeks {', '.join(map(str, t['weeks']))}).", ""]
    for view in ("all", "presumed_starters"):
        L += [f"### {view}", "", "| Source | Status changed thu -> sun |", "|---|---|"]
        for src, v in t[view].items():
            L.append(f"| {src} | {_fmt(v['changed'])} |")
        L.append("")
        for src, v in t[view].items():
            L += [f"**{src}: sit rate by thu status / by sun status**", "", "| Status | By thu status | By sun status |",
                  "|---|---|---|"]
            for k in sorted(set(v["sit_rate_by_thu_status"]) | set(v["sit_rate_by_sun_status"])):
                L.append(f"| {k} | {_fmt(v['sit_rate_by_thu_status'].get(k))} | {_fmt(v['sit_rate_by_sun_status'].get(k))} |")
            L.append("")
    d = res["output6_late_downgrades"]
    L += ["## 6. Late downgrades (sun runs: no Out/Doubtful from any source, sat anyway)", ""]
    for view in ("presumed_starters", "all"):
        v = d[view]
        kinds = ", ".join(f"{k} {n}" for k, n in v["by_kind"].items())
        L += [f"### {view}: {v['count']} of {v['of_population']} ({kinds})", "",
              "| Week | Player | Pos | Team | nflverse | ESPN | Yahoo | Weekly roster | Kind |", "|---|---|---|---|---|---|---|---|---|"]
        for p in v["players"]:
            L.append(f"| {p['week']} | {p['name']} | {p['pos']} | {p['team']} | {p['nflverse']} | {p['espn']} | "
                     f"{p['yahoo']} | {p['weekly_status']} | {p['kind']} |")
        L.append("")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------------- entry

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default=str(DB_PATH))
    ap.add_argument("--max-week", type=int, default=LAST_CALIBRATION_WEEK)
    ap.add_argument("--confirmation", action="store_true",
                    help="allow the held-back confirmation set (week 13 on). Step 2 only; never this step.")
    args = ap.parse_args(argv)
    try:
        check_weeks_allowed(range(FIRST_WEEK, args.max_week + 1), args.confirmation)   # before anything is read
        con = connect_ro(args.db)
        import features_lib
        fe = features_lib.FeatureEngine(connect_ro(args.db))
        res = build(con, fe, args.max_week, args.confirmation)
    except (ConfirmationSetRefused, AsOfViolation) as e:
        print(f"[REFUSED] {e}", file=sys.stderr)
        raise SystemExit(2)
    stem = OUT_STEM + ("_confirmation" if args.confirmation else "")
    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / f"{stem}.json").write_text(json.dumps(res, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                                              encoding="utf-8", newline="\n")
    (RESULTS_DIR / f"{stem}.md").write_text(render_md(res), encoding="utf-8", newline="\n")
    print(f"[DONE] {len(res['runs'])} runs; wrote evaluation/results/{stem}.json and .md")


if __name__ == "__main__":
    main()
