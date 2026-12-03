#!/usr/bin/env python3
"""Availability layer, step 2: sit probabilities for thu and sun runs (S, B_T, T, L), fitted once and frozen.

Implements the pre-registration in docs/availability_layer_step2_plan.md (sections 1-10, Amendments 1 and 2) and
nothing else. It reuses step 1's readers (evaluation/availability_calibration_2026.py) wherever the plan says
"as in step 1": the run list, the population, the pinned injury file, ESPN, Yahoo (incl. the raw-response parse),
the as-of assertion and the confirmation-set guard.

  * S, the Sunday rule: nflverse final report x last practice x role, fitted on 2022-2025 (regular season) only,
    with the four leave-one-season-out refits. Never fitted on 2026.
  * B_T: S read as if Thursday's listed status were the final designation (S_marg where practice wasn't captured).
  * T, the Thursday rule: (sat + 20 B_T) / (n + 20) per cell, on 2026 thu runs weeks 5-11 (week 12's Wednesday
    run is out).
  * L, the late-addition multipliers: r_g = (sat_g + 10) / (E_g + 10) for g in {late, carried}, on 2026 sun runs
    weeks 5-11; "unknown" is reported and left out.
  * Presumed starter v2 and the reserve override (0.99, never fitted; override rows are left out of every fit).

Read-only by construction: the DB is opened with ?mode=ro, and the only files written are
evaluation/results/availability_rules_fit.json and .md. Nothing live imports this module.

Confirmation set: weeks 13-17 are read only by the --confirmation run after week 17 (plan section 7), which needs
all five weeks loaded. Here that run is a guard and a stub; it is built after week 17.

Usage:  python evaluation/availability_rules_2026.py
"""
import argparse
import csv
import gzip
import io
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import availability_calibration_2026 as ac  # noqa: E402  (step 1: readers, guards, population)

REPO_ROOT = ac.REPO_ROOT
DB_PATH = ac.DB_PATH
RESULTS_DIR = ac.RESULTS_DIR
OUT_STEM = "availability_rules_fit"
NFLVERSE_RAW = REPO_ROOT / "nflverse_raw"
ROSTER_RAW_DIR = REPO_ROOT / "raw" / "rosters"

SEASON = ac.SEASON                                  # 2026
HISTORY_SEASONS = (2022, 2023, 2024, 2025)          # S's fit (plan section 4)
NO_SNAP_SEASONS = (2021,)                           # Amendment 2: stats rows only for these games
FIRST_WEEK, LAST_FIT_WEEK = ac.FIRST_WEEK, ac.LAST_CALIBRATION_WEEK   # 2026 weeks 5-12
CONFIRMATION_WEEKS = tuple(range(13, 18))
T_L_EXCLUDED_WEEKS = (12,)                          # week 12's thu run ran on Wednesday (plan section 5)
POSITIONS = ("QB", "RB", "WR", "TE")
STARTERS_PER_POSITION = {"QB": 1, "RB": 1, "WR": 2, "TE": 1}

K_T = 20                                            # fixed by the plan, not tuned
K_L = 10                                            # fixed by the plan, not tuned
POOL_MIN = 30
CLIP_LO, CLIP_HI = 0.01, 0.99
OVERRIDE_P = 0.99

REPORTS = ("Out", "Doubtful", "Questionable", "none")
PRACTICES = ("DNP", "Limited", "Full", "none")
NOT_CAPTURED = "not_captured"
T_PRACTICES = PRACTICES + (NOT_CAPTURED,)
ROLES = ("starter", "other")
SEVERITY = {"none": 0, "Questionable": 1, "Doubtful": 2, "Out": 3}
PRACTICE_SEVERITY = {"none": 0, "Full": 1, "Limited": 2, "DNP": 3}
PRACTICE_MAP = ac.PRACTICE_MAP

# Reserve override (plan section 3). Fixed at the plan's commit; a code first seen later is reported, not added.
OVERRIDE_ROSTER = frozenset({"RES", "CUT", "RET", "RLS", "EXE", "E01", "E14", "PUP"})   # plus any TR* code
OVERRIDE_YAHOO = frozenset({"IR", "IR-R", "NA", "PUP-R", "NFI-R", "EX", "CEL", "SUSP"})
OVERRIDE_ESPN = frozenset({"INJURY_RESERVE", "SUSPENSION"})
FALL_THROUGH_ROSTER = frozenset({"ACT", "INA", "DEV"})
ESPN_SEVERITY = {"OUT": "Out", "DOUBTFUL": "Doubtful", "QUESTIONABLE": "Questionable", "DAY_TO_DAY": "Questionable",
                 "ACTIVE": "none"}
YAHOO_SEVERITY = {"O": "Out", "D": "Doubtful", "Q": "Questionable", "": "none"}


class ConfirmationSetRefused(ac.ConfirmationSetRefused):
    """A week from 13 on was asked for outside the --confirmation run, or that run was asked for too early."""


# ------------------------------------------------------------------------------------------- pure rule pieces

def clip(p):
    return min(CLIP_HI, max(CLIP_LO, p))


