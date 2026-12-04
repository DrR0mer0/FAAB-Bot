# ODDS.2027 roadmap (running document)

**Status:** planning only. Nothing in this file is pre-registered. Each workstream gets its own pre-registration doc (rules fixed before anything runs, as with `docs/starter_absent_asof_plan.md`) before any code trains or evaluates. Update this file in the same PR as any work it describes, and add a line to the change log at the bottom.

## 0. Naming

- **v3** already means one thing in this repo: the `starter_absent_proxy` leak-fix candidate (`docs/starter_absent_asof_plan.md`, `model/train_candidate_v3.py`, `odds_xgb_model_candidate_v3.joblib`). Done 2026-11-17, tracked live as `candidate` from 2026 week 11 `thu`. Leave that name alone.
- **ODDS.2027** is the next-generation O.D.D.S. and everything built around it in the 2027 offseason: the retrain, the new target, the opportunity/efficiency split, the league scoring layer and the Trust metric. Use `ODDS.2027` in docs and `odds_2027` in code, file names and tracker `model_name` values.

## 1. Where things stand (2026-11-30)

Sources: `CLAUDE.md` (Project, Known model limitations, Backlog), `docs/starter_absent_asof_plan.md`, `tracker/reports/2026_season_summary.md`, and a read-only query of a copy of `faab_history_core_v0_1.db` taken 2026-11-30 (stats loaded through week 11).

- **Production** is the 13-feature model, trained 2010–2025. It has had no genuine held-out test of its own.
- **Shadow** is the 10-feature model. Its 2025 held-out result is the last honest number on record: precision@10 ≈ 28% against a 12.7% QB/RB/WR/TE base rate.
- **Candidate (v3)** is the `removed` arm (12 features, no proxy), trained 2010–2025 and tracked from week 11.
- **Weeks 15–17** production is decided between production and shadow by decision 17 (`docs/tracker_handoff.md`). The candidate isn't part of that decision.
- **Scores are not probabilities.** Production's top 25 ran about 2x high on weeks 4–5. The v3 candidate ran 0.88 predicted against 0.27 realized at the top 25 on 2024. The leak is cleared as a cause, and `scale_pos_weight` (20.13, all-rows ratio) is the main suspect. Ordering is intact.
- **Breakout-trend observations** (pre-registered 2026-10-20, decision 15; definitions hash `eb9fc142cb`). Multi-week payoff resolved for weeks 4–8 at the time of writing; weeks 9–14 resolve as weeks 12–17 load.
  - O.D.D.S. picks: production and shadow together, top 25 in the `all` and `u50` pools, a player picked in back-to-back weeks counted once. That gives **213 flags, 24 sustained breakouts (≈11%)**, from 168 distinct players. Dart rate ≈ 6–7%. This combined count is not the season summary's per-model count; see the summary for those.
  - Mean lift on O.D.D.S. picks is **negative** (about −0.7 pts/game) even though the hit rate beats dart. So most flags fade and a few break out.
  - The whole scored pool has outcomes too: **1,761 eligible player-weeks, 104 sustained breakouts** (weeks 4–8).

## 2. Evaluation slices: the constraint that shapes everything

The standing designations in `CLAUDE.md` (Methodology rules) leave very little clean data:

- **2023** is spent (Group 8 reserve test).
- **2024** is the dev slice and is not virgin.
- **2025** is closed.
- **2026 is the held-out test slice for ODDS.2027** (user decision, Nov 2026). Whichever of production, shadow or the v3 candidate wins the 2026 head-to-head becomes the baseline ODDS.2027 has to beat.
- **2027 live weeks** are the prospective confirmation, the same way 2026 weeks confirm promotions now.

Consequences to settle before anything trains:

1. **ODDS.2027 can't be scored on 2026 with `score_week.py`.** 2026 weeks can't be re-scored, because it reads live state. Testing on 2026 needs the as-of feature mode from workstream B, which builds week W's features with week W onward removed. Some live state can be partly rebuilt: the nflverse injury files pinned in `raw/injuries/` since 2026-10-08, ESPN statuses in `raw/ownership/` since 2026-10-03, and Yahoo statuses in the league snapshots since 2026-10-22. Fix in writing which 2026 weeks, which pool rule and which slot (`thu`/`sun`) the test uses.
2. **Anything fitted on 2026 outcomes spends 2026.** That includes tuning Trust weights on `tr_trend_outcomes`. Reading the observation-only summaries is fine; fitting to them is not. Trust's stage 2 (section 3F) therefore trains on walk-forward backtest seasons, not on the 2026 pool. An earlier chat suggested fitting Trust on the 2026 pool. That's superseded here.
3. **Development needs a slice.** Walk-forward backtests (B) give out-of-sample scores for many past seasons, which is the real fix for running out of virgin years. Decide which backtest seasons are dev and which, if any, are held back.

## 3. Workstreams

Ordered roughly by dependency. Each one names its source and its status.

### A. Availability layer and expected share (TOP PRIORITY, can run in season)

- **Source:** `docs/starter_absent_asof_plan.md` section 8; Backlog "TODO (TOP PRIORITY)".
- **Two parts:**
  1. Will the starter sit? A probability from every pre-game source.
  2. Where do his touches go? Expected share: his own trailing share plus the share he can expect to inherit. Not a separate flag.
