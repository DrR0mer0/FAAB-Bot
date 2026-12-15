# Predictions: 2026 week 14

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-12-10T15:24:48.601437+00:00

- Total eligible: 2244
- After position filter (QB/RB/WR/TE): 691
- Stable scored: 419 (405 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 73
- No game this week (bye), not scored: 50
- Not on an NFL roster (released, retired or unsigned), not scored: 64
- Out/Doubtful on the injury report, not ranked: 2
- Game-status designations (Out/Doubtful/Questionable) at generation time: 5 player(s) on 2 of the 24 teams on this week's report (MIN, NE) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 43
- Mixed-team trailing window suppressed: 25
- New-competitor suppressed: 15 (8 via production, 1 via draft, 6 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Ashton Jeanty | RB | LV | 0.9129 |
| 2 | Ollie Gordon II *(ESPN Questionable)* | RB | MIA | 0.9017 |
| 3 | Audric Estimé | RB | NO | 0.8929 |
| 4 | Braelon Allen | RB | NYJ | 0.8841 |
| 5 | Ladd McConkey *(starter back)* | WR | LAC | 0.8837 |
| 6 | Caleb Douglas | WR | MIA | 0.8830 |
| 7 | DK Metcalf | WR | PIT | 0.8819 |
| 8 | Saquon Barkley | RB | PHI | 0.8793 |
| 9 | Spencer Rattler *(starter back)* | QB | NO | 0.8741 |
| 10 | Breece Hall | RB | NYJ | 0.8738 |
| 11 | Kaleb Johnson *(starter back)* | RB | GB | 0.8727 |
| 12 | Rhamondre Stevenson | RB | NE | 0.8708 |
| 13 | DeMario Douglas | WR | NE | 0.8689 |
| 14 | Mike Washington Jr. | RB | LV | 0.8668 |
| 15 | Tre Tucker | WR | LV | 0.8665 |
| 16 | Jalen Coker | WR | CAR | 0.8664 |
| 17 | Kenny Pickett *(thin window)* | QB | CAR | 0.8644 |
| 18 | Tanner McKee *(thin window)* | QB | PHI | 0.8622 |
| 19 | Aaron Jones | RB | MIN | 0.8613 |
| 20 | Jordan Addison *(thin window)* | WR | MIN | 0.8612 |
| 21 | Jacory Croskey-Merritt | RB | WAS | 0.8606 |
| 22 | Konata Mumpfield | WR | LA | 0.8598 |
| 23 | Malachi Fields | WR | NYG | 0.8588 |
| 24 | Kyle Monangai | RB | CHI | 0.8588 |
| 25 | Samaje Perine | RB | CIN | 0.8576 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Ladd McConkey (#5): usage built while Theo Wease Jr. missed week 12; Theo Wease Jr. back in week 13 at 11% of snaps (Ladd McConkey 78%)
- Spencer Rattler (#9): usage built while Tyler Shough missed week 13; Tyler Shough not back yet, available this week
- Kaleb Johnson (#11): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Kenny Pickett (#17): played 0 of CAR's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 1-2, 7
- Tanner McKee (#18): played 0 of PHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 6-8
- Jordan Addison (#20): played 1 of MIN's last 3 games (missed weeks 11-12); the model's 3-game window is weeks 8-9, 13

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Ollie Gordon II (#2): DNP** (Ankle)
- Saquon Barkley (#8): Full (Neck)
- Rhamondre Stevenson (#12): Full (Not injury related - resting player)
- DeMario Douglas (#13): Full (Ankle)
- Tanner McKee (#18): Full (Rib)
- Jordan Addison (#20): Full (Thumb)

## Unofficial game status (display only)

_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._

- Ollie Gordon II (#2): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: DNP)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Drake Maye (QB, NE): Out
- Myles Price (WR, MIN): Out
