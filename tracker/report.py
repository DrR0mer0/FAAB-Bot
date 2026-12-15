#!/usr/bin/env python3
"""Newsletter-ready Markdown scoreboards and the season-to-date summary.

Weekly scoreboard: O.D.D.S. (production + shadow) vs dart vs heuristic vs
last_week, for the headline top-10 and the top-25, once for ALL eligible
players and once, as its own full section, for the sleeper pool (players
under 50% owned at pick time). Season summary: cumulative hit rates, mean
dart percentile, and bootstrap 95% confidence intervals -- resampling WEEKS
(not picks; picks within a week share one environment), using one run per
week (the first snapshot: thu if it exists, else sun), like verify_week.py.
That is the OFFICIAL season record. Below it the summary always carries a
second section, labelled observation only, with the same numbers computed
from each week's sun run (weeks without one are left out), and a "Thu vs Sun"
line per model: the difference in top-10 spike hits between the two slots
over the weeks that have both -- what Friday's and Saturday's news was worth.
Both sections are printed every week, whichever looks better.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "data"))
from team_crosswalk import norm_team  # noqa: E402

import model_roles  # noqa: E402 -- O.D.D.S. rows are keyed by model, not role (decision 17)

# A bootstrap over fewer weeks than this is a zero-width or meaningless interval; show the point estimate only.
MIN_WEEKS_FOR_CI = 3
HEADLINE_K = 10   # the headline pick set; the Thu-vs-Sun line is about its spike hits
SUNDAY_TITLE = "## Observation only: Sunday runs"

MODEL_ORDER = ["odds_prod", "odds_shadow", "dart", "heuristic", "last_week"]
MODEL_LABELS = {
    "odds_prod": "O.D.D.S. (13-feature)",
    "odds_shadow": "O.D.D.S. shadow (10-feature)",
    "dart": "Dart (avg of N random draws)",
    "heuristic": "Snap-share heuristic",
    "last_week": "Last week's points",
}
SCOPE_TITLES = {
    "all": "All eligible players",
    "u50": "Sleeper pool -- under 50% owned at pick time",
}
KNOWN_CAVEATS = [
    "**Known leak (flagged, not yet fixed):** the production model's `starter_absent_proxy` feature is built from "
    "whether the presumed starter played in the very week being predicted for training rows, but is empty at live "
    "scoring time. It's a small feature (~1% of importance) but it breaks the 'strictly before the week' rule and "
    "creates train/serve skew. A retrain with it computed strictly as-of (or removed) is queued; the tracker will log "
    "the fixed model as a new model_version so old vs fixed can be compared.",
    "**Scoring mismatch (flagged, not yet fixed):** this tracker scores every hit under the league's real settings "
    "(5-pt passing TDs; from scoring version 2 also sacks and returns). O.D.D.S.'s own training labels were built with a "
    "4-pt passing TD and without the sack and return scoring, which mainly affects how QB 'spikes' were defined. To be "
    "corrected in the same retrain.",
    "**Pick-sixes (not scored):** the league also docks 4 points for a pick-six thrown. nflverse's weekly stats file has no "
    "column for it, so it is the one league rule this tracker does not apply; in weeks 1-5 it accounted for the only 2 of 675 "
    "rostered player-weeks where the tracker's points differed from Yahoo's own.",
]
ROLE_SWAP_CAVEAT = ("**O.D.D.S. rows are per model, not per role** (decision 17, docs/tracker_handoff.md): from 2026 week 15 the "
                    "10-feature model is production and the 13-feature model the shadow. Each model's row adds up its own picks "
                    "across that change, and its label says which role it held in which weeks. The dart draws still copy each "
                    "run's production position mix, as pre-registered, so from week 15 they copy the 10-feature model's.")


def model_labels(con, runs):
    """MODEL_LABELS -- unless a run in `runs` (tr_runs rows) swapped the O.D.D.S. roles: then each O.D.D.S. row, which
    run_results keys by model (model_roles), is labelled with its model and the role it held in which weeks."""
    commits = model_roles.model_commits()
    held, any_swap = {key: {} for key in model_roles.ROLES}, False
    for r in runs:
        sw = model_roles.run_swapped(con, r["run_id"], commits)
        any_swap = any_swap or sw
        for role in model_roles.ROLES:
            held[model_roles.model_key(role, sw)].setdefault(model_roles.ROLE_WORD[role], set()).add(r["week"])
    labels = dict(MODEL_LABELS)
    if any_swap:
        for key in model_roles.ROLES:
            parts = sorted(held[key].items(), key=lambda kv: min(kv[1]))
            labels[key] = (f"{odds_word(key, labels=None)} ("
                           + "; ".join(f"{role} {model_roles.weeks_phrase(w)}" for role, w in parts) + ")")
    return labels


def odds_word(key, labels):
    """How the plain-English lines name an O.D.D.S. model: 'O.D.D.S.' while the roles never swapped (labels unchanged),
    else 'O.D.D.S. 13-feature' / 'O.D.D.S. 10-feature'."""
    if labels is not None and all(labels[k] == MODEL_LABELS[k] for k in model_roles.ROLES):
        return "O.D.D.S."
    words = model_roles.feature_words()
    return f"O.D.D.S. {words.get(model_roles.model_commits().get(key), 'model')}"


def role_swap_caveat(labels):
    return [] if all(labels[k] == MODEL_LABELS[k] for k in model_roles.ROLES) else [ROLE_SWAP_CAVEAT]


def pick_set_name(scope, k):
    return f"{scope}_k{k}"


def pool_rule_notes(runs):
    """Footnotes for runs whose pool was not built under the current pool rule
    (Out/Doubtful players excluded per the official injury report)."""
    notes = []
    for run in runs:
        cfg = json.loads(run["run_config_json"] or "{}")
        label = f"week {run['week']} `{run['run_slot']}` run"
        source = (cfg.get("injury") or {}).get("source")
        if "pool_rule" not in cfg:
            notes.append(f"**Pool rule:** the {label} was logged before the Out/Doubtful pool rule existed. Players already "
                         f"ruled Out or Doubtful were still in its pool and could be picked -- by any model and by the "
                         f"dart draws -- so some of its picks could not score. Its numbers are left as logged.")
        elif source == "espn-fallback":
            notes.append(f"**Pool rule:** for the {label} the official injury report was unavailable, so Out/Doubtful "
                         f"players were excluded using ESPN's injury status instead.")
        elif source in ("unavailable", "skipped"):
            notes.append(f"**Pool rule:** for the {label} no injury designations were available, so the Out/Doubtful "
                         f"exclusion was NOT applied; players already ruled out may have been in its pool.")
    return notes


def no_game_notes(con, runs):
    """Footnotes for runs logged before players without a game that week were
    excluded (no `excluded_no_game` in run_config_json) whose pool actually
    held some. Counted from the ledger: the team stored with each pool row
    against that week's schedule."""
    notes = []
    for run in runs:
        if "excluded_no_game" in json.loads(run["run_config_json"] or "{}"):
            continue
        playing = {norm_team(t) for row in con.execute(
            "SELECT home_team, away_team FROM nfl_games WHERE season=? AND week=? AND is_playoffs=0",
            (run["season"], run["week"])) for t in row}
        pool = con.execute("SELECT player_id, team FROM tr_pool WHERE run_id=?", (run["run_id"],)).fetchall()
        idle = {r["player_id"]: r["team"] for r in pool if r["team"] not in playing}
        if not idle or not playing:
            continue
        top10 = {m: 0 for m in ("odds_prod", "odds_shadow", "heuristic", "last_week")}
        for r in con.execute("SELECT model_name, player_id FROM tr_predictions WHERE run_id=? AND pick_set='all_k10'", (run["run_id"],)):
            if r["player_id"] in idle and r["model_name"] in top10:
                top10[r["model_name"]] += 1
        notes.append(
            f"**Pool rule:** the week {run['week']} `{run['run_slot']}` run was logged before players whose team has no game "
            f"that week were excluded. {len(idle)} of its {len(pool)} pool players were on a bye "
            f"({', '.join(sorted(set(idle.values())))}) and could not score. Top-10 picks among them: O.D.D.S. {top10['odds_prod']}, "
            f"shadow {top10['odds_shadow']}, snap-share heuristic {top10['heuristic']}, last week's points {top10['last_week']}; "
            f"about {100 * len(idle) / len(pool):.0f}% of every dart draw. Its numbers are left as logged.")
    return notes


