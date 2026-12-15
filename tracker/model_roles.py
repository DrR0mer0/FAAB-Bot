"""Which model held each O.D.D.S. role in a run -- so a model's record stays its own across decision 17's swap.

The tracker logs O.D.D.S. under two ROLE names, `odds_prod` and `odds_shadow`, with the model that played each role
as `model_version` (the prediction JSON's `model.git_commit`). Through 2026 week 14 the 13-feature model was production
and the 10-feature model the shadow; from week 15 (decision 17, docs/tracker_handoff.md) they swap. Anything that adds
up a role across weeks would then mix two models, so the reports and the trend tables re-key each run's rows by MODEL:
the key `odds_prod` always means the 13-feature model and `odds_shadow` the 10-feature model -- the role each held
through week 14 -- which leaves every pre-swap table exactly as it was. `verify_week.py` groups by git_commit instead.

Only the two role models' sidecars are read: a git_commit is not unique across all sidecars (262a04f is also a
rejected 11-feature candidate's).
"""
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ROLES = ("odds_prod", "odds_shadow")
# the model each role name stands for as a model key: the role it held through 2026 week 14
ROLE_SIDECARS = {"odds_prod": "odds_xgb_model_production.meta.json",
                 "odds_shadow": "odds_xgb_model_production_10feature.meta.json"}
ROLE_WORD = {"odds_prod": "production", "odds_shadow": "shadow"}


def _sidecar(role, root=None):
    try:
        return json.loads((Path(root or REPO_ROOT) / ROLE_SIDECARS[role]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def model_commits(root=None):
    """{model key: git_commit} -- odds_prod: the 13-feature model's commit, odds_shadow: the 10-feature model's."""
    return {role: _sidecar(role, root).get("git_commit") for role in ROLES}


def feature_words(root=None):
    """{git_commit: 'N-feature'} for the two role models."""
    out = {}
    for role in ROLES:
        meta = _sidecar(role, root)
        if meta.get("git_commit") and meta.get("feature_cols"):
            out[meta["git_commit"]] = f"{len(meta['feature_cols'])}-feature"
    return out


def swapped(prod_version, commits=None):
    """True when the production role ran the model whose key is odds_shadow (the 10-feature model)."""
    commits = model_commits() if commits is None else commits
    return bool(prod_version) and prod_version == commits.get("odds_shadow") and prod_version != commits.get("odds_prod")


def run_swapped(con, run_id, commits=None):
    r = con.execute("SELECT model_version FROM tr_predictions WHERE run_id=? AND model_name='odds_prod' LIMIT 1", (run_id,)).fetchone()
    return swapped(r[0] if r else None, commits)


def model_key(name, is_swapped):
    """The model key for a role name in a run: the other role's name when the run is swapped; anything else as is."""
    if is_swapped and name in ROLES:
        return ROLES[1 - ROLES.index(name)]
    return name


def week_ranges(weeks):
    """[16, 4, 5, 6, 8, 15, 17] -> '4-6, 8, 15-17'."""
    weeks, parts, start = sorted(set(weeks)), [], None
    for i, w in enumerate(weeks):
        start = w if start is None else start
        if i + 1 == len(weeks) or weeks[i + 1] != w + 1:
            parts.append(f"{start}" if start == w else f"{start}-{w}")
            start = None
    return ", ".join(parts)


def weeks_phrase(weeks):
    weeks = sorted(set(weeks))
    return f"week{'s' if len(weeks) > 1 else ''} {week_ranges(weeks)}"
