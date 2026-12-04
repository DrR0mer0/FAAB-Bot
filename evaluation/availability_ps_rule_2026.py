#!/usr/bin/env python3
"""Availability layer, step 2b: a practice-squad (PS) rule, fitted once and frozen.

Implements the pre-registration in docs/availability_layer_step2b_plan.md (sections 1-7, Amendments 1 and 2) and
nothing else. Every shared definition comes from step 2's script (evaluation/availability_rules_2026.py), imported
and not edited: the run list, population, contributors, roles, the roster row a run reads, the override reasons,
T and S (read from step 2's frozen fit file).

  * A PS row: a contributor whose weekly-roster row read by the run is DEV and whom no source other than Yahoo NA
    puts on step 2's override (plan section 2).
  * Information state (section 3): Thursday cells for a player whose game is after the run's own calendar day,
    Sunday cells otherwise -- see info_state() for the exact routing.
  * Thursday cells: used last game (yes/no). Sunday cells: Yahoo state (NA / no NA / not captured) x used last game.
  * PS(cell) = (sat + 20 p0(state)) / (n + 20), clipped to [0.01, 0.99]; p0 = the state's pooled PS sit rate.
    Fitted on thu runs weeks 5-11 (week 12's Wednesday run out) and sun runs weeks 5-12.
  * "Active weeks since the practice squad" is recorded as context only; it enters no probability.
  * Test D's baseline (step 2's handling of the same rows) is defined here, so it is frozen with the fit.

Read-only by construction: the DB is opened with ?mode=ro, and the only files written are
evaluation/results/availability_ps_fit.json and .md. Nothing live imports this module.

Confirmation set: weeks 13-17 are read only by the --confirmation run after week 17 (plan section 5), in the same
session as step 2's, and it needs all five weeks loaded. Here that run is a guard and a stub.

Usage:  python evaluation/availability_ps_rule_2026.py
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import availability_rules_2026 as ar  # noqa: E402  (step 2: every shared definition)

ac = ar.ac                                           # step 1's readers, via step 2
DB_PATH = ar.DB_PATH
RESULTS_DIR = ar.RESULTS_DIR
OUT_STEM = "availability_ps_fit"
STEP2_FIT = RESULTS_DIR / "availability_rules_fit.json"

SEASON = ar.SEASON
FIRST_WEEK, LAST_FIT_WEEK = ar.FIRST_WEEK, ar.LAST_FIT_WEEK
CONFIRMATION_WEEKS = ar.CONFIRMATION_WEEKS
FIT_WEEKS = {"thu": tuple(range(FIRST_WEEK, 12)),   # week 12's thu run (Wednesday) is left out, as in step 2
             "sun": tuple(range(FIRST_WEEK, 13))}

K_PS = 20                                            # fixed by the plan, not tuned
OVERRIDE_P = ar.OVERRIDE_P
PS_EXEMPT_REASON = "Yahoo NA"                        # the one override source a PS row ignores
STATES = ("thursday", "sunday")
YAHOO_STATES = ("NA", "no_NA", "not_captured")
USED = ("yes", "no")


class ConfirmationSetRefused(ar.ConfirmationSetRefused):
    """A week from 13 on was asked for outside the --confirmation run, or that run was asked for too early."""


# ------------------------------------------------------------------------------------------- pure rule pieces

def check_fit_weeks(weeks, confirmation=False):
    """Plan section 5: any week from 13 on is refused outside the --confirmation run."""
    held = sorted({w for w in weeks if w >= CONFIRMATION_WEEKS[0]})
    if held and not confirmation:
        raise ConfirmationSetRefused(
            f"refusing week(s) {held}: weeks 13-17 are read only by the single --confirmation run after week 17")


def is_ps_row(contributor, roster_status, yahoo=None, espn=None):
    """Plan section 2: a contributor whose run-read roster row is DEV, flagged by no override source but Yahoo NA."""
    if not contributor or roster_status != "DEV":
        return False
    return all(x == PS_EXEMPT_REASON for x in ar.override_reasons(roster_status, yahoo, espn))


def info_state(slot, game_after_run_day):
    """Plan section 3 (Amendment 1): Thursday cells for a game after the run's own day, Sunday cells for a game on
    it, whatever the slot. A Thursday-game player at a thu run takes the Sunday cells, and a Monday-night player at
    a sun run takes the Thursday cells (Amendment 2: his elevation comes after the run)."""
    return "thursday" if game_after_run_day else "sunday"


def yahoo_state(yahoo):
    """Plan section 3: NA, no NA (read: any other non-reserve value or none, Yahoo O included), or not captured."""
    if yahoo is None:
        return "not_captured"
    return "NA" if yahoo == "NA" else "no_NA"


def cell_key(state, used_last, ystate=None):
    used = "yes" if used_last else "no"
    if state == "thursday":
        return f"thursday | used last game {used}"
    return f"sunday | Yahoo {ystate} | used last game {used}"


def all_cells():
    return ([("thursday", u == "yes", None) for u in USED]
            + [("sunday", u == "yes", y) for y in YAHOO_STATES for u in USED])


def in_fit(slot, week):
    """Plan section 4: thu runs weeks 5-11, sun runs weeks 5-12."""
    return week in FIT_WEEKS[slot]


def used_last_game(data, pid, team, week):
    """Plan section 3: an offensive snap or a stats row for his team in that team's most recent game before the week."""
    last = data.team_last3(team, SEASON, week)
    if not last:
        return False
    s, w = last[-1]
    return data.played_for_team(pid, s, w, team)


