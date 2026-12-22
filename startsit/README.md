# FAAB start/sit simulator

Picks the lineup with the **best chance of beating this week's opponent**, not just the most projected points, and explains the close calls.

From the repo root:

```
python startsit/lineup_sim.py startsit/example_week.json --seed 7
python -m unittest discover -s startsit -v      # stdlib only, no pytest needed
```

Only dependency: `numpy` (already in `requirements.txt`). Runs in well under a second for a normal roster.

`example_week.json` uses made-up numbers and is safe to commit. Week files built from real Yahoo data belong in `league_data/`, which is gitignored, e.g. `league_data/2026_week05_thursday.json`. Reports generated from them belong there too.

## How it fits into FAAB

```
league/league_data.py snapshots (lg_* tables) ──► roster, slots, opponent ─┐
nfl_games + nflverse weekly roster + tracker/injuries.py ──► team, opp, status ─┼─► startsit/build_week.py ──► league_data/<season>_week<NN>_<stage>.json ──► lineup_sim.py ──► report / JSON
startsit/projections.py (baseline | csv) ──► p10 / p50 / p90 ──────────────┘
```

The simulator doesn't know or care where numbers come from. **`startsit/build_week.py` (from 2026-10-22) writes the week file from data the project already has:**

```
python startsit/build_week.py --season 2026 --week 7 --stage thursday --run
python startsit/build_week.py --season 2026 --week 7 --stage sunday --run
python startsit/build_week.py ... --projections csv --projections-file my_projections.csv
```

- **Roster and slots:** `league.slots` from the newest settings snapshot (Yahoo's positions straight through). `my_team.players` is the whole roster, bench and IR included, from the newest roster snapshot if it is for that week, else that week's final lineup. `--team-id` defaults to the team the logged-in Yahoo account owns.
- **Opponent:** this week's opponent from the scoreboard, non-BN/IR slots only. If their lineup isn't on record the file has no `opponent` (a warning says so) -- never a guessed lineup.
- **`team` / `opp`:** nflverse's weekly-roster team (Yahoo's otherwise; Yahoo's `LAR` is nflverse's `LA`, and an unknown code stops the build), and that week's opponent from `nfl_games`; no game = `BYE`.
- **`status`:** `BYE`, else nflverse's long-term roster status (`RES` -> `IR`, `PUP`, `SUS` -> `SUSP`, `EXE` -> `EXEMPT`, `CUT`/`RET` -> `O`), else the week's injury designation (`tracker/injuries.py`, resolved like a hand-run `score_week.py`: Out `O`, Doubtful `D`, Questionable `Q`). `play_prob` is left to `STATUS_PLAY_PROB`. The source and its age go into `_meta`. **A long-term `EXE` / `RES` / `PUP` / `SUS` stays authoritative unless Yahoo's current status for the player contradicts it** (Yahoo's status is stored with every roster row, `lg_rosters.status`, from 2026-10-22). Then Yahoo's status is used -- no status means available, subject to the week's injury report -- and the conflict is a `STATUS CONFLICT` warning and a `_meta.status_conflicts` entry. ESPN is only a cross-check: a disagreement adds an `ESPN CROSS-CHECK` warning, never a decision. Without a Yahoo status (a past week built from final lineups, or an older snapshot) the long-term status stands. Why: on 2026-10-22 nflverse still had a reinstated player on the exempt list; Yahoo had tracked the change (`CEL` on 10-15, no status a week later), while ESPN showed `DAY_TO_DAY` throughout -- including the weeks he really was exempt. `CUT` / `RET` stay as they are. **The other direction, in every stage (my players from 2026-10-28, opponent starters from 2026-11-03):** if Yahoo's current status means he can't play (play chance 0: `O`, `NA`, `IR`, `PUP`, `NFI`, `SUSP`, `CEL` -- a game-day inactive, say), it wins over a healthier nflverse / injury-report reading, as a `STATUS CONFLICT` too (`kind: "yahoo out"` in `_meta.status_conflicts`, with `side` `mine` or `opp`). An opponent starter out this way scores 0 in the simulation until his manager replaces him -- the week file only has the current starters, so the warning says so.
- **Projections (`startsit/projections.py`, swappable providers):** `baseline` is an **exponentially weighted mean** (half-life 3 games) of the player's last 8 league-scored games strictly *before* the week -- the tracker's league scoring, and never the week being projected (tested). It is a weighted mean, not a median, so it sits a little above the median lineup_sim treats `p50` as. `p10`/`p90` are his own weighted 10th/90th percentiles with 6+ games; otherwise left out, so `DEFAULT_SPREADS` applies. Players with 1-2 games ("thin history"), a new team, or no games this season are listed in `_meta` and in their `note`. **Zero-stat games (from 2026-11-03):** nflverse's weekly stats have no row for a player who played without recording a stat, so a game like Omar Cooper Jr.'s week 8 of 2026 (50 offense snaps, no catch) used to drop out of his history and leave his projection at his good games. With the DB's snap counts (`tr_snap_counts`, from `tracker.py fetch-snaps`), a game with offense snaps but no stats row counts as 0 points, once that week's stats are published; no snap row and no stats row means he didn't play, and the game is skipped as before. Each such game is listed in his `note`, and the provenance line says how far the snap counts reach -- run `fetch-snaps` every Tuesday, or the newest week's zero-stat games are simply skipped. `csv` layers a hand-supplied file (`id` or `name`, `p50`, optional `p10`/`p90`, optional `play_prob`) over the baseline, row by row. A `play_prob` (0-1) replaces the status-derived chance of playing -- the status is set aside so lineup_sim doesn't zero it, kept in the player's `note`, and the override is listed in `_meta.manual_overrides` and as a warning; a row with only `play_prob` keeps the baseline projection.
- **No projection:** one of *my* players with no `p50` is **left out with a loud warning** -- the simulator must never start or bench someone on an invented number (decide him by hand, or give him a csv row). An *opponent* starter with no `p50` gets a fallback (the median `p50` of that position in the file), labelled in his `note` -- he is starting, and leaving him out would overstate the win probability.
- **Sunday stage:** a game whose scheduled kickoff has passed is `locked`; `started` / `locked_slot` come from the newest roster snapshot, which must have been taken after that kickoff -- otherwise the build **stops** (moving a locked player is worse than no recommendation; run `league_data.py snapshot` first). `actual` is Yahoo's points for a completed week, else the league-scored nflverse stats once published.
- `--run` saves lineup_sim's report beside the file (`..._report.md`, `..._report.json`). Everything goes in gitignored `league_data/`.

