# Availability layer, step 2b: a practice-squad rule

**Status:** pre-registered 2026-12-03, before week 13 is loaded. No week 13–17 outcome has been read. Amended twice on 2026-12-04, before any fit (Amendments 1 and 2, at the end). Amendment 2 came after this file was first committed (`2cca76b`) and is committed before the fit. **Amendment 3** (2026-12-04) came **after the fit** and changes only how Test D decides; the fit is untouched. Part of ODDS.2027 workstream A (`docs/odds_2027_roadmap.md`).

**Step 2 isn't changed.** Its plan (`docs/availability_layer_step2_plan.md`), its fit (`9d44614`) and its tests stay frozen. This step defines a **separate, competing rule** for one group of players. It's fitted now and tested once in January, beside step 2's confirmation run.

**Deadline:** this file is committed on its own, and the fit in section 6 is committed, **before week 13 is loaded on Tuesday 2026-12-08**.

## 1. Why this step exists

Step 2's override puts P(sit) at 0.99 for every Yahoo `NA`. A read-only look on 2026-12-03 rebuilt step 2's own override rows for weeks 5–12 and found that:

- **All 23 override rows that played had Yahoo `NA` as their only flag,** and each moved up to the active roster by game day. 22 were at Thursday runs, 1 at a Sunday run. **22 of the 23 were practice-squad players** (weekly-roster `DEV` at the run). The 23rd, Cedric Tillman at week 6 `thu`, read `ACT` only because that run had no pinned roster file and used week 5's row; he isn't a PS row under section 2 and stays on step 2's override.
- **Every row flagged by a reserve source** (roster `RES`, Yahoo `IR`, ESPN `INJURY_RESERVE`) sat: 292 of 292.
- **At Thursday,** DEV + Yahoo `NA` contributors sat 78 of 99. At Sunday, DEV + `NA` sat 75 of 76, but DEV players without `NA` played 12 of 19 (13 of those 19 had no Yahoo status, 6 had Yahoo `O`).

So Yahoo `NA` mixes "off a roster" with "on the practice squad", and a practice-squad player is a genuine maybe, not a near-certainty. Clubs announce elevations the day before a game, so a Thursday run can't see them, while a Sunday-morning run can partly see them through Yahoo clearing `NA`.

**These weeks 5–12 rows have already been looked at.** Any rule fitted on them is in-sample. The honest test is weeks 13–17, read once.

## 2. Who the rule covers

**A practice-squad (PS) row:** a contributor (step 2's definition) at a `thu` or `sun` run whose weekly-roster row read by that run (step 2's section 3 rule) is `DEV`, **and** whom no other override source flags: no reserve roster code, no Yahoo `IR`, `IR-R`, `PUP-R`, `NFI-R`, `EX`, `CEL` or `SUSP`, and no ESPN `INJURY_RESERVE` or `SUSPENSION`.

- Yahoo `NA` **no longer triggers the override for a PS row.** For anyone else, step 2's override is unchanged.
- **Role doesn't matter:** a PS row that is a presumed starter is still a PS row.
- **Week 12's `thu` run is left out of the fit,** as in step 2.
- Every other row keeps step 2's rules exactly.

## 3. Inputs

- **Information state:** Thursday cells for a player whose game is **after** the run's own calendar day (US/Eastern); Sunday cells for a player whose game is **on** the run's day. A Thursday-game player at a `thu` run uses the Sunday cells: his elevation is announced the day before, so the run can see it the way a Sunday-morning run sees Sunday elevations. **A Monday-night player at a `sun` run uses the Thursday cells:** his elevation comes on Sunday afternoon, after the run, so the run knows no more about it than a Thursday run does. This rule goes by what the run can see, so it differs from step 2's split in one place: step 2 gives every `sun`-run row S, Monday-night players included.
- **Used last game:** yes if he had at least one offensive snap or a stats row for his team in that team's most recent game before the run's week; otherwise no.
- **Yahoo state** (Sunday cells only): `NA`, no `NA` (read, and any other non-reserve value or none, Yahoo `O` included), or not captured. In the Thursday cells, Yahoo isn't used; nearly every such PS row has `NA` then.
- **Recorded but not used: "active weeks since the practice squad".** The number of 2026 weeks before the run's week, after his first `DEV` row of the season in the final weekly roster, whose final weekly-roster row is `ACT`. The run's own row (`DEV`, by the PS definition) closes the window; the final row for the run's own week is never used, since that's the outcome. Back-to-back elevations show as consecutive `ACT` rows, and this count includes them. It also counts weeks after a signing, so it's a rough count of elevations and signings together. It's reported in the fit and the test as context, and enters no probability. Under the current CBA, a player gets three standard elevations per season, and a fourth game requires signing him.

