# Availability layer, step 1: how often does each pre-game status really mean "sat"?

**Status:** pre-registered 2026-12-02, before any of the joins below have been run or looked at. Amended once the same day, still before any sit outcome was read (see Amendment 1 at the end). Nothing here changes a model, a pool rule or a prediction file. Part of ODDS.2027 workstream A (`docs/odds_2027_roadmap.md`); the design it starts from is `docs/starter_absent_asof_plan.md` section 8.

## 1. What this step is, and what it isn't

Section 8 splits the Walker problem in two: **will the starter sit?** and **where do his touches go?** This step is only the first half's measurement. It answers, for every pre-game status a live run could see (the nflverse injury report and practice status, ESPN's `injuryStatus`, Yahoo's player status), **how often a player carrying it actually sat**, on 2026 weeks 5–12.

It **decides nothing**. It picks no combining rule, adds no feature, and fits no parameter that a model reads. Its outputs feed two later steps that get their own pre-registrations:
- **Step 2:** the rule that turns all live sources into one sit probability (section 8's "rule for combining them is fixed in advance").
- **Step 3:** expected share as a feature, as a pre-registered group test against the v3 final model.

## 2. Why using 2026 here doesn't spend ODDS.2027's test slice

2026 is ODDS.2027's held-out test season, and nothing may be fitted to 2026 outcomes (roadmap section 2). This step reads 2026 outcomes anyway. It's allowed because of what each half of the layer is used for:
- **Training and any 2026 test of ODDS.2027** see only the **historical mapping**: nflverse final designation plus last practice day, fitted on past seasons. A backtest pool is a `sun`-slot pool built from final designations (Tracker phase 2), and ESPN and Yahoo have no history, so neither can enter there.
- **ESPN and Yahoo enter only live runs**, which from now on means 2027. Calibrating them on 2026 weeks is the only way to calibrate them at all, and it touches no evaluation of ODDS.2027.

So the 2026 sit outcomes measured here must **never** be used to fit or tune the historical mapping. That mapping is fitted on past seasons only, under step 2's pre-registration.

## 3. Weeks and slots

- **Calibration set (this step):** every `log` run, `thu` and `sun`, from **2026 week 5 `thu`** (the first run with a pinned injury file, 2026-10-08) through **week 12 `sun`**. That's 16 runs, from `tr_runs`. Week 4 `sun` is out: it has no pinned injury file.
- **Confirmation set (held back):** the runs from week 13 `thu` through week 17 `sun`. **Nothing in this step reads them.** Once step 2's combining rule is fixed, it gets checked once on this set. The script must refuse a run from week 13 or later unless called with an explicit `--confirmation` flag, which this step never uses.
- **Slots are reported separately.** A `thu` run sees Thursday-game designations and little else; a `sun` run sees the final report. Pooling them would mix two different information states.

## 4. What a run could see (the as-of rule)

Every status is taken **as that run saw it**, never as later known:

| Source | Where it is | Which copy a run saw |
|---|---|---|
| nflverse injury report + practice status | `raw/injuries/` (pinned per `log` run); `tr_runs.run_config_json` → `injury.nflverse_file` names it | The file that run pinned |
| ESPN `injuryStatus` | `tr_ownership.injury_status` | The snapshot that run used: `tr_runs.ownership_snapshot_id` |
| Yahoo status, free agents and waivers | `tr_league_availability.player_status`, via `tr_league_snapshots.run_id` | That run's own league read. Filled from **week 8 `thu`** (stored since 2026-10-27); NULL in week 5 `sun` through week 7 `sun`; week 5 `thu` has no league read at all |
| Yahoo status, rostered players | `lg_rosters.status` | The newest daily league snapshot taken **before** the run's timestamp. Filled from 2026-10-22, i.e. from **week 7 `sun`** |

The script asserts, for every row, that the snapshot it used was taken before the run's kickoff cutoff (`tr_runs.kickoff_cutoff_utc`), and stops if one wasn't.

**Yahoo coverage.** Section 8 called free-agent Yahoo statuses a possible logging gap. It was closed on 2026-10-27, not earlier: both halves of Yahoo (free agents and rostered players) exist only for the **10 runs from week 8 `thu` through week 12 `sun`**. Every Yahoo table in section 7 uses those 10 runs only, so that whether a player's status was captured doesn't depend on whether he was rostered. Before running, check read-only whether the raw Yahoo responses kept in `raw/` for the earlier runs contain the player status. If they do, that is what those runs saw: parse it from there, say so, and include those runs. If they don't, those runs are "not captured" for Yahoo.

**Three states, never merged.** For every source a player is in exactly one of: **not captured** (no snapshot for that run, or a NULL field: the source wasn't read), **no status** (read, and the source gave none: `''`, or ESPN `ACTIVE`, or no row in a pinned injury file that was read), or **a status value**. "Not captured" rows are left out of that source's rates and counted in output 1.

## 5. Population

**Unit:** one player in one run.

**Starting list:** each run's own prediction JSON: `scored_pool` plus every watch list, QB/RB/WR/TE only, one row per player.

**Then excluded:** players on a bye (`no_game_watch_list`), already played (`already_played_watch_list`), and off an NFL roster (`off_roster_watch_list`).

**Where a list is missing** (the rules came in mid-season):
- No `no_game_watch_list` (week 5 `thu`): rebuild byes from `nfl_games` for that week.
- No `off_roster_watch_list` (week 5 `thu`, week 5 `sun`, week 6 `thu`, all before the off-roster rule; no pinned weekly roster either): rebuild it from `roster_weekly_2026.csv` using **only rows for weeks before the run's week**, the newest such row per player. A player whose newest earlier row is `CUT` or `RET`, or who has no 2026 row, is off-roster. That is information the run could have had. These three runs are flagged in every table's notes.

**Two views, both reported:**
- **All players** in that population.
- **Presumed starters:** the player with the highest trailing touch share at his position on his team over his last 3 games played, **counting only players who played in at least one of his team's last 3 games** (the recency limit section 8 asked for; without it a long-gone player like Tyreek Hill in 2026 stays "starter"). Section 8's historical rates were for presumed starters, so this is the view that compares with them. For WR, the top two count as starters; for TE and QB, the top one.

## 6. Outcomes

Measured from the week's final data, after the week was loaded:

- **Primary: sat.** No offensive snap in that week's game **and** no offensive stat that week. Snaps come from `tr_snap_counts` (its existing pfr→gsis crosswalk; the CSV has no gsis id): sat requires `offense_snaps` = 0 or no matched snap row while his team played. Then, as a guard against crosswalk misses, a player with a `player_week_stats` row that week showing any pass attempt, rush attempt or target counts as **played**. Report how many players were decided by that guard.
- **Secondary: inactive.** His `roster_weekly_2026.csv` status for that week is **anything other than `ACT`** (so `INA`, `RES`, `DEV`, `CUT`, `RET`, `EXE` and the `TR*` codes all count). This separates "declared out" from "active but unused".
- **Secondary, presumed starters only: reduced role.** He played, but his offensive snap share was below half his own trailing 3-game mean. This is "played hurt" or "eased back", the case where vacated share is partial, not zero.

## 7. Pre-registered outputs

All written to `evaluation/results/availability_calibration_2026.json` with a readable `.md` beside it. Each rate comes with **n, count and a Wilson 95% interval**. Cells with n < 10 are shown but flagged "too few", and no conclusion is drawn from them.

1. **Coverage:** for each run, how many population players each source matched, and how many had no status (no row, or empty). A source missing for a whole run is reported, not filled.
2. **Sit rate by single source and status,** per slot and per view:
   - nflverse report status (Out, Doubtful, Questionable, none) × last practice status (DNP, Limited, Full, none);
   - ESPN `injuryStatus` (OUT, DOUBTFUL, QUESTIONABLE, DAY_TO_DAY, ACTIVE, others);
   - Yahoo status (O, D, Q, IR, NA, others, none).
3. **History check, the train/serve question:** the nflverse-only rates on `sun` runs, side by side with section 8's 2022–2024 rates (Out ≈ 100%, Questionable with no practice 42%, limited 25%, full 9%). **For this output only, use section 8's own definitions, not section 5's,** so the two columns measure the same thing: read the code behind those numbers (the v3 work, commit `312734a`) and copy its population (RB/WR/TE), its presumed-starter rule (one per position, WR included, no recency limit) and its meaning of "sat" exactly. Any part that can't be reproduced for 2026 is listed beside the table. A second row gives the same statuses under this plan's own definitions, for reference. For each status, the check is whether the 2026 rate's Wilson interval contains the history rate. Where it does, the historical mapping is usable live as is. If not, that's reported as a train/serve gap for step 2 to deal with. Nothing is fitted to close it here.
4. **Disagreements:** every cell where the sources disagree (e.g. nflverse Questionable, ESPN OUT), with its sit rate. This is the table that tells step 2 whether ESPN or Yahoo adds information beyond nflverse.
5. **Thursday vs Sunday:** for players present in both runs of a week, how often a status changed between them, and the sit rate by `thu` status and by `sun` status.
6. **Late downgrades:** players with no Out/Doubtful anywhere at the `sun` run who sat anyway (the Walker case), listed by name, with what each source said. A count, and the list.

**No summary score** (Brier, log loss, AUC) is computed for any combination of sources here. Scoring a combination is choosing one, and that's step 2.

## 8. Checks before anything is reported

- The as-of assertion in section 4 passes for every row.
- Join match rates: the share of population players each source matched by gsis id. A source under 90% on any run gets its unmatched players listed (names and positions) for a manual look before the tables are trusted.
- Snap-count coverage: every team that played has rows that week (the same check the Tuesday cycle does).
- The script opens the DB **read-only** (`?mode=ro`) and writes only its two result files. It never writes to the DB, `predictions/` or `tracker/`.
- A rerun gives identical output (no randomness is involved; check it anyway).

## 9. Known gaps, stated up front

- **Eight weeks is small.** Most statuses will have few presumed-starter rows; Doubtful especially. The intervals will be wide, and that's the honest result.
- **Game-day inactives after the `sun` run** (90 minutes before kickoff) are unseen by every source. They show up as late downgrades (output 6), not as a source failure.
- **ESPN's status is editorial** and unofficial, from an undocumented endpoint. Its rates describe 2026's behaviour, which may change.
- **Snap counts measure offense only.** A player who played special teams but no offensive snap counts as sat. For fantasy purposes that's the right call.
- **Presumed starter is a heuristic.** The WR top-two rule and the recency limit are choices made here, before seeing data. They aren't tuned.

## 10. Run order and records

1. Write `evaluation/availability_calibration_2026.py`: read-only, no model code touched.
2. Run it on the live DB in read-only mode after the week-12 load (done 2026-12-01).
3. Commit the script, the JSON and the markdown together. Add an "Outcome" section to this file with the headline numbers and the date, without editing sections 1–9.
4. Update the roadmap's workstream A status and change log in the same commit.

## 11. Outcome

**Run 2026-12-02** on the live DB, read-only, after the week-12 load. Records: `evaluation/results/availability_calibration_2026.json` and `.md`, from `evaluation/availability_calibration_2026.py` (guards tested in `evaluation/availability_calibration_2026_test.py`). Measurement only; nothing was fitted or chosen.

**Checks (section 8): all passed.**
- **Runs and rows:** 16 runs and 7,700 player-run rows; 3,534 of the rows are `sun`, 978 of those presumed starters.
- **As-of rule:** 62 snapshot uses, every one before its run's kickoff cutoff.
- **Match rates:** ESPN and Yahoo each matched 99.5–100% of the population on every run, so no unmatched list was needed.
- **Snap coverage:** complete in all 8 weeks.
- **Stats guard:** 10 player-runs decided by it.
- **Hashes:** all 16 injury files and 30 raw Yahoo responses match their stored SHA-256.
- **Read-only and rerun:** the DB was unchanged, and a rerun was byte-identical, including under a different `PYTHONHASHSEED`.
- **Yahoo (section 4):** the raw responses do hold player status, so week 5 `sun` through week 7 `sun` were parsed from `raw/league/`. The parser agrees with the stored statuses on every run that has both. Yahoo therefore covers 15 runs; week 5 `thu` had no league read.

**History check (output 3): no train/serve gap that 2026 can detect.** These are `sun` runs, presumed starters, under section 8's own definitions:

| Status | 2026 | 2022–2024 rate | Rate inside the 2026 interval? |
|---|---|---|---|
| Out | 22/22 | ≈100% | yes |
| Questionable / DNP | 3/6 = 50% [19%, 81%] (too few) | 42% | yes |
| Questionable / Limited | 3/18 = 17% [6%, 39%] | 25% | yes |
| Questionable / Full | 1/6 = 17% [3%, 56%] (too few) | 9% | yes |

Under this plan's definitions the same cells read 47/47, 5/10 = 50%, 9/25 = 36% and 0/8. The intervals are wide; that's the honest result.

Not reproducible exactly: the script behind the history rates was never committed. The starter rule and "sat" are copied from `FeatureEngine` as of `312734a`, and the 7 tied team-weeks there are broken by player id. The full list is beside the table in the results.

**Headlines, `sun` runs, presumed starters:**
- **Out, all three sources:** nflverse Out, ESPN `OUT` and Yahoo `O` all sat (47/47 each).
- **Questionable:** sat about 30% of the time from every source (nflverse 14/44, ESPN 12/42, Yahoo 12/42).
- **No status:** ESPN `ACTIVE` sat 21/847 (2%) and Yahoo "none" 19/848 (2%). nflverse "no status" sat 53/671 (8%), because players on IR aren't on the injury report.
- **Where ESPN and Yahoo differ from the nflverse report:** only on IR (35/35 sat), which the weekly roster also shows.

**Other findings:**
- **Thursday OUT isn't final.** At `thu` runs ESPN `OUT` sat 13/16 presumed starters and 79/88 players overall; at `sun` runs 162/162.
- **Thursday-to-Sunday changes:** statuses changed between the two runs for 9–14% of players, depending on the source.
- **Late downgrades (output 6):** 68 of 978 presumed starters sat without an Out or Doubtful from any source. 37 had a reserve-list or `NA` status somewhere, 12 were Questionable somewhere, 17 had no status anywhere and 2 had something else.
- **Backup quarterbacks:** 11 of those 17 are quarterbacks, backups that the touch-share starter rule picked (the QB limitation in `CLAUDE.md`). Step 2 or 3 should deal with that in its own pre-registration; it isn't tuned here.

**Confirmation set:** weeks 13–17 remain unread.

## Amendment 1 (2026-12-02, before any sit outcome was read)

Claude Code checked the plan against the data, looking only at schemas, columns, run metadata and how full each field is. It found one error and five gaps. All are fixed above, in place:

1. **Wrong: Yahoo coverage.** Free-agent statuses are filled from week 8 `thu`, not week 5 `sun`, and rostered statuses from week 7 `sun`. Section 4 corrected; Yahoo tables restricted to the 10 runs with both halves, unless raw responses recover earlier runs.
2. **Not captured vs no status:** now three separate states (section 4).
3. **Population source** and the three early runs missing exclusion lists: section 5.
4. **Snap matching:** `tr_snap_counts` crosswalk plus a `player_week_stats` guard (section 6).
5. **Inactive:** any weekly status other than `ACT` (section 6).
6. **Output 3** now copies section 8's definitions so the comparison is like with like (section 7).
