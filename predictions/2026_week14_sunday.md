# Predictions: 2026 week 14

Model: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

Generated: 2026-12-13T17:14:39.549868+00:00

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
| 1 | Ashton Jeanty | RB | LV | 0.7819 |
| 2 | Audric Estimé | RB | NO | 0.7311 |
| 3 | Ladd McConkey | WR | LAC | 0.7307 |
| 4 | Saquon Barkley | RB | PHI | 0.7169 |
| 5 | Braelon Allen | RB | NYJ | 0.7166 |
| 6 | DK Metcalf | WR | PIT | 0.7130 |
| 7 | Caleb Douglas | WR | MIA | 0.6934 |
| 8 | Jalen Coker | WR | CAR | 0.6822 |
| 9 | Breece Hall | RB | NYJ | 0.6781 |
| 10 | Samaje Perine | RB | CIN | 0.6765 |
| 11 | Will Shipley | RB | PHI | 0.6743 |
| 12 | Makai Lemon | WR | PHI | 0.6731 |
| 13 | Konata Mumpfield | WR | LA | 0.6704 |
| 14 | Mike Washington Jr. | RB | LV | 0.6653 |
| 15 | Tank Bigsby *(thin window)* | RB | PHI | 0.6649 |
| 16 | Jacory Croskey-Merritt | RB | WAS | 0.6614 |
| 17 | Christian Watson | WR | GB | 0.6614 |
| 18 | Jack Bech | WR | LV | 0.6589 |
| 19 | Malachi Fields | WR | NYG | 0.6588 |
| 20 | Tre Tucker | WR | LV | 0.6572 |
| 21 | D'Andre Swift *(ESPN Out)* | RB | CHI | 0.6568 |
| 22 | Kaleb Johnson *(starter back)* | RB | GB | 0.6559 |
| 23 | Darius Cooper | WR | PHI | 0.6554 |
| 24 | Khalil Shakir | WR | BUF | 0.6524 |
| 25 | Mike Evans *(starter back)* | WR | SF | 0.6508 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#22): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Mike Evans (#25): usage built while Jordan Watkins missed week 12; Jordan Watkins back in week 13 at 59% of snaps (Mike Evans 66%)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Tank Bigsby (#15): played 0 of PHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 2-4

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Saquon Barkley (#4): Full (Neck)
- Will Shipley (#11): Full (Foot)
- Makai Lemon (#12): Full (Hip)
- **Christian Watson (#17): Limited** (Rib)

## Unofficial game status (display only)

_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._

- D'Andre Swift (#21): ESPN Out, Yahoo O; official report: Questionable (latest practice: Limited)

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

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-12-13 17:13 UTC (260 of the pool's 376 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 903 of the 971 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 11 | Will Shipley | RB | PHI | 0.6743 | Free agent |
| 12 | Makai Lemon | WR | PHI | 0.6731 | Free agent |
| 14 | Mike Washington Jr. | RB | LV | 0.6653 | Free agent |
| 15 | Tank Bigsby *(thin window)* | RB | PHI | 0.6649 | Free agent |
| 18 | Jack Bech | WR | LV | 0.6589 | Free agent |
| 20 | Tre Tucker | WR | LV | 0.6572 | Free agent |
| 22 | Kaleb Johnson *(starter back)* | RB | GB | 0.6559 | Free agent |
| 23 | Darius Cooper | WR | PHI | 0.6554 | Free agent |
| 26 | Tanner McKee *(thin window)* | QB | PHI | 0.6494 | Free agent |
| 30 | Jerry Jeudy | WR | CLE | 0.6475 | Free agent |
| 33 | Tre Harris | WR | LAC | 0.6456 | Free agent |
| 36 | Josh Cameron | WR | JAX | 0.6423 | Free agent |
| 37 | Ted Hurst III | WR | TB | 0.6410 | Free agent |
| 39 | Spencer Rattler | QB | NO | 0.6374 | Free agent |
| 45 | Germie Bernard *(starter back)* | WR | PIT | 0.6296 | Free agent |
| 46 | Chig Okonkwo | TE | WAS | 0.6293 | Free agent |
| 47 | Kyle McCord | QB | MIA | 0.6281 | Free agent |
| 48 | Michael Mayer | TE | LV | 0.6280 | Free agent |
| 50 | Adonai Mitchell | WR | NYJ | 0.6273 | Free agent |
| 53 | Chris Rodriguez Jr. | RB | JAX | 0.6234 | Free agent |
| 55 | Tyson Bagent *(starter back)* *(thin window)* | QB | CHI | 0.6222 | Free agent |
| 56 | Sam Darnold | QB | SEA | 0.6220 | Free agent |
| 59 | Kenny Pickett *(thin window)* | QB | CAR | 0.6201 | Free agent |
| 62 | Davis Mills *(thin window)* | QB | HOU | 0.6151 | Free agent |
| 63 | Chris Bell | WR | MIA | 0.6150 | Free agent |

_Starter back:_
- Kaleb Johnson (#22): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Germie Bernard (#45): usage built while Michael Pittman missed week 11; Michael Pittman back in week 13 at 26% of snaps (Germie Bernard 72%)
- Tyson Bagent (#55): usage built while Caleb Williams missed weeks 4-5; Caleb Williams back in week 13 at 100% of snaps (Tyson Bagent did not play)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Tank Bigsby (#15): played 0 of PHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 2-4
- Tanner McKee (#26): played 0 of PHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 6-8
- Tyson Bagent (#55): played 0 of CHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 2, 4-5
- Kenny Pickett (#59): played 0 of CAR's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 1-2, 7
- Davis Mills (#62): played 0 of HOU's last 3 games (missed weeks 11-13); the model's 3-game window is 2025 weeks 12, 18 and week 9
