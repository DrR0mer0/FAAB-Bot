# Predictions: 2026 week 15

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-12-20T15:00:38.505457+00:00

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
| 1 | Raheim Sanders | RB | CLE | 0.9168 |
| 2 | Josh Jacobs | RB | GB | 0.9105 |
| 3 | Jacory Croskey-Merritt | RB | WAS | 0.9046 |
| 4 | DK Metcalf | WR | PIT | 0.9025 |
| 5 | Ollie Gordon II | RB | MIA | 0.8994 |
| 6 | Chase Brown | RB | CIN | 0.8897 |
| 7 | Cam Skattebo | RB | NYG | 0.8868 |
| 8 | Garrett Wilson | WR | NYJ | 0.8846 |
| 9 | Chig Okonkwo | TE | WAS | 0.8841 |
| 10 | Tyler Allgeier | RB | ARI | 0.8840 |
| 11 | Jaylen Wright *(starter back)* | RB | MIA | 0.8799 |
| 12 | Josh Downs | WR | KC | 0.8776 |
| 13 | Kaleb Johnson *(starter back)* | RB | GB | 0.8775 |
| 14 | Xavier Hutchinson | WR | HOU | 0.8723 |
| 15 | Tyler Warren | TE | IND | 0.8700 |
| 16 | Jordan Mason | RB | MIN | 0.8695 |
| 17 | Laquon Treadwell | WR | IND | 0.8681 |
| 18 | Kaytron Allen *(starter back)* | RB | MIA | 0.8679 |
| 19 | Konata Mumpfield | WR | LA | 0.8658 |
| 20 | Courtland Sutton | WR | DEN | 0.8651 |
| 21 | Kenny Pickett *(thin window)* | QB | CAR | 0.8647 |
| 22 | Stefon Diggs | WR | WAS | 0.8634 |
| 23 | Josh Cameron *(starter back)* | WR | JAX | 0.8611 |
| 24 | Bryce Young | QB | CAR | 0.8597 |
| 25 | Caleb Douglas | WR | MIA | 0.8586 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Jaylen Wright (#11): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Kaleb Johnson (#13): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Kaytron Allen (#18): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Josh Cameron (#23): usage built while Parker Washington missed weeks 12-14; Parker Washington not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Kenny Pickett (#21): played 0 of CAR's last 3 games (missed weeks 12-14); the model's 3-game window is weeks 1-2, 7

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Josh Jacobs (#2): Limited** (Finger)
- Josh Downs (#12): Full (Hip)
- Xavier Hutchinson (#14): Full (Hip)
- Konata Mumpfield (#19): Full (Chest)
- **Stefon Diggs (#22): DNP** (Not injury related - resting player)
- Bryce Young (#24): Full (Foot)
- Caleb Douglas (#25): Full (Quadricep)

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