def roster_override(status):
    return bool(status) and (status in OVERRIDE_ROSTER or status.startswith("TR"))


def override_reasons(roster_status=None, yahoo=None, espn=None):
    """Plan section 3: the sources that put a player on the 0.99 override. yahoo/espn None = not captured."""
    out = []
    if roster_override(roster_status):
        out.append(f"weekly roster {roster_status}")
    if yahoo is not None and yahoo in OVERRIDE_YAHOO:
        out.append(f"Yahoo {yahoo}")
    if espn is not None and espn in OVERRIDE_ESPN:
        out.append(f"ESPN {espn}")
    return out


def report_of(raw):
    """nflverse report status -> Out / Doubtful / Questionable / none ('Note', blank and anything else -> none)."""
    raw = (raw or "").strip()
    return raw if raw in ("Out", "Doubtful", "Questionable") else "none"


def practice_of(raw):
    return PRACTICE_MAP.get((raw or "").strip(), "none")


def espn_level(value, new_codes=None):
    """ESPN injuryStatus -> severity level; None = not captured. A code in no list counts as none (Amendment 2)."""
    if value is None:
        return None
    if value in OVERRIDE_ESPN:
        return "reserve"
    if value not in ESPN_SEVERITY and new_codes is not None:
        new_codes["espn"][value] += 1
    return ESPN_SEVERITY.get(value, "none")


def yahoo_level(value, new_codes=None):
    if value is None:
        return None
    if value in OVERRIDE_YAHOO:
        return "reserve"
    if value not in YAHOO_SEVERITY and new_codes is not None:
        new_codes["yahoo"][value] += 1
    return YAHOO_SEVERITY.get(value, "none")


def worst(levels):
    """Worst of the captured severity levels (None = not captured, ignored); reserve beats everything."""
    vals = [v for v in levels if v is not None]
    if "reserve" in vals:
        return "reserve"
    return max(vals, key=lambda v: SEVERITY[v]) if vals else "none"


def rank_starters(candidates, n_starters):
    """candidates: [(player_id, share)] (share None = not eligible). Top n by share, ties by gsis id ascending."""
    ranked = sorted(((-s, pid) for pid, s in candidates if s is not None))
    return [pid for _s, pid in ranked[:n_starters]]


def shrink(sat, n, prior, k):
    """Beta-binomial shrinkage toward the prior: (sat + k prior) / (n + k); a cell with no data stays at the prior."""
    return (sat + k * prior) / (n + k)


def late_group(thu):
    """Plan section 6. thu: the player's state at the week's thu run --
    nfl_report, espn_level, yahoo_level (None = not captured), practice (DNP/Limited/Full/none/not_captured)."""
    listed = (thu["nfl_report"] != "none"
              or thu["espn_level"] not in (None, "none")
              or thu["yahoo_level"] not in (None, "none"))
    if listed or thu["practice"] in ("DNP", "Limited"):
        return "carried"
    if thu["practice"] == NOT_CAPTURED:
        return "unknown"
    return "late"


def check_fit_weeks(weeks, confirmation=False):
    """Plan section 9: any week from 13 on is refused outside the --confirmation run."""
    held = sorted({w for w in weeks if w >= CONFIRMATION_WEEKS[0]})
    if held and not confirmation:
        raise ConfirmationSetRefused(
            f"refusing week(s) {held}: weeks 13-17 are read only by the single --confirmation run after week 17")


# ---------------------------------------------------------------------------------------------------- S fitting

def fit_S(rows):
    """rows: dicts with report, practice, role, sat (override rows already left out). -> S table (plan section 4)."""
    cnt = defaultdict(lambda: [0, 0])                  # (report, practice, role) -> [n, sat]
    for r in rows:
        c = cnt[(r["report"], r["practice"], r["role"])]
        c[0] += 1
        c[1] += int(r["sat"])

    def tot(pred):
        n = sum(v[0] for k, v in cnt.items() if pred(k))
        s = sum(v[1] for k, v in cnt.items() if pred(k))
        return n, s

    level2 = {}
    for rep in REPORTS:
        n, s = tot(lambda k, rep=rep: k[0] == rep)
        level2[rep] = {"n": n, "sat": s, "rate": (s / n) if n else None}
    cells = {}
    for rep in REPORTS:
        for prac in PRACTICES:
            n1, s1 = tot(lambda k, rep=rep, prac=prac: k[0] == rep and k[1] == prac)
            for role in ROLES:
                n, s = cnt[(rep, prac, role)] if (rep, prac, role) in cnt else (0, 0)
                if n >= POOL_MIN:
                    level, rate = "cell", s / n
                elif n1 >= POOL_MIN:
                    level, rate = "level 1 (roles merged)", s1 / n1
                else:
                    level, rate = "level 2 (whole report status)", level2[rep]["rate"]
                    if level2[rep]["n"] < POOL_MIN:
                        level += ", under 30, kept"
                cells[f"{rep} | {prac} | {role}"] = {
                    "report": rep, "practice": prac, "role": role, "n": n, "sat": s,
                    "raw_rate": round(s / n, 6) if n else None, "pooled": level,
                    "rate": round(clip(rate), 6) if rate is not None else None}
    marg = {}
    for rep in REPORTS:
        for role in ROLES:
            n, s = tot(lambda k, rep=rep, role=role: k[0] == rep and k[2] == role)
            if n >= POOL_MIN:
                level, rate = "report x role", s / n
            else:
                level, rate = "level 2 (whole report status)", level2[rep]["rate"]
                if level2[rep]["n"] < POOL_MIN:
                    level += ", under 30, kept"
            marg[f"{rep} | {role}"] = {"report": rep, "role": role, "n": n, "sat": s,
                                       "raw_rate": round(s / n, 6) if n else None, "pooled": level,
                                       "rate": round(clip(rate), 6) if rate is not None else None}
    return {"cells": cells, "S_marg": marg,
            "level2": {k: {**v, "rate": round(v["rate"], 6) if v["rate"] is not None else None}
                       for k, v in level2.items()},
            "rows": len(rows)}


