# Predictions: 2026 week 11

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-11-19T15:00:44.926141+00:00

- Total eligible: 2192
- After position filter (QB/RB/WR/TE): 673
- Stable scored: 330 (316 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 63
- No game this week (bye), not scored: 122
- Not on an NFL roster (released, retired or unsigned), not scored: 57
- Out/Doubtful on the injury report, not ranked: 4
- Game-status designations (Out/Doubtful/Questionable) at generation time: 16 player(s) on 2 of the 24 teams on this week's report (HOU, IND) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 36
- Mixed-team trailing window suppressed: 43
- New-competitor suppressed: 18 (11 via production, 1 via draft, 6 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Emmett Johnson *(starter back)* | RB | KC | 0.3819 |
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
| 16 | Jonathan Taylor | RB | IND | 0.2785 |
| 17 | Courtland Sutton | WR | DEN | 0.2733 |
| 18 | David Montgomery *(thin window)* | RB | HOU | 0.2728 |
| 19 | Jordan Mason | RB | MIN | 0.2715 |
| 20 | Elic Ayomanor | WR | TEN | 0.2696 |
| 21 | Zay Flowers | WR | BAL | 0.2678 |
| 22 | Malik Washington | WR | MIA | 0.2651 |
| 23 | Pat Bryant *(thin window)* | WR | DEN | 0.2648 |
| 24 | Garrett Wilson | WR | NYJ | 0.2637 |
| 25 | Elijah Mitchell | RB | PHI | 0.2630 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Emmett Johnson (#1): usage built while Kenneth Walker III missed week 10; Kenneth Walker III not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Carnell Tate (#5): played 1 of TEN's last 3 games (missed weeks 8, 10); the model's 3-game window is weeks 5-7
- Travis Etienne (#14): played 1 of NO's last 3 games (missed weeks 7, 9); the model's 3-game window is weeks 2-3, 10
- David Montgomery (#18): played 0 of HOU's last 3 games (missed weeks 7, 9-10); the model's 3-game window is weeks 3-5
- Pat Bryant (#23): played 1 of DEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 3-4, 9

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Carnell Tate (#5): Limited** (Shoulder)
- Saquon Barkley (#6): Full (Hamstring)
- **Courtland Sutton (#17): Limited** (Not injury related - resting player)
- David Montgomery (#18): Full (Groin)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Brevin Jordan (TE, HOU): Out
- Marvin Harrison Jr. (WR, HOU): Out
- Will Mallory (TE, IND): Out
- Woody Marks (RB, HOU): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-11-19 15:00 UTC (228 of the pool's 330 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 902 of the 970 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 9 | Austin Ekeler | RB | WAS | 0.2945 | Free agent |
| 10 | Rachaad White | RB | WAS | 0.2928 | Waivers (2026-11-20) |
| 15 | Justice Hill | RB | BAL | 0.2809 | Free agent |
| 17 | Courtland Sutton | WR | DEN | 0.2733 | Free agent |
| 20 | Elic Ayomanor | WR | TEN | 0.2696 | Free agent |
| 22 | Malik Washington | WR | MIA | 0.2651 | Free agent |
| 23 | Pat Bryant *(thin window)* | WR | DEN | 0.2648 | Free agent |
| 25 | Elijah Mitchell | RB | PHI | 0.2630 | Free agent |
| 27 | Tank Dell | WR | HOU | 0.2620 | Waivers (2026-11-20) |
| 29 | Tyjae Spears *(thin window)* | RB | TEN | 0.2603 | Free agent |
| 31 | Marvin Mims Jr. | WR | DEN | 0.2571 | Free agent |
| 33 | Jordan Addison | WR | MIN | 0.2554 | Waivers (2026-11-20) |
| 34 | Devin Singletary | RB | NYG | 0.2545 | Free agent |
| 35 | Germie Bernard | WR | PIT | 0.2544 | Waivers (2026-11-20) |
| 36 | Xavier Hutchinson | WR | HOU | 0.2533 | Free agent |
| 38 | Chris Bell | WR | MIA | 0.2520 | Free agent |
| 40 | Chimere Dike *(starter back)* | WR | TEN | 0.2485 | Free agent |
| 41 | Caleb Douglas | WR | MIA | 0.2478 | Free agent |
| 44 | Xavier Worthy | WR | KC | 0.2450 | Free agent |
| 45 | Kimani Vidal | RB | LAC | 0.2441 | Free agent |
| 49 | Antonio Williams | WR | WAS | 0.2415 | Free agent |
| 50 | Tre Harris | WR | LAC | 0.2402 | Free agent |
| 51 | Justin Herbert | QB | LAC | 0.2400 | Free agent |
| 53 | Omar Cooper Jr. *(starter back)* | WR | NYJ | 0.2384 | Waivers (2026-11-20) |
| 54 | Malachi Fields | WR | NYG | 0.2382 | Free agent |

_Starter back:_
- Chimere Dike (#40): usage built while Calvin Ridley missed week 7; Calvin Ridley back in week 10 at 7% of snaps (Chimere Dike 95%)
- Chimere Dike (#40): usage built while Carnell Tate missed weeks 8, 10; Carnell Tate not back yet, available this week
- Omar Cooper Jr. (#53): usage built while Adonai Mitchell missed week 6; Adonai Mitchell back in week 10 at 87% of snaps (Omar Cooper Jr. 1%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Pat Bryant (#23): played 1 of DEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 3-4, 9
- Tyjae Spears (#29): played 1 of TEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 5-6, 10
