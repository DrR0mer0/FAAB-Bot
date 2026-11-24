# Predictions: 2026 week 11

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-11-22T15:00:41.427223+00:00

- Total eligible: 2192
- After position filter (QB/RB/WR/TE): 673
- Stable scored: 297 (293 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 56
- Long-term roster status overruled by Yahoo's current status (scored): 2
- No game this week (bye), not scored: 121
- Not on an NFL roster (released, retired or unsigned), not scored: 60
  - of them, per Yahoo (NA) while the weekly roster still says active: 1
- Out/Doubtful on the injury report, not ranked: 9
- Game-status designations (Out/Doubtful/Questionable) at generation time: 143 player(s) on 25 of the 26 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 41
- Team-changed suppressed: 32
- Mixed-team trailing window suppressed: 40
- New-competitor suppressed: 17 (10 via production, 1 via draft, 6 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Emmett Johnson | RB | KC | 0.3819 |
| 2 | Omarion Hampton | RB | LAC | 0.3449 |
| 3 | Jonah Coleman | RB | DEN | 0.3368 |
| 4 | Tyler Allgeier | RB | ARI | 0.3171 |
| 5 | Carnell Tate *(thin window)* | WR | TEN | 0.3148 |
| 6 | Saquon Barkley | RB | PHI | 0.3142 |
| 7 | Ashton Jeanty | RB | LV | 0.2993 |
| 8 | Ryan Flournoy | WR | DAL | 0.2968 |
| 9 | Austin Ekeler | RB | WAS | 0.2945 |
| 10 | Rachaad White | RB | WAS | 0.2928 |
| 11 | Justin Jefferson | WR | MIN | 0.2892 |
| 12 | Derrick Henry | RB | BAL | 0.2824 |
| 13 | Kaelon Black | RB | SF | 0.2818 |
| 14 | Travis Etienne *(thin window)* | RB | NO | 0.2814 |
| 15 | Justice Hill | RB | BAL | 0.2809 |
| 16 | Courtland Sutton | WR | DEN | 0.2733 |
| 17 | Jordan Mason | RB | MIN | 0.2715 |
| 18 | Elic Ayomanor | WR | TEN | 0.2696 |
| 19 | Zay Flowers | WR | BAL | 0.2678 |
| 20 | Malik Washington | WR | MIA | 0.2651 |
| 21 | Pat Bryant *(thin window)* | WR | DEN | 0.2648 |
| 22 | Garrett Wilson | WR | NYJ | 0.2637 |
| 23 | Elijah Mitchell | RB | PHI | 0.2630 |
| 24 | Aaron Jones | RB | MIN | 0.2626 |
| 25 | Jaylen Waddle | WR | DEN | 0.2607 |

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Carnell Tate (#5): played 1 of TEN's last 3 games (missed weeks 8, 10); the model's 3-game window is weeks 5-7
- Travis Etienne (#14): played 1 of NO's last 3 games (missed weeks 7, 9); the model's 3-game window is weeks 2-3, 10
- Pat Bryant (#21): played 1 of DEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 3-4, 9

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Saquon Barkley (#6): Full (Hamstring)
- Courtland Sutton (#16): Full (Not injury related - resting player)
- Jaylen Waddle (#25): Full (Concussion)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Dalton Kincaid (TE, BUF): Doubtful
- Dontayvion Wicks (WR, PHI): Out
- Isaiah Williams (WR, NYJ): Out
- Jake Ferguson (TE, DAL): Out
- Jonathan Mingo (WR, DAL): Out
- Jordan Addison (WR, MIN): Out
- Kenneth Walker III (RB, KC): Out
- Kyler Murray (QB, MIN): Out
- Omar Cooper Jr. (WR, NYJ): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-11-22 15:00 UTC (198 of the pool's 297 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 902 of the 970 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 10 | Rachaad White | RB | WAS | 0.2928 | Waivers (2026-11-23) |
| 20 | Malik Washington | WR | MIA | 0.2651 | Waivers (2026-11-23) |
| 21 | Pat Bryant *(thin window)* | WR | DEN | 0.2648 | Free agent |
| 23 | Elijah Mitchell | RB | PHI | 0.2630 | Free agent |
| 26 | Tyjae Spears *(thin window)* | RB | TEN | 0.2603 | Free agent |
| 28 | Marvin Mims Jr. | WR | DEN | 0.2571 | Free agent |
| 30 | Devin Singletary | RB | NYG | 0.2545 | Free agent |
| 31 | Germie Bernard | WR | PIT | 0.2544 | Free agent |
| 32 | Chris Bell | WR | MIA | 0.2520 | Free agent |
| 34 | Chimere Dike *(starter back)* | WR | TEN | 0.2485 | Free agent |
| 35 | Caleb Douglas | WR | MIA | 0.2478 | Free agent |
| 38 | Xavier Worthy | WR | KC | 0.2450 | Free agent |
| 39 | Kimani Vidal | RB | LAC | 0.2441 | Free agent |
| 43 | Antonio Williams | WR | WAS | 0.2415 | Free agent |
| 44 | Tre Harris | WR | LAC | 0.2402 | Free agent |
| 45 | Justin Herbert | QB | LAC | 0.2400 | Free agent |
| 47 | Malachi Fields | WR | NYG | 0.2382 | Free agent |
| 50 | Treylon Burks | WR | WAS | 0.2343 | Free agent |
| 53 | Makai Lemon | WR | PHI | 0.2314 | Free agent |
| 54 | Nick Mullens *(thin window)* | QB | JAX | 0.2312 | Free agent |
| 57 | Chris Rodriguez Jr. | RB | JAX | 0.2299 | Free agent |
| 60 | Will Shipley *(starter back)* *(thin window)* | RB | PHI | 0.2284 | Free agent |
| 64 | AJ Dillon *(thin window)* | RB | CAR | 0.2241 | Free agent |
| 70 | Keaton Mitchell | RB | LAC | 0.2228 | Free agent |
| 71 | Trevor Etienne | RB | CAR | 0.2226 | Free agent |

_Starter back:_
- Chimere Dike (#34): usage built while Calvin Ridley missed week 7; Calvin Ridley back in week 10 at 7% of snaps (Chimere Dike 95%)
- Chimere Dike (#34): usage built while Carnell Tate missed weeks 8, 10; Carnell Tate not back yet, available this week
- Will Shipley (#60): usage built while Saquon Barkley missed week 5; Saquon Barkley back in week 9 at 59% of snaps (Will Shipley did not play)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Pat Bryant (#21): played 1 of DEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 3-4, 9
- Tyjae Spears (#26): played 1 of TEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 5-6, 10
- Nick Mullens (#54): played 0 of JAX's last 3 games (missed weeks 8-10); the model's 3-game window is 2025 weeks 15, 18 and week 1
- Will Shipley (#60): played 0 of PHI's last 3 games (missed weeks 7-9); the model's 3-game window is weeks 3-5
- AJ Dillon (#64): played 0 of CAR's last 3 games (missed weeks 8-10); the model's 3-game window is weeks 2-4
