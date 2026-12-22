# Predictions: 2026 week 15

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-12-17T15:00:43.683546+00:00

- Total eligible: 2257
- After position filter (QB/RB/WR/TE): 694
- Stable scored: 445 (430 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 89
- Not on an NFL roster (released, retired or unsigned), not scored: 66
- Out/Doubtful on the injury report, not ranked: 1
- Game-status designations (Out/Doubtful/Questionable) at generation time: 10 player(s) on 2 of the 30 teams on this week's report (LAC, SF) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 47
- Mixed-team trailing window suppressed: 32
- New-competitor suppressed: 14 (8 via production, 2 via draft, 4 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Raheim Sanders | RB | CLE | 0.9168 |
| 2 | Josh Jacobs *(ESPN Questionable)* | RB | GB | 0.9105 |
| 3 | Jacory Croskey-Merritt | RB | WAS | 0.9046 |
| 4 | DK Metcalf | WR | PIT | 0.9025 |
| 5 | Ollie Gordon II *(ESPN Questionable)* | RB | MIA | 0.8994 |
| 6 | Chase Brown | RB | CIN | 0.8897 |
| 7 | Cam Skattebo | RB | NYG | 0.8868 |
| 8 | Garrett Wilson | WR | NYJ | 0.8846 |
| 9 | Chig Okonkwo | TE | WAS | 0.8841 |
| 10 | Tyler Allgeier | RB | ARI | 0.8840 |
| 11 | Saquon Barkley | RB | PHI | 0.8825 |
| 12 | Quentin Johnston | WR | LAC | 0.8803 |
| 13 | Jaylen Wright *(starter back)* | RB | MIA | 0.8799 |
| 14 | Josh Downs | WR | KC | 0.8776 |
| 15 | Kaleb Johnson *(starter back)* | RB | GB | 0.8775 |
| 16 | Kyle Monangai | RB | CHI | 0.8772 |
| 17 | Xavier Hutchinson *(ESPN Questionable)* | WR | HOU | 0.8723 |
| 18 | Tyler Warren | TE | IND | 0.8700 |
| 19 | Jordan Mason | RB | MIN | 0.8695 |
| 20 | Ladd McConkey | WR | LAC | 0.8695 |
| 21 | Kalif Raymond | WR | CHI | 0.8685 |
| 22 | Laquon Treadwell | WR | IND | 0.8681 |
| 23 | Kaytron Allen *(starter back)* | RB | MIA | 0.8679 |
| 24 | Konata Mumpfield *(ESPN Questionable)* | WR | LA | 0.8658 |
| 25 | Courtland Sutton | WR | DEN | 0.8651 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Jaylen Wright (#13): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Kaleb Johnson (#15): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Kaytron Allen (#23): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Josh Jacobs (#2): Limited** (Finger)
- **Ollie Gordon II (#5): DNP** (Ankle)
- **Xavier Hutchinson (#17): Limited** (Hip)
- **Konata Mumpfield (#24): Limited** (Chest)

## Unofficial game status (display only)

_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._

- Josh Jacobs (#2): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Ollie Gordon II (#5): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: DNP)
- Xavier Hutchinson (#17): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Konata Mumpfield (#24): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Kimani Vidal (RB, LAC): Out
