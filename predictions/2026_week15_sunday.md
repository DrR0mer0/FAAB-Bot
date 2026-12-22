# Predictions: 2026 week 15

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-12-20T15:00:38.434029+00:00

- Total eligible: 2257
- After position filter (QB/RB/WR/TE): 694
- Stable scored: 346 (345 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 68
- Long-term roster status overruled by Yahoo's current status (scored): 2
- Not on an NFL roster (released, retired or unsigned), not scored: 69
  - of them, per Yahoo (NA) while the weekly roster still says active: 1
- Out/Doubtful on the injury report, not ranked: 15
- Game-status designations (Out/Doubtful/Questionable) at generation time: 147 player(s) on 32 of the 32 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 120
- Team-changed suppressed: 38
- Mixed-team trailing window suppressed: 26
- New-competitor suppressed: 12 (6 via production, 2 via draft, 4 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Jacory Croskey-Merritt | RB | WAS | 0.3446 |
| 2 | Kaytron Allen *(starter back)* | RB | MIA | 0.3435 |
| 3 | Josh Jacobs | RB | GB | 0.3360 |
| 4 | Josh Downs | WR | KC | 0.3222 |
| 5 | Cam Skattebo | RB | NYG | 0.3160 |
| 6 | Jaylen Wright *(starter back)* | RB | MIA | 0.3062 |
| 7 | Aaron Jones | RB | MIN | 0.3029 |
| 8 | Raheim Sanders | RB | CLE | 0.3017 |
| 9 | Chase Brown | RB | CIN | 0.3012 |
| 10 | Xavier Hutchinson | WR | HOU | 0.2942 |
| 11 | Seth McGowan *(thin window)* | RB | IND | 0.2890 |
| 12 | Woody Marks | RB | HOU | 0.2886 |
| 13 | Kaleb Johnson *(starter back)* | RB | GB | 0.2884 |
| 14 | Konata Mumpfield | WR | LA | 0.2877 |
| 15 | DK Metcalf | WR | PIT | 0.2793 |
| 16 | Jordan Mason | RB | MIN | 0.2783 |
| 17 | Tank Dell | WR | HOU | 0.2781 |
| 18 | Chris Bell | WR | MIA | 0.2775 |
| 19 | Drake London | WR | ATL | 0.2771 |
| 20 | Ja'Marr Chase | WR | CIN | 0.2762 |
| 21 | Rashee Rice | WR | KC | 0.2751 |
| 22 | Devin Singletary *(starter back)* | RB | NYG | 0.2746 |
| 23 | Marvin Harrison Jr. | WR | HOU | 0.2730 |
| 24 | Mike Washington Jr. | RB | LV | 0.2714 |
| 25 | Kevin Coleman Jr. | WR | MIA | 0.2713 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaytron Allen (#2): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Jaylen Wright (#6): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Kaleb Johnson (#13): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Devin Singletary (#22): usage built while Cam Skattebo missed week 13; Cam Skattebo back in week 14 at 48% of snaps (Devin Singletary 6%)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Seth McGowan (#11): played 1 of IND's last 3 games (missed weeks 12, 14); the model's 3-game window is weeks 9-11

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Josh Jacobs (#3): Limited** (Finger)
- Josh Downs (#4): Full (Hip)
- Xavier Hutchinson (#10): Full (Hip)
- Seth McGowan (#11): Full (Hamstring)
- Konata Mumpfield (#14): Full (Chest)
- Tank Dell (#17): Full (Shoulder)
- Rashee Rice (#21): Full (Knee)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Darren Waller (TE, CAR): Doubtful
- Andrew Ogletree (TE, IND): Out
- Barion Brown (WR, NO): Out
- Bucky Irving (RB, TB): Out
- Darnell Mooney (WR, NYG): Out
- Devontez Walker (WR, BAL): Out
- Drake Maye (QB, NE): Out
- Dyami Brown (WR, WAS): Out
- Feleipe Franks (TE, CAR): Out
- Marlin Klein (TE, HOU): Out
- Quinshon Judkins (RB, CLE): Out
- Sione Vaki (RB, DET): Out
- Trevor Lawrence (QB, JAX): Out
- Tyler Shough (QB, NO): Out
- Will Mallory (TE, IND): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-12-20 15:00 UTC (244 of the pool's 346 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 905 of the 972 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 2 | Kaytron Allen *(starter back)* | RB | MIA | 0.3435 | Free agent |
| 6 | Jaylen Wright *(starter back)* | RB | MIA | 0.3062 | Free agent |
| 10 | Xavier Hutchinson | WR | HOU | 0.2942 | Free agent |
| 13 | Kaleb Johnson *(starter back)* | RB | GB | 0.2884 | Free agent |
| 18 | Chris Bell | WR | MIA | 0.2775 | Free agent |
| 22 | Devin Singletary *(starter back)* | RB | NYG | 0.2746 | Free agent |
| 23 | Marvin Harrison Jr. | WR | HOU | 0.2730 | Free agent |
| 24 | Mike Washington Jr. | RB | LV | 0.2714 | Free agent |
| 25 | Kevin Coleman Jr. | WR | MIA | 0.2713 | Free agent |
| 30 | Ted Hurst III *(starter back)* | WR | TB | 0.2676 | Free agent |
| 34 | Savion Williams | WR | GB | 0.2595 | Free agent |
| 36 | Xavier Restrepo | WR | TEN | 0.2575 | Free agent |
| 37 | Rachaad White | RB | WAS | 0.2574 | Free agent |
| 40 | Bam Knight | RB | ARI | 0.2551 | Free agent |
| 41 | Zachariah Branch *(starter back)* | WR | ATL | 0.2546 | Free agent |
| 44 | Chris Brooks | RB | GB | 0.2519 | Free agent |
| 46 | Justice Hill | RB | BAL | 0.2486 | Waivers (2026-12-21) |
| 47 | Germie Bernard | WR | PIT | 0.2486 | Free agent |
| 49 | Chris Rodriguez Jr. | RB | JAX | 0.2484 | Free agent |
| 50 | Jerry Jeudy | WR | CLE | 0.2481 | Free agent |
| 55 | Antonio Williams *(thin window)* | WR | WAS | 0.2468 | Free agent |
| 56 | Harrison Wallace III | WR | ARI | 0.2450 | Free agent |
| 57 | Elic Ayomanor | WR | TEN | 0.2447 | Free agent |
| 60 | Tre Tucker | WR | LV | 0.2397 | Free agent |
| 61 | Anthony Gould | WR | IND | 0.2394 | Free agent |

_Starter back:_
- Kaytron Allen (#2): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Jaylen Wright (#6): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Kaleb Johnson (#13): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Devin Singletary (#22): usage built while Cam Skattebo missed week 13; Cam Skattebo back in week 14 at 48% of snaps (Devin Singletary 6%)
- Ted Hurst III (#30): usage built while Chris Godwin Jr. missed week 14; Chris Godwin Jr. not back yet, available this week
- Zachariah Branch (#41): usage built while Jahan Dotson missed week 13; Jahan Dotson back in week 14 at 93% of snaps (Zachariah Branch 59%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Antonio Williams (#55): played 1 of WAS's last 3 games (missed weeks 13-14); the model's 3-game window is weeks 10-12