OFF_ROSTER_AUDIT = Path(__file__).resolve().parent / "off_roster_audit_20261015.json"
SCOPE_WORDS = {"all": "all", "u50": "under-50%"}


def off_roster_notes(runs, audit_path=OFF_ROSTER_AUDIT):
    """Footnotes for runs logged before pool rule v3 (no `excluded_off_roster`
    in run_config_json): how many of their pool players were not on an NFL
    roster, or on the exempt list, and where they sat in the tracked pick sets.
    Read from the committed audit file (built 2026-10-15 from the weekly roster
    file of that morning) rather than recomputed, so the footnote doesn't depend
    on a gitignored file -- and it says when that file is later than the run."""
    try:
        audit = json.loads(Path(audit_path).read_text(encoding="utf-8"))["runs"]
    except (OSError, ValueError, KeyError):
        audit = {}
    notes = []
    for run in runs:
        if "excluded_off_roster" in json.loads(run["run_config_json"] or "{}"):
            continue
        a = audit.get(run["run_id"])
        if not a or not (a["off_roster"] or a["exempt"]):
            continue
        n_off, exempt = len(a["off_roster"]), [v["name"] for v in a["exempt"].values()]
        by_model = {}
        for pk in a["picks"]:
            if pk["model"] == "dart":
                continue
            scope, k = pk["pick_set"].split("_k")
            by_model.setdefault(pk["model"], []).append(
                f"{SCOPE_WORDS.get(scope, scope)} top {k} #{pk['rank']} {pk['name']}" + (" (exempt)" if pk["exempt"] else ""))
        picks = "; ".join(f"{MODEL_LABELS[m]}: {', '.join(by_model[m]) if m in by_model else 'none'}"
                          for m in ("odds_prod", "odds_shadow", "heuristic", "last_week"))
        share = 100 * (n_off + len(exempt)) / a["pool_size"] if a["pool_size"] else 0
        note = (f"**Pool rule (not on an NFL roster):** the week {run['week']} `{run['run_slot']}` run was logged before players "
                f"not on an NFL roster were excluded. {n_off} of its {a['pool_size']} pool players were released, retired or "
                f"unsigned per nflverse's weekly roster"
                + (f", and {len(exempt)} more ({', '.join(exempt)}) {'was' if len(exempt) == 1 else 'were'} on the exempt list"
                   if exempt else "")
                + f"; none of them could score. Tracked picks among them -- {picks}. They were about {share:.0f}% of the pool, "
                f"so of every dart draw. Its numbers are left as logged.")
        if a["roster_file_later_than_run"]:
            note += (" Counted with the weekly roster file of 2026-10-15, which is later than the one this run used: a "
                     "release recorded after the run is counted here although the run could not have known it.")
        notes.append(note)
    return notes


