# Predictions: 2026 week 16

Model: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

Generated: 2026-12-24T15:00:41.613080+00:00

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
| 1 | Chris Olave | WR | NO | 0.7653 |
| 2 | Ollie Gordon II *(thin window)* *(ESPN Questionable)* | RB | MIA | 0.7633 |
| 3 | Cam Skattebo | RB | NYG | 0.7620 |
| 4 | Kyle Monangai | RB | CHI | 0.7380 |
| 5 | Jaylen Wright *(starter back)* *(ESPN Questionable)* | RB | MIA | 0.7266 |
| 6 | Jacory Croskey-Merritt | RB | WAS | 0.7200 |
| 7 | DeVonta Smith | WR | PHI | 0.7178 |
| 8 | Garrett Wilson | WR | NYJ | 0.7150 |
| 9 | CeeDee Lamb | WR | DAL | 0.7129 |
| 10 | Sam LaPorta | TE | DET | 0.7127 |
| 11 | D'Andre Swift | RB | CHI | 0.7124 |
| 12 | Makai Lemon | WR | PHI | 0.7079 |
| 13 | Chris Bell | WR | MIA | 0.7075 |
| 14 | Travis Etienne | RB | NO | 0.7057 |
| 15 | Laquon Treadwell | WR | IND | 0.7036 |
| 16 | Kaytron Allen *(starter back)* | RB | MIA | 0.7029 |
| 17 | Luther Burden III | WR | CHI | 0.7019 |
| 18 | Ryan Flournoy | WR | DAL | 0.7003 |
| 19 | Derrick Henry | RB | BAL | 0.6964 |
| 20 | Michael Mayer *(ESPN Questionable)* | TE | LV | 0.6963 |
| 21 | Kalif Raymond | WR | CHI | 0.6914 |
| 22 | Tre Tucker | WR | LV | 0.6906 |
| 23 | Germie Bernard | WR | PIT | 0.6869 |
| 24 | Raheim Sanders *(starter back)* | RB | CLE | 0.6858 |
| 25 | Rico Dowdle | RB | PIT | 0.6830 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Jaylen Wright (#5): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Kaytron Allen (#16): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Raheim Sanders (#24): usage built while Quinshon Judkins missed weeks 14-15; Quinshon Judkins not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Ollie Gordon II (#2): played 1 of MIA's last 3 games (missed weeks 14-15); the model's 3-game window is weeks 11-13

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Ollie Gordon II (#2): Limited** (Ankle)
- **Jaylen Wright (#5): Limited** (Shoulder)
- DeVonta Smith (#7): Full (Glute)
- **Michael Mayer (#20): DNP** (Knee)

## Unofficial game status (display only)

_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._

- Ollie Gordon II (#2): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Jaylen Wright (#5): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Michael Mayer (#20): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: DNP)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Darius Cooper (WR, PHI): Out
- Marlin Klein (TE, HOU): Out
- Will Shipley (RB, PHI): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-12-24 15:00 UTC (312 of the pool's 444 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 906 of the 972 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 5 | Jaylen Wright *(starter back)* *(ESPN Questionable)* | RB | MIA | 0.7266 | Free agent |
| 12 | Makai Lemon | WR | PHI | 0.7079 | Free agent |
| 13 | Chris Bell | WR | MIA | 0.7075 | Free agent |
| 15 | Laquon Treadwell | WR | IND | 0.7036 | Free agent |
| 16 | Kaytron Allen *(starter back)* | RB | MIA | 0.7029 | Free agent |
| 18 | Ryan Flournoy | WR | DAL | 0.7003 | Free agent |
| 20 | Michael Mayer *(ESPN Questionable)* | TE | LV | 0.6963 | Free agent |
| 22 | Tre Tucker | WR | LV | 0.6906 | Free agent |
| 23 | Germie Bernard | WR | PIT | 0.6869 | Free agent |
| 25 | Rico Dowdle | RB | PIT | 0.6830 | Free agent |
| 31 | Mike Washington Jr. | RB | LV | 0.6690 | Free agent |
| 32 | Anthony Gould *(ESPN Questionable)* | WR | IND | 0.6681 | Free agent |
| 35 | Kimani Vidal *(thin window)* *(ESPN Questionable)* | RB | LAC | 0.6648 | Free agent |
| 38 | Josh Cameron *(starter back)* | WR | JAX | 0.6576 | Free agent |
| 39 | Ted Hurst III *(starter back)* | WR | TB | 0.6541 | Free agent |
| 41 | Mack Hollins | WR | NE | 0.6517 | Free agent |
| 42 | Courtland Sutton | WR | DEN | 0.6511 | Free agent |
| 52 | J.J. McCarthy | QB | NYG | 0.6442 | Free agent |
| 55 | Reggie Virgil | WR | ARI | 0.6430 | Free agent |
| 56 | Woody Marks | RB | HOU | 0.6427 | Waivers (2026-12-25) |
| 59 | Spencer Rattler *(starter back)* | QB | NO | 0.6405 | Free agent |
| 63 | Marvin Harrison Jr. | WR | HOU | 0.6374 | Free agent |
| 64 | Jahan Dotson | WR | ATL | 0.6373 | Free agent |
| 66 | Simi Fehoko | WR | ARI | 0.6369 | Free agent |
| 67 | Jalen Nailor | WR | LV | 0.6365 | Free agent |

_Starter back:_
- Jaylen Wright (#5): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Kaytron Allen (#16): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Josh Cameron (#38): usage built while Parker Washington missed weeks 13-14; Parker Washington back in week 15 at 64% of snaps (Josh Cameron 38%)
- Ted Hurst III (#39): usage built while Chris Godwin Jr. missed week 14; Chris Godwin Jr. back in week 15 at 16% of snaps (Ted Hurst III 65%)
- Spencer Rattler (#59): usage built while Tyler Shough missed weeks 13-15; Tyler Shough not back yet, available this week

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Kimani Vidal (#35): played 0 of LAC's last 3 games (missed weeks 13-15); the model's 3-game window is weeks 10-12

_Unofficial game status (ESPN or Yahoo more severe than the official report; see the main report's section):_
- Jaylen Wright (#5): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Michael Mayer (#20): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: DNP)
- Anthony Gould (#32): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Kimani Vidal (#35): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
