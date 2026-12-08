# Predictions: 2026 week 13

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-12-03T15:00:39.296521+00:00

- Total eligible: 2231
- After position filter (QB/RB/WR/TE): 686
- Stable scored: 379 (365 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 79
- No game this week (bye), not scored: 82
- Not on an NFL roster (released, retired or unsigned), not scored: 61
- Game-status designations (Out/Doubtful/Questionable) at generation time: 7 player(s) on 2 of the 26 teams on this week's report (KC, LA) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 44
- Mixed-team trailing window suppressed: 27
  - of the team-changed, on a new team per Yahoo that the weekly roster doesn't show yet: 1
- New-competitor suppressed: 14 (8 via production, 1 via draft, 5 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Tyler Allgeier | RB | ARI | 0.9316 |
| 2 | Jaylen Warren | RB | PIT | 0.9159 |
| 3 | Travis Etienne | RB | NO | 0.9148 |
| 4 | Jordan Mason | RB | MIN | 0.8876 |
| 5 | Ladd McConkey | WR | LAC | 0.8796 |
| 6 | Kaleb Johnson *(starter back)* | RB | GB | 0.8727 |
| 7 | Rico Dowdle | RB | PIT | 0.8723 |
| 8 | Aaron Jones | RB | MIN | 0.8716 |
| 9 | Caleb Douglas | WR | MIA | 0.8703 |
| 10 | Jalen Coker | WR | CAR | 0.8695 |
| 11 | Simi Fehoko | WR | ARI | 0.8694 |
| 12 | Rhamondre Stevenson | RB | NE | 0.8688 |
| 13 | Harrison Wallace III | WR | ARI | 0.8651 |
| 14 | Bam Knight | RB | ARI | 0.8598 |
| 15 | Tanner McKee *(thin window)* | QB | PHI | 0.8584 |
| 16 | Ted Hurst III | WR | TB | 0.8577 |
| 17 | Will Shipley | RB | PHI | 0.8571 |
| 18 | Spencer Rattler *(thin window)* | QB | NO | 0.8571 |
| 19 | D'Andre Swift | RB | CHI | 0.8565 |
| 20 | Jacory Croskey-Merritt | RB | WAS | 0.8559 |
| 21 | Corey Kiner | RB | NE | 0.8554 |
| 22 | Shedeur Sanders | QB | CLE | 0.8554 |
| 23 | Tyson Bagent *(starter back)* *(thin window)* | QB | CHI | 0.8552 |
| 24 | Zach Charbonnet | RB | SEA | 0.8548 |
| 25 | Mason Rudolph | QB | PIT | 0.8538 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#6): usage built while Josh Jacobs missed weeks 10, 12; Josh Jacobs not back yet, available this week
- Kaleb Johnson (#6): usage built while MarShawn Lloyd missed week 9; MarShawn Lloyd back in week 12 at 7% of snaps (Kaleb Johnson 52%)
- Tyson Bagent (#23): usage built while Caleb Williams missed weeks 4-5; Caleb Williams back in week 12 at 100% of snaps (Tyson Bagent did not play)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Tanner McKee (#15): played 0 of PHI's last 3 games (missed weeks 9, 11-12); the model's 3-game window is weeks 6-8
- Spencer Rattler (#18): played 1 of NO's last 3 games (missed weeks 10-11); the model's 3-game window is 2025 weeks 8, 15 and week 12
- Tyson Bagent (#23): played 0 of CHI's last 3 games (missed weeks 9, 11-12); the model's 3-game window is weeks 2, 4-5

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Harrison Wallace III (#13): Limited** (Quadricep)
- **Bam Knight (#14): DNP** (Back)
- Tanner McKee (#15): Full (Rib)
- **Will Shipley (#17): Limited** (Foot)