SCORING_NOTES = Path(__file__).resolve().parent / "scoring_notes.json"


def scoring_notes(season, weeks, path=SCORING_NOTES):
    """Hand-written footnotes for scored weeks, from the committed tracker/scoring_notes.json, in week order. They ride
    alongside the numbers and never change one: e.g. a player Yahoo scores differently from nflverse's weekly stats in a
    way that would flip a hit (2026 week 8, a fumble lost after a lateral). A missing or unreadable file means none."""
    try:
        notes = json.loads(Path(path).read_text(encoding="utf-8"))["notes"]
    except (OSError, ValueError, KeyError):
        return []
    weeks = set(weeks)
    return [n["text"] for n in sorted(notes, key=lambda n: (n["week"], n.get("id", "")))
            if n.get("season") == season and n.get("week") in weeks]


def sleeper_pool_lines(con, runs, only_if_unknown=False):
    """One line per run saying how big its under-50% pool was and how many of
    those players had UNKNOWN ownership (no row in the roster-% snapshot the
    run used). From `sleeper_pool_rule` v2 on they are kept in the pool and
    counted here; the one earlier run dropped them, which is said instead."""
    lines = []
    for run in runs:
        if run["ownership_snapshot_id"] is None:
            continue
        n_pool, n_in, n_out = con.execute(
            "SELECT COALESCE(SUM(in_u50), 0), COALESCE(SUM(CASE WHEN in_u50=1 AND percent_owned IS NULL THEN 1 ELSE 0 END), 0), "
            "COALESCE(SUM(CASE WHEN in_u50=0 AND percent_owned IS NULL THEN 1 ELSE 0 END), 0) FROM tr_pool WHERE run_id=?",
            (run["run_id"],)).fetchone()
        label = f"week {run['week']} `{run['run_slot']}` run"
        if "sleeper_pool_rule" in json.loads(run["run_config_json"] or "{}"):
            if only_if_unknown and not n_in:
                continue
            lines.append(f"**Under-50% pool, {label}:** {n_pool} players, {n_in} of them with **ownership unknown** (no "
                         f"roster-% row for them in the snapshot used). Unknown is not treated as under 50% or as 0%: those "
                         f"players are kept in the pool and counted here rather than dropped.")
        else:
            if only_if_unknown and not n_out:
                continue
            lines.append(f"**Under-50% pool, {label}:** {n_pool} players. {n_out} pool player(s) with unknown ownership were "
                         f"left OUT of it -- the rule for this run only; later runs keep such players in, flagged.")
    return lines


STALE_NOTE_HOURS_DEFAULT = 12


def ownership_notes(con, runs):
    """Footnotes about the roster-% snapshot behind a run's under-50% pool: one
    that was not taken the same morning (older than the run's own
    ownership_stale_note_hours at log time)."""
    notes = []
    for run in runs:
        if run["ownership_snapshot_id"] is None:
            continue
        snap = con.execute("SELECT taken_at FROM tr_ownership_snapshots WHERE snapshot_id=?", (run["ownership_snapshot_id"],)).fetchone()
        if snap is None:
            continue
        cfg = json.loads(run["run_config_json"] or "{}")
        limit = (cfg.get("run") or {}).get("ownership_stale_note_hours", STALE_NOTE_HOURS_DEFAULT)
        age_h = (datetime.fromisoformat(run["run_timestamp"]) - datetime.fromisoformat(snap["taken_at"])).total_seconds() / 3600
        if age_h > limit:
            notes.append(f"**Roster-%:** the week {run['week']} `{run['run_slot']}` run used a roster-% snapshot that was "
                         f"{age_h:.0f} hours old when the run was logged (taken {snap['taken_at'][:16].replace('T', ' ')} UTC), "
                         f"not that morning's. Its under-50% pool reflects ownership as of then; players whose ownership "
                         f"crossed 50% in between are on the wrong side of the line.")
    return notes


def fmt_hits(h, n):
    if n is None or n == 0:
        return "-"
    h = 0.0 if h is None else h
    hs = f"{h:.0f}" if abs(h - round(h)) < 1e-9 else f"{h:.1f}"
    ns = f"{n:.0f}" if abs(n - round(n)) < 1e-9 else f"{n:.1f}"
    return f"{hs}/{ns} ({100 * h / n:.0f}%)"


def fmt_pct(p):
    return "-" if p is None else f"{p:.0f}%"


# ---- bootstrap ----