def S_value(S, report, practice, role):
    return S["cells"][f"{report} | {practice} | {role}"]["rate"]


def B_T_value(S, listed, practice, role):
    """Plan section 5: S's cell as if Thursday's listed status were final; S_marg where practice wasn't captured."""
    if practice == NOT_CAPTURED:
        return S["S_marg"][f"{listed} | {role}"]["rate"]
    return S_value(S, listed, practice, role)


def fit_T(rows, S):
    cnt = defaultdict(lambda: [0, 0])
    for r in rows:
        c = cnt[(r["listed"], r["practice"], r["role"])]
        c[0] += 1
        c[1] += int(r["sat"])
    cells = {}
    for listed in REPORTS:
        for prac in T_PRACTICES:
            for role in ROLES:
                n, s = cnt.get((listed, prac, role), (0, 0))
                b = B_T_value(S, listed, prac, role)
                if b is None:
                    raise ValueError(f"S has no rate for {listed} / {prac} / {role} (no history rows at all)")
                t = clip(shrink(s, n, b, K_T))
                cells[f"{listed} | {prac} | {role}"] = {
                    "listed": listed, "practice": prac, "role": role, "n": n, "sat": s,
                    "raw_rate": round(s / n, 6) if n else None, "B_T": round(b, 6), "T": round(t, 6),
                    "T_minus_B_T": round(t - b, 6)}
    return {"k": K_T, "cells": cells, "rows": len(rows)}


def fit_L(rows):
    """rows: sun-run Questionable contributors with group late/carried/unknown, sat and S (their S probability)."""
    out = {"k": K_L}
    for g in ("late", "carried", "unknown"):
        rs = [r for r in rows if r["group"] == g]
        sat, E = sum(int(r["sat"]) for r in rs), sum(r["S"] for r in rs)
        entry = {"n": len(rs), "sat": sat, "E": round(E, 6)}
        if g != "unknown":
            entry["r"] = round((sat + K_L) / (E + K_L), 6)
        else:
            entry["note"] = "left out of L's fit and of Test C; these players get S unchanged (plan section 6)"
        out[g] = entry
    out["r_late"], out["r_carried"] = out["late"]["r"], out["carried"]["r"]
    out["direction"] = ("r_late > r_carried (the hypothesis' direction)" if out["r_late"] > out["r_carried"]
                        else "r_late <= r_carried (against the hypothesis' direction)")
    return out


# -------------------------------------------------------------------------------------------- shared data layer

