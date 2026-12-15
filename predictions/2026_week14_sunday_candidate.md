# Predictions: 2026 week 14

Model: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

Generated: 2026-12-13T17:14:39.625796+00:00

- Total eligible: 2244
- After position filter (QB/RB/WR/TE): 691
- Stable scored: 376 (374 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 70
- No game this week (bye), not scored: 50
- Not on an NFL roster (released, retired or unsigned), not scored: 65
- Out/Doubtful on the injury report, not ranked: 15
- Game-status designations (Out/Doubtful/Questionable) at generation time: 122 player(s) on 29 of the 30 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 43
- Team-changed suppressed: 38
- Mixed-team trailing window suppressed: 21
- New-competitor suppressed: 13 (6 via production, 1 via draft, 6 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Ashton Jeanty | RB | LV | 0.9129 |
| 2 | Audric Estimé | RB | NO | 0.8929 |
| 3 | Braelon Allen | RB | NYJ | 0.8841 |
| 4 | Ladd McConkey | WR | LAC | 0.8837 |
| 5 | Caleb Douglas | WR | MIA | 0.8830 |
| 6 | DK Metcalf | WR | PIT | 0.8819 |
| 7 | Saquon Barkley | RB | PHI | 0.8793 |
| 8 | Spencer Rattler | QB | NO | 0.8741 |
| 9 | Breece Hall | RB | NYJ | 0.8738 |
| 10 | Kaleb Johnson *(starter back)* | RB | GB | 0.8727 |
| 11 | Tank Bigsby *(thin window)* | RB | PHI | 0.8717 |
| 12 | Mike Washington Jr. | RB | LV | 0.8668 |
| 13 | Tre Tucker | WR | LV | 0.8665 |
| 14 | Jalen Coker | WR | CAR | 0.8664 |
| 15 | Kenny Pickett *(thin window)* | QB | CAR | 0.8644 |
| 16 | Tanner McKee *(thin window)* | QB | PHI | 0.8622 |
| 17 | Jacory Croskey-Merritt | RB | WAS | 0.8606 |
| 18 | Konata Mumpfield | WR | LA | 0.8598 |
| 19 | Malachi Fields | WR | NYG | 0.8588 |
| 20 | Kyle Monangai | RB | CHI | 0.8588 |
| 21 | Samaje Perine | RB | CIN | 0.8576 |
| 22 | Jack Bech | WR | LV | 0.8575 |
| 23 | Christian Watson | WR | GB | 0.8567 |
| 24 | Kyle McCord | QB | MIA | 0.8554 |
| 25 | Will Shipley | RB | PHI | 0.8554 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#10): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Tank Bigsby (#11): played 0 of PHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 2-4
- Kenny Pickett (#15): played 0 of CAR's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 1-2, 7
- Tanner McKee (#16): played 0 of PHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 6-8

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Saquon Barkley (#7): Full (Neck)
- Tanner McKee (#16): Full (Rib)
- **Christian Watson (#23): Limited** (Rib)
- Will Shipley (#25): Full (Foot)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Ollie Gordon II (RB, MIA): Doubtful
- Rashod Bateman (WR, BAL): Doubtful
- Antonio Williams (WR, WAS): Out
- Barion Brown (WR, NO): Out
- Beaux Collins (WR, ATL): Out
- Colston Loveland (TE, CHI): Out
- Dallas Goedert (TE, PHI): Out
- Jared Wayne (WR, MIA): Out
- Kayshon Boutte (WR, HOU): Out
- Kimani Vidal (RB, LAC): Out
- Parker Washington (WR, JAX): Out
- Quinshon Judkins (RB, CLE): Out
- Skyy Moore (WR, GB): Out
- Tyler Shough (QB, NO): Out
- Will Mallory (TE, IND): Out