def bootstrap_ratio_ci(nums, dens, resamples, seed, level=0.95):
    """CI for sum(nums)/sum(dens) resampling weeks. -> (estimate, lo, hi)."""
    nums, dens = np.asarray(nums, float), np.asarray(dens, float)
    n = len(nums)
    if n == 0 or dens.sum() == 0:
        return None, None, None
    est = nums.sum() / dens.sum()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(resamples, n))
    d = dens[idx].sum(axis=1)
    r = np.where(d > 0, nums[idx].sum(axis=1) / np.where(d > 0, d, 1), np.nan)
    a = (1 - level) / 2
    return est, float(np.nanpercentile(r, 100 * a)), float(np.nanpercentile(r, 100 * (1 - a)))


def bootstrap_mean_ci(vals, resamples, seed, level=0.95):
    vals = np.asarray([v for v in vals if v is not None], float)
    if vals.size == 0:
        return None, None, None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, vals.size, size=(resamples, vals.size))
    m = vals[idx].mean(axis=1)
    a = (1 - level) / 2
    return float(vals.mean()), float(np.percentile(m, 100 * a)), float(np.percentile(m, 100 * (1 - a)))


def bootstrap_diff_ci(nums_a, dens_a, nums_b, dens_b, resamples, seed, level=0.95):
    """CI for rate_a - rate_b, resampling the SAME weeks for both (paired)."""
    na, da, nb, db = (np.asarray(x, float) for x in (nums_a, dens_a, nums_b, dens_b))
    n = len(na)
    if n == 0 or da.sum() == 0 or db.sum() == 0:
        return None, None, None
    est = na.sum() / da.sum() - nb.sum() / db.sum()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(resamples, n))
    d1, d2 = da[idx].sum(axis=1), db[idx].sum(axis=1)
    ok = (d1 > 0) & (d2 > 0)
    r = na[idx].sum(axis=1)[ok] / d1[ok] - nb[idx].sum(axis=1)[ok] / d2[ok]
    a = (1 - level) / 2
    return est, float(np.percentile(r, 100 * a)), float(np.percentile(r, 100 * (1 - a)))


# ---- data access ----

def latest_scoring_id(con, season, week):
    r = con.execute("SELECT MAX(scoring_id) FROM tr_scorings WHERE season=? AND week=?", (season, week)).fetchone()
    return r[0]


def scored_weeks(con, season):
    return [r[0] for r in con.execute("SELECT DISTINCT week FROM tr_scorings WHERE season=? ORDER BY week", (season,))]


def run_results(con, scoring_id, run_id):
    """(results, percentiles) of one run, keyed by MODEL: in a run that swapped the O.D.D.S. roles (decision 17) the
    odds_prod and odds_shadow rows trade keys, so a key is always the same model (model_roles)."""
    sw = model_roles.run_swapped(con, run_id)
    res = {}
    for r in con.execute("SELECT model_name, pick_set, n_picks, n_played, top24_hits, spike_hits, total_points, n_draws "
                         "FROM tr_run_results WHERE scoring_id=? AND run_id=?", (scoring_id, run_id)):
        res[(model_roles.model_key(r["model_name"], sw), r["pick_set"])] = dict(r)
    pct = {}
    for r in con.execute("SELECT model_name, pick_set, metric, percentile, dart_mean FROM tr_percentiles "
                         "WHERE scoring_id=? AND run_id=?", (scoring_id, run_id)):
        pct[(model_roles.model_key(r["model_name"], sw), r["pick_set"], r["metric"])] = r["percentile"]
    return res, pct


def _scoreboard_table(res, pct, scope, k, labels=MODEL_LABELS):
    ps = pick_set_name(scope, k)
    lines = ["| Model | Top-24 finish | Spike week | Points | Dart pctile (top-24) | Dart pctile (spike) |",
             "|---|---:|---:|---:|---:|---:|"]
    any_row = False
    for m in MODEL_ORDER:
        r = res.get((m, ps))
        if not r:
            continue
        any_row = True
        label = labels[m].replace("N", str(r["n_draws"])) if m == "dart" and r.get("n_draws") else labels[m]
        show_pct = m not in ("dart",)
        lines.append(f"| {label} | {fmt_hits(r['top24_hits'], r['n_picks'])} | {fmt_hits(r['spike_hits'], r['n_picks'])} "
                     f"| {r['total_points']:.1f} | "
                     f"{fmt_pct(pct.get((m, ps, 'top24_hits'))) if show_pct else '-'} | "
                     f"{fmt_pct(pct.get((m, ps, 'spike_hits'))) if show_pct else '-'} |")
    return lines if any_row else None


def _scoring_words(rules):
    """The league settings a scoring was made under, in words: the categories every definition has, plus the ones
    added in scoring version 2 when the definition has them."""
    words = "0.5 PPR, 5-pt passing TDs, 6-pt rushing/receiving TDs, -2 INT, -2 fumbles lost, +2 per 2-pt conversion"
    if rules.get("sack"):
        words += f", {rules['sack']:g} per sack taken"
    if rules.get("return_yd"):
        words += f", {rules['return_yd']:g} per return yard"
    if rules.get("return_td") or rules.get("fumble_recovery_td"):
        words += ", 6-pt return and fumble-return TDs"
    return words