class Data:
    """Stats, snaps and schedule for 2021-2026, read once from the read-only DB."""

    def __init__(self, con):
        nt = ac.norm_team
        self.team_games = defaultdict(list)            # team -> sorted [(season, week)] regular season
        self.kickoff = {}                              # (season, week, team) -> kickoff (UTC)
        for s, w, h, a, ko in con.execute(
                "SELECT season, week, home_team, away_team, kickoff_utc FROM nfl_games WHERE season BETWEEN 2021 "
                "AND ? AND is_playoffs=0 ORDER BY season, week", (SEASON,)):
            if s == SEASON and w > LAST_FIT_WEEK:
                continue                               # weeks 13+ of 2026: never read here
            for t in (h, a):
                t = nt(t)
                self.team_games[t].append((s, w))
                self.kickoff[(s, w, t)] = ac.kickoff_utc(ko) if ko else None
        for t in self.team_games:
            self.team_games[t].sort()
        self.stats = {}                                # (pid, s, w) -> (team, pass att, rush att, targets)
        self.team_att = Counter()                      # (s, w, team) -> pass attempts
        for pid, s, w, team, att, ratt, tgt in con.execute(
                "SELECT player_id, season, week, team, attempts, rush_att, rec_tgt FROM player_week_stats WHERE "
                "season BETWEEN 2021 AND ? AND week <= 18", (SEASON,)):
            if s == SEASON and w > LAST_FIT_WEEK:
                continue
            t = nt(team)
            self.stats[(pid, s, w)] = (t, att or 0, ratt or 0, tgt or 0)
            self.team_att[(s, w, t)] += att or 0
        self.snaps = {}                                # (pid, s, w) -> (team, offense snaps)
        for pid, s, w, team, osn in con.execute(
                "SELECT player_id, season, week, team, offense_snaps FROM tr_snap_counts WHERE player_id IS NOT NULL "
                "ORDER BY player_id, season, week, team"):
            if s == SEASON and w > LAST_FIT_WEEK:
                continue
            prev = self.snaps.get((pid, s, w))
            if prev is None or (osn or 0) > prev[1]:
                self.snaps[(pid, s, w)] = (nt(team), osn or 0)
        self.player_games = defaultdict(list)          # pid -> sorted [(s, w, team)] played (stats row or snap)
        seen = set()
        for (pid, s, w), (t, *_r) in self.stats.items():
            seen.add((pid, s, w, t))
        for (pid, s, w), (t, osn) in self.snaps.items():
            if osn > 0 and s not in NO_SNAP_SEASONS:
                seen.add((pid, s, w, t))
        for pid, s, w, t in seen:
            self.player_games[pid].append((s, w, t))
        for pid in self.player_games:
            self.player_games[pid].sort()

    def team_last3(self, team, season, week):
        return [g for g in self.team_games.get(team, ()) if g < (season, week)][-3:]

    def played_for_team(self, pid, s, w, team):
        st = self.stats.get((pid, s, w))
        if st and st[0] == team:
            return True
        if s in NO_SNAP_SEASONS:                       # Amendment 2: 2021 games, stats rows only
            return False
        sn = self.snaps.get((pid, s, w))
        return bool(sn and sn[0] == team and sn[1] > 0)

    def contributor(self, pid, team, season, week):
        return any(self.played_for_team(pid, s, w, team) for s, w in self.team_last3(team, season, week))

    def qb_share(self, pid, team, season, week):
        """Plan section 3: his attempts / team attempts, totalled over his last 3 games played for the team."""
        games = [(s, w) for s, w, t in self.player_games.get(pid, ())
                 if t == team and (s, w) < (season, week) and (s, w) in self._team_game_set(team)][-3:]
        if not games:
            return None
        mine = sum(self.stats.get((pid, s, w), (None, 0))[1] for s, w in games)
        teams = sum(self.team_att[(s, w, team)] for s, w in games)
        return (mine / teams) if teams else 0.0

    def _team_game_set(self, team):
        cache = self.__dict__.setdefault("_tgs", {})
        if team not in cache:
            cache[team] = set(self.team_games.get(team, ()))
        return cache[team]

    def sat(self, pid, s, w):
        """Plan section 3 (as step 1): no offensive snap and no pass attempt, carry or target that week."""
        sn = self.snaps.get((pid, s, w))
        if sn and sn[1] > 0:
            return False
        st = self.stats.get((pid, s, w))
        return not (st and (st[1] > 0 or st[2] > 0 or st[3] > 0))


def assign_roles(players, data, fe, season, week):
    """players: {pid: {"team", "pos", "contributor"}} -> {pid: "starter" | "other"} for contributors (plan section 3)."""
    by_tp = defaultdict(list)
    for pid, p in players.items():
        if p["contributor"]:
            by_tp[(p["team"], p["pos"])].append(pid)
    roles = {}
    for (team, pos), pids in by_tp.items():
        cands = []
        for pid in pids:
            if pos == "QB":
                share = data.qb_share(pid, team, season, week)
            else:
                share, _w = fe._trailing_touch_share(pid, season, week)
            cands.append((pid, share))
        starters = set(rank_starters(cands, STARTERS_PER_POSITION[pos]))
        for pid in pids:
            roles[pid] = "starter" if pid in starters else "other"
    return roles


# ---------------------------------------------------------------------------------------------------- history