def active_weeks(final_rows, week):
    """Plan section 3 (Amendment 1): weeks before the run's week, after his first DEV row of the season in the final
    weekly roster, whose final row is ACT. final_rows: {week: status}. The run's own week is never read."""
    earlier = {w: s for w, s in final_rows.items() if w < week}
    devs = [w for w, s in earlier.items() if s == "DEV"]
    if not devs:
        return 0
    first = min(devs)
    return sum(1 for w, s in earlier.items() if w > first and s == "ACT")


def fit_ps(rows):
    """rows: dicts with state, used_last, ystate, sat (PS fit rows). -> priors and the 8 cells (plan section 4)."""
    p0 = {}
    for st in STATES:
        rs = [r for r in rows if r["state"] == st]
        if not rs:
            raise ValueError(f"no fit rows for the {st} state: p0 undefined")
        p0[st] = {"n": len(rs), "sat": sum(int(r["sat"]) for r in rs),
                  "p0": round(sum(int(r["sat"]) for r in rs) / len(rs), 6)}
    cnt = defaultdict(lambda: [0, 0])
    for r in rows:
        c = cnt[cell_key(r["state"], r["used_last"], r.get("ystate"))]
        c[0] += 1
        c[1] += int(r["sat"])
    cells = {}
    for st, used, ys in all_cells():
        k = cell_key(st, used, ys)
        n, s = cnt.get(k, (0, 0))
        prior = p0[st]["p0"]
        cells[k] = {"state": st, "used_last_game": "yes" if used else "no", "yahoo_state": ys, "n": n, "sat": s,
                    "raw_rate": round(s / n, 6) if n else None,
                    "PS": round(ar.clip(ar.shrink(s, n, prior, K_PS)), 6)}
    unknown = set(cnt) - set(cells)
    if unknown:
        raise ValueError(f"rows in no cell: {sorted(unknown)}")
    return {"k": K_PS, "p0": p0, "cells": cells, "rows": len(rows)}


def ps_value(fit, state, used_last, ystate=None):
    return fit["cells"][cell_key(state, used_last, ystate if state == "sunday" else None)]["PS"]


