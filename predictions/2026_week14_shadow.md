# Predictions: 2026 week 14

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-12-10T15:24:48.559534+00:00

- Total eligible: 2244
- After position filter (QB/RB/WR/TE): 691
- Stable scored: 419 (405 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 73
- No game this week (bye), not scored: 50
- Not on an NFL roster (released, retired or unsigned), not scored: 64
- Out/Doubtful on the injury report, not ranked: 2
- Game-status designations (Out/Doubtful/Questionable) at generation time: 5 player(s) on 2 of the 24 teams on this week's report (MIN, NE) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 43
- Mixed-team trailing window suppressed: 25
- New-competitor suppressed: 15 (8 via production, 1 via draft, 6 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Ashton Jeanty | RB | LV | 0.3550 |
| 2 | Audric Estimé | RB | NO | 0.3207 |
| 3 | Braelon Allen | RB | NYJ | 0.3166 |
| 4 | Saquon Barkley | RB | PHI | 0.3117 |
| 5 | Quinshon Judkins *(ESPN Questionable)* | RB | CLE | 0.3066 |
| 6 | Jameson Williams | WR | DET | 0.3063 |
| 7 | Mike Washington Jr. | RB | LV | 0.3041 |
| 8 | Chase Brown | RB | CIN | 0.2996 |
| 9 | Aaron Jones | RB | MIN | 0.2980 |
| 10 | Samaje Perine | RB | CIN | 0.2973 |
| 11 | Amon-Ra St. Brown | WR | DET | 0.2918 |
| 12 | Jadarian Price *(ESPN IR)* | RB | SEA | 0.2883 |
| 13 | Will Shipley | RB | PHI | 0.2879 |
| 14 | Matthew Golden *(ESPN Questionable)* | WR | GB | 0.2862 |
| 15 | Kaleb Johnson *(starter back)* | RB | GB | 0.2858 |
| 16 | Jordan Mason | RB | MIN | 0.2850 |
| 17 | Rhamondre Stevenson | RB | NE | 0.2838 |
| 18 | Christian Watson *(ESPN Questionable)* | WR | GB | 0.2789 |
| 19 | Antonio Williams *(ESPN Out)* | WR | WAS | 0.2759 |
| 20 | Makai Lemon | WR | PHI | 0.2749 |
| 21 | Zay Flowers | WR | BAL | 0.2729 |
| 22 | Jordan Addison *(thin window)* | WR | MIN | 0.2726 |
| 23 | Jacory Croskey-Merritt | RB | WAS | 0.2703 |
| 24 | DK Metcalf | WR | PIT | 0.2701 |
| 25 | Kimani Vidal *(ESPN Doubtful)* | RB | LAC | 0.2688 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#15): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Jordan Addison (#22): played 1 of MIN's last 3 games (missed weeks 11-12); the model's 3-game window is weeks 8-9, 13

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Saquon Barkley (#4): Full (Neck)
- **Quinshon Judkins (#5): DNP** (Concussion)
- Will Shipley (#13): Full (Foot)
- **Matthew Golden (#14): Limited** (Ankle)
- Rhamondre Stevenson (#17): Full (Not injury related - resting player)
- **Christian Watson (#18): Limited** (Rib)
- **Antonio Williams (#19): DNP** (Knee)
- Jordan Addison (#22): Full (Thumb)

## Unofficial game status (display only)

_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._

- Quinshon Judkins (#5): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: DNP)
- Jadarian Price (#12): ESPN IR, Yahoo IR; official report: no game status yet
- Matthew Golden (#14): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Christian Watson (#18): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Antonio Williams (#19): ESPN Out, Yahoo O; official report: no game status yet (latest practice: DNP)
- Kimani Vidal (#25): ESPN Doubtful, Yahoo D; official report: no game status yet

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Drake Maye (QB, NE): Out
- Myles Price (WR, MIN): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-12-10 15:24 UTC (293 of the pool's 419 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 904 of the 972 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 7 | Mike Washington Jr. | RB | LV | 0.3041 | Free agent |
| 12 | Jadarian Price *(ESPN IR)* | RB | SEA | 0.2883 | Free agent |
| 13 | Will Shipley | RB | PHI | 0.2879 | Free agent |
| 15 | Kaleb Johnson *(starter back)* | RB | GB | 0.2858 | Free agent |
| 19 | Antonio Williams *(ESPN Out)* | WR | WAS | 0.2759 | Free agent |
| 20 | Makai Lemon | WR | PHI | 0.2749 | Waivers (2026-12-11) |
| 25 | Kimani Vidal *(ESPN Doubtful)* | RB | LAC | 0.2688 | Free agent |
| 30 | Tre Harris *(ESPN Questionable)* | WR | LAC | 0.2642 | Free agent |
| 33 | DeMario Douglas | WR | NE | 0.2612 | Free agent |
| 34 | Tai Felton *(starter back)* | WR | MIN | 0.2607 | Free agent |
| 35 | Chris Rodriguez Jr. | RB | JAX | 0.2602 | Waivers (2026-12-11) |
| 38 | Germie Bernard *(starter back)* | WR | PIT | 0.2579 | Free agent |
| 41 | Darius Cooper | WR | PHI | 0.2576 | Free agent |
| 42 | Corey Kiner | RB | NE | 0.2564 | Free agent |
| 45 | Jerry Jeudy *(ESPN Questionable)* | WR | CLE | 0.2528 | Free agent |
| 50 | Chris Brooks | RB | GB | 0.2495 | Free agent |
| 55 | Josh Cameron | WR | JAX | 0.2484 | Free agent |
| 56 | Chris Bell | WR | MIA | 0.2484 | Free agent |
| 59 | Greg Dulcich | TE | MIA | 0.2464 | Free agent |
| 60 | Ted Hurst III | WR | TB | 0.2452 | Free agent |
| 61 | Hunter Henry | TE | NE | 0.2451 | Free agent |
| 64 | Jack Bech | WR | LV | 0.2440 | Free agent |
| 67 | Marvin Harrison Jr. | WR | HOU | 0.2408 | Free agent |
| 74 | Austin Ekeler | RB | WAS | 0.2373 | Free agent |
| 75 | Mack Hollins | WR | NE | 0.2361 | Free agent |

_Starter back:_
- Kaleb Johnson (#15): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Tai Felton (#34): usage built while Jordan Addison missed weeks 11-12; Jordan Addison back in week 13 at 41% of snaps (Tai Felton 49%)
- Germie Bernard (#38): usage built while Michael Pittman missed week 11; Michael Pittman back in week 13 at 26% of snaps (Germie Bernard 72%)

_Unofficial game status (ESPN or Yahoo more severe than the official report; see the main report's section):_
- Jadarian Price (#12): ESPN IR, Yahoo IR; official report: no game status yet
- Antonio Williams (#19): ESPN Out, Yahoo O; official report: no game status yet (latest practice: DNP)
- Kimani Vidal (#25): ESPN Doubtful, Yahoo D; official report: no game status yet
- Tre Harris (#30): ESPN Questionable, Yahoo Q; official report: no game status yet
- Jerry Jeudy (#45): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