def _hit_defs_block(cfg_json):
    h = cfg_json["hit"]
    return [
        f"**How a pick is scored** (league settings: {_scoring_words(cfg_json.get('scoring') or {})}):",
        f"- **Top-24 finish** -- the player finishes top-{h['top_n_per_position']} at his position that week "
        "(\"does it help me win\").",
        f"- **Spike week** -- the player scores at least {h['spike']['multiplier']}x his trailing "
        f"{h['spike']['baseline_games']}-game average and at least {h['spike']['min_points']:.0f} points "
        "(\"does O.D.D.S. beat chance at its own job\").",
        "- **Dart percentile** -- where the model's result falls among N random draws from the same pool with the "
        "same position mix (\"beat 85% of dart throws\"). 50% is chance; ties count half.",
    ]


def stats_warning(stats_notes):
    """Lines for the top of a report whose numbers were scored from stats that have since been corrected."""
    if not stats_notes:
        return []
    return [f"> **Warning -- stats corrected after scoring.** {n}" for n in stats_notes] + [""]


def build_weekly_report(con, season, week, stats_notes=None):
    sid = latest_scoring_id(con, season, week)
    if sid is None:
        return None
    sc = con.execute("SELECT * FROM tr_scorings WHERE scoring_id=?", (sid,)).fetchone()
    cfg_json = json.loads(sc["hit_config_json"])
    runs = con.execute("SELECT * FROM tr_runs WHERE season=? AND week=? ORDER BY run_timestamp", (season, week)).fetchall()
    ks = sorted({int(r[0].split("_k")[1]) for r in con.execute(
        "SELECT DISTINCT pick_set FROM tr_run_results WHERE scoring_id=?", (sid,))})
    labels = model_labels(con, runs)
    out = [f"# O.D.D.S. vs the baselines -- {season} Week {week}", "",
           f"_Scored {sc['scored_at'][:16].replace('T', ' ')} UTC; hit definition `{sc['hit_config_hash'][:10]}`._", "",
           f"_Week {week}'s breakout-trend windows (observation only) resolve after week {week + 3} at the latest (role growth "
           f"after week {week + 2}); they appear in the season summary, never in this scoreboard._", ""]
    out += stats_warning(stats_notes)
    out += _hit_defs_block(cfg_json) + [""]
    for scope in ("all", "u50"):
        out += [f"## {SCOPE_TITLES[scope]}", ""]
        wrote = False
        for run in runs:
            res, pct = run_results(con, sc["scoring_id"], run["run_id"])
            for k in ks:
                tbl = _scoreboard_table(res, pct, scope, k, labels)
                if tbl is None:
                    continue
                if not wrote and scope == "u50":
                    out += [f"_Pool restricted to players under {cfg_json['crowd_hit']['owned_pct_threshold']}% owned "
                            f"at the time of the run; every model re-picks from that smaller pool._", ""]
                    out += [f"- {line}" for line in sleeper_pool_lines(con, runs)] + [""]
                wrote = True
                out += [f"### Top {k} -- {run['run_slot']} run ({run['run_timestamp'][:16].replace('T', ' ')} UTC)", ""] + tbl + [""]
        if not wrote:
            out += ["_No results for this section (no roster-% was available when the run was logged)._", ""]
    out += ["## Caveats", ""] + [f"- {c}" for c in KNOWN_CAVEATS + role_swap_caveat(labels) + pool_rule_notes(runs) + no_game_notes(con, runs)
                                 + off_roster_notes(runs) + ownership_notes(con, runs) + scoring_notes(season, [week])] + [""]
    return "\n".join(out)


def _week_run(con, season, week):
    r = con.execute("SELECT run_id FROM tr_runs WHERE season=? AND week=? ORDER BY CASE run_slot WHEN 'thu' THEN 0 ELSE 1 END LIMIT 1",
                    (season, week)).fetchone()
    return r[0] if r else None


def _slot_run(con, season, week, slot):
    r = con.execute("SELECT run_id FROM tr_runs WHERE season=? AND week=? AND run_slot=?", (season, week, slot)).fetchone()
    return r[0] if r else None


