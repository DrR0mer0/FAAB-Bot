#!/usr/bin/env python3
"""Score a committed prediction file against what actually happened.

Given a completed (season, week), loads the committed prediction record
from predictions/<season>_week<NN>.json -- never regenerated, since
score_week.py run again later would see different roster/DB state -- and
scores it against labels_player_week AS THE PIPELINE COMPUTED IT
(fantasy_points_half, spike_flag). Hit/miss is always read directly from
spike_flag, never recomputed here, since a spike is defined relative to
each player's own trailing baseline and generate_labels_and_breakouts.py
is the single source of truth for that. The trailing baseline and spike
threshold shown in the report ARE recomputed here (they aren't persisted
anywhere), mirroring generate_labels_and_breakouts.py's own gap-aware
windowing logic exactly, for display purposes only.

Reports both the original pooled precision@10/@25 (from the committed
top-N list, unchanged so already-logged weeks stay comparable) and
per-position precision@10 (from the full scored_pool, via
evaluation/metrics.py -- the same shared logic the feature-group
hypothesis tests use), since a pooled metric can be dominated by whichever
position the model happens to rank highest that week.

If a matching shadow file (predictions/<season>_week<NN>_shadow.json,
written by score_week.py's shadow scoring) exists alongside the production
one, it's verified the same way and reported side by side -- production
and shadow are scored against the exact same actual outcomes, so this is a
direct head-to-head. Both get recorded in verification_log.json (shadow
under a "shadow" key on the same week entry) so the head-to-head
accumulates week over week; a week with no shadow file just has no
"shadow" key, same as every week logged before shadow scoring existed.

Fails fast if the labels pipeline hasn't been run for this week yet --
verification against raw points would silently ignore each player's own
baseline, which is exactly the thing a "spike" is defined relative to.

SNAPSHOTS: score_week.py's kickoff guard means a week can now have more
than one committed prediction file -- the first (bare, unsuffixed) run,
plus a later same-week run under a snapshot-labeled name, e.g.
2026_week04_sunday.json, generated after the kickoff guard has excluded
whoever's already played. This script is deliberately UNCHANGED here: it
only ever reads the bare `predictions/<season>_week<NN>.json` (and its
`_shadow` pair), so the first snapshot remains the sole authoritative
record for verification_log.json and the production/shadow head-to-head,
exactly as before snapshots existed. Comparing a later snapshot against
the first one directly (outside this script) needs restricting to their
shared population first -- the later snapshot's stable/scored_pool
excludes anyone the kickoff guard already carried forward, so a naive
diff would misread "excluded, not re-scored" as "model disagreement."
"""
import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

# Windows' default console codepage (cp1252) can't encode the checkmark/cross
# status marks printed below; without this, the script dies partway through
# the per-player table -- before the log and markdown report are written.
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

from metrics import POSITIONS, pooled_report, per_position_report

# Mirrors model/score_week.py's ROSTERABLE_POSITIONS: the only positions live
# scoring ranks. The pooled base rate the pooled lift is measured against is
# taken over these positions only (see main()).
ROSTERABLE_POSITIONS = set(POSITIONS)

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(REPO_ROOT / "tracker"))
import model_roles  # noqa: E402 -- which commit is which O.D.D.S. model (decision 17's swap)


def _model_entries(week_entry):
    """[(role, entry)] of one verification_log week: production, then shadow and candidate where present."""
    return [("production", week_entry)] + [(role, week_entry[role]) for role in ("shadow", "candidate") if role in week_entry]


def _commit(entry):
    return (entry.get("model") or {}).get("git_commit")


def model_tallies(weeks):
    """{git_commit: tally} over verification_log weeks, by MODEL whatever role it held: each model keeps its own record
    across a role change (the Group 1 promotion after week 2, decision 17's swap from 2026 week 15)."""
    out = {}
    for w in weeks:
        for role, e in _model_entries(w):
            a = out.setdefault(_commit(e), {"roles": {}, "h10": 0, "n10": 0, "h25": 0, "n25": 0})
            a["roles"].setdefault(role, []).append((w["season"], w["week"]))
            a["h10"] += e["precision_at_10"]["hits"]
            a["n10"] += e["precision_at_10"]["n"]
            a["h25"] += e["precision_at_25"]["hits"]
            a["n25"] += e["precision_at_25"]["n"]
    return out


