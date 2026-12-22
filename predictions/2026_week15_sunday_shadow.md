# Predictions: 2026 week 15

Model: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

Generated: 2026-12-20T15:00:38.465239+00:00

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
| 1 | Jacory Croskey-Merritt | RB | WAS | 0.7712 |
| 2 | Josh Jacobs | RB | GB | 0.7659 |
| 3 | DK Metcalf | WR | PIT | 0.7486 |
| 4 | Ollie Gordon II | RB | MIA | 0.7402 |
| 5 | Raheim Sanders | RB | CLE | 0.7309 |
| 6 | Cam Skattebo | RB | NYG | 0.7236 |
| 7 | Chase Brown | RB | CIN | 0.7226 |
| 8 | Garrett Wilson | WR | NYJ | 0.7207 |
| 9 | Josh Downs | WR | KC | 0.7066 |
| 10 | Xavier Hutchinson | WR | HOU | 0.6955 |
| 11 | Jaylen Wright *(starter back)* | RB | MIA | 0.6886 |
| 12 | Jordan Mason | RB | MIN | 0.6863 |
| 13 | Chig Okonkwo | TE | WAS | 0.6807 |
| 14 | Konata Mumpfield | WR | LA | 0.6748 |
| 15 | Braelon Allen | RB | NYJ | 0.6734 |
| 16 | Kaleb Johnson *(starter back)* | RB | GB | 0.6726 |
| 17 | Stefon Diggs | WR | WAS | 0.6689 |
| 18 | Malachi Fields | WR | NYG | 0.6687 |
| 19 | Caleb Douglas | WR | MIA | 0.6680 |
| 20 | Josh Cameron *(starter back)* | WR | JAX | 0.6630 |
| 21 | Chris Bell | WR | MIA | 0.6595 |
| 22 | Tre Tucker | WR | LV | 0.6583 |
| 23 | Rashee Rice | WR | KC | 0.6548 |
| 24 | Aaron Jones | RB | MIN | 0.6531 |
| 25 | Tyler Warren | TE | IND | 0.6528 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Jaylen Wright (#11): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Kaleb Johnson (#16): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Josh Cameron (#20): usage built while Parker Washington missed weeks 12-14; Parker Washington not back yet, available this week

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Josh Jacobs (#2): Limited** (Finger)
- Josh Downs (#9): Full (Hip)
- Xavier Hutchinson (#10): Full (Hip)
- Konata Mumpfield (#14): Full (Chest)
- **Stefon Diggs (#17): DNP** (Not injury related - resting player)
- Malachi Fields (#18): Full (Quadricep)
- Caleb Douglas (#19): Full (Quadricep)
- Rashee Rice (#23): Full (Knee)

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
| 10 | Xavier Hutchinson | WR | HOU | 0.6955 | Free agent |
| 11 | Jaylen Wright *(starter back)* | RB | MIA | 0.6886 | Free agent |
| 13 | Chig Okonkwo | TE | WAS | 0.6807 | Free agent |
| 16 | Kaleb Johnson *(starter back)* | RB | GB | 0.6726 | Free agent |
| 20 | Josh Cameron *(starter back)* | WR | JAX | 0.6630 | Free agent |
| 21 | Chris Bell | WR | MIA | 0.6595 | Free agent |
| 22 | Tre Tucker | WR | LV | 0.6583 | Free agent |
| 26 | Mike Washington Jr. | RB | LV | 0.6528 | Free agent |
| 27 | Bo Nix | QB | DEN | 0.6518 | Free agent |
| 29 | Courtland Sutton | WR | DEN | 0.6482 | Free agent |
| 30 | Xavier Restrepo | WR | TEN | 0.6474 | Free agent |
| 32 | Tommy Tremble | TE | CAR | 0.6454 | Free agent |
| 33 | Mack Hollins | WR | NE | 0.6450 | Free agent |
| 34 | Michael Mayer | TE | LV | 0.6422 | Free agent |
| 35 | DeMario Douglas | WR | NE | 0.6417 | Free agent |
| 36 | Marvin Harrison Jr. | WR | HOU | 0.6406 | Free agent |
| 38 | Bam Knight | RB | ARI | 0.6397 | Free agent |
| 39 | Ted Hurst III *(starter back)* | WR | TB | 0.6381 | Free agent |
| 42 | Omar Cooper Jr. *(thin window)* | WR | NYJ | 0.6338 | Free agent |
| 50 | Jerry Jeudy | WR | CLE | 0.6293 | Free agent |
| 56 | Antonio Williams *(thin window)* | WR | WAS | 0.6213 | Free agent |
| 57 | Spencer Rattler | QB | NO | 0.6212 | Free agent |
| 58 | Mason Rudolph | QB | PIT | 0.6204 | Free agent |
| 59 | Adonai Mitchell | WR | NYJ | 0.6204 | Free agent |
| 60 | Kenny Pickett *(thin window)* | QB | CAR | 0.6201 | Free agent |

_Starter back:_
- Jaylen Wright (#11): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Kaleb Johnson (#16): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Josh Cameron (#20): usage built while Parker Washington missed weeks 12-14; Parker Washington not back yet, available this week
- Ted Hurst III (#39): usage built while Chris Godwin Jr. missed week 14; Chris Godwin Jr. not back yet, available this week

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Omar Cooper Jr. (#42): played 1 of NYJ's last 3 games (missed weeks 11-12); the model's 3-game window is weeks 7, 9, 14
- Antonio Williams (#56): played 1 of WAS's last 3 games (missed weeks 13-14); the model's 3-game window is weeks 10-12
- Kenny Pickett (#60): played 0 of CAR's last 3 games (missed weeks 12-14); the model's 3-game window is weeks 1-2, 7