def baseline(row, step2_fit):
    """Plan section 5 (Amendments 1 and 2): step 2's handling of a PS row, by slot. 0.99 where Yahoo says NA;
    otherwise step 2's T for a thu-run player whose game is after the run's day, and S for everyone else (every
    sun-run row, Monday-night players included, and Thursday-game players at thu runs). T, never B_T. S with
    practice not captured falls back to S_marg, as in step 2's B_T."""
    if row["yahoo"] == "NA":
        return OVERRIDE_P
    if row["slot"] == "thu" and row["game_after_run_day"]:
        return step2_fit["T"]["cells"][f"{row['listed']} | {row['practice']} | {row['role']}"]["T"]
    return ar.B_T_value(step2_fit["S"]["full"], row["report"], row["practice"], row["role"])


# --------------------------------------------------------------------------------------------------- the build

def refuse_later_weeks(con):
    """As step 2's build(): a DB holding week-13+ stats rows is refused outside --confirmation."""
    later = con.execute("SELECT COUNT(*) FROM player_week_stats WHERE season=? AND week>=?",
                        (SEASON, CONFIRMATION_WEEKS[0])).fetchone()[0]
    if later:
        raise ConfirmationSetRefused(
            f"the DB holds {later} player_week_stats rows from week 13 on; the fit reads weeks 5-12 only")