def model_name(commit, roles, words=None):
    """'13-feature model (7f21e5c)', 'v3 candidate (312734a)', ..."""
    words = model_roles.feature_words() if words is None else words
    name = f"{words[commit]} model" if commit in words else "v3 candidate" if set(roles) == {"candidate"} else "model"
    return f"{name} ({(commit or 'unknown')[:7]})"


def roles_phrase(roles):
    """'production 2026 weeks 3-14; shadow 2026 weeks 15-17'."""
    parts = []
    for role, sw in sorted(roles.items(), key=lambda kv: min(kv[1])):
        for season in sorted({s for s, _ in sw}):
            parts.append(f"{role} {season} {model_roles.weeks_phrase([wk for s, wk in sw if s == season])}")
    return "; ".join(parts)


def _p(h, n):
    return f"{h}/{n}" + (f" = {h / n:.4f}" if n else "")


def cumulative_lines(weeks, words=None, commits=None):
    """(console lines, markdown lines) of the cumulative tallies, by model."""
    commits = model_roles.model_commits() if commits is None else commits
    first = [commits.get(r) for r in model_roles.ROLES]          # the 13-feature model, then the 10-feature model, then the rest

    def ordered(t):
        return sorted(t.items(), key=lambda kv: first.index(kv[0]) if kv[0] in first else len(first))
    tallies = model_tallies(weeks)
    con, md = [f"\n=== Cumulative by model across {len(weeks)} verified week(s): each model's own weeks, whatever its role ==="], []
    for c, a in ordered(tallies):
        name = model_name(c, a["roles"], words)
        con.append(f"  {name}, {roles_phrase(a['roles'])}: precision@10 {_p(a['h10'], a['n10'])}, precision@25 {_p(a['h25'], a['n25'])}")
        md.append(f"- Cumulative {name}, {roles_phrase(a['roles'])}: P@10 {_p(a['h10'], a['n10'])}, P@25 {_p(a['h25'], a['n25'])}")
    con.append("(a single week is far too noisy to read on its own -- watch these cumulative figures over time)")
    c13, c10 = commits.get("odds_prod"), commits.get("odds_shadow")
    both = [w for w in weeks if {c13, c10} <= {_commit(e) for _r, e in _model_entries(w)}]
    if both:
        h2h = model_tallies(both)
        n13, n10 = model_name(c13, h2h[c13]["roles"], words), model_name(c10, h2h[c10]["roles"], words)
        con += [f"\n=== Head-to-head, precision@10, {len(both)} week(s) with both the {n13} and the {n10} ===",
                f"  {n13}: {_p(h2h[c13]['h10'], h2h[c13]['n10'])}", f"  {n10}: {_p(h2h[c10]['h10'], h2h[c10]['n10'])}"]
        md.append(f"- Cumulative head-to-head (precision@10, {len(both)} week(s) with both): {n13} {_p(h2h[c13]['h10'], h2h[c13]['n10'])}, "
                  f"{n10} {_p(h2h[c10]['h10'], h2h[c10]['n10'])}")
    with_cand = [w for w in weeks if "candidate" in w]
    if with_cand:
        cand = model_tallies(with_cand)
        con.append(f"\n=== Cumulative precision@10 over the {len(with_cand)} week(s) with a CANDIDATE file ===")
        con += [f"  {model_name(c, a['roles'], words)}: {_p(a['h10'], a['n10'])}" for c, a in ordered(cand)]
        md.append(f"- Cumulative over the {len(with_cand)} week(s) with a candidate file (precision@10): "
                  + ", ".join(f"{model_name(c, a['roles'], words)} {_p(a['h10'], a['n10'])}" for c, a in ordered(cand)))
    return con, md


PREDICTIONS_DIR = REPO_ROOT / "predictions"
PER_POSITION_K = 10

