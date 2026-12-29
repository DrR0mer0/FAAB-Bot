# Predictions: 2026 week 16

Model: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

Generated: 2026-12-27T15:00:43.220529+00:00

- Total eligible: 2269
- After position filter (QB/RB/WR/TE): 697
- Stable scored: 260 (270 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 54
- Not on an NFL roster (released, retired or unsigned), not scored: 68
- Out/Doubtful on the injury report, not ranked: 18
- Game-status designations (Out/Doubtful/Questionable) at generation time: 153 player(s) on 32 of the 32 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 238
- Team-changed suppressed: 28
- Mixed-team trailing window suppressed: 21
- New-competitor suppressed: 10 (4 via production, 2 via draft, 4 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Chris Olave | WR | NO | 0.7653 |
| 2 | Ollie Gordon II *(thin window)* | RB | MIA | 0.7633 |
| 3 | Cam Skattebo | RB | NYG | 0.7620 |
| 4 | Jaylen Wright *(starter back)* | RB | MIA | 0.7266 |
| 5 | Garrett Wilson | WR | NYJ | 0.7150 |
| 6 | CeeDee Lamb | WR | DAL | 0.7129 |
| 7 | Sam LaPorta | TE | DET | 0.7127 |
| 8 | Chris Bell | WR | MIA | 0.7075 |
| 9 | Travis Etienne | RB | NO | 0.7057 |
| 10 | Kaytron Allen *(starter back)* | RB | MIA | 0.7029 |
| 11 | Ryan Flournoy | WR | DAL | 0.7003 |
| 12 | Derrick Henry | RB | BAL | 0.6964 |
| 13 | Tre Tucker | WR | LV | 0.6906 |
| 14 | Germie Bernard | WR | PIT | 0.6869 |
| 15 | Raheim Sanders *(starter back)* | RB | CLE | 0.6858 |
| 16 | Jeremiyah Love *(thin window)* | RB | ARI | 0.6853 |
| 17 | Rico Dowdle | RB | PIT | 0.6830 |
| 18 | Sean Tucker | RB | TB | 0.6820 |
| 19 | Breece Hall | RB | NYJ | 0.6764 |
| 20 | DK Metcalf | WR | PIT | 0.6759 |
| 21 | Mike Washington Jr. | RB | LV | 0.6690 |
| 22 | Josh Downs | WR | KC | 0.6670 |
| 23 | Kimani Vidal *(thin window)* | RB | LAC | 0.6648 |
| 24 | Malik Nabers | WR | NYG | 0.6639 |
| 25 | Amon-Ra St. Brown | WR | DET | 0.6628 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Jaylen Wright (#4): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Kaytron Allen (#10): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Raheim Sanders (#15): usage built while Quinshon Judkins missed weeks 14-15; Quinshon Judkins not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Ollie Gordon II (#2): played 1 of MIA's last 3 games (missed weeks 14-15); the model's 3-game window is weeks 11-13
- Jeremiyah Love (#16): played 0 of ARI's last 3 games (missed weeks 12-13, 15); the model's 3-game window is weeks 4-5, 8
- Kimani Vidal (#23): played 0 of LAC's last 3 games (missed weeks 13-15); the model's 3-game window is weeks 10-12

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Ollie Gordon II (#2): Full (Ankle)
- Cam Skattebo (#3): Full (Illness)
- Jaylen Wright (#4): Full (Shoulder)
- Jeremiyah Love (#16): Full (Ankle)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Darren Waller (TE, CAR): Doubtful
- Barion Brown (WR, NO): Out
- Bijan Robinson (RB, ATL): Out
- Bucky Irving (RB, TB): Out
- Carnell Tate (WR, TEN): Out
- Darnell Mooney (WR, NYG): Out
- Deebo Samuel Sr. (WR, SF): Out
- Drake London (WR, ATL): Out
- Drake Maye (QB, NE): Out
- Jalen Reagor (WR, MIA): Out
- Kedon Slovis (QB, ARI): Out
- LeQuint Allen Jr. (RB, JAX): Out
- Mason Rudolph (QB, PIT): Out
- Michael Mayer (TE, LV): Out
- Mike Evans (WR, SF): Out
- Pat Freiermuth (TE, PIT): Out
- Tre Harris (WR, LAC): Out
- Tyler Shough (QB, NO): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-12-27 15:00 UTC (186 of the pool's 260 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 906 of the 972 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 4 | Jaylen Wright *(starter back)* | RB | MIA | 0.7266 | Free agent |
| 8 | Chris Bell | WR | MIA | 0.7075 | Free agent |
| 10 | Kaytron Allen *(starter back)* | RB | MIA | 0.7029 | Free agent |
| 11 | Ryan Flournoy | WR | DAL | 0.7003 | Free agent |
| 13 | Tre Tucker | WR | LV | 0.6906 | Free agent |
| 14 | Germie Bernard | WR | PIT | 0.6869 | Free agent |
| 17 | Rico Dowdle | RB | PIT | 0.6830 | Free agent |
| 21 | Mike Washington Jr. | RB | LV | 0.6690 | Free agent |
| 23 | Kimani Vidal *(thin window)* | RB | LAC | 0.6648 | Free agent |
| 26 | Josh Cameron *(starter back)* | WR | JAX | 0.6576 | Free agent |
| 27 | Ted Hurst III *(starter back)* | WR | TB | 0.6541 | Free agent |
| 28 | Mack Hollins | WR | NE | 0.6517 | Free agent |
| 36 | J.J. McCarthy | QB | NYG | 0.6442 | Free agent |
| 38 | Reggie Virgil | WR | ARI | 0.6430 | Free agent |
| 39 | Spencer Rattler | QB | NO | 0.6405 | Free agent |
| 42 | Jahan Dotson | WR | ATL | 0.6373 | Free agent |
| 44 | Simi Fehoko | WR | ARI | 0.6369 | Free agent |
| 45 | Jalen Nailor | WR | LV | 0.6365 | Free agent |
| 47 | Malik Willis *(thin window)* | QB | MIA | 0.6338 | Free agent |
| 48 | Juwan Johnson | TE | NO | 0.6335 | Free agent |
| 49 | Ja'Kobi Lane | WR | BAL | 0.6318 | Free agent |
| 50 | Adonai Mitchell | WR | NYJ | 0.6296 | Free agent |
| 51 | DeMario Douglas | WR | NE | 0.6294 | Free agent |
| 56 | Kyle McCord *(starter back)* | QB | MIA | 0.6201 | Free agent |
| 57 | Brian Robinson *(thin window)* | RB | ATL | 0.6188 | Free agent |

_Starter back:_
- Jaylen Wright (#4): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Kaytron Allen (#10): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Josh Cameron (#26): usage built while Parker Washington missed weeks 13-14; Parker Washington back in week 15 at 64% of snaps (Josh Cameron 38%)
- Ted Hurst III (#27): usage built while Chris Godwin Jr. missed week 14; Chris Godwin Jr. back in week 15 at 16% of snaps (Ted Hurst III 65%)
- Kyle McCord (#56): usage built while Malik Willis missed weeks 12-14; Malik Willis back in week 15 at 100% of snaps (Kyle McCord did not play)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Kimani Vidal (#23): played 0 of LAC's last 3 games (missed weeks 13-15); the model's 3-game window is weeks 10-12
- Malik Willis (#47): played 1 of MIA's last 3 games (missed weeks 13-14); the model's 3-game window is weeks 8-9, 15
- Brian Robinson (#57): played 1 of ATL's last 3 games (missed weeks 13-14); the model's 3-game window is weeks 5-6, 15
