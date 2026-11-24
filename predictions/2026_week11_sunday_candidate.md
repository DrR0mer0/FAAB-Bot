# Predictions: 2026 week 11

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-11-22T15:00:41.472728+00:00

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
| 1 | Omarion Hampton | RB | LAC | 0.9228 |
| 2 | Jonah Coleman | RB | DEN | 0.9211 |
| 3 | Emmett Johnson | RB | KC | 0.9010 |
| 4 | Zay Flowers | WR | BAL | 0.8979 |
| 5 | Adonai Mitchell *(starter back)* | WR | NYJ | 0.8885 |
| 6 | Derrick Henry | RB | BAL | 0.8860 |
| 7 | Tyler Allgeier | RB | ARI | 0.8729 |
| 8 | Mike Washington Jr. | RB | LV | 0.8729 |
| 9 | Parker Washington | WR | JAX | 0.8717 |
| 10 | Elic Ayomanor | WR | TEN | 0.8698 |
| 11 | Jordan Mason | RB | MIN | 0.8686 |
| 12 | Carnell Tate *(thin window)* | WR | TEN | 0.8675 |
| 13 | Saquon Barkley | RB | PHI | 0.8653 |
| 14 | Breece Hall | RB | NYJ | 0.8652 |
| 15 | Jaylen Waddle | WR | DEN | 0.8649 |
| 16 | Kenny Pickett *(thin window)* | QB | CAR | 0.8644 |
| 17 | Tre Harris | WR | LAC | 0.8636 |
| 18 | Garrett Wilson | WR | NYJ | 0.8617 |
| 19 | Tetairoa McMillan | WR | CAR | 0.8580 |
| 20 | Tyjae Spears *(thin window)* | RB | TEN | 0.8566 |
| 21 | Courtland Sutton | WR | DEN | 0.8564 |
| 22 | Stefon Diggs | WR | WAS | 0.8556 |
| 23 | Ashton Jeanty | RB | LV | 0.8555 |
| 24 | Tyson Bagent *(starter back)* *(thin window)* | QB | CHI | 0.8553 |
| 25 | Travis Kelce | TE | KC | 0.8536 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Adonai Mitchell (#5): usage built while Garrett Wilson missed week 9; Garrett Wilson back in week 10 at 94% of snaps (Adonai Mitchell 87%)
- Tyson Bagent (#24): usage built while Caleb Williams missed weeks 4-5; Caleb Williams back in week 9 at 100% of snaps (Tyson Bagent did not play)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Carnell Tate (#12): played 1 of TEN's last 3 games (missed weeks 8, 10); the model's 3-game window is weeks 5-7
- Kenny Pickett (#16): played 0 of CAR's last 3 games (missed weeks 8-10); the model's 3-game window is weeks 1-2, 7
- Tyjae Spears (#20): played 1 of TEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 5-6, 10
- Tyson Bagent (#24): played 0 of CHI's last 3 games (missed weeks 7-9); the model's 3-game window is weeks 2, 4-5

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Saquon Barkley (#13): Full (Hamstring)
- Jaylen Waddle (#15): Full (Concussion)
- Courtland Sutton (#21): Full (Not injury related - resting player)
- **Stefon Diggs (#22): DNP** (Not injury related - resting player)
- Travis Kelce (#25): Full (Calf)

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