### Automatic runs (`startsit/autorun.py`, from 2026-10-29: week 8's Thursday game)

Reports are produced on a schedule timed to each lock, so nobody has to remember to run them. Registered with `python tracker/scheduled_run.py install --job startsit` (two tasks; `status` shows them, `uninstall` removes them):

- **Preliminary:** 06:50 on the morning of each week's first game day (Thursday most weeks, Wednesday in week 12), after the 06:35 league snapshot (a fresh one is taken only if the newest is over an hour old): the same file as `--stage thursday`.
- **Pre-lock:** for every kickoff time at which one of my rostered players plays (starters or bench; not `IR` / `IR+` / `NA`), 60 minutes before kickoff -- inactives post about 90 minutes before, and Yahoo needs a while to show them -- and before the lock. A fresh league snapshot first (current locks, lineup and Yahoo statuses), then Yahoo's live points of my team and my opponent for the week (two read-only calls: `league_data.py`'s per-week roster call, made for the week in progress), then `--stage sunday --live-points` as of that moment: a locked player whose game is over (kicked off 4+ hours ago) is scored from Yahoo's live points, so the win probability starts from the real score. A locked player whose game is still being played keeps his projection (listed in `_meta.locks`). Opponent-only kickoffs get no run. That covers TNF, the 9:30 AM ET international games, each Sunday kickoff time (the 1:05 and 1:25 PM PT games are separate runs: they lock separately, and a merged run would come before the later game's inactives), SNF, MNF and the odd days (week 12 Wednesday / Thanksgiving / Friday, week 15 Saturday, week 16 Christmas).
- **Season end:** nothing after the league's `end_week` (Yahoo settings: 17), and nothing in a week where my team has no matchup on Yahoo's scoreboard (a playoff bye, or eliminated; a consolation game counts as eliminated). Yahoo publishes a week's matchups in the Tuesday 06:35 snapshot, so a week is only planned from then.
- **Scheduling:** `startsit-plan` (daily 06:45) downloads nflverse's schedule -- flex moves included, without loading the DB; else the newest copy on disk, else `nfl_games` -- computes the next 8 days' runs from it and my current roster, and registers them as one-shot triggers on `startsit-run`. Every run time records which schedule source it came from (`league_data/startsit/plan.json`). `python startsit/autorun.py table` prints every remaining week's runs for the current roster without registering anything.
- **The plan waits for the day's league snapshot (from 2026-12-22).** The scheduled plan reads the league snapshot's scoreboard (which weeks I have a matchup in) and roster, so it first waits until the league job's most recent 06:35 run has logged its line in `scheduled_runs.log` (`autorun.league_snapshot_pending`, through the runner's `already_handled`), up to 10 minutes (`PLAN_WAIT`); after that it plans anyway and its log line says so. Why: on 2026-12-22 the PC slept through 06:35 and 06:45, Task Scheduler's missed-start catch-up started both jobs on waking at 07:11:30, and the plan finished 2 seconds later on the day before's scoreboard, which had no week-16 matchups yet -- no runs planned (they were registered by hand the same morning). A longer sign-in delay would not have helped: catch-up on waking ignores it. A plan run by hand doesn't wait. **A failed snapshot ends the wait too** (the runner logs a line whatever the outcome), so every plan run also checks its data (`autorun.stale_league_data`): when the league run of the latest 06:35 slot logged `FAILED`, or the newest successful scoreboard snapshot is older than that slot, the plan still runs and registers, but its output and its `scheduled_runs.log` line start with **`[PLAN STALE DATA]`** and the reason, and `plan.json` carries them as `stale_data`. A registering plan also raises a message box (non-blocking; none on a dry run or with `--no-popup`) in two cases: **the wait timed out** with no league line for the latest 06:35 slot ("league snapshot didn't run before planning", with the commands to take the snapshot and re-run the plan), or **a stale or missing scoreboard after an `OK` league run**. A `FAILED` league run gets no box from the plan: the runner already raised its own. A normal on-time run raises nothing. Since the league job is `OK` only when every resource of its snapshot was, that box is a backstop for the two records disagreeing (clock skew, the plan reading another DB, a resource failure made non-fatal later). A week whose matchups were published since then has no runs in that plan; re-run `python startsit/autorun.py plan --register` after a good league snapshot.
- **Output** in `league_data/startsit/`, never overwritten by another run: `<season>_week<NN>_preliminary.json` and `<season>_week<NN>_prelock_<kickoff local YYYYMMDD_HHMM>.json`, each with `_report.md` / `_report.json`. The `--stage thursday` / `sunday` commands are unchanged.
- **Each report says what it is** under its title (from 2026-11-10; `autorun.report_label`, passed as `build_week.py --label`): `Preliminary (Thu 11-12 06:50): an early look ...`, `Pre-lock: Sun 11-15, 10:00 kickoff (MIN@GB, CAR@NO, JAX@TEN), after inactives`, and for the week's last pre-lock run in the plan -- the last kickoff with one of my players -- `Final call: Mon 11-16, 17:15 kickoff (LAC@BAL), after inactives -- the week's last kickoff with one of my players`. Before, every pre-lock report read "Final call (Sunday, post-inactives)", a Thursday one included. A week file built by hand without a label keeps the stage's wording.
- **On demand:** `python startsit/autorun.py now` -- a report for the current league week (Yahoo's scoreboard; `--week` to choose), as of now, built like a pre-lock run: a fresh league snapshot, Yahoo's live points, `--stage sunday`, compared with my current Yahoo lineup. Written to `league_data/startsit/<season>_week<NN>_ondemand_<local YYYYMMDD_HHMMSS>.json` (+ `_report.md` / `_report.json`), printed to the console, and a Windows notification only when the recommendation differs from the Yahoo lineup. It waits while a tracker log job runs (up to 10 minutes) and then gives up rather than run alongside it (exit 3). It is not a planned run: no `scheduled_runs.log` line, and the plan is left alone. Dry runs: `--no-snapshot --no-live --no-notify --db <copy> --out-dir <scratch>`.
- **Alerts only when there's something to act on:** after a pre-lock run, if the recommended starters differ from my current Yahoo lineup in the fresh snapshot, a Windows notification (non-blocking) says what to swap and how strong the case is -- the recommended lineup is scored against the current one on lineup_sim's own simulations (same draws, same seed) and labelled like its close calls: *coin flip* / *lean* / *clear*. Silent when they agree; the files are written either way. The preliminary run alerts only when a current Yahoo starter can't play at all (bye, an out status such as `IR` / `O` / `NA`, or Out on the injury report).
- **Failures and missed runs:** a failure is a FAILED line in `tracker/logs/scheduled_runs.log` and a message box (the runner's pattern). A pre-lock run that can't start at least 10 minutes before its kickoff (PC asleep or off) is logged `MISSED` with a notification and is never run late. Of several due runs, only the latest runs; the earlier ones are logged as superseded. **The log jobs come first:** sign-in catch-up can start the plan job, a start/sit run and a tracker log job at once, so a start/sit task waits while `tracker-log-thu` / `tracker-log-sun` is running (Task Scheduler's own state); a pre-lock run that is still waiting 13 minutes before kickoff is `MISSED`, never run against a busy log job. Every connection also waits up to 30 s for a lock (the DB is in WAL mode, so reads never block the log job anyway).
- **Read-only toward Yahoo:** nothing here changes a lineup.
- **Limits:** a game still being played when a later pre-lock run happens (the 10:00 games during the 1:05 / 1:25 runs, say) is projected, not scored from its points so far. Yahoo's live points for the week in progress were first checked on 2026-10-28, before any week-8 game (the call works; points 0.0); that they update during games is to be confirmed after the first Thursday game. A `log` run by hand isn't seen by the wait (only the scheduled tasks are).

**Still missing:** projections with real uncertainty (the baseline's spread is a player's own history, or position defaults), a better-chosen weighting -- the baseline's half-life and window were not chosen by projection error, and the 2026 weeks 1-6 backtest's two big misses show what that costs: in week 4 an established second-year receiver was projected 7.7 because the weighting leaned hard on a short slump (his newest game, 2.7 points, carried the most weight, with two other low games in the window) -- he scored 38.2; in week 2 a player with a single prior game was projected from that one game. A player who hasn't played this season is projected from last season's games however old they are (correctly read across the season boundary, but stale), per-player projections from Yahoo (its API has none: `stats;type=week` returns actual points, `projected_week` / `projected_stats` are rejected; only team totals, `team_projected_points`, exist), and lock state from Yahoo itself (derived from kickoff times and snapshot timing instead).

## What it does

1. **Simulates** every player on both rosters 20,000 times. Each player's points follow their own floor/median/ceiling, with a right-skewed tail for boom weeks.
2. **Correlates** players who share an NFL team or game. For example, a QB and his WR boom together, and two RBs on the same team split work. This is what makes stacks show up correctly in win probability.
3. **Rolls for availability**: a 75%-to-play player scores zero in 25% of simulations.
4. **Tries every legal lineup** for your slots, including the flex, and picks the one that beats the opponent's total most often.
5. **Explains close calls**: every one-swap alternative, with the win-probability margin and its noise (±), labelled *coin flip*, *lean*, or *clear*, plus the reason (ceiling vs floor, availability, your `note`).

As an underdog it leans toward ceiling; as a favorite, toward floor. When that makes it differ from the highest-projected lineup by more than noise, the report explains why.

## Week file contract (`schema_version: 1`)

Unknown keys are ignored, so the fetcher can include extra fields like `_comment` or Yahoo keys.

### Top level

| Field | Required | Notes |
|---|---|---|
| `schema_version` | no | `1` |
| `season`, `week` | no | shown in the report |
| `stage` | no | `"thursday"` (preliminary lean) or `"sunday"` (final, post-inactives) |
| `label` | no | what the report says it is, under its title; wins over the stage's wording (`autorun.py` sets it for every run it makes) |
| `league.slots` | no* | starting slots; *defaults to QB, 2 WR, 2 RB, TE, W/R/T with a warning |
| `my_team.name`, `my_team.players` | **players required** | your **whole roster**, bench included |
| `opponent.name`, `opponent.starters` | no | opponent's **starters only**; without them it maximizes points instead |

### `league.slots`

Each entry is one of:
- **A Yahoo-style string:** `"QB"`, `"WR"`, `"W/R/T"`, `"W/R"`, `"Q/W/R/T"` (superflex), `"K"`, `"DEF"`, `"D/ST"`. `BN`, `IR`, `IR+`, and `NA` are ignored, so you can pass Yahoo's roster positions straight through.
- **An object:** `{"name": "FLEX", "eligible": ["WR","RB","TE"]}` or `{"position": "WR", "count": 2}`.

### Player fields

| Field | Required | Notes |
|---|---|---|
| `id` | recommended | stable id (Yahoo `player_key` is ideal). Default: side + name |
| `name`, `pos` | **yes** | `pos` is one of QB / RB / WR / TE / K / DEF (`DST`, `D/ST` accepted) |
| `team`, `opp` | no | NFL team and this week's NFL opponent; turns on correlation. Without them players are treated as independent |
| `p10`, `p50`, `p90` | `p50` **yes** | floor / median / ceiling in **your league's scoring**. `proj` is accepted for `p50` |
| `play_prob` | no | 0–1. Default 1, or from `status` |
| `status` | no | `Q` → 0.80, `GTD` → 0.70, `D` → 0.30 (if no `play_prob`). `O`, `IR`, `SUSP`, `PUP`, `NFI`, `BYE`, `EXEMPT` → 0 |
| `actual` | no | points already scored (game played); replaces the simulation |
| `locked` | no | game has kicked off, so the lineup spot can't change. Defaults to true when `actual` is set |
| `started` | no | with `locked`: was he in your lineup at kickoff? Locked starters must stay; locked bench players can't come in |
| `locked_slot` | no | the slot he's locked into, e.g. `"W/R/T"` |
| `note` | no | short reason shown in the close-call explanation, e.g. `"opportunity edge"` |

If only `p50` is given, floor and ceiling come from rough position defaults (`DEFAULT_SPREADS`), and the report says so. That means you can plug in plain point projections today, and the output gets better once the models produce real quantiles.

Invalid files fail with **every** problem listed at once (`WeekFileError.problems`, exit code 2), so a half-working fetcher gets one complete report instead of a crash on the first bad field.

## Mapping from Yahoo (for the fetcher)

Check these against what the API actually returns once it's working.

| week.json | Yahoo roster data |
|---|---|
| `league.slots` | league settings → roster positions (each with a count) |
| `id` | `player_key` |
| `pos` | the player's display/eligible position |
| `status` | injury status (`Q`, `D`, `O`, `IR`, `SUSP`, `PUP-R`, …) |
| `started`, `locked_slot` | selected position (anything but `BN`/`IR` = started) |
| `locked` | player's lineup spot no longer editable (game started) |
| `actual` | player points for the week, once the game is final |
| opponent `starters` | opponent team's roster for the week, filtered to non-`BN`/`IR` selected positions |

## Output

`run_week(week_dict, n_sims=20000, seed=None)` returns a dict with: `win_prob`, `my_median`, `opp_median`, `lineup` (slot → player), `bench`, `out`, `max_points_lineup` + `max_points_win_prob`, `close_calls` (start / over / margin / se / label / why), `warnings`, and `report_md` (ready for the newsletter or chat). The CLI writes the same with `--json` and `--md`.

Use `--seed` when you want repeatable output, such as a newsletter run you might re-generate.

## Knobs to tune later

All are module-level constants at the top of `lineup_sim.py`:
- `DEFAULT_SPREADS`: fallback floor/ceiling multipliers. Retire them once the opportunity × efficiency models output quantiles.
- `SAME_TEAM_CORR`, `OPP_TEAM_CORR`: correlation priors. You can fit these from `player_week_stats` in the history database (correlation of weekly fantasy points by position pair, same team / same game).
- `STATUS_PLAY_PROB`: injury-designation priors. You can fit these from historical designations vs. actual snaps.

As with the model, any fitted constant should come from a chronological split, never from the season it will be used on.

## Where O.D.D.S. plugs in

Upstream, in the projections, and only as a signal. O.D.D.S. ranks low-usage players by spike-week likelihood; it isn't a start/sit model for established starters and shouldn't be used as one. Where it matters here is the edges of the lineup: the flex, bench depth, and a waiver add you're deciding whether to start. A high O.D.D.S. rank can widen that player's `p90` and set `note` (e.g. `"O.D.D.S. top-10"`) so the reason shows up in the close-call explanation. The simulator stays model-agnostic, so you can A/B projection sources by running the same week file twice.

## Backtesting

For past weeks, build week files with the projections you *would have had* plus real `actual`s. Run the simulator with actuals removed, then score its lineup with the actuals. Track two numbers: **points left on the bench** vs. the hindsight-optimal lineup, and **record on calls labelled lean/clear** vs. just starting Yahoo's top projections. As with O.D.D.S., 2026 weeks can only be judged prospectively, as they happen.