def read_history_injuries(season):
    """(week, gsis) -> (report, practice) from injuries_<season>.csv, REG rows; a duplicate takes the worst."""
    out = {}
    with open(NFLVERSE_RAW / f"injuries_{season}.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("game_type") != "REG" or not r.get("gsis_id"):
                continue
            key = (int(r["week"]), r["gsis_id"])
            rep, prac = report_of(r.get("report_status")), practice_of(r.get("practice_status"))
            if key in out:
                orep, oprac = out[key]
                rep = max(rep, orep, key=lambda v: SEVERITY[v])
                prac = max(prac, oprac, key=lambda v: PRACTICE_SEVERITY[v])
            out[key] = (rep, prac)
    return out


def history_rows(data, fe):
    rows, gap_2021 = [], {"population_2022_weeks_1_3": 0, "could_be_affected": 0}
    r2021 = {}
    with open(NFLVERSE_RAW / "roster_weekly_2021.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("game_type") == "REG" and r.get("gsis_id"):
                r2021[(r["gsis_id"], int(r["week"]), ac.norm_team(r["team"]))] = r["status"]
    for season in HISTORY_SEASONS:
        inj = read_history_injuries(season)
        weekly = defaultdict(dict)                       # week -> pid -> (team, pos, status)
        with open(NFLVERSE_RAW / f"roster_weekly_{season}.csv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r.get("game_type") != "REG" or r.get("position") not in POSITIONS or not r.get("gsis_id"):
                    continue
                weekly[int(r["week"])][r["gsis_id"]] = (ac.norm_team(r["team"]), r["position"], r["status"])
        for week in range(1, 19):
            players = {}
            for pid, (team, pos, status) in sorted(weekly.get(week, {}).items()):
                if (season, week, team) not in data.kickoff:
                    continue                             # his team doesn't play that week
                contrib = data.contributor(pid, team, season, week)
                players[pid] = {"team": team, "pos": pos, "status": status, "contributor": contrib}
                if season == 2022 and week <= 3:
                    gap_2021["population_2022_weeks_1_3"] += 1
                    last3 = data.team_last3(team, season, week)
                    if not contrib and any(s == 2021 and r2021.get((pid, w, team)) == "ACT"
                                           and (pid, s, w) not in data.stats for s, w in last3):
                        gap_2021["could_be_affected"] += 1
            roles = assign_roles(players, data, fe, season, week)
            for pid, p in players.items():
                if not p["contributor"]:
                    continue
                rep, prac = inj.get((week, pid), ("none", "none"))
                rows.append({"season": season, "week": week, "player_id": pid, "team": p["team"], "pos": p["pos"],
                             "report": rep, "practice": prac, "role": roles[pid],
                             "override": override_reasons(roster_status=p["status"]),
                             "sat": data.sat(pid, season, week)})
    return rows, gap_2021


# ------------------------------------------------------------------------------------------------------- 2026

def pinned_roster_rows(run_cfg, run, as_of_log):
    """The run's pinned weekly roster (week 6 sun on): gsis -> status for the run's own week."""
    f = (run_cfg.get("off_roster") or {}).get("weekly_roster_file")
    if not f:
        return None
    taken = ac.file_ts(f)
    ac.assert_as_of(run, "pinned weekly roster", taken)
    as_of_log.append((run["run_id"], "weekly_roster", taken.isoformat()))
    text = gzip.decompress((ROSTER_RAW_DIR / f).read_bytes()).decode("utf-8")
    out = {}
    for r in csv.DictReader(io.StringIO(text)):
        if r.get("season") == str(SEASON) and r.get("week") == str(run["week"]) and r.get("gsis_id"):
            out[r["gsis_id"]] = r["status"]
    return out


def season_rows(con, data, fe, confirmation=False):
    runs = ac.select_runs(con, LAST_FIT_WEEK, confirmation)
    check_fit_weeks([r["week"] for r in runs], confirmation)
    cfgs = {rid: json.loads(cfg or "{}") for rid, cfg in con.execute(
        "SELECT run_id, run_config_json FROM tr_runs WHERE season=?", (SEASON,))}
    games = defaultdict(dict)
    for (s, w, t), ko in data.kickoff.items():
        if s == SEASON:
            games[w][t] = ko
    # Step 1's off-roster rebuild for the early runs, and the roster row the override reads before week 6 sun.
    rw = defaultdict(dict)
    with open(ac.ROSTER_WEEKLY, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("season") == str(SEASON) and r.get("gsis_id") and int(r["week"]) <= LAST_FIT_WEEK:
                rw[r["gsis_id"]][int(r["week"])] = r["status"]

    def newest_before(pid, week):
        ws = [w for w in rw.get(pid, {}) if w < week]
        return rw[pid][max(ws)] if ws else None

    as_of_log, yahoo_checks = [], []
    new_codes = {"espn": Counter(), "yahoo": Counter(), "weekly_roster": Counter()}
    rows, run_info = [], []
    for run in runs:
        week = run["week"]
        injury, _inj_info = ac.read_injury_file(run, as_of_log)
        injury_teams = {ac.norm_team(r["team"]) for r in injury.values()}
        espn, _ = ac.read_espn(con, run, as_of_log)
        yahoo, _ = ac.read_yahoo(con, run, as_of_log, yahoo_checks)
        pinned = pinned_roster_rows(cfgs.get(run["run_id"], {}), run, as_of_log)
        pop, counts, notes = ac.load_population(run, games, {"newest_before": newest_before})
        players = {pid: {"team": r["team"], "pos": r["pos"], "name": r["name"],
                         "contributor": data.contributor(pid, r["team"], SEASON, week)} for pid, r in pop.items()}
        roles = assign_roles(players, data, fe, SEASON, week)
        run_day = ac.parse_dt(run["run_timestamp"]).astimezone(ac.KICKOFF_TZ).date()
        for pid, p in sorted(players.items()):
            inj = injury.get(pid)
            report = report_of(inj.get("report_status")) if inj else "none"
            if p["team"] not in injury_teams:
                practice = NOT_CAPTURED
            else:
                practice = practice_of(inj.get("practice_status")) if inj else "none"
            e_raw = espn.get(pid) if espn is not None else None
            y_raw = yahoo.get(pid) if yahoo is not None else None
            if pinned is not None:
                r_status = pinned.get(pid)
            else:
                r_status = newest_before(pid, week)
            if r_status and not roster_override(r_status) and r_status not in FALL_THROUGH_ROSTER:
                new_codes["weekly_roster"][r_status] += 1
            el, yl = espn_level(e_raw, new_codes), yahoo_level(y_raw, new_codes)
            ko = games[week].get(p["team"])
            rows.append({
                "run_id": run["run_id"], "week": week, "slot": run["slot"], "player_id": pid, "name": p["name"],
                "team": p["team"], "pos": p["pos"], "contributor": p["contributor"],
                "role": roles.get(pid), "report": report, "practice": practice,
                "espn": e_raw, "espn_level": el, "yahoo": y_raw, "yahoo_level": yl,
                "listed": worst([report if report != "none" else "none", el, yl]),
                "override": override_reasons(r_status, y_raw, e_raw),
                "roster_status": r_status,
                "game_after_run_day": bool(ko and ko.astimezone(ac.KICKOFF_TZ).date() > run_day),
                "sat": data.sat(pid, SEASON, week)})
        run_info.append({"run_id": run["run_id"], "week": week, "slot": run["slot"], "population": len(pop),
                         "contributors": sum(1 for p in players.values() if p["contributor"]),
                         "starters": sum(1 for v in roles.values() if v == "starter"),
                         "roster_row_from": "pinned file, run's own week" if pinned is not None
                         else "roster_weekly_2026.csv, newest row before the week",
                         "injury_teams_with_rows": len(injury_teams), "notes": notes})
    return rows, run_info, as_of_log, yahoo_checks, new_codes


# ----------------------------------------------------------------------------------------------------- build

def override_check(rows):
    rs = [r for r in rows if r["override"]]
    return {"n": len(rs), "sat": sum(int(r["sat"]) for r in rs),
            "rate": round(sum(int(r["sat"]) for r in rs) / len(rs), 4) if rs else None,
            "ci95": list(ac.wilson(sum(int(r["sat"]) for r in rs), len(rs))),
            "by_reason": dict(sorted(Counter(x for r in rs for x in r["override"]).items()))}


def build(con, fe, confirmation=False):
    if confirmation:
        raise SystemExit("--confirmation must go through run_confirmation()")
    later = con.execute("SELECT COUNT(*) FROM player_week_stats WHERE season=? AND week>=?",
                        (SEASON, CONFIRMATION_WEEKS[0])).fetchone()[0]
    if later:
        raise ConfirmationSetRefused(
            f"the DB holds {later} player_week_stats rows from week 13 on; the fit reads weeks 5-12 only. Point --db "
            f"at a copy loaded through week 12 (the fit is frozen once committed; a refit voids the test)")
    data = Data(con)

    hist, gap_2021 = history_rows(data, fe)
    hist_fit = [r for r in hist if not r["override"]]
    S_full = fit_S(hist_fit)
    S_loso = {str(s): fit_S([r for r in hist_fit if r["season"] != s]) for s in HISTORY_SEASONS}

    srows, run_info, as_of_log, yahoo_checks, new_codes = season_rows(con, data, fe)
    contrib = [r for r in srows if r["contributor"]]

    t_rows = [r for r in contrib if r["slot"] == "thu" and r["week"] not in T_L_EXCLUDED_WEEKS
              and r["game_after_run_day"] and not r["override"]]
    T = fit_T(t_rows, S_full)

    thu_state = {(r["week"], r["player_id"]): r for r in srows if r["slot"] == "thu"}
    l_rows = []
    for r in contrib:
        if r["slot"] != "sun" or r["week"] in T_L_EXCLUDED_WEEKS or r["override"] or r["report"] != "Questionable":
            continue
        thu = thu_state.get((r["week"], r["player_id"]))
        if thu is None:
            continue
        g = late_group({"nfl_report": thu["report"], "espn_level": thu["espn_level"],
                        "yahoo_level": thu["yahoo_level"], "practice": thu["practice"]})
        l_rows.append({"week": r["week"], "player_id": r["player_id"], "name": r["name"], "role": r["role"],
                       "group": g, "sat": r["sat"], "S": S_value(S_full, "Questionable", r["practice"], r["role"])})
    L = fit_L(l_rows)

    hist_counts = Counter((r["season"]) for r in hist)
    result = {
        "plan": "docs/availability_layer_step2_plan.md (pre-registered 2026-12-02, Amendments 1 and 2)",
        "constants": {"k_T": K_T, "k_L": K_L, "pool_min": POOL_MIN, "clip": [CLIP_LO, CLIP_HI],
                      "override_p": OVERRIDE_P, "override_weekly_roster": sorted(OVERRIDE_ROSTER) + ["TR*"],
                      "override_yahoo": sorted(OVERRIDE_YAHOO), "override_espn": sorted(OVERRIDE_ESPN),
                      "espn_severity": ESPN_SEVERITY, "yahoo_severity": YAHOO_SEVERITY,
                      "starters_per_position": STARTERS_PER_POSITION},
        "S": {"fitted_on": list(HISTORY_SEASONS), "full": S_full, "leave_one_season_out": S_loso},
        "T": {"fitted_on": "2026 thu runs weeks 5-11 (week 12 out), contributors whose game is after the run's "
                           "own day, override rows out", **T},
        "L": {"fitted_on": "2026 sun runs weeks 5-11 (week 12 out), contributors Questionable on Sunday and in "
                           "that week's thu population, override rows out", **L},
        "checks": {
            "db_opened": "read-only (?mode=ro)",
            "history": {"contributor_rows_by_season": {str(k): v for k, v in sorted(hist_counts.items())},
                        "override_rows_left_out": sum(1 for r in hist if r["override"]),
                        "rows_in_S_fit": len(hist_fit),
                        "gap_2021_snaps": {**gap_2021, "rule": "2021 games: 'played for the team' = a stats row "
                                           "(Amendment 2); 'could_be_affected' = not a contributor on the data we "
                                           "have but ACT on that team's 2021 weekly roster in a window game with no "
                                           "stats row"}},
            "as_of": {"snapshot_uses": len(as_of_log), "violations": 0,
                      "rule": "every snapshot a 2026 row used was taken before its run's kickoff cutoff"},
            "yahoo_raw_checks": {"responses": len(yahoo_checks),
                                 "sha256_ok": sum(1 for x in yahoo_checks if x["raw_sha256_ok"]),
                                 "raw_vs_db_mismatches": sum(x["raw_vs_db_mismatches"] or 0 for x in yahoo_checks)},
            "codes_in_no_list": {k: dict(sorted(v.items())) for k, v in new_codes.items()},
            "runs": run_info,
            "rows_2026": {"all": len(srows), "contributors": len(contrib), "T_fit": len(t_rows),
                          "L_rows": len(l_rows)},
        },
        "override_check": {
            "history_contributors": override_check(hist),
            "2026_thu_contributors": override_check([r for r in contrib if r["slot"] == "thu"]),
            "2026_sun_contributors": override_check([r for r in contrib if r["slot"] == "sun"]),
        },
        "readings_recorded": [
            "Presumed starter v2 ranks every contributor, override rows included (plan: 'only contributors are "
            "eligible'); override rows are then left out of the fits.",
            "A team's last 3 games and a QB's last 3 games for the team are regular-season games, as in step 1.",
            "RB/WR/TE trailing touch share is FeatureEngine._trailing_touch_share (3 prior games, any team), as in "
            "step 1; a player without one is not ranked and has the role 'other'.",
            "T's listed status is the worst of the captured sources; reserve-level statuses are override rows.",
            "Clipping to [0.01, 0.99] is applied to every S, S_marg, B_T and T value; L's multiplier is applied to "
            "the clipped S and clipped again (S+L).",
            "A Yahoo or ESPN code in no list counts as none (Amendment 2); any seen are listed under "
            "checks.codes_in_no_list.",
        ],
    }
    return result


def check_confirmation_ready(con):
    """Plan section 7: the confirmation run needs weeks 13-17 all loaded and --confirmation."""
    have = {w for (w,) in con.execute("SELECT DISTINCT week FROM player_week_stats WHERE season=? AND week BETWEEN "
                                      "13 AND 17", (SEASON,))}
    missing = [w for w in CONFIRMATION_WEEKS if w not in have]
    if missing:
        raise ConfirmationSetRefused(f"the confirmation run needs weeks 13-17 loaded; missing week(s) {missing}")


def run_confirmation(con):
    check_confirmation_ready(con)
    raise SystemExit("[STUB] the --confirmation run (plan section 7: Tests A-C) is built after week 17, against "
                     "the frozen fit in evaluation/results/availability_rules_fit.json")


# -------------------------------------------------------------------------------------------------- markdown

def _p(x):
    return "-" if x is None else f"{x:.1%}"


def render_md(res):
    S, T, L, ch = res["S"]["full"], res["T"], res["L"], res["checks"]
    out = ["# Availability rules fit (availability layer step 2)", "",
           "_Pre-registered in `docs/availability_layer_step2_plan.md` (2026-12-02, Amendments 1 and 2). Generated by "
           "`evaluation/availability_rules_2026.py`; the JSON beside this file holds every table, including S's four "
           "leave-one-season-out fits. Frozen once committed: weeks 13-17 are read only by the single "
           "`--confirmation` run after week 17._", ""]
    out += ["## Checks", "",
            f"- **DB:** opened {ch['db_opened']}; only this file and the JSON are written.",
            f"- **History (S):** {sum(ch['history']['contributor_rows_by_season'].values())} contributor rows over "
            f"2022-2025 ({', '.join(f'{k}: {v}' for k, v in ch['history']['contributor_rows_by_season'].items())}); "
            f"{ch['history']['override_rows_left_out']} override rows left out; {ch['history']['rows_in_S_fit']} "
            "rows in S's fit.",
            f"- **2021 snap gap (Amendment 2):** {ch['history']['gap_2021_snaps']['could_be_affected']} of "
            f"{ch['history']['gap_2021_snaps']['population_2022_weeks_1_3']} population player-weeks in 2022 weeks "
            "1-3 could be affected (not a contributor on the data on disk, but active for that team in a 2021 "
            "window game with no stats row).",
            f"- **As-of rule (2026):** {ch['as_of']['snapshot_uses']} snapshot uses, all before their run's kickoff "
            "cutoff.",
            f"- **Yahoo raw responses:** {ch['yahoo_raw_checks']['sha256_ok']} of {ch['yahoo_raw_checks']['responses']}"
            f" match their SHA-256; {ch['yahoo_raw_checks']['raw_vs_db_mismatches']} raw-vs-DB mismatches.",
            "- **Codes in no list:** " + ("; ".join(f"{k}: {v}" for k, v in ch["codes_in_no_list"].items() if v)
                                         or "none seen") + ".",
            f"- **2026 rows:** {ch['rows_2026']['all']} player-runs, {ch['rows_2026']['contributors']} contributors; "
            f"T's fit {ch['rows_2026']['T_fit']} rows, L {ch['rows_2026']['L_rows']} rows.", ""]
    oc = res["override_check"]
    out += ["**Override check** (rows the 0.99 override covers; left out of every fit):", "",
            "| Population | n | Sat | Rate [95%] |", "|---|---:|---:|---|"]
    for k, v in oc.items():
        lo, hi = v["ci95"]
        out.append(f"| {k} | {v['n']} | {v['sat']} | {_p(v['rate'])} [{_p(lo)}, {_p(hi)}] |")
    out += ["", "## S, the Sunday rule (2022-2025, all four seasons)", "",
            "| Report | Practice | Role | n | Sat | Raw rate | Pooled | S |", "|---|---|---|---:|---:|---:|---|---:|"]
    for c in S["cells"].values():
        out.append(f"| {c['report']} | {c['practice']} | {c['role']} | {c['n']} | {c['sat']} | {_p(c['raw_rate'])} | "
                   f"{c['pooled']} | {_p(c['rate'])} |")
    out += ["", "**S_marg** (report x role over every practice status; the prior where practice wasn't captured):", "",
            "| Report | Role | n | Sat | S_marg | Pooled |", "|---|---|---:|---:|---:|---|"]
    for c in S["S_marg"].values():
        out.append(f"| {c['report']} | {c['role']} | {c['n']} | {c['sat']} | {_p(c['rate'])} | {c['pooled']} |")
    out += ["", "## T, the Thursday rule (2026 thu runs, weeks 5-11; k = 20)", "",
            "| Listed | Practice | Role | n | Sat | Raw rate | B_T | T | T - B_T |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for c in T["cells"].values():
        out.append(f"| {c['listed']} | {c['practice']} | {c['role']} | {c['n']} | {c['sat']} | {_p(c['raw_rate'])} | "
                   f"{_p(c['B_T'])} | {_p(c['T'])} | {c['T_minus_B_T']:+.1%} |")
    out += ["", "## L, the late-addition multipliers (2026 sun runs, weeks 5-11; k = 10)", "",
            "| Group | n | Sat | E (sum of S) | r |", "|---|---:|---:|---:|---:|"]
    for g in ("late", "carried", "unknown"):
        v = L[g]
        r = f"{v['r']:.3f}" if "r" in v else "- (left out)"
        out.append(f"| {g} | {v['n']} | {v['sat']} | {v['E']:.2f} | {r} |")
    out += ["", f"**r_late = {L['r_late']:.3f}, r_carried = {L['r_carried']:.3f}:** {L['direction']}.", "",
            "## Readings recorded", ""] + [f"- {x}" for x in res["readings_recorded"]]
    out += ["", "## Runs (2026)", "", "| Run | Population | Contributors | Starters | Teams on injury file | "
            "Roster row from |", "|---|---:|---:|---:|---:|---|"]
    for r in ch["runs"]:
        out.append(f"| {r['run_id'][:11]} | {r['population']} | {r['contributors']} | {r['starters']} | "
                   f"{r['injury_teams_with_rows']} | {r['roster_row_from']} |")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------------ entry

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default=str(DB_PATH))
    ap.add_argument("--max-week", type=int, default=LAST_FIT_WEEK,
                    help="the fit reads 2026 weeks 5-12; anything from 13 on is refused without --confirmation")
    ap.add_argument("--confirmation", action="store_true",
                    help="the single confirmation run after week 17 (plan section 7). A stub until then.")
    args = ap.parse_args(argv)
    try:
        check_fit_weeks(range(FIRST_WEEK, args.max_week + 1), args.confirmation)   # before anything is read
        con = ac.connect_ro(args.db)
        if args.confirmation:
            run_confirmation(con)
        import features_lib
        fe = features_lib.FeatureEngine(ac.connect_ro(args.db))
        res = build(con, fe)
    except (ac.ConfirmationSetRefused, ac.AsOfViolation) as e:
        print(f"[REFUSED] {e}", file=sys.stderr)
        raise SystemExit(2)
    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / f"{OUT_STEM}.json").write_text(json.dumps(res, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                                                  encoding="utf-8", newline="\n")
    (RESULTS_DIR / f"{OUT_STEM}.md").write_text(render_md(res), encoding="utf-8", newline="\n")
    print(f"[DONE] wrote evaluation/results/{OUT_STEM}.json and .md")


if __name__ == "__main__":
    main()
