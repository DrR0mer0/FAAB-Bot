# Availability layer, step 2: sit probabilities for Thursday and Sunday runs

**Status:** pre-registered 2026-12-02. Week 13's games haven't been played, and no week 13–17 outcome has been read. Rules, populations, fitting procedures and test criteria are all fixed here before anything is fitted. Amended twice the same day, still before any fit and without reading any sit outcome (Amendments 1 and 2, at the end). Part of ODDS.2027 workstream A (`docs/odds_2027_roadmap.md`). It builds on step 1 (`docs/availability_layer_plan.md` and its Outcome section) and on `docs/starter_absent_asof_plan.md` section 8.

**Deadline:** this file is committed on its own, and the fit in section 9 is committed, **before week 13 is loaded on Tuesday 2026-12-08**.

## 1. What this step does, and what it doesn't

It defines **P(sit)** for every player in a live run: the chance he takes no offensive snap in that week's game. It does this separately for the two slots, because they are different information states:

- **Sunday rule (S):** what the final injury report says. Fitted on past seasons only.
- **Thursday rule (T):** what Thursday morning can see: ESPN, Yahoo, Wednesday's practice report. Fitted on 2026 weeks 5–12, because no history exists for Thursday.
- **Late-addition adjustment (L):** a tested addition to S. A player who is Questionable on Sunday but wasn't listed anywhere on Thursday may sit at a different rate from one who was listed all week.

It also fixes the **presumed-starter rule (v2)**, which step 1 showed picks backup QBs.

It changes no model, pool rule or prediction file. Step 3, expected share as an ODDS.2027 feature, gets its own pre-registration and uses these probabilities.

## 2. What step 1 showed (the basis for this design)

From `evaluation/results/availability_calibration_2026.md`, weeks 5–12:

- **Sunday:** the nflverse final report already does the work. Every 2026 rate's interval contains the 2022–2024 rate. ESPN and Yahoo add nothing beyond it except reserve-list statuses, all of which sat.
- **Thursday:** information is incomplete and partly wrong. Among presumed starters, ESPN `OUT` sat 13/16, ESPN `QUESTIONABLE` 43/147 (29%), and no designation with a Wednesday DNP 36/73 (49%).
- **Reserve-list or `NA` statuses** sat in every case, in both slots.
- **The touch-share starter rule** picked 11 backup QBs among the 17 starters who sat with no status anywhere.

## 3. Shared definitions

**Population and outcome:** exactly as in step 1 (`docs/availability_layer_plan.md` sections 5–6, as amended), including the two choices Claude Code recorded in step 1:
- a player whose game had already kicked off by the schedule at the run's timestamp is dropped;
- "played for the team" means a stats row or an offensive snap for that team.

**"Sat"** = no offensive snap and no pass attempt, carry or target that week.

**Contributor:** a population player who played for his current team in at least one of that team's last 3 games. Every player gets a P(sit), but only contributors are evaluated, because only they have a share for step 3 to redistribute.

**Presumed starter v2.** Only contributors are eligible.
- **QB:** the top 1 by share of the team's pass attempts over his last 3 games played for the team. Touch share is no longer used for QBs.
- **RB and TE:** the top 1 by trailing touch share, as in step 1.
- **WR:** the top 2 by trailing touch share, as in step 1.
- **Ties:** broken by gsis id, ascending.

Every other contributor has the role **other**.

**QB pass-attempt share:** his pass attempts divided by his team's pass attempts (summed from `player_week_stats` over every player on the team), totalled over his last 3 games played for the team. One to three games are enough.

**History population** (S's fit; step 1's population came from run files, which history doesn't have): every QB/RB/WR/TE with a weekly-roster row for week W whose team plays that week, on that row's team. Regular-season weeks 1–18. A team's "last 3 games" and a player's trailing window reach back into the previous season where needed. **2021 games have no snap counts on disk,** so for those games alone (they matter only to 2022 weeks 1–3), "played for the team" means a stats row. The fit file states how many 2022 week 1–3 player-weeks this could affect.

**Not captured.** As in step 1, a source that wasn't read for a run (no snapshot, NULL field, or a player it didn't match) is **ignored**, and the worst status among the captured sources is used. For nflverse practice, "not captured" means **his team has no rows in that run's injury file**. That differs from "none", which means his team reported and he wasn't on the report.