# Must match generate_labels_and_breakouts.py exactly -- these are the rules
# a "spike" was actually labeled under, reproduced here only to show the
# threshold each player needed to clear, not to redetermine hit/miss.
SPIKE_MULTIPLIER = 1.5
SPIKE_MIN_POINTS = 10.0
MIN_PRIOR_GAMES = 3


def gap_after_for(loaded_seasons, target_season):
    combined = sorted(set(loaded_seasons) | {target_season})
    return {combined[i - 1] for i in range(1, len(combined)) if combined[i] - combined[i - 1] > 1}


def crosses_gap(prev_season, cur_season, gap_after):
    return any(prev_season <= g < cur_season for g in gap_after)


def trailing_baseline(con, player_id, season, week, loaded_seasons):
    """Recomputes the trailing-3-game fantasy_points_half baseline and the
    spike threshold it implies, for display only. Uses the same
    structural season-gap reset as the labels pipeline (never bridges a
    genuinely missing season)."""
    rows = con.execute(
        """SELECT season, week, fantasy_points_half FROM labels_player_week
           WHERE player_id=? AND (season < ? OR (season = ? AND week < ?))
           ORDER BY season, week""",
        (player_id, season, season, week),
    ).fetchall()

    gap_after = gap_after_for(loaded_seasons, season)
    window = []
    for (s, w, pts) in rows:
        if window and crosses_gap(window[-1][0], s, gap_after):
            window = []
        window.append((s, w, pts))
    if window and crosses_gap(window[-1][0], season, gap_after):
        window = []

    if len(window) < MIN_PRIOR_GAMES:
        return None, None

    last3 = window[-MIN_PRIOR_GAMES:]
    baseline = sum(p for (_, _, p) in last3) / MIN_PRIOR_GAMES
    threshold = max(SPIKE_MULTIPLIER * baseline, SPIKE_MIN_POINTS)
    return baseline, threshold


def resolve_status(label_row):
    """label_row is (fantasy_points_half, spike_flag) or None (no row at
    all for this player-week -- DNP). Returns (status, actual_pts, hit)."""
    if label_row is None:
        return "DNP", None, False
    actual_pts, spike_flag = label_row
    if spike_flag is None:
        return "NO_LABEL", actual_pts, False
    return ("HIT", actual_pts, True) if spike_flag == 1 else ("MISS", actual_pts, False)


def load_or_init_log(log_path):
    if log_path.exists():
        with open(log_path, encoding="utf-8") as f:
            return json.load(f)
    return {"weeks": []}


def fmt_metric(m, label, base_label="base rate"):
    """m: a dict from pooled_report/per_position_report's per-k or
    per-position entry -- {hits, n, precision, base_rate, lift, ...}."""
    if m["precision"] is None:
        return f"{label}: n/a (0 candidates)"
    lift_s = f"  ({m['lift']:.1f}x {base_label})" if m["lift"] else ""
    hits_s = f"{m['hits']}/{m['n']}" if m["hits"] is not None else f"n={m['n']}"
    return f"{label}: {hits_s} = {m['precision']:.4f}{lift_s}"