def read_final_rows(max_week):
    """roster_weekly_2026.csv (final weekly roster): gsis -> {week: status}, weeks <= max_week only."""
    out = defaultdict(dict)
    with open(ac.ROSTER_WEEKLY, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("season") == str(SEASON) and r.get("gsis_id") and int(r["week"]) <= max_week:
                out[r["gsis_id"]][int(r["week"])] = r["status"]
    return out


def ps_rows(srows, data, final_rows):
    out = []
    for r in srows:
        if not is_ps_row(r["contributor"], r["roster_status"], r["yahoo"], r["espn"]):
            continue
        st = info_state(r["slot"], r["game_after_run_day"])
        out.append({**r, "state": st, "used_last": used_last_game(data, r["player_id"], r["team"], r["week"]),
                    "ystate": yahoo_state(r["yahoo"]) if st == "sunday" else None,
                    "active_weeks": active_weeks(final_rows.get(r["player_id"], {}), r["week"]),
                    "in_fit": in_fit(r["slot"], r["week"])})
    return out


def build(con, fe):
    refuse_later_weeks(con)
    step2 = json.loads(STEP2_FIT.read_text(encoding="utf-8"))
    data = ar.Data(con)
    srows, run_info, as_of_log, yahoo_checks, new_codes = ar.season_rows(con, data, fe)
    check_fit_weeks([r["week"] for r in srows])
    rows = ps_rows(srows, data, read_final_rows(LAST_FIT_WEEK))
    fit_rows = [r for r in rows if r["in_fit"]]
    fit = fit_ps(fit_rows)

    contrib = [r for r in srows if r["contributor"]]
    na_only_not_ps = Counter(f"{r['slot']} {r['roster_status'] or '(no row)'}" for r in contrib
                             if r["override"] == [PS_EXEMPT_REASON] and r["roster_status"] != "DEV")
    act = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in fit_rows:
        a = act[r["state"]][r["active_weeks"]]
        a[0] += 1
        a[1] += int(r["sat"])
    for r in rows:                                   # the baseline must resolve for every PS row
        baseline(r, step2)
    result = {
        "plan": "docs/availability_layer_step2b_plan.md (pre-registered 2026-12-03; Amendments 1 and 2, 2026-12-04)",
        "step2_fit": {"file": "evaluation/results/availability_rules_fit.json",
                      "sha256": ac.sha256(STEP2_FIT.read_bytes())},
        "constants": {"k": K_PS, "clip": [ar.CLIP_LO, ar.CLIP_HI],
                      "fit_weeks": {k: list(v) for k, v in FIT_WEEKS.items()},
                      "ps_exempt_override_reason": PS_EXEMPT_REASON, "override_p": OVERRIDE_P},
        "PS": fit,
        "active_weeks": {"note": "recorded only; enters no probability (plan section 3, Amendment 1)",
                         "fit_rows_by_state": {st: {str(k): {"n": v[0], "sat": v[1]} for k, v in sorted(d.items())}
                                               for st, d in sorted(act.items())}},
        "checks": {
            "db_opened": "read-only (?mode=ro)",
            "as_of": {"snapshot_uses": len(as_of_log), "violations": 0},
            "ps_rows_weeks_5_12": dict(sorted(Counter(r["slot"] for r in rows).items())),
            "ps_rows_by_slot_and_state": {f"{k[0]} -> {k[1]}": v for k, v in sorted(
                Counter((r["slot"], r["state"]) for r in rows).items())},
            "ps_rows_left_out_of_fit": dict(sorted(Counter(f"{r['slot']} week {r['week']}" for r in rows
                                                           if not r["in_fit"]).items())),
            "fit_rows": dict(sorted(Counter(r["slot"] for r in fit_rows).items())),
            "ps_rows_with_yahoo_na": dict(sorted(Counter(r["slot"] for r in rows if r["yahoo"] == "NA").items())),
            "dev_contributors_with_another_override_source": sum(
                1 for r in contrib if r["roster_status"] == "DEV" and r["override"]
                and set(r["override"]) != {PS_EXEMPT_REASON}),
            "yahoo_na_only_rows_not_ps_stay_on_step2_override": dict(sorted(na_only_not_ps.items())),
            "baseline_resolved_for_every_ps_row": True,
            "baseline_kind": dict(sorted(Counter(
                "0.99 (Yahoo NA)" if r["yahoo"] == "NA" else ("T" if r["slot"] == "thu" and r["game_after_run_day"]
                                                              else "S") for r in rows).items())),
            "runs": [{"run_id": x["run_id"], "slot": x["slot"], "week": x["week"],
                      "ps_rows": sum(1 for r in rows if r["run_id"] == x["run_id"])} for x in run_info],
        },
        "readings_recorded": [
            "Information state is decided by the game's day against the run's own day, whatever the slot: a "
            "Monday-night player at a sun run takes the Thursday cells (Amendment 2), while Test D's baseline gives "
            "him S, as step 2 does for every sun-run row.",
            "'Used last game' uses step 2's 'played for the team' (an offensive snap or a stats row for that team) in "
            "the team's most recent regular-season game before the run's week (step 2's team_last3).",
            "Active weeks read roster_weekly_2026.csv rows for weeks before the run's week only; a player with no "
            "DEV row before the run's week has 0.",
            "Test D's baseline uses step 2's frozen fit file (its SHA-256 is recorded above); S for a row whose "
            "practice wasn't captured is S_marg, as in step 2's B_T.",
        ],
    }
    return result


def check_confirmation_ready(con):
    """Plan section 5: the confirmation run needs weeks 13-17 all loaded and --confirmation."""
    have = {w for (w,) in con.execute("SELECT DISTINCT week FROM player_week_stats WHERE season=? AND week BETWEEN "
                                      "13 AND 17", (SEASON,))}
    missing = [w for w in CONFIRMATION_WEEKS if w not in have]
    if missing:
        raise ConfirmationSetRefused(f"the confirmation run needs weeks 13-17 loaded; missing week(s) {missing}")


def run_confirmation(con):
    check_confirmation_ready(con)
    raise SystemExit("[STUB] the --confirmation run (plan section 5: Test D) is built after week 17, against the "
                     "frozen fit in evaluation/results/availability_ps_fit.json")


# -------------------------------------------------------------------------------------------------- markdown

def _p(x):
    return "-" if x is None else f"{x:.1%}"


def render_md(res):
    fit, ch = res["PS"], res["checks"]
    out = ["# Practice-squad rule fit (availability layer step 2b)", "",
           "_Pre-registered in `docs/availability_layer_step2b_plan.md` (2026-12-03; Amendments 1 and 2, "
           "2026-12-04). Generated by `evaluation/availability_ps_rule_2026.py`. Frozen once committed: weeks "
           "13-17 are read only by the single `--confirmation` run after week 17 (Test D), beside step 2's._", "",
           "## Checks", "",
           f"- **DB:** opened {ch['db_opened']}; only this file and the JSON are written.",
           f"- **As-of rule:** {ch['as_of']['snapshot_uses']} snapshot uses, all before their run's kickoff cutoff.",
           f"- **PS rows, weeks 5-12:** {', '.join(f'{k} {v}' for k, v in ch['ps_rows_weeks_5_12'].items())}; "
           f"with Yahoo NA: {', '.join(f'{k} {v}' for k, v in ch['ps_rows_with_yahoo_na'].items())}.",
           "- **Routing (slot -> information state):** "
           + ", ".join(f"{k} {v}" for k, v in ch["ps_rows_by_slot_and_state"].items()) + ".",
           "- **Left out of the fit:** " + (", ".join(f"{k}: {v}" for k, v in ch["ps_rows_left_out_of_fit"].items())
                                            or "none") + f"; fit rows {ch['fit_rows']}.",
           f"- **DEV contributors with another override source:** {ch['dev_contributors_with_another_override_source']}"
           " (they would stay on step 2's override).",
           "- **Yahoo-NA-only rows that are not PS rows** (step 2's override unchanged): "
           + (", ".join(f"{k} {v}" for k, v in ch["yahoo_na_only_rows_not_ps_stay_on_step2_override"].items())
              or "none") + ".",
           "- **Test D baseline** resolves for every PS row: "
           + ", ".join(f"{k} {v}" for k, v in ch["baseline_kind"].items()) + ".",
           f"- **Step 2's fit file** (baseline source): SHA-256 `{res['step2_fit']['sha256']}`.", "",
           f"## Priors (k = {fit['k']})", "", "| State | n | Sat | p0 |", "|---|---:|---:|---:|"]
    for st, v in fit["p0"].items():
        out.append(f"| {st} | {v['n']} | {v['sat']} | {_p(v['p0'])} |")
    out += ["", "## Cells", "", "| State | Yahoo | Used last game | n | Sat | Raw rate | PS |",
            "|---|---|---|---:|---:|---:|---:|"]
    for c in fit["cells"].values():
        out.append(f"| {c['state']} | {c['yahoo_state'] or '-'} | {c['used_last_game']} | {c['n']} | {c['sat']} | "
                   f"{_p(c['raw_rate'])} | {_p(c['PS'])} |")
    out += ["", "## Active weeks since the practice squad (recorded only, fit rows)", "",
            "| State | Active weeks | n | Sat |", "|---|---:|---:|---:|"]
    for st, d in res["active_weeks"]["fit_rows_by_state"].items():
        for k, v in d.items():
            out.append(f"| {st} | {k} | {v['n']} | {v['sat']} |")
    out += ["", "## Readings recorded", ""] + [f"- {x}" for x in res["readings_recorded"]]
    out += ["", "## Runs (2026)", "", "| Run | Slot | Week | PS rows |", "|---|---|---:|---:|"]
    for r in ch["runs"]:
        out.append(f"| {r['run_id']} | {r['slot']} | {r['week']} | {r['ps_rows']} |")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------------ entry

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", default=str(DB_PATH))
    ap.add_argument("--max-week", type=int, default=LAST_FIT_WEEK,
                    help="the fit reads 2026 weeks 5-12; anything from 13 on is refused without --confirmation")
    ap.add_argument("--confirmation", action="store_true",
                    help="the single confirmation run after week 17 (plan section 5, Test D). A stub until then.")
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