def _season_tables(per_week, weeks, ks, B, seed, level="##", suffix="", labels=MODEL_LABELS):
    """The season-to-date tables for ONE choice of run per week. per_week:
    {week: (results, percentiles)} as run_results gives them. -> (lines,
    notes); a note is (scope, k, metric name, number of weeks, O.D.D.S.-minus-
    dart estimate with its interval, model key). `level` is the heading level of
    a scope, `suffix` is appended to its title. Notes cover the 13-feature model
    (odds_prod), and the 10-feature model too once the roles have swapped."""
    out, notes = [], []
    for scope in ("all", "u50"):
        out += [f"{level} {SCOPE_TITLES[scope]}{suffix}", ""]
        for k in ks:
            ps = pick_set_name(scope, k)
            wk = [w for w in weeks if ("odds_prod", ps) in per_week[w][0]]
            if not wk:
                continue
            out += [f"{level}# Top {k} ({len(wk)} week(s))", "",
                    "| Model | Top-24 rate (95% CI) | Spike rate (95% CI) | Mean dart pctile, top-24 (95% CI) | Mean dart pctile, spike (95% CI) |",
                    "|---|---|---|---|---|"]
            series = {}
            for m in MODEL_ORDER:
                rows = [per_week[w][0].get((m, ps)) for w in wk]
                if not all(rows):
                    continue
                nums_t = [r["top24_hits"] or 0 for r in rows]
                nums_s = [r["spike_hits"] or 0 for r in rows]
                dens = [r["n_picks"] for r in rows]
                series[m] = (nums_t, nums_s, dens)
                et = bootstrap_ratio_ci(nums_t, dens, B, seed)
                es = bootstrap_ratio_ci(nums_s, dens, B, seed + 1)

                def ci(e):
                    if e[0] is None:
                        return "-"
                    if len(wk) < MIN_WEEKS_FOR_CI:
                        return f"{100 * e[0]:.1f}% (CI needs {MIN_WEEKS_FOR_CI}+ weeks)"
                    return f"{100 * e[0]:.1f}% ({100 * e[1]:.1f}-{100 * e[2]:.1f})"

                def pci(metric):
                    if m == "dart":
                        return "-"
                    vals = [per_week[w][1].get((m, ps, metric)) for w in wk]
                    e = bootstrap_mean_ci(vals, B, seed + 2)
                    if e[0] is None:
                        return "-"
                    if len(wk) < MIN_WEEKS_FOR_CI:
                        return f"{e[0]:.0f}% (CI needs {MIN_WEEKS_FOR_CI}+ weeks)"
                    return f"{e[0]:.0f}% ({e[1]:.0f}-{e[2]:.0f})"

                out.append(f"| {labels[m].replace('N ', '')} | {ci(et)} | {ci(es)} | {pci('top24_hits')} | {pci('spike_hits')} |")
            out.append("")
            swapped = role_swap_caveat(labels) != []
            for key in (model_roles.ROLES if swapped else ("odds_prod",)):
                if key in series and "dart" in series:
                    for idx, name in ((0, "top-24 finish"), (1, "spike week")):
                        e = bootstrap_diff_ci(series[key][idx], series[key][2], series["dart"][idx],
                                              series["dart"][2], B, seed + 3 + idx)
                        notes.append((scope, k, name, len(wk), e, key))
    return out, notes


def _fmt_count(x):
    return f"{x:.0f}" if abs(x - round(x)) < 1e-9 else f"{x:.1f}"


def thu_vs_sun_lines(thu, sun, labels=MODEL_LABELS):
    """The "Thu vs Sun" lines: for each model, its top-10 spike hits among all
    eligible players summed over the weeks that have BOTH a thu and a sun run,
    and the difference (Sunday minus Thursday). thu / sun: {week: results} for
    exactly those weeks."""
    ps = pick_set_name("all", HEADLINE_K)
    weeks = sorted(w for w in thu if w in sun and ("odds_prod", ps) in thu[w] and ("odds_prod", ps) in sun[w])
    title = ["### Thu vs Sun: the value of Friday/Saturday information", ""]
    if not weeks:
        return title + ["_No scored week has both a `thu` and a `sun` run yet, so there is nothing to compare._", ""]
    out = title + [
        f"_Top-{HEADLINE_K} spike hits among all eligible players, season to date, over the {len(weeks)} week(s) that have both a "
        f"`thu` and a `sun` run ({', '.join(str(w) for w in weeks)}). The difference is Sunday minus Thursday: what waiting for "
        f"Friday's and Saturday's news was worth. The two runs also draw from different pools -- the `sun` pool has no Thursday or "
        f"early-game players -- and the dart line shows how much of a difference the pool alone makes._", ""]
    for m in MODEL_ORDER:
        rows = [(thu[w].get((m, ps)), sun[w].get((m, ps))) for w in weeks]
        if not all(a and b for a, b in rows):
            continue
        t, s_ = sum(a["spike_hits"] or 0 for a, _ in rows), sum(b["spike_hits"] or 0 for _, b in rows)
        nt, ns = sum(a["n_picks"] for a, _ in rows), sum(b["n_picks"] for _, b in rows)
        diff = s_ - t
        shown = "0" if abs(diff) < 1e-9 else f"{diff:+.0f}" if abs(diff - round(diff)) < 1e-9 else f"{diff:+.1f}"
        out.append(f"- {labels[m].replace('N ', '')}: thu {_fmt_count(t)}/{_fmt_count(nt)}, sun {_fmt_count(s_)}/{_fmt_count(ns)} "
                   f"-- **{shown}**")
    return out + [""]