def verify_prediction_file(pred_path, labels_this_week, base_rate_df, base_rate_rosterable_df,
                           loaded_seasons, con, args):
    """Loads and scores ONE committed prediction file (production or
    shadow) against labels_this_week/base_rate_df. The pooled lift is also
    computed against base_rate_rosterable_df (QB/RB/WR/TE only, the
    population live scoring ranks). Returns a result dict,
    or None if pred_path doesn't exist (the caller decides whether that's
    fatal -- required for production, optional for shadow)."""
    if not pred_path.exists():
        return None
    with open(pred_path, encoding="utf-8") as f:
        predictions = json.load(f)

    rows_out = []
    for entry in predictions["top"]:
        pid = entry["player_id"]
        status, actual_pts, hit = resolve_status(labels_this_week.get(pid))
        baseline, threshold = trailing_baseline(con, pid, args.season, args.week, loaded_seasons)
        rows_out.append({
            "rank": entry["rank"], "player_id": pid, "name": entry["name"],
            "pos": entry["pos"], "team": entry["team"], "predicted_score": entry["score"],
            "actual_fantasy_points_half": actual_pts, "trailing_baseline": baseline,
            "spike_threshold": threshold, "status": status, "hit": hit,
        })
    top_df = pd.DataFrame([
        {"season": args.season, "week": args.week, "pos": r["pos"],
         "proba": r["predicted_score"], "spike_flag": 1 if r["hit"] else 0}
        for r in rows_out
    ])

    pool_rows = []
    for entry in predictions.get("scored_pool", []):
        pid = entry["player_id"]
        _status, _actual_pts, hit = resolve_status(labels_this_week.get(pid))
        pool_rows.append({
            "season": args.season, "week": args.week, "pos": entry["pos"],
            "proba": entry["score"], "spike_flag": 1 if hit else 0,
        })
    pool_df = pd.DataFrame(pool_rows)

    pooled = pooled_report(top_df, base_rate_df, ks=(10, 25), use_mean=False)
    pooled_rosterable = pooled_report(top_df, base_rate_rosterable_df, ks=(10, 25), use_mean=False)
    per_pos = per_position_report(pool_df, base_rate_df, k=PER_POSITION_K, positions=POSITIONS) if len(pool_df) else {
        p: {"k": PER_POSITION_K, "hits": 0, "n": 0, "precision": None, "base_rate": None,
            "n_eligible": 0, "n_spiked": 0, "lift": None}
        for p in POSITIONS
    }

    n_dnp = sum(1 for r in rows_out if r["status"] == "DNP")
    n_no_label = sum(1 for r in rows_out if r["status"] == "NO_LABEL")

    return {
        "pred_path": pred_path, "predictions": predictions, "rows_out": rows_out,
        "pooled": pooled, "pooled_rosterable": pooled_rosterable,
        "per_pos": per_pos, "n_dnp": n_dnp, "n_no_label": n_no_label,
        "has_scored_pool": bool(predictions.get("scored_pool")),
    }


def print_result(result, label):
    predictions = result["predictions"]
    model = predictions.get("model", {})
    print(f"\n--- {label}: {model.get('filename')} (git_commit={model.get('git_commit')}) ---")
    if not result["has_scored_pool"]:
        print("[WARN] no scored_pool in this prediction file -- per-position metrics will be empty "
              "(predates score_week.py writing scored_pool, or nothing was scored that week)")
    print(fmt_metric(result["pooled_rosterable"][10], "Precision@10 (pooled)", "QB/RB/WR/TE base rate"))
    print(fmt_metric(result["pooled_rosterable"][25], "Precision@25 (pooled)", "QB/RB/WR/TE base rate"))
    print(f"Of the top 25: {sum(1 for r in result['rows_out'] if r['status']=='HIT')} actually spiked")
    print(f"DNP (didn't play): {result['n_dnp']}; no label produced (ineligible despite playing): {result['n_no_label']} "
          f"-- both counted as non-hits in precision@k above, not silently dropped from the denominator")

    print(f"Per-position precision@{PER_POSITION_K} (base rate is each position's OWN rate -- not "
          f"comparable to the pooled figure or across positions):")
    for pos in POSITIONS:
        print("  " + fmt_metric(result["per_pos"][pos], pos))

    print(f"\n{'Rk':3} {'Name':22} {'Pos':4} {'Team':5} {'Pred':>6} {'Actual':>7} {'Baseline':>9} {'Threshold':>10} {'Status'}")
    print("-" * 90)
    for r in result["rows_out"]:
        actual_s = f"{r['actual_fantasy_points_half']:.1f}" if r["actual_fantasy_points_half"] is not None else "  --"
        base_s = f"{r['trailing_baseline']:.2f}" if r["trailing_baseline"] is not None else "  N/A"
        thr_s = f"{r['spike_threshold']:.2f}" if r["spike_threshold"] is not None else "  N/A"
        mark = {"HIT": "✓", "MISS": "✗", "DNP": "DNP", "NO_LABEL": "N/A"}[r["status"]]
        print(f"{r['rank']:3d} {r['name']:22.22} {r['pos']:4} {r['team']:5} {r['predicted_score']:6.4f} "
              f"{actual_s:>7} {base_s:>9} {thr_s:>10} {mark}")


