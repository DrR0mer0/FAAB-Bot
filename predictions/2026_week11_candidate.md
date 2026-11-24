# Predictions: 2026 week 11

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-11-19T15:00:44.966328+00:00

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
| 1 | Omarion Hampton | RB | LAC | 0.9228 |
| 2 | Jonah Coleman | RB | DEN | 0.9211 |
| 3 | Emmett Johnson *(starter back)* | RB | KC | 0.9010 |
| 4 | Zay Flowers | WR | BAL | 0.8979 |
| 5 | Adonai Mitchell *(starter back)* | WR | NYJ | 0.8885 |
| 6 | Derrick Henry | RB | BAL | 0.8860 |
| 7 | Jonathan Taylor | RB | IND | 0.8799 |
| 8 | Tyler Allgeier | RB | ARI | 0.8729 |
| 9 | Mike Washington Jr. | RB | LV | 0.8729 |
| 10 | Parker Washington | WR | JAX | 0.8717 |
| 11 | Elic Ayomanor | WR | TEN | 0.8698 |
| 12 | Jordan Mason | RB | MIN | 0.8686 |
| 13 | Carnell Tate *(thin window)* | WR | TEN | 0.8675 |
| 14 | Saquon Barkley | RB | PHI | 0.8653 |
| 15 | Breece Hall | RB | NYJ | 0.8652 |
| 16 | Jaylen Waddle | WR | DEN | 0.8649 |
| 17 | Davis Mills *(thin window)* | QB | HOU | 0.8648 |
| 18 | Kenny Pickett *(thin window)* | QB | CAR | 0.8644 |
| 19 | Tre Harris | WR | LAC | 0.8636 |
| 20 | Garrett Wilson | WR | NYJ | 0.8617 |
| 21 | Tyler Warren | TE | IND | 0.8611 |
| 22 | Nico Collins | WR | HOU | 0.8584 |
| 23 | Tetairoa McMillan | WR | CAR | 0.8580 |
| 24 | Tyjae Spears *(thin window)* | RB | TEN | 0.8566 |
| 25 | Courtland Sutton | WR | DEN | 0.8564 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Emmett Johnson (#3): usage built while Kenneth Walker III missed week 10; Kenneth Walker III not back yet, available this week
- Adonai Mitchell (#5): usage built while Garrett Wilson missed week 9; Garrett Wilson back in week 10 at 94% of snaps (Adonai Mitchell 87%)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Carnell Tate (#13): played 1 of TEN's last 3 games (missed weeks 8, 10); the model's 3-game window is weeks 5-7
- Davis Mills (#17): played 1 of HOU's last 3 games (missed weeks 7, 10); the model's 3-game window is 2025 weeks 12, 18 and week 9
- Kenny Pickett (#18): played 0 of CAR's last 3 games (missed weeks 8-10); the model's 3-game window is weeks 1-2, 7
- Tyjae Spears (#24): played 1 of TEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 5-6, 10

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Carnell Tate (#13): Limited** (Shoulder)
- Saquon Barkley (#14): Full (Hamstring)
- Jaylen Waddle (#16): Full (Concussion)
- **Tyjae Spears (#24): DNP** (Knee)
- **Courtland Sutton (#25): Limited** (Not injury related - resting player)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Brevin Jordan (TE, HOU): Out
- Marvin Harrison Jr. (WR, HOU): Out
- Will Mallory (TE, IND): Out
- Woody Marks (RB, HOU): Out