def build_season_report(con, season, report_cfg, stats_notes=None, trend=None):
    weeks = scored_weeks(con, season)
    if not weeks:
        return None
    B, seed, min_weeks = report_cfg["bootstrap_resamples"], report_cfg["bootstrap_seed"], report_cfg["min_weeks_to_call"]
    per_week = {}  # week -> (res, pct) of the week's first snapshot: the official record
    sun_week, thu_res, sun_res = {}, {}, {}   # the same for each week's sun run; results of weeks that have both slots
    hashes = set()
    used_runs, sun_runs = [], []
    for w in weeks:
        sid = latest_scoring_id(con, season, w)
        hashes.add(con.execute("SELECT hit_config_hash FROM tr_scorings WHERE scoring_id=?", (sid,)).fetchone()[0])
        rid = _week_run(con, season, w)
        per_week[w] = run_results(con, sid, rid)
        used_runs.append(con.execute("SELECT * FROM tr_runs WHERE run_id=?", (rid,)).fetchone())
        thu_id, sun_id = _slot_run(con, season, w, "thu"), _slot_run(con, season, w, "sun")
        if sun_id is not None:
            sun_week[w] = run_results(con, sid, sun_id)
            sun_runs.append(con.execute("SELECT * FROM tr_runs WHERE run_id=?", (sun_id,)).fetchone())
            if thu_id is not None:
                thu_res[w], sun_res[w] = run_results(con, sid, thu_id)[0], sun_week[w][0]
    ks = sorted({int(ps.split("_k")[1]) for (res, _p) in list(per_week.values()) + list(sun_week.values()) for (_m, ps) in res})
    out = [f"# O.D.D.S. vs the baselines -- {season} season to date", "",
           f"_{len(weeks)} scored week(s): {', '.join(str(w) for w in weeks)}. One run per week (the first snapshot)._", "",
           "_The tables that follow are the official season record: "
           + ", ".join(f"week {r['week']} `{r['run_slot']}`" for r in used_runs)
           + ". The same numbers from each week's Sunday run are further down, for observation only._", ""]
    out += stats_warning(stats_notes)
    if len(hashes) > 1:
        out += [f"> **Warning:** these weeks were scored under {len(hashes)} different hit definitions "
                f"({', '.join(h[:8] for h in sorted(hashes))}); cumulative numbers mix definitions.", ""]

    labels = model_labels(con, used_runs)
    tables, notes = _season_tables(per_week, weeks, ks, B, seed, labels=labels)
    out += tables
    out += ["## Plain-English read", ""]
    if not notes:
        out += ["Nothing to compare yet."]
    else:
        n_weeks = len(weeks)
        if n_weeks < min_weeks:
            intervals = ("no confidence intervals are shown yet -- they need at least "
                         f"{MIN_WEEKS_FOR_CI} weeks, one data point per week" if n_weeks < MIN_WEEKS_FOR_CI else
                         f"the confidence intervals above are wide because they're built from {n_weeks} data point(s) (one per week)")
            out += [f"**Too early to call a winner.** Only {n_weeks} scored week(s) so far, and {intervals}. "
                    f"Read every number as a first look, not a verdict; we'd want at least {min_weeks} weeks before "
                    "saying whether O.D.D.S. is better than chance."]
        for scope, k, name, n, (est, lo, hi), key in notes:
            if est is None:
                continue
            head = f"- {SCOPE_TITLES[scope]}, top {k}, {name}: {odds_word(key, labels)} minus dart = {100 * est:+.1f} points"
            if n < MIN_WEEKS_FOR_CI:   # an interval over one or two weeks is a resample of one or two numbers: print neither it nor a verdict
                out.append(f"{head} over {n} week(s) (no interval or verdict until {MIN_WEEKS_FOR_CI}+ weeks).")
                continue
            verdict = ("ahead of chance" if lo > 0 else "behind chance" if hi < 0 else "not distinguishable from chance")
            out.append(f"{head} (95% CI {100 * lo:+.1f} to {100 * hi:+.1f}) over {n} week(s) -- {verdict}"
                       + (" (but see the small-sample note)." if n_weeks < min_weeks else "."))

    # the same numbers from each week's Sunday run: always printed, never the record
    left_out = [w for w in weeks if w not in sun_week]
    out += ["", SUNDAY_TITLE, "",
            "_Not the official record. The season record above takes each week's first snapshot (the `thu` run when the week has "
            "one). This section recomputes the same season-to-date numbers from each week's `sun` run instead"
            + (f" -- {len(sun_week)} week(s): {', '.join(str(w) for w in sorted(sun_week))}" if sun_week else "")
            + (f"; no `sun` run, left out: {', '.join(str(w) for w in left_out)}" if left_out and sun_week else "")
            + ". It is printed every week, whichever of the two looks better._", ""]
    if sun_week:
        out += _season_tables(sun_week, sorted(sun_week), ks, B, seed, level="###", suffix=" -- Sunday runs",
                              labels=model_labels(con, sun_runs))[0]
    else:
        out += ["_No scored week has a `sun` run yet._", ""]
    out += thu_vs_sun_lines(thu_res, sun_res, model_labels(con, [r for r in used_runs if r["week"] in thu_res]))

    crowd = build_trend_section(con, season, *trend, runs=used_runs) if trend else build_crowd_section(con, season)
    noted = used_runs + [r for r in sun_runs if r["run_id"] not in {u["run_id"] for u in used_runs}]
    out += crowd + ["", "## Caveats", ""] + [f"- {c}" for c in KNOWN_CAVEATS + role_swap_caveat(model_labels(con, noted))
                                                    + pool_rule_notes(noted) + no_game_notes(con, noted)
                                                    + off_roster_notes(noted) + ownership_notes(con, noted)
                                                    + sleeper_pool_lines(con, noted, only_if_unknown=True)
                                                    + scoring_notes(season, {r["week"] for r in noted})] + [""]
    return "\n".join(out)


