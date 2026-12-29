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
- **2026 is the held-out test slice for ODDS.2027** (user decision, Nov 2026). **Baseline (amended 2026-12-29, before any week 17 run):** ODDS.2027 must beat all three 2026 models: the 10-feature model, the 13-feature model and the v3 candidate. Each comparison is over the same weeks and on the same pool for both models. The candidate only has weeks 11–17, so the comparison against it covers those weeks only. This replaces the earlier rule, under which whichever model won the 2026 head-to-head became the single baseline. The amendment was written after seeing 2026 results through week 16.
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

- **Evidence from the 2026 season summary** (`tracker/reports/2026_season_summary.md` as of the week-13 report (commit `9e39d65`, 2026-12-08); Observation only: 10 weeks, overlapping intervals, and partly non-pre-registered sections. These are leads for pre-registered tests, not results.):
  - **Late-week news doesn't move the model.** Top-10 spike hits, Thursday run vs Sunday run, weeks 5–13: production +1 (20 → 21 of 90), shadow 0 (24 → 24), dart +0.7, snap-share heuristic +4 (14 → 18). The model has no input that reacts to a teammate's absence, while a usage ranking gains once injured players leave the pool. Expected vacated share (part 2) is the missing input.
  - **It can't tell a backup from this week's starter.** The week-13 candidate top 25 held five backup QBs (McKee, Rattler, Bagent, Rudolph, Sanders), several on thin, stale windows; shadow's top 25 had 3 non-players. The starter rule v2 (QB by pass-attempt share, recency limit) belongs in the model's inputs, not only in this layer.

