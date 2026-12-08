# Predictions: 2026 week 13

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-12-06T15:00:35.214852+00:00

- Total eligible: 2231
- After position filter (QB/RB/WR/TE): 686
- Stable scored: 336 (345 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 64
- Long-term roster status overruled by Yahoo's current status (scored): 4
- No game this week (bye), not scored: 82
- Not on an NFL roster (released, retired or unsigned), not scored: 60
- Out/Doubtful on the injury report, not ranked: 23
- Game-status designations (Out/Doubtful/Questionable) at generation time: 160 player(s) on 28 of the 28 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 38
- Team-changed suppressed: 42
- Mixed-team trailing window suppressed: 26
- New-competitor suppressed: 15 (8 via production, 1 via draft, 6 via both)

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
| 14 | Tanner McKee *(thin window)* | QB | PHI | 0.8584 |
| 15 | Ted Hurst III | WR | TB | 0.8577 |
| 16 | Will Shipley | RB | PHI | 0.8571 |
| 17 | Spencer Rattler *(thin window)* | QB | NO | 0.8571 |
| 18 | D'Andre Swift | RB | CHI | 0.8565 |
| 19 | Jacory Croskey-Merritt | RB | WAS | 0.8559 |
| 20 | Corey Kiner | RB | NE | 0.8554 |
| 21 | Shedeur Sanders | QB | CLE | 0.8554 |
| 22 | Tyson Bagent *(starter back)* *(thin window)* | QB | CHI | 0.8552 |
| 23 | Zach Charbonnet | RB | SEA | 0.8548 |
| 24 | Mason Rudolph | QB | PIT | 0.8538 |
| 25 | Germie Bernard *(starter back)* | WR | PIT | 0.8535 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#6): usage built while Josh Jacobs missed weeks 10, 12; Josh Jacobs not back yet, available this week
- Kaleb Johnson (#6): usage built while MarShawn Lloyd missed week 9; MarShawn Lloyd back in week 12 at 7% of snaps (Kaleb Johnson 52%)
- Tyson Bagent (#22): usage built while Caleb Williams missed weeks 4-5; Caleb Williams back in week 12 at 100% of snaps (Tyson Bagent did not play)
- Germie Bernard (#25): usage built while Michael Pittman missed weeks 10-11; Michael Pittman back in week 12 at 38% of snaps (Germie Bernard 77%)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Tanner McKee (#14): played 0 of PHI's last 3 games (missed weeks 9, 11-12); the model's 3-game window is weeks 6-8
- Spencer Rattler (#17): played 1 of NO's last 3 games (missed weeks 10-11); the model's 3-game window is 2025 weeks 8, 15 and week 12
- Tyson Bagent (#22): played 0 of CHI's last 3 games (missed weeks 9, 11-12); the model's 3-game window is weeks 2, 4-5

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Jaylen Warren (#2): Full (Not injury related - personal matter)
- Travis Etienne (#3): Full (Not injury related - personal matter)
- Harrison Wallace III (#13): Full (Quadricep)
- Tanner McKee (#14): Full (Rib)
- Will Shipley (#16): Full (Foot)
- Zach Charbonnet (#23): Full (Shoulder)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Antonio Williams (WR, WAS): Out
- Bam Knight (RB, ARI): Out
- Bhayshul Tuten (RB, JAX): Out
- Brenton Strange (TE, JAX): Out
- Cam Skattebo (RB, NYG): Out
- Chimere Dike (WR, TEN): Out
- Colston Loveland (TE, CHI): Out
- Dallas Goedert (TE, PHI): Out
- Deebo Samuel Sr. (WR, SF): Out
- Derius Davis (WR, LAC): Out
- Drake Maye (QB, NE): Out
- Jadarian Price (RB, SEA): Out
- Jahan Dotson (WR, ATL): Out
- Jake Ferguson (TE, DAL): Out
- Jonathan Mingo (WR, DAL): Out
- KaVontae Turpin (WR, DAL): Out
- Kayshon Boutte (WR, HOU): Out
- Kimani Vidal (RB, LAC): Out
- Luke McCaffrey (WR, WAS): Out
- Malachi Corley (WR, CLE): Out
- Nikko Remigio (WR, HOU): Out
- Parker Washington (WR, JAX): Out
- Tyler Shough (QB, NO): Out