TREND_TITLE = "## Observation only: breakout trends"
TREND_METRICS = (
    ("payoff", "Multi-week payoff (weeks W..W+3 vs his trailing baseline)", "Sustained breakouts", "Mean lift (pts/game)", 1.0),
    ("snap_growth", "Role growth: snap share (W..W+2 vs W-3..W-1)", "Role-growth hits", "Mean change (pct pts)", 100.0),
    ("target_growth", "Role growth: target share (W..W+2 vs W-3..W-1, RB/WR/TE)", "Role-growth hits", "Mean change (pct pts)", 100.0),
    ("crowd", "Crowd: ownership crosses 50% within 14 days (ESPN)", "Crowd hits", None, None),
    ("league_add", "League add: added by a team in my league within 14 days", "Added", None, None),
)
BLOCK_WEEKS = {"payoff": 4, "snap_growth": 3, "target_growth": 3, "crowd": 2, "league_add": 2}


def fmt_rate(r):
    return "-" if r is None else f"{100 * r:.0f}%"


def build_trend_section(con, season, cfg, pending_rows, runs=None):
    """The breakout-trend observations (trends.py), after the Sunday section: never part of the official record."""
    import trends
    t = cfg["trend"]
    out = ["", TREND_TITLE, "",
           f"_Observation only, pre-registered {t['pre_registered']} -- NOT part of the official record above. Definitions hash "
           f"`{trends.trend_hash(cfg)[:10]}`. One run per week (the first snapshot). A player picked by the same model in consecutive "
           f"weeks counts once (dart: per draw). Dart = the same 1000 draws as the scoring; the percentile is where the model's rate "
           f"falls among them. No interval until {t['intervals']['min_weeks']} weeks have resolved; then a moving-block bootstrap "
           f"(block = the window length), because consecutive windows overlap. League adds are counts and rates only._", ""]
    for metric, title, hit_label, value_label, scale in TREND_METRICS:
        try:
            table, weeks = trends.season_table(con, season, metric, cfg)
        except Exception:  # noqa: BLE001 -- the table doesn't exist yet
            table, weeks = {}, []
        waiting = [f"week {w} `{s}` ({why})" for w, s, m, why in pending_rows if m == metric]
        out += [f"### {title}", ""]
        out.append(f"_Resolved: {', '.join(f'week {w}' for w in weeks) if weeks else 'none yet'}. "
                   f"Pending: {'; '.join(waiting) if waiting else 'none'}._")
        out.append("")
        if not table:
            continue
        labels = model_labels(con, [r for r in runs if r["week"] in weeks]) if runs else MODEL_LABELS
        ci = len(weeks) >= t["intervals"]["min_weeks"]
        head = ["Model", "Pick set", "Picks evaluated", hit_label, "Rate"] + ([value_label] if value_label else []) + ["Dart rate", "Dart percentile"] + (["95% interval"] if ci else [])
        out += ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * 2 + ["---:"] * (len(head) - 2)) + "|"]
        for (model, ps), a in sorted(table.items(), key=lambda kv: (kv[0][1], MODEL_ORDER.index(kv[0][0]) if kv[0][0] in MODEL_ORDER else 9)):
            cells = [labels.get(model, model), ps, str(a["n"]), str(a["hits"]), fmt_rate(a["rate"])]
            if value_label:
                cells.append("-" if a["mean_value"] is None else f"{a['mean_value'] * scale:+.2f}")
            cells += [fmt_rate(a["dart_mean_rate"]),
                      "-" if a["percentile"] is None else f"{a['percentile']:.0f}"]
            if ci:
                iv = trends.moving_block_ci(a["per_week"], BLOCK_WEEKS[metric])
                cells.append("-" if iv is None else f"{fmt_rate(iv[0])}-{fmt_rate(iv[1])}")
            out.append("| " + " | ".join(cells) + " |")
        out.append("")
    out += ["_The original crowd-hit table (every run, one stored dart draw) is still computed into `tr_crowd_results`; this "
            "section replaces it in the summary._"]
    return out


def build_crowd_section(con, season):
    rows = con.execute(
        "SELECT c.model_name, c.pick_set, COUNT(*) AS n_total, "
        "SUM(CASE WHEN c.crowd_hit IS NOT NULL THEN 1 ELSE 0 END) AS n_eval, SUM(COALESCE(c.crowd_hit, 0)) AS hits "
        "FROM tr_crowd_results c JOIN tr_runs r ON r.run_id = c.run_id WHERE r.season=? GROUP BY c.model_name, c.pick_set",
        (season,)).fetchall()
    out = ["## Crowd hits (secondary metric)", ""]
    if not rows:
        out += ["_No picks have a closed 2-week window yet. A crowd hit = a pick that started at or under 50% owned and "
                "rose above 50% (ESPN percentOwned) within 14 days. Picks already over 50% can't qualify and are excluded._"]
        return out
    out += ["| Model | Pick set | Picks evaluated | Crowd hits | Rate |", "|---|---|---:|---:|---:|"]
    for r in sorted(rows, key=lambda r: (r["pick_set"], MODEL_ORDER.index(r["model_name"]) if r["model_name"] in MODEL_ORDER else 9)):
        rate = f"{100 * r['hits'] / r['n_eval']:.0f}%" if r["n_eval"] else "-"
        out.append(f"| {MODEL_LABELS.get(r['model_name'], r['model_name'])} | {r['pick_set']} | {r['n_eval']} | {r['hits']} | {rate} |")
    out += ["", "_Excluded from any backtest: roster-% history only exists from the day collection started._"]
    return out