**Reserve override, not fitted.** If any of the following holds at the run, P(sit) = 0.99, whatever else is said:
- the weekly-roster row for the run's week is `RES`, `CUT`, `RET`, `RLS`, `EXE`, `E01`, `E14`, `PUP` or a `TR*` code. Live, that row comes from the run's pinned file, which holds the run's own week from week 6 `sun` on; before that, rows for earlier weeks only, as in step 1's Amendment 1. In history, it is week W's own row;
- Yahoo says `IR`, `IR-R`, `NA`, `PUP-R`, `NFI-R`, `EX`, `CEL` or `SUSP`;
- ESPN says `INJURY_RESERVE` or `SUSPENSION`.

`DEV` (practice squad) is **not** in the override: an elevated practice-squad player can play. `ACT`, `INA` and `DEV` fall through to the cells. A code that is in neither list and first appears later is reported and falls through to the cells; the lists aren't changed after this commit. A Yahoo or ESPN code that first appears later counts as **none** in T's listed status and L's groups.

**Override rows are left out of every fit** (S, T and L, including the n used for pooling and L's expected counts) **and out of every test population** in section 7. Their count and realized sit rate are reported separately, as a check on the override itself.

**Status severity**, used wherever sources are combined: reserve > Out > Doubtful > Questionable > none. ESPN `DAY_TO_DAY` counts as Questionable. The worst status wins.

**Bounds:** every probability is clipped to [0.01, 0.99].

## 4. Sunday rule (S)

**Inputs:** the nflverse final report status (Out, Doubtful, Questionable, none) and the last practice status in the same file (DNP, Limited, Full, none), the player's role, and the reserve override. ESPN and Yahoo enter **only** through the override.

**Cells:** report status × practice status × role, 32 in all.

**Fitted on 2022–2025, regular season.** These seasons have local snap counts (`nflverse_raw/snap_counts_2022–2025.csv`), so "sat" means the same as in 2026. They're also the era of section 8's history rates. History holds only final designations, which is what a `sun` run sees, so there's no gap between fit and use.
- History uses the same population, contributor, starter-v2 and override definitions. The override uses the weekly roster only, since ESPN and Yahoo have no history.
- **Rate per cell** = sat / n.
- **Pooling:** a cell with n < 30 takes a pooled rate; only that cell's rate is replaced. Level 1 merges the two roles within its report × practice cell. If that's still under 30, level 2 uses the whole report status, across both roles and every practice status. If level 2 is still under 30, its rate is kept anyway.
- **Odd values in the history files:** a duplicate player-week takes the worst status; a `Note` report status counts as none; a blank or whitespace practice value counts as none.
- **S_marg(report status, role):** S's rate for a report status and role, pooled over every practice status. Section 5 uses it where practice wasn't captured. If it rests on fewer than 30 rows (possible in a leave-one-season-out fit), it takes the level-2 rate (the whole report status, both roles); if that is still under 30, the level-2 rate is kept anyway.

**Not fitted on 2026 at all.** Step 1's 2026 Sunday outcomes stay out of S.

**For step 3's training use:** S applied to a season from 2022 to 2025 is refitted without that season (leave-one-season-out). Applied to any other season, live runs or a 2026 test, it uses all four seasons. All five tables (the full fit and the four leave-one-out fits) are written to the fit file, so they're frozen with it.

## 5. Thursday rule (T)

**Who it covers:** contributors at a `thu` run whose game is **after the run's own calendar day** (US/Eastern). A player whose game is on the run's day has his final report already, so S applies to him.

**Week 12's `thu` run is left out of T's fit, and out of L's.** It ran on Wednesday (Thanksgiving week), and its injury file has rows for only 2 of the 24 later-game teams. That's a different information state from every other Thursday run. This is decided from run metadata and file coverage, without reading outcomes.

**Inputs:**
- the **listed status**: the worst of ESPN, Yahoo and any nflverse report status present at the run (Out, Doubtful, Questionable, none);
- **Wednesday's practice status** from the pinned nflverse file (DNP, Limited, Full, none, or **not captured** when his team has no rows in the file: Monday-night teams always, and a few others in weeks 5–11);
- the player's role;
- the reserve override.

**Cells:** listed status × practice status × role, 40 in all.

**Prior, B_T:** for each cell, S's rate for the matching cell, treating the listed status as if it were the final designation. This is "what Sunday's rule would say if Thursday's information were final". For a "not captured" practice cell, B_T is S_marg for that listed status and role.

**Fit:** beta-binomial shrinkage toward B_T, on every `thu` run from week 5 through week 12:

> T(cell) = (sat + k · B_T(cell)) / (n + k), with **k = 20**

k is fixed here and isn't tuned. A cell with no data stays at B_T.

## 6. Late-addition adjustment (L), tested and not assumed

**Applies to:** contributors whose Sunday nflverse status is **Questionable** and who were in the same week's `thu` run's population. Anyone else gets S unchanged.

**Groups:**
- **Late addition:** at the `thu` run, ESPN had `ACTIVE` or no status, Yahoo had no status, there was no nflverse report status, and his team's practice report **was captured** with him either absent from it or Full. Nothing that could be read on Thursday pointed to an injury.
- **Carried:** some captured source had him listed, or limited or out of practice, by Thursday.
- **Unknown:** his team's practice report wasn't captured at the `thu` run, and no other source had him listed. These players get S unchanged and are **left out of L's fit and of Test C**, since "late" can't be told from "not yet reported".

Sources that weren't captured are ignored, as in section 3.

**Fit:** one multiplier per group, from every `sun` run from week 5 through week 12:

> r_g = (sat_g + k) / (E_g + k), with **k = 10**

Here E_g is the sum of S's probabilities over group g's rows. k shrinks the ratio toward 1.

**Adjusted rule:** S+L = clip(S × r_g).

**The user's hypothesis, recorded before the fit:** late additions sit more than S expects, relative to carried players (r_late > r_carried). The fit reports which way it came out. The adoption test in section 7 doesn't depend on the direction.

## 7. The confirmation test: weeks 13–17, run once

**When:** after week 17 is loaded, once. **No interim looks.** Nothing needs these probabilities in season, so waiting costs nothing. The test script refuses to run unless weeks 13 through 17 are all loaded, and needs an explicit `--confirmation` flag.

**Data:** every `thu` and `sun` run from week 13 through week 17. A run that failed or is missing is reported, not replaced. Override rows are excluded from every test population (section 3), and reported separately.

**Shared settings:**
- **Primary metric:** Brier score on presumed starters.
- **Secondary metrics:** log loss; the Brier score over all contributors, weighted by trailing touch share (pass-attempt share for QBs); a reliability table in bands (0–10%, 10–30%, 30–60%, 60–90%, 90–100%), each with n, realized rate and a Wilson 95% interval.
- **Paired bootstrap:** 10,000 resamples of player-runs, seed 12345.
- **Adoption rule:** a candidate is adopted only if its Brier score is lower than the baseline's **and** it wins in **at least 90%** of bootstrap resamples.

**Test A: Thursday rule.**
- Population: contributors in `thu` runs with a game after Thursday.
- T is compared against B_T.
- If T qualifies, Thursday runs use T. If not, they use B_T. Thursday gets probabilities either way; this test only decides whether 2026's Thursday data improved on the as-if-final prior.

**Test B: Sunday rule, a calibration report only.**
- S's Brier score and reliability table on `sun` presumed starters.
- No decision rides on it. A band whose interval excludes its predicted rate is flagged for step 3's attention.

**Test C: late addition.**
- Population: contributors in `sun` runs who were Questionable on Sunday and were in that week's `thu` run's population, in the late-addition or carried group (not unknown).
- S+L is compared against S.
- If it qualifies, Sunday runs use S+L. If not, they use S, and late-addition status is **shown in the explanation only** (e.g. "added to the report after Thursday"). The adjustment is then retested on 2027 weeks under a new pre-registration.

**Expected sizes, stated honestly:** roughly 25–40 Sunday-Questionable presumed starters, and perhaps 60–100 contributors, in Test C. The adjustment can fail for lack of data even if the idea is right. A failure means "not shown yet", not "false".

## 8. What step 3 receives

- **For training (history):** S only, leave-one-season-out where it applies, plus the reserve override from the weekly roster. Step 3's history is a `sun`-slot history.
- **For live runs (2027):**
  - `thu`: T if Test A qualified, else B_T;
  - `sun`: S+L if Test C qualified, else S;
  - both: the reserve override from every source.
- **Train/serve gap:** training sees S; live Thursday sees T or B_T. That gap is deliberate, and it's measured by this step's tests. Step 3's pre-registration has to say how a Thursday run uses a model trained on Sunday-like inputs.

## 9. Run order

1. **Commit this file alone**, before anything is fitted.
2. **Write `evaluation/availability_rules_2026.py`.** It defines the starter rule v2, the override, S, B_T, T and L. It sits in `evaluation/`, not `model/`, and nothing live imports it; step 3 moves what it needs into model code under its own diff review. It also refuses any week from 13 on except in the `--confirmation` test.
3. **Fit** S on 2022–2025, and T and L on 2026 weeks 5–12. Write the fitted tables to `evaluation/results/availability_rules_fit.json` and `.md`, including r_late and r_carried.
4. **Record the fit:** add a "Fit" section to this file with the date, the fit file's SHA-256 and the headline parameters. Commit the code, the tests, the fit files and that section together, **before the week-13 load**. The fit is frozen from then on: if it changes, the test is void.
5. **After week 17 is loaded,** run `--confirmation` once. Add an "Outcome" section, without editing sections 1–9, and commit.

## 10. Known gaps, stated up front

- **Small samples everywhere,** especially Test C. Intervals will be wide.
- **The Thursday and Sunday tests share players.** The same player-week can appear in both, so they're related, not independent evidence.
- **The bootstrap resamples player-runs,** so it ignores correlation within a team-week. It overstates certainty somewhat; the 90% bar is set with that in mind.
- **S's history fit** has the Saturday changes baked into the final designation. A `sun` run at 07:00 PT sees the same thing, but game-day inactives remain unseen by every rule.
- **k = 20 and k = 10 are choices, not estimates.** They're fixed here so they can't be tuned to the result.
- **The QB pass-attempt starter rule is new and untested.** Step 1's backup-QB cases are why it's here; step 3 will show whether it helps.
- **Week 17 can include starters resting** for clinched seeds. Those sit with no status, and that hurts every rule equally.
- **Week 12's `thu` run was on Wednesday** (Thanksgiving week). It's left out of T's and L's fits (section 5).
- **Monday-night teams never have practice rows at a `thu` run,** so their players are always "not captured" for practice and "unknown" for L. That shrinks Test C further.
- **From 2025 the injury files have no `date_modified` column,** so the day a practice status comes from can't be checked. At a Thursday run it should be Wednesday's.

## Amendment 1 (2026-12-02, before any fit, without reading any sit outcome)

Claude Code checked the plan against file headers, status-code counts and run metadata. Two premises didn't hold, and twelve readings were open. All are fixed above, in place:

1. **Thursday practice coverage.** Not every Sunday-game team has rows at a `thu` run (Monday-night teams never do). "Not captured" is now separate from "none" for practice (section 3), with its own T cells and prior (section 5) and an "unknown" group for L (section 6).
2. **Reserve codes the override missed:** Yahoo `CEL` and `SUSP`; weekly-roster `E01`, `E14`, `PUP`, `RLS`. Added. `DEV` is deliberately left out, and ESPN `DAY_TO_DAY` counts as Questionable (section 3).
3. **History population:** defined in section 3.
4. **Override rows:** left out of every fit and test population (section 3).
5. **The roster row the override reads:** the run's own week, live and in history (section 3).
6. **Uncaptured sources in T's listed status:** ignored (section 3).
7. **L's groups:** late addition also needs no nflverse status at Thursday and a captured practice report; population means the `thu` run's population (section 6).
8. **QB pass-attempt share:** defined in section 3.
9. **Pooling in S:** only the small cell is replaced; level 2 is the whole report status; it's kept if still under 30 (section 4).
10. **Odd history values:** duplicates, `Note` and blanks (section 4).
11. **Week 12's Wednesday run:** left out of T's and L's fits; the "run's own day" rule replaces "Thursday" (section 5).
12. **Leave-one-season-out tables:** all stored in the fit file (section 4).

## Amendment 2 (2026-12-02, before any fit, without reading any sit outcome)

Claude Code's re-check found one data gap and one open reading:

1. **2021 snap counts aren't on disk,** and 2022 weeks 1–3 reach back into 2021 games to decide who is a contributor. For 2021 games only, "played for the team" means a stats row (section 3). Claude Code's estimate from rosters and stats, without outcomes: at most 91 of 2,509 population player-weeks in those three weeks could be affected, almost all role "other", well under 1% of S's history rows.
2. **S_marg with under 30 rows:** falls back to the level-2 rate (section 4).
3. **Recorded, not changed:** a Yahoo or ESPN code that first appears later counts as none in T's listed status and L's groups (section 3).

## Fit

**Fitted 2026-12-02,** before the week-13 load, on the live DB opened read-only (loaded through week 12). Code: `evaluation/availability_rules_2026.py`, with its tests in `evaluation/availability_rules_2026_test.py`. Records: `evaluation/results/availability_rules_fit.json` and `.md`.

**SHA-256 of `availability_rules_fit.json`** (as written and stored, LF line endings): `bac6829db3e05921009d8e51f2b4fedb68678456a78010de4169ecb6817165d4`. The fit is frozen from here. If it changes, the confirmation test is void.

**Checks:**
- A rerun was byte-identical, including under a different `PYTHONHASHSEED`, and the DB was unchanged.
- **As-of rule:** 75 snapshot uses, all before their run's kickoff cutoff.
- **Yahoo raw responses:** all 30 match their SHA-256.
- **Codes in no list:** none seen.
- **2021 snap gap:** 91 of 2,506 population player-weeks in 2022 weeks 1–3 could be affected.

**Rows:**
- **S:** 30,153 history contributor rows, after 1,409 override rows were left out.
- **T:** 2,339 `thu` rows.
- **L:** 99 `sun` rows.

**The override** (not fitted; checked here):
- **History:** 1,409 of 1,409 sat.
- **2026 `sun` runs:** 224 of 225 sat.
- **2026 `thu` runs:** 238 of 260 sat (92%).

**S, presumed starters:**

| Report / practice | Sat |
|---|---|
| Out | 99% (every Out cell sat in full and is clipped) |
| Doubtful / DNP | 99% |
| Doubtful / Limited | 97.5% (roles merged) |
| Questionable / DNP | 41.8% (n = 122) |
| Questionable / Limited | 25.2% (n = 441) |
| Questionable / Full | 9.8% (n = 92) |
| No status / no practice entry | 2.5% (n = 7,601) |

The three Questionable rates match section 8's 2022–2024 rates (42%, 25%, 9%). For "other" contributors, Questionable reads 62.5%, 43.8% and 28.5%, and no status 22.2%.

**T against B_T, where they differ most:**

| Cell | n | T | B_T |
|---|---|---|---|
| Questionable / Limited / starter | 69 (3 sat) | 9.0% | 25.2% |
| Questionable / Limited / other | 84 | 33.4% | 43.8% |
| Questionable / not captured / starter | 15 | 34.8% | 26.0% |
| Questionable / DNP / starter | 53 | 49.8% | 41.8% |
| No status / not captured / other | 195 | 15.9% | 21.3% |

**L:**
- **Late additions:** n = 19, 9 sat against 8.61 expected; **r_late = 1.021**.
- **Carried:** n = 77, 25 sat against 26.99 expected; **r_carried = 0.946**.
- **Unknown:** 3 rows, left out.
- r_late > r_carried, the hypothesis' direction, but both are close to 1 at this size.

## Outcome

_Not run yet._
