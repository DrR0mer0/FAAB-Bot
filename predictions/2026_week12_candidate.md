# Predictions: 2026 week 12

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-11-25T20:44:22.757484+00:00

- Total eligible: 2212
- After position filter (QB/RB/WR/TE): 679
- Stable scored: 426 (406 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 81
- Not on an NFL roster (released, retired or unsigned), not scored: 71
- Game-status designations (Out/Doubtful/Questionable) at generation time: 11 player(s) on 2 of the 10 teams on this week's report (GB, LA) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 40
- Mixed-team trailing window suppressed: 42
- New-competitor suppressed: 19 (12 via production, 1 via draft, 6 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Zach Charbonnet | RB | SEA | 0.9124 |
| 2 | David Montgomery *(thin window)* | RB | HOU | 0.9088 |
| 3 | Jordan Mason | RB | MIN | 0.8998 |
| 4 | Ashton Jeanty | RB | LV | 0.8949 |
| 5 | Blake Corum | RB | LA | 0.8933 |
| 6 | Shedeur Sanders *(starter back)* | QB | CLE | 0.8932 |
| 7 | A.J. Brown *(thin window)* | WR | NE | 0.8923 |
| 8 | Aaron Jones | RB | MIN | 0.8860 |
| 9 | Drake London | WR | ATL | 0.8810 |
| 10 | Samaje Perine | RB | CIN | 0.8807 |
| 11 | Ladd McConkey *(thin window)* | WR | LAC | 0.8805 |
| 12 | Darius Cooper *(starter back)* | WR | PHI | 0.8792 |
| 13 | Caleb Douglas | WR | MIA | 0.8785 |
| 14 | Jakobi Meyers | WR | JAX | 0.8765 |
| 15 | Braelon Allen | RB | NYJ | 0.8762 |
| 16 | Tre Harris | WR | LAC | 0.8760 |
| 17 | Tyler Allgeier | RB | ARI | 0.8721 |
| 18 | Derrick Henry | RB | BAL | 0.8712 |
| 19 | Jacory Croskey-Merritt *(thin window)* | RB | WAS | 0.8697 |
| 20 | Tai Felton *(starter back)* | WR | MIN | 0.8696 |
| 21 | Quinshon Judkins | RB | CLE | 0.8682 |
| 22 | Mike Washington Jr. | RB | LV | 0.8673 |
| 23 | Jack Bech | WR | LV | 0.8659 |
| 24 | Omarion Hampton | RB | LAC | 0.8650 |
| 25 | Tanner McKee *(thin window)* | QB | PHI | 0.8636 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Shedeur Sanders (#6): usage built while Deshaun Watson missed week 9; Deshaun Watson back in week 10 at 100% of snaps (Shedeur Sanders did not play)
- Darius Cooper (#12): usage built while DeVonta Smith missed weeks 8-9; DeVonta Smith back in week 11 at 81% of snaps (Darius Cooper 92%)
- Tai Felton (#20): usage built while Jordan Addison missed weeks 10-11; Jordan Addison not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- David Montgomery (#2): played 1 of HOU's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- A.J. Brown (#7): played 1 of NE's last 3 games (missed weeks 8-9); the model's 3-game window is weeks 6-7, 10
- Ladd McConkey (#11): played 1 of LAC's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 6, 8, 11
- Jacory Croskey-Merritt (#19): played 1 of WAS's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- Tanner McKee (#25): played 1 of PHI's last 3 games (missed weeks 9, 11); the model's 3-game window is weeks 6-8

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Tanner McKee (#25): Full (Rib)