def markdown_for_result(result, label):
    predictions = result["predictions"]
    model = predictions.get("model", {})
    pooled, per_pos = result["pooled"], result["per_pos"]
    lines = [
        f"## {label}: `{model.get('filename')}` (commit `{model.get('git_commit')}`)",
        "",
        f"- {fmt_metric(result['pooled_rosterable'][10], 'Precision@10 (pooled)', 'QB/RB/WR/TE base rate')}",
        f"- {fmt_metric(result['pooled_rosterable'][25], 'Precision@25 (pooled)', 'QB/RB/WR/TE base rate')}",
        f"- Of the top 25: {sum(1 for r in result['rows_out'] if r['status']=='HIT')} actually spiked",
        f"- DNP: {result['n_dnp']}, no label produced: {result['n_no_label']} -- both counted as non-hits above, not dropped from the denominator",
        "",
        f"*Per-position base rate is each position's own spike rate among all eligible players at that "
        f"position -- a different, position-specific denominator from the pooled base rate above. Not "
        f"directly comparable across positions or against the pooled figure; each row's lift is only "
        f"meaningful against that row's own base rate.*",
        "",
        "| Pos | Hits/N | Precision | Base rate | Lift |",
        "|---|---:|---:|---:|---:|",
    ]
    for pos in POSITIONS:
        m = per_pos[pos]
        if m["precision"] is None:
            lines.append(f"| {pos} | -- | n/a | -- | -- |")
        else:
            br_s = f"{m['base_rate']:.4f}" if m["base_rate"] is not None else "n/a"
            lift_s = f"{m['lift']:.1f}x" if m["lift"] else "n/a"
            lines.append(f"| {pos} | {m['hits']}/{m['n']} | {m['precision']:.4f} | {br_s} | {lift_s} |")
    lines += [
        "",
        "| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |",
        "|---:|---|---|---|---:|---:|---:|---:|:---:|",
    ]
    for r in result["rows_out"]:
        actual_s = f"{r['actual_fantasy_points_half']:.1f}" if r["actual_fantasy_points_half"] is not None else "--"
        base_s = f"{r['trailing_baseline']:.2f}" if r["trailing_baseline"] is not None else "N/A"
        thr_s = f"{r['spike_threshold']:.2f}" if r["spike_threshold"] is not None else "N/A"
        mark = {"HIT": "✓", "MISS": "✗", "DNP": "DNP", "NO_LABEL": "N/A"}[r["status"]]
        lines.append(
            f"| {r['rank']} | {r['name']} | {r['pos']} | {r['team']} | {r['predicted_score']:.4f} | "
            f"{actual_s} | {base_s} | {thr_s} | {mark} |"
        )
    return lines