## 4. Cells and fit

**Thursday cells:** used last game, yes or no. Two cells.

**Sunday cells:** Yahoo state × used last game. Six cells. The two "not captured" cells have no rows in weeks 5–12 and stay at p0.

**Prior:** for each information state, the pooled PS sit rate over all of that state's fit rows, p0(Thursday) and p0(Sunday).

**Fit:** every `thu` run from week 5 through week 11, and every `sun` run from week 5 through week 12, each row going to the cells of its information state:

> PS(cell) = (sat + k · p0(state)) / (n + k), with **k = 20**, clipped to [0.01, 0.99]

A cell with no rows stays at p0(state).

**No history prior.** History's weekly roster records each week's final status, so an elevated player shows `ACT` for that week. History can't show "on the practice squad as of Thursday" without guessing, so this rule is fitted on 2026 alone.

## 5. The test (Test D): weeks 13–17, once

**When:** after week 17 is loaded, once, in the same session as step 2's confirmation run, and with no interim looks. This step's script has its own `--confirmation` flag. Like step 2's, it refuses any week from 13 on without that flag, and refuses to run until weeks 13 through 17 are all loaded.

**Population:** every PS row (section 2) in every `thu` and `sun` run from week 13 through week 17.

**Compared:**
- **PS rule:** section 4's fitted cells.
- **Baseline: step 2's handling of the same rows.** That's 0.99 where Yahoo says `NA`. Otherwise it's what step 2 assigns. At a `sun` run that's S for **every** row, Monday-night players included. At a `thu` run it's T for a player whose game is after the run's day, and S for a Thursday-game player. The baseline follows step 2 by slot even where the PS rule's information state differs (section 3). T is used, not B_T, whatever Test A decides, so the baseline is fixed now.

