# Predictions: 2026 week 16

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-12-27T15:00:43.258662+00:00

- Total eligible: 2269
- After position filter (QB/RB/WR/TE): 697
- Stable scored: 260 (270 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 54
- Not on an NFL roster (released, retired or unsigned), not scored: 68
- Out/Doubtful on the injury report, not ranked: 18
- Game-status designations (Out/Doubtful/Questionable) at generation time: 153 player(s) on 32 of the 32 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 238
- Team-changed suppressed: 28
- Mixed-team trailing window suppressed: 21
- New-competitor suppressed: 10 (4 via production, 2 via draft, 4 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Ollie Gordon II *(thin window)* | RB | MIA | 0.9100 |
| 2 | Cam Skattebo | RB | NYG | 0.9017 |
| 3 | Raheim Sanders *(starter back)* | RB | CLE | 0.8995 |
| 4 | Chris Olave | WR | NO | 0.8973 |
| 5 | Jaylen Wright *(starter back)* | RB | MIA | 0.8972 |
| 6 | Sean Tucker | RB | TB | 0.8942 |
| 7 | Omarion Hampton | RB | LAC | 0.8873 |
| 8 | CeeDee Lamb | WR | DAL | 0.8863 |
| 9 | Sam LaPorta | TE | DET | 0.8842 |
| 10 | Bhayshul Tuten | RB | JAX | 0.8836 |
| 11 | Rico Dowdle | RB | PIT | 0.8823 |
| 12 | Chris Bell | WR | MIA | 0.8811 |
| 13 | Kaytron Allen *(starter back)* | RB | MIA | 0.8804 |
| 14 | Travis Etienne | RB | NO | 0.8778 |
| 15 | Ryan Flournoy | WR | DAL | 0.8763 |
| 16 | Garrett Wilson | WR | NYJ | 0.8762 |
| 17 | Derrick Henry | RB | BAL | 0.8725 |
| 18 | Breece Hall | RB | NYJ | 0.8700 |
| 19 | Mike Washington Jr. | RB | LV | 0.8684 |
| 20 | Jeremiyah Love *(thin window)* | RB | ARI | 0.8675 |
| 21 | Tre Tucker | WR | LV | 0.8665 |
| 22 | Germie Bernard | WR | PIT | 0.8655 |
| 23 | DK Metcalf | WR | PIT | 0.8647 |
| 24 | Malik Nabers | WR | NYG | 0.8644 |
| 25 | Malachi Fields | WR | NYG | 0.8637 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Raheim Sanders (#3): usage built while Quinshon Judkins missed weeks 14-15; Quinshon Judkins not back yet, available this week
- Jaylen Wright (#5): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Kaytron Allen (#13): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Ollie Gordon II (#1): played 1 of MIA's last 3 games (missed weeks 14-15); the model's 3-game window is weeks 11-13
- Jeremiyah Love (#20): played 0 of ARI's last 3 games (missed weeks 12-13, 15); the model's 3-game window is weeks 4-5, 8

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Ollie Gordon II (#1): Full (Ankle)
- Cam Skattebo (#2): Full (Illness)
- Jaylen Wright (#5): Full (Shoulder)
- Bhayshul Tuten (#10): Full (Ankle)
- Jeremiyah Love (#20): Full (Ankle)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Darren Waller (TE, CAR): Doubtful
- Barion Brown (WR, NO): Out
- Bijan Robinson (RB, ATL): Out
- Bucky Irving (RB, TB): Out
- Carnell Tate (WR, TEN): Out
- Darnell Mooney (WR, NYG): Out
- Deebo Samuel Sr. (WR, SF): Out
- Drake London (WR, ATL): Out
- Drake Maye (QB, NE): Out
- Jalen Reagor (WR, MIA): Out
- Kedon Slovis (QB, ARI): Out
- LeQuint Allen Jr. (RB, JAX): Out
- Mason Rudolph (QB, PIT): Out
- Michael Mayer (TE, LV): Out
- Mike Evans (WR, SF): Out
- Pat Freiermuth (TE, PIT): Out
- Tre Harris (WR, LAC): Out
- Tyler Shough (QB, NO): Out
