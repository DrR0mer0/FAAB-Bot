# Predictions: 2026 week 12

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-11-29T15:00:35.672840+00:00

- Total eligible: 2212
- After position filter (QB/RB/WR/TE): 679
- Stable scored: 279 (277 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 52
- Long-term roster status overruled by Yahoo's current status (scored): 2
- Not on an NFL roster (released, retired or unsigned), not scored: 75
  - of them, per Yahoo (NA) while the weekly roster still says active: 3
- Out/Doubtful on the injury report, not ranked: 17
- Game-status designations (Out/Doubtful/Questionable) at generation time: 155 player(s) on 32 of the 32 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 182
- Team-changed suppressed: 33
- Mixed-team trailing window suppressed: 25
  - of the team-changed, on a new team per Yahoo that the weekly roster doesn't show yet: 1
- New-competitor suppressed: 16 (10 via production, 1 via draft, 5 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Zach Charbonnet | RB | SEA | 0.9124 |
| 2 | David Montgomery *(thin window)* | RB | HOU | 0.9088 |
| 3 | Jordan Mason | RB | MIN | 0.8998 |
| 4 | Ashton Jeanty | RB | LV | 0.8949 |
| 5 | Shedeur Sanders *(starter back)* | QB | CLE | 0.8932 |
| 6 | Aaron Jones | RB | MIN | 0.8860 |
| 7 | Drake London | WR | ATL | 0.8810 |
| 8 | Samaje Perine | RB | CIN | 0.8807 |
| 9 | Ladd McConkey *(thin window)* | WR | LAC | 0.8805 |
| 10 | Caleb Douglas | WR | MIA | 0.8785 |
| 11 | Jakobi Meyers | WR | JAX | 0.8765 |
| 12 | Braelon Allen | RB | NYJ | 0.8762 |
| 13 | Tre Harris | WR | LAC | 0.8760 |
| 14 | Tyler Allgeier | RB | ARI | 0.8721 |
| 15 | Derrick Henry | RB | BAL | 0.8712 |
| 16 | Jacory Croskey-Merritt *(thin window)* | RB | WAS | 0.8697 |
| 17 | Tai Felton | WR | MIN | 0.8696 |
| 18 | Quinshon Judkins | RB | CLE | 0.8682 |
| 19 | Mike Washington Jr. | RB | LV | 0.8673 |
| 20 | Jack Bech | WR | LV | 0.8659 |
| 21 | Omarion Hampton | RB | LAC | 0.8650 |
| 22 | Chase Brown | RB | CIN | 0.8611 |
| 23 | Davis Mills *(thin window)* | QB | HOU | 0.8596 |
| 24 | Anthony Richardson *(thin window)* | QB | IND | 0.8585 |
| 25 | Kenny Gainwell | RB | TB | 0.8583 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Shedeur Sanders (#5): usage built while Deshaun Watson missed week 9; Deshaun Watson back in week 10 at 100% of snaps (Shedeur Sanders did not play)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- David Montgomery (#2): played 1 of HOU's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- Ladd McConkey (#9): played 1 of LAC's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 6, 8, 11
- Jacory Croskey-Merritt (#16): played 1 of WAS's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- Davis Mills (#23): played 1 of HOU's last 3 games (missed weeks 10-11); the model's 3-game window is 2025 weeks 12, 18 and week 9
- Anthony Richardson (#24): played 1 of IND's last 3 games (missed weeks 9-10); the model's 3-game window is 2025 week 5 and weeks 8, 11

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **David Montgomery (#2): Limited** (Not injury related - resting player)
- Jakobi Meyers (#11): Full (Ankle)
- Derrick Henry (#15): Full (Concussion)
- Tai Felton (#17): Full (Hip)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- A.J. Brown (WR, NE): Out
- Bhayshul Tuten (RB, JAX): Out
- Brevin Jordan (TE, HOU): Out
- Brock Purdy (QB, SF): Out
- Drake Maye (QB, NE): Out
- Jahan Dotson (WR, ATL): Out
- Jordan Addison (WR, MIN): Out
- Jordan Watkins (WR, SF): Out
- Justin Herbert (QB, LAC): Out
- Juwan Johnson (TE, NO): Out
- Kayshon Boutte (WR, HOU): Out
- Keaton Mitchell (RB, LAC): Out
- Omar Cooper Jr. (WR, NYJ): Out
- Parker Washington (WR, JAX): Out
- Seth McGowan (RB, IND): Out
- Will Mallory (TE, IND): Out
- Zachariah Branch (WR, ATL): Out