**Metric and rule** (step 2's settings, decided **separately for each information state**; Amendment 3):
- **Two decisions, D-Thu and D-Sun.** D-Thu covers PS rows in the Thursday information state (section 3: `thu`-run rows whose game is after the run's day, plus Monday-night rows at `sun` runs). D-Sun covers PS rows in the Sunday information state (`sun`-run rows whose game is on the run's day, plus Thursday-game rows at `thu` runs).
- **For each:** Brier score over that state's rows; paired bootstrap, 10,000 resamples of that state's player-runs, seed 12345.
- **Each is adopted only if** the PS rule's Brier score is lower on that state's rows **and** it wins in at least 90% of that state's resamples.
- **Reported as well:** the pooled result over both states (which decides nothing), each state's result by slot, log loss, and step 2's reliability bands.

**If adopted:** from 2027, live runs use the PS rule's cells for PS rows in each information state that passed, and step 2's handling for each state that didn't. Either way, the display line shows the practice-squad facts ("practice squad; active 2 of the last 3 weeks").

**Expected size:** weeks 5–12 gave 111 PS rows at `thu` runs (84 in the fit's weeks) and 95 at `sun` runs, so weeks 13–17 should give roughly 60–70 at each. That's bigger than step 2's Test C, and the baseline is far off at Thursday (0.99 against about 79% observed), so this test has a fair chance of a clear answer either way.

## 6. Run order

1. **Commit this file alone**, before anything is fitted.
2. **Write `evaluation/availability_ps_rule_2026.py`.** It imports step 2's script for every shared definition (population, contributors, roster row, override reasons, T, S) and doesn't edit it. Tests cover:
   - the week-13 refusal and the confirmation guard;
   - k fixed at 20;
   - the PS definition (a DEV row with Yahoo `NA` and no other flag is a PS row; DEV plus any reserve flag is not);
   - the "used last game" rule;
   - week 12 `thu` left out.
3. **Fit** on the weeks in section 4. Write `evaluation/results/availability_ps_fit.json` and `.md`. Include each cell's n, sat, raw rate and fitted value, both priors, and the active-weeks counts.
4. **Record the fit:** add a "Fit" section here with the date, the fit JSON's SHA-256 and the cell values. Commit the code, tests, fit files and that section together **before the week-13 load**. From then on the fit is frozen.
5. **In January,** run `--confirmation` once, in the same session as step 2's. Add an "Outcome" section without editing sections 1–6, and commit.

## 7. Known gaps

- **In-sample fit:** the rule was designed after looking at weeks 5–12. Test D is the only honest evidence.
- **Elevation versus signing:** a signed player stays `ACT` and should no longer be a PS row. A late signing that the Thursday file doesn't show yet will look like a PS row that played.
- **Monday-night elevations** come after both morning runs, so no run sees them.
- **Small cells,** especially at Sunday, where six cells share about 60 rows. Shrinkage toward p0 handles empty or thin cells; it doesn't create information.
- **"Used last game" is a choice,** fixed here and not tuned. A longer window (last 2 or 3 games) might do better, but that's for a later step.

## Amendment 1 (2026-12-04, before any fit, no week 13+ data read)

Claude Code checked the plan against the weeks 5–12 data (already looked at on 2026-12-03) and run metadata. Fixed above, in place:

1. **"Active weeks" was ambiguous** and its plain reading missed back-to-back elevations, which show as consecutive `ACT` rows. It's now defined as `ACT` weeks since his first `DEV` row, closed by the run's own `DEV` row (section 3). Still recorded only.
2. **Thursday-game players at `thu` runs:** the PS rule uses the Sunday cells for them, and Test D's baseline gives them S, as step 2 does (sections 3 and 5). There were 5 such rows in weeks 5–12, all with Yahoo `NA`.
3. **Factual corrections, no rule change:** 22 of the 23 misses were `DEV` at the run (Tillman's week 6 row was a missing-file artefact); the "no `NA`" Sunday group includes 6 Yahoo `O` rows; the PS row counts are 111 Thursday (84 in the fit) and 95 Sunday (sections 1 and 5).

## Amendment 2 (2026-12-04, after the plan's first commit `2cca76b`, before any fit, no week 13+ data read)

Claude Code found that Amendment 1's wording sent the 7 Monday-night PS rows at `sun` runs in weeks 5–12 (weeks 6, 7, 9 and 12; all Yahoo `NA`) to opposite cells in sections 3 and 5. Fixed in place:

1. **The PS rule:** a Monday-night player at a `sun` run uses the **Thursday** cells, by the information-state logic of section 3. These 7 rows join p0(Thursday) and the Thursday cells' fit.
2. **Test D's baseline:** step 2's handling by slot, so S for every `sun`-run row, these 7 included (section 5).
3. **Removed** the claim that section 3's split matches step 2's. It doesn't for Monday-night players at `sun` runs, and section 3 now says so.

## Fit

**Fitted 2026-12-04**, after Amendment 2's commit (`e482f83`) and before the week-13 load, by `evaluation/availability_ps_rule_2026.py`. Results: `evaluation/results/availability_ps_fit.json` (SHA-256 `db4fbc271a8ba08602531d6557fa2a8828e9fc729183e6ac71fd1be5eac348d7`) and `.md`. Frozen from this commit on.

**Checks:**
- **Data:** DB opened read-only; its hash was the same before and after. Two runs with different hash seeds wrote byte-identical files. No week 13+ data was read: the script refuses a DB with week-13 stats rows, and none was present.
- **As-of rule:** 75 snapshot uses, all before their run's kickoff cutoff.
- **Step 2's fit file,** the source of Test D's baseline, was read at SHA-256 `bac6829d…` (the value in step 2's Fit section).
- **Rows and baseline:**
  - **PS rows, weeks 5–12:** 111 at `thu` runs and 95 at `sun` runs, as section 5 says. 99 and 76 of them had Yahoo `NA`.
  - **Fit rows:** 84 `thu` (week 12's 27 left out) and 95 `sun`.
  - **No `DEV` contributor carried another override source,** so none was turned away from the PS rule. The Yahoo-`NA`-only rows that aren't PS rows (13 at `thu` runs, 5 at `sun`) stay on step 2's override.
  - **Routing (Amendments 1 and 2):** 2 Thursday-game rows from `thu` runs in the fit's weeks go to the Sunday cells, and 7 Monday-night rows from `sun` runs go to the Thursday cells.
  - **Test D's baseline** resolves for every PS row in weeks 5–12: 0.99 for 175, S for 19, T for 12.

**Priors:**

| State | n | Sat | p0 |
|---|---:|---:|---:|
| Thursday | 89 | 69 | 77.5% |
| Sunday | 90 | 78 | 86.7% |

**Cells (k = 20):**

| State | Yahoo | Used last game | n | Sat | Raw rate | PS |
|---|---|---|---:|---:|---:|---:|
| Thursday | – | yes | 38 | 22 | 57.9% | 64.7% |
| Thursday | – | no | 51 | 47 | 92.2% | 88.0% |
| Sunday | `NA` | yes | 30 | 30 | 100% | 94.7% |
| Sunday | `NA` | no | 41 | 41 | 100% | 95.6% |
| Sunday | no `NA` | yes | 13 | 3 | 23.1% | 61.6% |
| Sunday | no `NA` | no | 6 | 4 | 66.7% | 82.1% |
| Sunday | not captured | yes | 0 | 0 | – | 86.7% (p0) |
| Sunday | not captured | no | 0 | 0 | – | 86.7% (p0) |

**What the in-sample fit shows,** which Test D has to confirm:
- **Thursday:** "used last game" separates sharply: 58% sat against 92%.
- **Sunday, Yahoo `NA`:** all 71 rows sat. The one Sunday miss in step 2's override check, a Monday-night player, now sits in the Thursday cells.
- **Sunday, no `NA`:** the cells are thin (19 rows), so the shrinkage toward p0 keeps them far from their raw rates.

**Active weeks** (recorded only; fit rows, sat of n):
- **Thursday:** 0 weeks 23 of 29, 1 week 29 of 38, 2 weeks 5 of 9, 3+ weeks 12 of 13.
- **Sunday:** 0 weeks 19 of 21, 1 week 33 of 39, 2 weeks 6 of 9, 3+ weeks 20 of 21.

The full table is in the fit files.

## Amendment 3 (2026-12-04, after the fit `e22d454`, before the week-13 load, no week 13+ data read)

**What changed:** Test D's adoption decision. It's now made separately for the Thursday and Sunday information states (D-Thu and D-Sun), each with the original Brier and 90% bootstrap bar. Before, one decision was made on both states pooled. Section 5 is edited in place. **The fit, its cells and k are unchanged.**

**Why, stated plainly:** this was decided **after seeing the fitted cells**. k = 20 pulls the thin Sunday cells hard toward p0(Sunday) = 86.7%: Yahoo `NA` from 100% raw to about 95%, and "no `NA`, used last game" from 23% raw to 62%. Step 2's handling already gives `NA` 0.99, and gives a no-status backup S's rate (about 22% for role "other"). So on Sunday-state rows the PS rule may well be worse than the baseline. A pooled decision could then adopt the Sunday cells on the strength of the Thursday cells alone. Deciding per state means each half is adopted only on its own evidence.

**Why it's still a fair test:** the fitted values come only from weeks 5–12, which had already been read. They carry no information about weeks 13–17, and no week 13–17 outcome had been read when this was committed.

**The cost:** two decisions instead of one give two chances of a false adoption. The 90% bar is kept for each, and that cost is accepted.

## Outcome

_Not run yet._