- **Also:** fix the long-gone presumed starter in the same work.
- **Baseline:** the v3 final model. Pre-registered group test, precision@10 per position plus the label-mechanism check.
- **Feeds ODDS.2027** as a feature, and Trust (F) as the contingency input.
- **Status:** step 1 done 2026-12-02: the calibration of every live pre-game status against who sat, 2026 weeks 5–12, pre-registered in `docs/availability_layer_plan.md` (results: `evaluation/results/availability_calibration_2026.md`). Step 2 fitted 2026-12-02, before the week-13 load: sit probabilities for `thu` and `sun` runs (Sunday rule S on 2022–2025, Thursday rule T and late-addition multipliers L on 2026 weeks 5–11, presumed-starter rule v2 with a pass-attempt rule for QBs, and a reserve override), pre-registered in `docs/availability_layer_step2_plan.md` (Amendments 1 and 2; fit: `evaluation/results/availability_rules_fit.md`, headlines in that plan's Fit section). The fit is frozen; weeks 13–17 are read once, by its `--confirmation` run after week 17, which decides T against B_T and S+L against S. Step 2b pre-registered 2026-12-03 and fitted 2026-12-04, before the week-13 load: a separate practice-squad rule competing with step 2's handling of practice-squad rows (`docs/availability_layer_step2b_plan.md`, Amendments 1 and 2; fit: `evaluation/results/availability_ps_fit.md`). It's frozen and is tested once (Test D) in January, in the same session as step 2's confirmation run. Next: those two runs, then step 3's pre-registration (expected share as a feature). Work DB `faab_history_v3_work.db` is kept for it.
- **Findings for step 3** (from the 2026-12-03 read-only look at step 2's override rows, weeks 5–12):
  - **Yahoo `NA` mixes two things:** a player off any roster and a practice-squad (`DEV`) player. All 23 override rows that played had Yahoo `NA` as their only flag, and 22 were practice-squad players who moved up by game day.
  - **Reserve sources held at both slots:** every row flagged by roster `RES`, Yahoo `IR` or ESPN `INJURY_RESERVE` sat, 292 of 292.
  - **Yahoo clearing `NA` at Sunday works as an elevation signal for practice-squad players:** DEV + `NA` sat 75 of 76 at `sun` runs, while DEV players without Yahoo NA (no status or Yahoo O) played 12 of 19. At Thursday nothing shows it yet (DEV + `NA` played 21 of 99).

### B. Walk-forward backtest infrastructure

- **Source:** Backlog "Tracker phase 2 (backtest)".
- **Pieces:**
  1. A training wrapper parameterized by season cutoff.
  2. An as-of feature mode.
  3. A label-shuffle check.
  4. The as-of recomputation diff.
  5. Pool parity with live runs. Backtest pools match the `sun` slot only, because history holds final designations only.
- **Why ODDS.2027 needs it:**
  - Out-of-sample scores for every past season are the training data for Trust stage 2.
  - It allows honest per-season comparisons of model variants.
  - It's the only way to score 2026 as a test slice (section 2).
- **Note:** as-of availability exists only from 2016 (`WEEKLY_ROSTER_FIRST_SEASON`), and snap counts from 2012. Backtest seasons that use either are bounded by them.
- **Status:** not started. Touches model code, so show the diff first.

### C. Retrain hygiene (the "v3 change set" items, folded into ODDS.2027)

- **Source:** Backlog "With the retrain above, as one v3 change set". Kept here so they ship in one retrain:
  1. **Calibration.** Train on QB/RB/WR/TE rows only and recompute `scale_pos_weight` from that population (about 6, not 20.13). Then check calibration. If scores still run high, calibrate them, or state plainly that they are ranks.
  2. **Labels under the league's full scoring**, sacks and returns included.
  3. **Pick-sixes (−4) and fumbles lost after a lateral** as tracker scoring version 3. Run `check-scoring` first.
  4. **Zero-touch games.** Rebuild trailing windows from snap counts (2012+) so a game played without a stat counts as 0.
- **Status:** not started.

### D. Breakout-trend target

- **Source:** Backlog v3 change set item (4); user's stated priority: O.D.D.S. should learn whether a player is trending toward a breakout, not whether he spikes in one week.
- **Candidate target:** the pre-registered multi-week payoff (mean of weeks W..W+3 against the trailing 3-game baseline, 1.5x, at least 10 points; hash `eb9fc142cb`). Role-growth (snap or target share, W..W+2 against W-3..W-1) is the alternative or companion.
- **Conditions before adopting**, already written in the Backlog:
  - (a) computable over the whole training history;
  - (b) the Group 5 label-mechanism check, because any baseline-relative label rewards a depressed baseline;
  - (c) judged on a metric pre-registered for it, plus spike precision@10 for continuity;
  - (d) the tracker's trend observations are its live check.
- **Status:** not started.

### E. Opportunity / efficiency split, plus a league scoring layer

- **Source:** user's v3 idea (Oct–Nov 2026), renamed here.
- **Sketch** (not decided):
  - **Opportunity model:** predicts a player's share of team snaps, routes, targets and carries over the next few weeks. Role growth is its natural target.
  - **Efficiency model:** predicts points per opportunity, shrunk toward a position or role prior, since efficiency is noisy and regresses.
  - **League layer:** expected points = opportunity × efficiency, scored with the league's own scoring profile (`scoring_profiles`, `lg_scoring_rules`). This is the hook for the league-agnostic goal: another league's settings change only this layer.
- **Why:**
  - It separates what lasts (role) from what fades (efficiency). That is also Trust's "driver" component.
  - It sidesteps the Group 5 problem, where efficiency features were rejected because the spike label depends on a points baseline. The efficiency model's target isn't baseline-relative. Still run the check.
- **Open questions:**
  - Exact targets for each model.
  - How the parts recombine into a breakout ranking or probability.
  - The pre-registered metric.
  - Whether it replaces the single model or runs as a separate arm against it.
- **Feature ideas** (idea only, nothing built):
  - **Elevation count** as a possible breakout-trend signal: a practice-squad player who keeps getting elevated is gaining a role. A player gets 3 standard elevations a season, and a 4th game requires signing him. The weekly roster can't yet separate an elevation from a signing (both show as `ACT`); step 2b records a rough count ("active weeks since the practice squad").
- **Status:** idea only.

### F. Trust metric

- **Source:** chat, 2026-11-29/30.
- **Definition:** Trust = the chance a flagged breakout actually holds, given who the player is and the conditions he's in. It is **not** the model's score. The score is one input, and it's uncalibrated (section 1), so it enters as a rank percentile, not as a probability.
- **Components** (first draft):

| Component | What it measures | Where it comes from |
|---|---|---|
| Track record in similar spots | Hit rate of past flags of the same kind (position, depth-chart role, how the signal arose) | Backtest outcomes (B); 2026 tracker outcomes for monitoring only |
| Driver | Opportunity-driven (snap, route, target share rising) lasts; efficiency-driven (TDs, yards on few touches) fades | E when built; until then, proxies from snap/target trends against points |
| Contingency | Does the breakout lean on a teammate's absence that could end? | Expected vacated share (A); `starter_back` field in prediction files |
| Model agreement | Production, shadow and candidate disagreeing means more uncertainty | All three prediction files, same week |
| Signal maturity | Weeks of trend behind it; thin or stale history | Games in window; `team_changed`, `mixed_window` and `new_competitor` watch lists |
| Model score | The model's own view | Rank percentile within the week's pool |

- **Stage 1: a scorecard** (can start before ODDS.2027).
  - Each component gets a score with fixed, written weights and is shown with its reasons.
  - Example display line: "Trust 42: opportunity-driven ✓; 60% of his targets came while [starter] was out; [starter] returns Week 14."
  - Display only, never a ranking input. Fits the goal of reasoning through decisions, not bare picks.
- **Stage 2: a meta-model.**
  - Trained on walk-forward backtest seasons (B), with the breakout-trend label (D) as the outcome and the components as inputs.
  - Tested once on the 2026 frozen scored pool (`predictions/*.json` `scored_pool` plus `tr_trend_outcomes`).
  - It must be calibrated: across all flags given Trust 70, about 70% should hold. Show a reliability table by Trust band.
- **Label-mechanism check (required):** the payoff label is relative to a trailing 3-game baseline. So any input that tracks a recently depressed baseline (a quiet stretch, an efficiency dip) can predict "held" through the baseline alone. Check every input the way Group 5 was checked.
- **Data on hand** (2026-11-30): 213 resolved O.D.D.S. flags with 24 holds is too few to fit a model on picks alone. Stage 2 depends on B.
- **Status:** design only.

## 4. Suggested order

1. **A** (in season): pre-register, then run the read-only join of 2026 status snapshots with who played.
2. **F stage 1** in parallel: rules written and display-only, using proxies where A or E don't exist yet.
3. **B** after the season: the backtest wrapper and as-of mode. Everything below needs it.
4. **C + D** as one retrain on B's infrastructure.
5. **E** built and tested against the C+D model.
6. **F stage 2** trained on B's backtests and tested on 2026.
7. **2027 season:** ODDS.2027 runs live alongside the 2026 winner, with Trust displayed.

## 5. Open questions for the user

- **2026 test design:** which weeks, which slot, which pool rule. Does Trust stage 2 share the 2026 slice with ODDS.2027, or does one of them get only prospective 2027 weeks?
- **Breakout label:** payoff (points), role growth (snaps/targets), or both as separate targets?
- **Primary pool:** should ODDS.2027 be judged mainly on the under-50%-rostered pool (`u50`), since waiver adds are the point?
- **E's role:** replace the single model, or run as an arm against it?

## Change log

- 2026-11-30: created from a claude.ai chat. Gathers plan section 8, Tracker phase 2, the v3 change set items, the breakout-trend target, the opportunity/efficiency idea and the Trust metric under the ODDS.2027 name.
- 2026-12-02: workstream A step 1 pre-registered (`docs/availability_layer_plan.md`, with Amendment 1) and run (`evaluation/availability_calibration_2026.py`); status line updated.
- 2026-12-02: workstream A step 2 pre-registered (`docs/availability_layer_step2_plan.md`, with Amendments 1 and 2) and fitted (`evaluation/availability_rules_2026.py`, `evaluation/results/availability_rules_fit.json`); status line updated.
- 2026-12-04: workstream A step 2b pre-registered (`docs/availability_layer_step2b_plan.md`, with Amendments 1 and 2) and fitted (`evaluation/availability_ps_rule_2026.py`, `evaluation/results/availability_ps_fit.json`); status line, "Findings for step 3" note and E's "elevation count" idea added.
- 2026-12-04: step 2b: Test D decided per information state, Amendment 3 (`docs/availability_layer_step2b_plan.md`; D-Thu and D-Sun, each with the Brier and 90% bootstrap bar; the fit is unchanged).