def log_entry_for(result):
    pooled, per_pos = result["pooled"], result["per_pos"]
    return {
        "prediction_file": str(result["pred_path"].relative_to(REPO_ROOT)),
        "model": result["predictions"].get("model"),
        "precision_at_10": {"hits": pooled[10]["hits"], "n": pooled[10]["n"], "precision": pooled[10]["precision"]},
        "precision_at_25": {"hits": pooled[25]["hits"], "n": pooled[25]["n"], "precision": pooled[25]["precision"]},
        "per_position": {"k": PER_POSITION_K, **{pos: per_pos[pos] for pos in POSITIONS}},
        "n_dnp": result["n_dnp"], "n_no_label": result["n_no_label"],
        # Pooled precision as a multiple of the week's QB/RB/WR/TE base rate
        # (base_rate_rosterable on the week entry). See the metric_changes marker.
        "lift_rosterable": {
            "at_10": result["pooled_rosterable"][10]["lift"],
            "at_25": result["pooled_rosterable"][25]["lift"],
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(REPO_ROOT / "faab_history_core_v0_1.db"))
    ap.add_argument("--season", type=int, required=True)
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--predictions-dir", default=str(PREDICTIONS_DIR))
    ap.add_argument("--log", default=str(PREDICTIONS_DIR / "verification_log.json"))
    args = ap.parse_args()

    pred_path = Path(args.predictions_dir) / f"{args.season}_week{args.week:02d}.json"
    shadow_path = Path(args.predictions_dir) / f"{args.season}_week{args.week:02d}_shadow.json"
    # v3 candidate (third tracked model; start week in docs/starter_absent_asof_plan.md, section 4): verified the same way, against the same half12
    # labels as production and shadow so the comparison is like for like, and logged under its own "candidate" key.
    # It doesn't enter the decision-17 production/shadow head-to-head.
    candidate_path = Path(args.predictions_dir) / f"{args.season}_week{args.week:02d}_candidate.json"
    if not pred_path.exists():
        raise SystemExit(
            f"[ERROR] No committed prediction file at {pred_path}. "
            f"Nothing to verify -- run model/score_week.py --json-out for this week first, and commit it."
        )

    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row

    label_count = con.execute(
        "SELECT COUNT(*) FROM labels_player_week WHERE season=? AND week=?",
        (args.season, args.week),
    ).fetchone()[0]
    if label_count == 0:
        raise SystemExit(
            f"[ERROR] No labels_player_week rows for {args.season} week {args.week} -- "
            f"the labels pipeline hasn't been run for this week yet. Verification must score "
            f"against labels as the pipeline computes them (each player's own trailing baseline), "
            f"not raw fantasy points recomputed here. Run, in order, for all loaded seasons "
            f"including {args.season}:\n"
            f"  python data/load_nflverse_into_history_SAFE_v3.py --seasons {args.season}\n"
            f"  python model/generate_labels_and_breakouts.py --seasons <all loaded seasons incl. {args.season}>\n"
            f"then rerun this script."
        )

    loaded_seasons = [r[0] for r in con.execute("SELECT DISTINCT season FROM labels_player_week ORDER BY season")]

    # One label lookup for the whole week, reused across both prediction
    # files and their full scored pools (avoids per-player queries against
    # pools that can run into the hundreds).
    labels_this_week = {
        r["player_id"]: (r["fantasy_points_half"], r["spike_flag"])
        for r in con.execute(
            "SELECT player_id, fantasy_points_half, spike_flag FROM labels_player_week WHERE season=? AND week=?",
            (args.season, args.week),
        )
    }

    # Base-rate population: every eligible, labeled player that week,
    # regardless of whether either model actually scored them --
    # population-wide, and identical for production and shadow (the actual
    # world outcome doesn't depend on which model predicted it).
    base_rate_df = pd.DataFrame([
        {"season": args.season, "week": args.week, "pos": r["pos"], "proba": 0.0, "spike_flag": r["spike_flag"]}
        for r in con.execute(
            """SELECT s.pos, l.spike_flag FROM labels_player_week l
               JOIN player_week_stats s ON l.season=s.season AND l.week=s.week AND l.player_id=s.player_id
               WHERE l.season=? AND l.week=? AND l.spike_flag IS NOT NULL""",
            (args.season, args.week),
        )
    ])
    n_eligible_week = len(base_rate_df)
    n_spiked_week = int(base_rate_df["spike_flag"].sum()) if n_eligible_week else 0
    base_rate_val = (n_spiked_week / n_eligible_week) if n_eligible_week else None

    # The same population restricted to QB/RB/WR/TE -- the positions live
    # scoring ranks. About two thirds of eligible player-weeks are other
    # positions (defenders, linemen, kickers) that almost never spike, so
    # the all-positions rate above is roughly a third of the rate among
    # players the model can actually pick; pooled lift is measured against
    # this one. base_rate (all positions) stays in the log for continuity.
    base_rate_rosterable_df = (
        base_rate_df[base_rate_df["pos"].isin(ROSTERABLE_POSITIONS)] if n_eligible_week else base_rate_df
    )
    n_eligible_ros = len(base_rate_rosterable_df)
    n_spiked_ros = int(base_rate_rosterable_df["spike_flag"].sum()) if n_eligible_ros else 0
    base_rate_ros_val = (n_spiked_ros / n_eligible_ros) if n_eligible_ros else None

    prod_result = verify_prediction_file(pred_path, labels_this_week, base_rate_df, base_rate_rosterable_df,
                                         loaded_seasons, con, args)
    shadow_result = verify_prediction_file(shadow_path, labels_this_week, base_rate_df, base_rate_rosterable_df,
                                           loaded_seasons, con, args)
    candidate_result = verify_prediction_file(candidate_path, labels_this_week, base_rate_df, base_rate_rosterable_df,
                                              loaded_seasons, con, args)

    con.close()

    # ---- console report ----
    print(f"[INFO] production file: {pred_path}")
    print(f"[INFO] shadow file: {shadow_path}" + ("" if shadow_result else " (not found -- shadow verification skipped)"))
    print(f"\n=== Verification: {args.season} week {args.week} ===")
    print(f"Week base rate, QB/RB/WR/TE (shared by production and shadow -- same actual outcomes): "
          f"{n_spiked_ros}/{n_eligible_ros} eligible players spiked "
          f"({base_rate_ros_val:.4f})" if base_rate_ros_val is not None else "Week base rate (QB/RB/WR/TE): unavailable")
    print(f"Week base rate, all positions (logged as base_rate for continuity; not what pooled lift is "
          f"measured against): {n_spiked_week}/{n_eligible_week}"
          + (f" ({base_rate_val:.4f})" if base_rate_val is not None else ""))

    print_result(prod_result, "PRODUCTION")
    if shadow_result:
        print_result(shadow_result, "SHADOW")
    if candidate_result:
        print_result(candidate_result, "CANDIDATE")

    # ---- log ----
    log_path = Path(args.log)
    log = load_or_init_log(log_path)
    log["weeks"] = [w for w in log["weeks"] if not (w["season"] == args.season and w["week"] == args.week)]
    week_entry = {
        "season": args.season, "week": args.week,
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "base_rate": base_rate_val,
        "base_rate_rosterable": {
            "positions": sorted(ROSTERABLE_POSITIONS),
            "n_eligible": n_eligible_ros, "n_spiked": n_spiked_ros, "rate": base_rate_ros_val,
        },
        **log_entry_for(prod_result),
    }
    if shadow_result:
        week_entry["shadow"] = log_entry_for(shadow_result)
    if candidate_result:
        week_entry["candidate"] = log_entry_for(candidate_result)
    log["weeks"].append(week_entry)
    log["weeks"].sort(key=lambda w: (w["season"], w["week"]))
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)
    print(f"\n[SAVED] appended to {log_path}")

    cum_console, cum_md = cumulative_lines(log["weeks"])
    print("\n".join(cum_console))

    # ---- markdown report ----
    md_path = Path(args.predictions_dir) / f"{args.season}_week{args.week:02d}_verified.md"
    lines = [
        f"# Verification: {args.season} week {args.week}",
        "",
        f"- Week base rate, QB/RB/WR/TE (shared by production and shadow): {n_spiked_ros}/{n_eligible_ros} "
        f"eligible players spiked" + (f" ({base_rate_ros_val:.4f})" if base_rate_ros_val is not None else ""),
        f"- Week base rate, all positions (kept for continuity; pooled lift is measured against the "
        f"QB/RB/WR/TE rate above): {n_spiked_week}/{n_eligible_week}"
        + (f" ({base_rate_val:.4f})" if base_rate_val is not None else ""),
    ] + cum_md
    lines.append("")
    lines += markdown_for_result(prod_result, "PRODUCTION")
    if shadow_result:
        lines.append("")
        lines += markdown_for_result(shadow_result, "SHADOW")
    if candidate_result:
        lines.append("")
        lines += markdown_for_result(candidate_result, "CANDIDATE")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[SAVED] markdown report written to {md_path}")


if __name__ == "__main__":
    main()
