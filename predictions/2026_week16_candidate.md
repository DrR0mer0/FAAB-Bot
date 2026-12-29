# Predictions: 2026 week 16

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-12-24T15:00:41.652052+00:00

- Total eligible: 2269
- After position filter (QB/RB/WR/TE): 697
- Stable scored: 444 (433 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 97
- Not on an NFL roster (released, retired or unsigned), not scored: 70
- Out/Doubtful on the injury report, not ranked: 3
- Game-status designations (Out/Doubtful/Questionable) at generation time: 14 player(s) on 2 of the 29 teams on this week's report (HOU, PHI) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 44
- Mixed-team trailing window suppressed: 27
- New-competitor suppressed: 12 (6 via production, 2 via draft, 4 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Ollie Gordon II *(thin window)* *(ESPN Questionable)* | RB | MIA | 0.9100 |
| 2 | Cam Skattebo | RB | NYG | 0.9017 |
| 3 | Raheim Sanders *(starter back)* | RB | CLE | 0.8995 |
| 4 | Chris Olave | WR | NO | 0.8973 |
| 5 | Jaylen Wright *(starter back)* *(ESPN Questionable)* | RB | MIA | 0.8972 |
| 6 | DeVonta Smith | WR | PHI | 0.8954 |
| 7 | Kyle Monangai | RB | CHI | 0.8948 |
| 8 | Sean Tucker *(starter back)* | RB | TB | 0.8942 |
| 9 | Omarion Hampton | RB | LAC | 0.8873 |
| 10 | CeeDee Lamb | WR | DAL | 0.8863 |
| 11 | Michael Mayer *(ESPN Questionable)* | TE | LV | 0.8854 |
| 12 | Kalif Raymond | WR | CHI | 0.8851 |
| 13 | Jacory Croskey-Merritt | RB | WAS | 0.8847 |
| 14 | Luther Burden III | WR | CHI | 0.8847 |
| 15 | Sam LaPorta | TE | DET | 0.8842 |
| 16 | Bhayshul Tuten *(ESPN Questionable)* | RB | JAX | 0.8836 |
| 17 | Rico Dowdle | RB | PIT | 0.8823 |
| 18 | Chris Bell | WR | MIA | 0.8811 |
| 19 | Kaytron Allen *(starter back)* | RB | MIA | 0.8804 |
| 20 | Travis Etienne | RB | NO | 0.8778 |
| 21 | Ryan Flournoy | WR | DAL | 0.8763 |
| 22 | Garrett Wilson | WR | NYJ | 0.8762 |
| 23 | Makai Lemon | WR | PHI | 0.8737 |
| 24 | Derrick Henry | RB | BAL | 0.8725 |
| 25 | Laquon Treadwell | WR | IND | 0.8704 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Raheim Sanders (#3): usage built while Quinshon Judkins missed weeks 14-15; Quinshon Judkins not back yet, available this week
- Jaylen Wright (#5): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Sean Tucker (#8): usage built while Bucky Irving missed week 15; Bucky Irving not back yet, available this week
- Kaytron Allen (#19): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Ollie Gordon II (#1): played 1 of MIA's last 3 games (missed weeks 14-15); the model's 3-game window is weeks 11-13

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Ollie Gordon II (#1): Limited** (Ankle)
- **Jaylen Wright (#5): Limited** (Shoulder)
- DeVonta Smith (#6): Full (Glute)
- **Michael Mayer (#11): DNP** (Knee)
- **Bhayshul Tuten (#16): Limited** (Ankle)

## Unofficial game status (display only)

_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._

- Ollie Gordon II (#1): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Jaylen Wright (#5): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Michael Mayer (#11): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: DNP)
- Bhayshul Tuten (#16): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Darius Cooper (WR, PHI): Out
- Marlin Klein (TE, HOU): Out
- Will Shipley (RB, PHI): Out
