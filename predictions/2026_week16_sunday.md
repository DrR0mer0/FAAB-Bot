# Predictions: 2026 week 16

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-12-27T15:00:43.186269+00:00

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
| 1 | Sean Tucker | RB | TB | 0.3790 |
| 2 | Jaylen Wright *(starter back)* | RB | MIA | 0.3300 |
| 3 | Tre Tucker | WR | LV | 0.3190 |
| 4 | DK Metcalf | WR | PIT | 0.3130 |
| 5 | Breece Hall | RB | NYJ | 0.3123 |
| 6 | Germie Bernard | WR | PIT | 0.3115 |
| 7 | Elic Ayomanor | WR | TEN | 0.3105 |
| 8 | Cam Skattebo | RB | NYG | 0.3087 |
| 9 | Kaytron Allen *(starter back)* | RB | MIA | 0.3070 |
| 10 | Justice Hill | RB | BAL | 0.3045 |
| 11 | Chris Olave | WR | NO | 0.2981 |
| 12 | Derrick Henry | RB | BAL | 0.2959 |
| 13 | Ryan Flournoy | WR | DAL | 0.2946 |
| 14 | CeeDee Lamb | WR | DAL | 0.2909 |
| 15 | Jakobi Meyers | WR | JAX | 0.2845 |
| 16 | Malik Nabers | WR | NYG | 0.2836 |
| 17 | Mike Washington Jr. | RB | LV | 0.2795 |
| 18 | Jameson Williams | WR | DET | 0.2766 |
| 19 | Omarion Hampton | RB | LAC | 0.2752 |
| 20 | Josh Cameron *(starter back)* | WR | JAX | 0.2713 |
| 21 | Jack Bech | WR | LV | 0.2708 |
| 22 | Jeremiyah Love *(thin window)* | RB | ARI | 0.2703 |
| 23 | Raheim Sanders *(starter back)* | RB | CLE | 0.2703 |
| 24 | George Pickens | WR | DAL | 0.2699 |
| 25 | Garrett Wilson | WR | NYJ | 0.2699 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Jaylen Wright (#2): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Kaytron Allen (#9): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Josh Cameron (#20): usage built while Parker Washington missed weeks 13-14; Parker Washington back in week 15 at 64% of snaps (Josh Cameron 38%)
- Raheim Sanders (#23): usage built while Quinshon Judkins missed weeks 14-15; Quinshon Judkins not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Jeremiyah Love (#22): played 0 of ARI's last 3 games (missed weeks 12-13, 15); the model's 3-game window is weeks 4-5, 8

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Jaylen Wright (#2): Full (Shoulder)
- Cam Skattebo (#8): Full (Illness)
- Jack Bech (#21): Full (Neck)
- Jeremiyah Love (#22): Full (Ankle)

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
| 2 | Jaylen Wright *(starter back)* | RB | MIA | 0.3300 | Free agent |
| 3 | Tre Tucker | WR | LV | 0.3190 | Free agent |
| 6 | Germie Bernard | WR | PIT | 0.3115 | Free agent |
| 7 | Elic Ayomanor | WR | TEN | 0.3105 | Free agent |
| 9 | Kaytron Allen *(starter back)* | RB | MIA | 0.3070 | Free agent |
| 13 | Ryan Flournoy | WR | DAL | 0.2946 | Free agent |
| 17 | Mike Washington Jr. | RB | LV | 0.2795 | Free agent |
| 20 | Josh Cameron *(starter back)* | WR | JAX | 0.2713 | Free agent |
| 21 | Jack Bech | WR | LV | 0.2708 | Free agent |
| 31 | Kimani Vidal *(thin window)* | RB | LAC | 0.2634 | Free agent |
| 34 | Chris Bell | WR | MIA | 0.2617 | Free agent |
| 35 | DeMario Douglas | WR | NE | 0.2616 | Free agent |
| 37 | Kevin Coleman Jr. | WR | MIA | 0.2569 | Free agent |
| 41 | Ted Hurst III *(starter back)* | WR | TB | 0.2551 | Free agent |
| 42 | Rico Dowdle | RB | PIT | 0.2550 | Free agent |
| 45 | Ja'Kobi Lane | WR | BAL | 0.2500 | Free agent |
| 47 | Quentin Johnston | WR | LAC | 0.2488 | Free agent |
| 49 | Jahan Dotson | WR | ATL | 0.2469 | Free agent |
| 50 | Zachariah Branch *(starter back)* | WR | ATL | 0.2463 | Free agent |
| 51 | Xavier Restrepo | WR | TEN | 0.2452 | Free agent |
| 52 | Audric Estimé | RB | NO | 0.2446 | Free agent |
| 53 | Bam Knight | RB | ARI | 0.2442 | Free agent |
| 55 | Omar Cooper Jr. | WR | NYJ | 0.2415 | Free agent |
| 56 | Hunter Henry | TE | NE | 0.2413 | Free agent |
| 59 | Brian Robinson *(thin window)* | RB | ATL | 0.2396 | Free agent |

_Starter back:_
- Jaylen Wright (#2): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Kaytron Allen (#9): usage built while Ollie Gordon II missed weeks 14-15; Ollie Gordon II not back yet, available this week
- Josh Cameron (#20): usage built while Parker Washington missed weeks 13-14; Parker Washington back in week 15 at 64% of snaps (Josh Cameron 38%)
- Ted Hurst III (#41): usage built while Chris Godwin Jr. missed week 14; Chris Godwin Jr. back in week 15 at 16% of snaps (Ted Hurst III 65%)
- Zachariah Branch (#50): usage built while Olamide Zaccheaus missed week 15; Olamide Zaccheaus not back yet, available this week
- Zachariah Branch (#50): usage built while Jahan Dotson missed week 13; Jahan Dotson back in week 15 at 94% of snaps (Zachariah Branch 58%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Kimani Vidal (#31): played 0 of LAC's last 3 games (missed weeks 13-15); the model's 3-game window is weeks 10-12
- Brian Robinson (#59): played 1 of ATL's last 3 games (missed weeks 13-14); the model's 3-game window is weeks 5-6, 15