- **Cases for step 3** (motivation only, recorded from a claude.ai chat on 2026-12-18; not pre-registered, and not data for any fit or test). Each entry records only what was known before that week's games. In line with section 2's rule on spending 2026, no week 13–17 outcome is recorded here: no results, and nothing about who sat, which step 2's confirmation run reads once after week 17.
  - **Walker → Emmett Johnson (KC RB, week 10): a short absence the system couldn't see.** At Thursday's run Kenneth Walker had no designation. At Sunday's 07:00 run nflverse had him Questionable (groin, no practice all week) while ESPN had him Out; nflverse decides that disagreement, so he stayed in the pool, and he was a game-day inactive. Johnson ranked production #171 and shadow #102 on Thursday (#134 and #76 on Sunday), then scored 32.1 on 88% of the snaps. The v3 as-of flag (not yet live in week 10) would have been 0 at both runs, since it reads nflverse's designation. In week 11 he scored 22.3 on 82% of the snaps but wasn't a spike: his week-10 game was now in his window and raised his bar to 32.15.
  - **Irving → Sean Tucker (TB RB, week 15): a permanent departure.** Bucky Irving left the team mid-season, effectively retiring, and the user picked up Tucker as his replacement. The week-15 start/sit pre-lock report (Thu 12-17, after inactives) still gave Tucker a 3.3-point median, because it's built from his trailing usage as a backup. That's the same blind spot as O.D.D.S., one layer over.
  - **Hockenson → Gavin Bartholomew (MIN TE, week 10): what v3 does catch.** T.J. Hockenson was designated Out; Bartholomew went from 9% to 77% of the snaps and scored 11.1. He ranked 215 (production) and 195 (shadow) on Thursday, 178 and 158 on Sunday. The v3 as-of flag catches this kind of case, because the absence was on the official report (by Sunday's run at the latest).
- **Design points the cases add for step 3:**
  - **The effect lasts until the window is rebuilt.** Expected share shouldn't fire only in the week of the absence. It should blend inherited share into the trailing share until the player's window is built around the new role, about three games (Johnson's week 11; Tucker's backup games still in his window).
  - **A permanent departure keeps the sit chance at 100%** from then on: retired, released, or IR for the season. That's unlike a week-to-week injury, which step 2 estimates fresh each week.
  - **Measure where the feature should matter, as well as pooled.** Real handoffs are rare (a handful a week across the league), so a large per-case effect can barely move pooled precision@10. Step 3's pre-registration should add precision on player-weeks with a meaningful vacated share, with the threshold fixed in that doc, alongside the usual pooled and per-position precision and the label-mechanism check.
  - **Feed it to the start/sit simulation too.** The simulation's medians come from trailing usage, so it needs expected share as much as the ranking does (Tucker's 3.3 median in week 15).
  - **Every absent teammate counts, not just the presumed starter.** The week-11 Ridley case (Wan'Dale Robinson on IR, the single presumed starter Tate available) is why expected share sums over all same-position teammates.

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
  3. **Pick-sixes (−4) and fumbles lost outside the rushing, receiving and sack columns** as tracker scoring version 3. Yahoo docks these fumbles on offensive plays, kickoff returns and muffed punts. The fix is `fumbles_lost_total` in place of the three-column sum from 2025 on; earlier files don't have it, so historical labels need play-by-play. Details, effects and the acceptance test are in the `CLAUDE.md` Backlog. Run `check-scoring` first.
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

- **Evidence from the 2026 season summary** (`tracker/reports/2026_season_summary.md` as of the week-13 report (commit `9e39d65`, 2026-12-08); Observation only: 10 weeks, overlapping intervals, and partly non-pre-registered sections. These are leads for pre-registered tests, not results.):
  - **It catches breakouts, then regresses.** Multi-week payoff, all players top 10, weeks 4–10: production 19% (11 of 58) and shadow 23% (13 of 57), against 7% for dart. That's about 3x chance, yet mean lift is negative (−0.22 and −0.77 pts/game). A spike-trained model picks some players at a local peak. A trend target should reward the ones whose rise lasts.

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
- **Evidence from the 2026 season summary** (`tracker/reports/2026_season_summary.md` as of the week-13 report (commit `9e39d65`, 2026-12-08); Observation only: 10 weeks, overlapping intervals, and partly non-pre-registered sections. These are leads for pre-registered tests, not results.):
  - **Its sleeper picks lose playing time afterward.** Snap-share role growth, under-50%-owned top 10, weeks 4–11: production 10% (6 of 61), the same as dart (10%, 52nd percentile), with a mean change of −8.3 snap-share points. Shadow did 12% (−5.9 points). The snap-share heuristic (17%) and last week's points (15%) both did better. In the sleeper pool, O.D.D.S. tends to pick spikes not backed by a growing role (a touchdown, a big play, a fill-in week). This is the clearest case for separating opportunity from efficiency.
  - **More features didn't help; different ones might.** Shadow (10 features) has led production (13) on most measures this season. The gaps above are about opportunity and context, not more box-score stats.
  - **A strength to protect:** O.D.D.S. finds players before the crowd. 30% of shadow's top-10 picks (6 of 20) crossed 50% ESPN ownership within 14 days, against 3% for dart, and 41% of its top 25 (16 of 39) were added by a team in the user's league (dart 10%). Whatever replaces the single model should be checked against this as well as against hit rates.
- **Feature ideas** (idea only, nothing built):
  - **Recency of evidence:** how many of the team's last 3 games his trailing window actually covers. Today it's only a display note (`model/thin_window.py`); the week-13 backup-QB cases suggest the model needs it as an input.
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

- **Evidence from the 2026 season summary:** the same pattern as D. Flags beat chance on multi-week payoff, but most picks fade (negative mean lift). That gap, between "flagged" and "flagged and lasted", is what Trust is meant to measure. (`tracker/reports/2026_season_summary.md` as of the week-13 report (commit `9e39d65`, 2026-12-08); Observation only: 10 weeks, overlapping intervals, and partly non-pre-registered sections. These are leads for pre-registered tests, not results.)

### G. Trade engine: packages other managers will accept

- **Source:** chat, 2026-12-13.
- **The problem:** only about 4–5 trades went through in the league all of 2026. The user's read: managers overvalue their own players and undervalue what comes back. A value chart that calls an offer "fair" doesn't get it accepted. Example of a rejected offer: C. McCaffrey + D. Henry for K. Walker.
- **Goal:** for each other team, draft 2–3 offers ranked by (chance they accept) × (what the user gains), each with plain-language reasons the user can put in Yahoo's trade note. The user sends offers himself; the engine never proposes on its own.
- **Timing:** the 2026 deadline (Nov 28) has passed. Aim to have it working by about 2027 week 3, when rosters and needs are clear.

**What Yahoo gives us**

- Already fetched by `league/league_data.py`: completed trades (`lg_transactions` with `trader_team_id` / `tradee_team_id`, players in `lg_transaction_players`), `number_of_trades` per team, every roster, weekly lineups, FAAB balances.
- **To check:**
  - Whether the API returns rejected or pending trades. Yahoo's site lists rejected trades in the league transactions page, but `league_data.py` notes the API returned only successful transactions. Try the `types=trade` filter and the team-level `pending_trade` type.
  - The API can propose, accept and reject trades (`pending_trade` transactions). Read-only use is enough for now.
  - Yahoo allows two-team trades only.

**Core idea: value it from the other side**

1. **Marginal lineup value.** What a trade is worth to a team is the change in its expected best starting lineup, rest of season with extra weight on playoff weeks 15–17, not the sum of player values. Bench players a team can't start are worth little to it. Reuses the start/sit simulation and, later, E's league layer.
2. **The roster cost of a 2-for-1.** With 4 bench spots and IR, taking two players for one forces the other manager to drop someone. Price that: the value of the player he'd cut, against waiver replacement level. The McCaffrey + Henry offer asked for exactly that.
3. **Need and surplus map, per team.** Lineup slots filled below replacement level, bye and injury holes ahead, and depth sitting on the bench. A good package moves our surplus into their hole and theirs into ours.
4. **Perception vs. our model.** Managers judge by name, draft price and recent points; we can judge by role. Sell players whose points ran ahead of their role (the 2026 tracker shows most O.D.D.S. flags fade after a spike); buy players with a growing role and quiet box scores (E's opportunity model). This is where the edge is.
5. **Endowment discount ("crowd model").** An offer has to beat the other manager's inflated view of his own players. Start with one flat hurdle (the receiver's marginal gain must clear X%), then a per-manager adjustment from behavior: how long he holds underperformers, how he bids FAAB, whether he has ever traded. Inactive managers (full $100 FAAB, no moves) get no offers.
6. **League context.** Contenders vs. teams out of the playoff race, and each team's upcoming schedule and byes.

**Data on acceptance**

- 4–5 trades a season is far too few to fit anything. Rules first, written down, with fixed weights.
- Log every offer the user sends: date, players each way, the engine's scores, the outcome (accepted, rejected, countered, expired) and any reply. That log is the only acceptance data we'll get for the user's own offers.

- **Depends on:** weekly projections (exist now); E's league layer improves it later.
- **The league is redraft** (user, 2026-12-13): no keepers, so a trade is valued on rest of season only. Teams out of the race have no future value to play for, and they may simply stop trading.
- **Status:** idea only.

### H. League configurations (cross-cutting)

- **Source:** chat, 2026-12-13. The league voted on adding an IDP slot in 2026 and it failed, but settings may change. The long-term goal is league-agnostic anyway. So plan from the start for the most common configurations, not just this league's.
- **Rule:** no code path assumes this league's settings. Slots, scoring, bench size and format come from the league's settings snapshot, and every consumer (start/sit, G's trade values, E's league layer, the newsletter) reads them from there.

**What already works** (read 2026-12-13):

- `league_data.py` stores roster slots (`lg_roster_slots`) and scoring rules (`lg_scoring_rules`) from Yahoo settings.
- `startsit/lineup_sim.py` handles any slot whose eligible positions are listed, including Yahoo flex shorthand (`W/R/T`, `W/R`, `W/T`) and superflex (`Q/W/R/T`). `build_week.py` reads slots from the settings snapshot, and a slot it doesn't recognize is placed last in order instead of failing.

**Coverage tiers**

| Tier | Configuration | What's needed |
|---|---|---|
| 1, should already work; prove it with fixtures | Scoring: standard, half and full PPR, 4 or 6 pt pass TDs, yardage and long-TD bonuses. Lineups: 1QB, 2QB, superflex, 3 WR, a second flex. Bench size and IR count | A test week for each, so the parts that assume this league's settings get caught. G's 2-for-1 roster cost reads bench size from settings |
| 2, likely to come up | **K and DEF** slots (default in most Yahoo and ESPN leagues). **TE premium** (extra points per TE catch) | Simple K/DEF projections, e.g. from team scoring and betting lines; no O.D.D.S. model. Check whether the scoring layer can apply a rule to one position only |
| 3, plan the hooks, build if adopted | **IDP**: individual slots (DL, LB, DB) or a single defender flex (`D`); tackles, sacks, INTs, forced fumbles, passes defended | Defensive stats ingest (nflverse has defensive player stats; check the columns); a map from Yahoo IDP slots to player positions (DE/DT → DL, CB/S → DB); IDP scoring rules in the scoring layer; projections. A breakout model for IDP is its own project |
| Format | **Redraft** (this league), **keeper**, **dynasty** | A valuation-horizon setting: rest of season for redraft; next season and beyond for keeper/dynasty. Only the redraft path gets built now |
| Platform | Yahoo now; **Sleeper** (popular, open read API) and **ESPN** later | One adapter per platform that fills the same `lg_*` tables, so nothing downstream changes |

**Known assumptions to fix:**

- `FLEX_LETTERS` in `lineup_sim.py` knows only Q/W/R/T, with no IDP groups.
- `SLOT_ORDER` in `build_week.py` has no IDP slot names.
- The O.D.D.S. pool is QB/RB/WR/TE only. That's fine, but reports should say so when a league has other slots.

- **Status:** idea only. First step: canonical test configs (this league; 1QB full PPR with K/DEF; superflex; one IDP league), run through `build_week.py` and `lineup_sim.py`.

## 4. Suggested order

1. **A** (in season): pre-register, then run the read-only join of 2026 status snapshots with who played.
2. **F stage 1** in parallel: rules written and display-only, using proxies where A or E don't exist yet.
3. **B** after the season: the backtest wrapper and as-of mode. Everything below needs it.
4. **C + D** as one retrain on B's infrastructure.
5. **E** built and tested against the C+D model.
6. **F stage 2** trained on B's backtests and tested on 2026.
7. **2027 season:** ODDS.2027 runs live alongside the three 2026 models it has to beat (section 2), with Trust displayed.
8. **G** (trade engine) can be built in the offseason on current projections, independent of B–F, and ready by about 2027 week 3. First step: check what trade data the Yahoo API returns.
9. **H** (league configurations): add the tier-1 test configs early, before G and E build on settings. Tier 2 before the 2027 season; tier 3 only if the league adopts IDP.

## 5. Open questions for the user

- **2026 test design:** which weeks, which slot, which pool rule. Does Trust stage 2 share the 2026 slice with ODDS.2027, or does one of them get only prospective 2027 weeks?
- **Breakout label:** payoff (points), role growth (snaps/targets), or both as separate targets?
- **Primary pool:** should ODDS.2027 be judged mainly on the under-50%-rostered pool (`u50`), since waiver adds are the point?
- **E's role:** replace the single model, or run as an arm against it?
- ~~**G (trades):** keepers, dynasty or redraft?~~ Answered 2026-12-13: redraft (see G).

## Change log

- 2026-11-30: created from a claude.ai chat. Gathers plan section 8, Tracker phase 2, the v3 change set items, the breakout-trend target, the opportunity/efficiency idea and the Trust metric under the ODDS.2027 name.
- 2026-12-02: workstream A step 1 pre-registered (`docs/availability_layer_plan.md`, with Amendment 1) and run (`evaluation/availability_calibration_2026.py`); status line updated.
- 2026-12-02: workstream A step 2 pre-registered (`docs/availability_layer_step2_plan.md`, with Amendments 1 and 2) and fitted (`evaluation/availability_rules_2026.py`, `evaluation/results/availability_rules_fit.json`); status line updated.
- 2026-12-04: workstream A step 2b pre-registered (`docs/availability_layer_step2b_plan.md`, with Amendments 1 and 2) and fitted (`evaluation/availability_ps_rule_2026.py`, `evaluation/results/availability_ps_fit.json`); status line, "Findings for step 3" note and E's "elevation count" idea added.
- 2026-12-04: step 2b: Test D decided per information state, Amendment 3 (`docs/availability_layer_step2b_plan.md`; D-Thu and D-Sun, each with the Brier and 90% bootstrap bar; the fit is unchanged).
- 2026-12-08: evidence notes from the 2026 season summary (week-13 report, `9e39d65`) added under workstreams A, D, E and F, plus a recency feature idea under E. From a claude.ai chat.
- 2026-12-13: workstream G (trade engine) added, with an order item and an open question. From a claude.ai chat.
- 2026-12-13: G's open question answered (redraft); workstream H (league configurations: coverage tiers, IDP hooks, platform adapters) added, with an order item. From a claude.ai chat.
- 2026-12-18: workstream A: "Cases for step 3" (Walker → Johnson, Irving → Tucker, Hockenson → Bartholomew; pre-game facts only, no week 13–17 outcomes) and "Design points the cases add for step 3" added. From a claude.ai chat.
- 2026-12-29: section 2's baseline rule amended before any week 17 run, after seeing results through week 16: ODDS.2027 must beat all three 2026 models, not only the head-to-head winner (section 4, item 7 updated to match). Workstream C item 3 updated: fumbles lost outside the three columns, per the `CLAUDE.md` Backlog.
