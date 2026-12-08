# Predictions: 2026 week 13

Model: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

Generated: 2026-12-06T15:00:35.129751+00:00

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
| 1 | Tyler Allgeier | RB | ARI | 0.7848 |
| 2 | Jaylen Warren | RB | PIT | 0.7555 |
| 3 | Travis Etienne | RB | NO | 0.7416 |
| 4 | Jordan Mason | RB | MIN | 0.7274 |
| 5 | David Montgomery | RB | HOU | 0.6967 |
| 6 | Ladd McConkey | WR | LAC | 0.6902 |
| 7 | Aaron Jones | RB | MIN | 0.6841 |
| 8 | Kaleb Johnson *(starter back)* | RB | GB | 0.6840 |
| 9 | Simi Fehoko | WR | ARI | 0.6765 |
| 10 | Rhamondre Stevenson | RB | NE | 0.6752 |
| 11 | Jalen Coker | WR | CAR | 0.6745 |
| 12 | DK Metcalf | WR | PIT | 0.6737 |
| 13 | Harrison Wallace III | WR | ARI | 0.6698 |
| 14 | Malachi Fields | WR | NYG | 0.6685 |
| 15 | Caleb Douglas | WR | MIA | 0.6672 |
| 16 | Ted Hurst III | WR | TB | 0.6603 |
| 17 | Germie Bernard *(starter back)* | WR | PIT | 0.6597 |
| 18 | D'Andre Swift | RB | CHI | 0.6586 |
| 19 | Samaje Perine | RB | CIN | 0.6583 |
| 20 | Jacory Croskey-Merritt | RB | WAS | 0.6582 |
| 21 | Saquon Barkley | RB | PHI | 0.6533 |
| 22 | Will Shipley | RB | PHI | 0.6521 |
| 23 | Quinshon Judkins | RB | CLE | 0.6510 |
| 24 | DeMario Douglas | WR | NE | 0.6483 |
| 25 | Emeka Egbuka | WR | TB | 0.6470 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#8): usage built while Josh Jacobs missed weeks 10, 12; Josh Jacobs not back yet, available this week
- Kaleb Johnson (#8): usage built while MarShawn Lloyd missed week 9; MarShawn Lloyd back in week 12 at 7% of snaps (Kaleb Johnson 52%)
- Germie Bernard (#17): usage built while Michael Pittman missed weeks 10-11; Michael Pittman back in week 12 at 38% of snaps (Germie Bernard 77%)

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Jaylen Warren (#2): Full (Not injury related - personal matter)
- Travis Etienne (#3): Full (Not injury related - personal matter)
- David Montgomery (#5): Full (Foot)
- DK Metcalf (#12): Full (Groin)
- Harrison Wallace III (#13): Full (Quadricep)
- Saquon Barkley (#21): Full (Neck)
- Will Shipley (#22): Full (Foot)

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

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-12-06 15:00 UTC (232 of the pool's 336 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 902 of the 970 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 6 | Ladd McConkey | WR | LAC | 0.6902 | Waivers (2026-12-07) |
| 8 | Kaleb Johnson *(starter back)* | RB | GB | 0.6840 | Free agent |
| 9 | Simi Fehoko | WR | ARI | 0.6765 | Free agent |
| 13 | Harrison Wallace III | WR | ARI | 0.6698 | Free agent |
| 16 | Ted Hurst III | WR | TB | 0.6603 | Free agent |
| 17 | Germie Bernard *(starter back)* | WR | PIT | 0.6597 | Free agent |
| 22 | Will Shipley | RB | PHI | 0.6521 | Free agent |
| 24 | DeMario Douglas | WR | NE | 0.6483 | Free agent |
| 31 | Cam Ward | QB | TEN | 0.6411 | Free agent |
| 32 | Cooper Kupp | WR | SEA | 0.6400 | Free agent |
| 33 | Tai Felton *(starter back)* | WR | MIN | 0.6399 | Free agent |
| 34 | Tanner McKee *(thin window)* | QB | PHI | 0.6380 | Free agent |
| 36 | Elic Ayomanor | WR | TEN | 0.6377 | Free agent |
| 38 | Mack Hollins | WR | NE | 0.6366 | Free agent |
| 41 | Darius Cooper *(starter back)* | WR | PHI | 0.6337 | Free agent |
| 42 | Tyson Bagent *(starter back)* *(thin window)* | QB | CHI | 0.6329 | Free agent |
| 44 | Audric Estimé | RB | NO | 0.6324 | Free agent |
| 47 | Pat Bryant | WR | DEN | 0.6262 | Free agent |
| 48 | Jerry Jeudy | WR | CLE | 0.6260 | Free agent |
| 49 | Jordan Addison *(thin window)* | WR | MIN | 0.6247 | Free agent |
| 52 | Corey Kiner | RB | NE | 0.6223 | Free agent |
| 53 | Michael Pittman *(thin window)* | WR | PIT | 0.6217 | Free agent |
| 55 | AJ Barner | TE | SEA | 0.6214 | Free agent |
| 56 | Shedeur Sanders | QB | CLE | 0.6210 | Free agent |
| 59 | Courtland Sutton | WR | DEN | 0.6183 | Free agent |

_Starter back:_
- Kaleb Johnson (#8): usage built while Josh Jacobs missed weeks 10, 12; Josh Jacobs not back yet, available this week
- Kaleb Johnson (#8): usage built while MarShawn Lloyd missed week 9; MarShawn Lloyd back in week 12 at 7% of snaps (Kaleb Johnson 52%)
- Germie Bernard (#17): usage built while Michael Pittman missed weeks 10-11; Michael Pittman back in week 12 at 38% of snaps (Germie Bernard 77%)
- Tai Felton (#33): usage built while Jordan Addison missed weeks 10-12; Jordan Addison not back yet, available this week
- Darius Cooper (#41): usage built while DeVonta Smith missed week 9; DeVonta Smith back in week 12 at 73% of snaps (Darius Cooper 83%)
- Tyson Bagent (#42): usage built while Caleb Williams missed weeks 4-5; Caleb Williams back in week 12 at 100% of snaps (Tyson Bagent did not play)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Tanner McKee (#34): played 0 of PHI's last 3 games (missed weeks 9, 11-12); the model's 3-game window is weeks 6-8
- Tyson Bagent (#42): played 0 of CHI's last 3 games (missed weeks 9, 11-12); the model's 3-game window is weeks 2, 4-5
- Jordan Addison (#49): played 0 of MIN's last 3 games (missed weeks 10-12); the model's 3-game window is weeks 7-9
- Michael Pittman (#53): played 1 of PIT's last 3 games (missed weeks 10-11); the model's 3-game window is weeks 3-4, 12
