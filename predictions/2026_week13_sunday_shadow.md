# Predictions: 2026 week 13

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-12-06T15:00:35.162318+00:00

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
| 1 | Tyler Allgeier | RB | ARI | 0.3380 |
| 2 | Jaylen Warren | RB | PIT | 0.3370 |
| 3 | Rhamondre Stevenson | RB | NE | 0.3205 |
| 4 | Rico Dowdle | RB | PIT | 0.3036 |
| 5 | Travis Etienne | RB | NO | 0.3002 |
| 6 | DeVonta Smith | WR | PHI | 0.2919 |
| 7 | Jordan Mason | RB | MIN | 0.2905 |
| 8 | Emeka Egbuka | WR | TB | 0.2872 |
| 9 | Will Shipley | RB | PHI | 0.2866 |
| 10 | Malachi Fields | WR | NYG | 0.2857 |
| 11 | Ted Hurst III | WR | TB | 0.2839 |
| 12 | Simi Fehoko | WR | ARI | 0.2833 |
| 13 | Samaje Perine | RB | CIN | 0.2820 |
| 14 | Chris Godwin Jr. | WR | TB | 0.2774 |
| 15 | Aaron Jones | RB | MIN | 0.2767 |
| 16 | Kaleb Johnson *(starter back)* | RB | GB | 0.2753 |
| 17 | Jacory Croskey-Merritt | RB | WAS | 0.2720 |
| 18 | Cooper Kupp | WR | SEA | 0.2715 |
| 19 | David Montgomery | RB | HOU | 0.2715 |
| 20 | Quinshon Judkins | RB | CLE | 0.2692 |
| 21 | Corey Kiner | RB | NE | 0.2678 |
| 22 | D'Andre Swift | RB | CHI | 0.2675 |
| 23 | Devaughn Vele | WR | NO | 0.2665 |
| 24 | Makai Lemon | WR | PHI | 0.2653 |
| 25 | Malik Nabers | WR | NYG | 0.2641 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#16): usage built while Josh Jacobs missed weeks 10, 12; Josh Jacobs not back yet, available this week
- Kaleb Johnson (#16): usage built while MarShawn Lloyd missed week 9; MarShawn Lloyd back in week 12 at 7% of snaps (Kaleb Johnson 52%)

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Jaylen Warren (#2): Full (Not injury related - personal matter)
- Travis Etienne (#5): Full (Not injury related - personal matter)
- Will Shipley (#9): Full (Foot)
- **Cooper Kupp (#18): Limited** (Hip)
- David Montgomery (#19): Full (Foot)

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
| 9 | Will Shipley | RB | PHI | 0.2866 | Free agent |
| 11 | Ted Hurst III | WR | TB | 0.2839 | Free agent |
| 12 | Simi Fehoko | WR | ARI | 0.2833 | Free agent |
| 16 | Kaleb Johnson *(starter back)* | RB | GB | 0.2753 | Free agent |
| 18 | Cooper Kupp | WR | SEA | 0.2715 | Free agent |
| 21 | Corey Kiner | RB | NE | 0.2678 | Free agent |
| 27 | Germie Bernard *(starter back)* | WR | PIT | 0.2609 | Free agent |
| 35 | Velus Jones Jr. *(starter back)* *(thin window)* | RB | SEA | 0.2521 | Free agent |
| 36 | Harrison Wallace III | WR | ARI | 0.2511 | Free agent |
| 40 | DeMario Douglas | WR | NE | 0.2466 | Free agent |
| 41 | Audric Estimé | RB | NO | 0.2456 | Free agent |
| 42 | Elic Ayomanor | WR | TEN | 0.2452 | Free agent |
| 44 | Jerry Jeudy | WR | CLE | 0.2432 | Free agent |
| 46 | Jordan Addison *(thin window)* | WR | MIN | 0.2407 | Free agent |
| 48 | Tai Felton *(starter back)* | WR | MIN | 0.2392 | Free agent |
| 50 | Cam Ward | QB | TEN | 0.2381 | Free agent |
| 51 | Mack Hollins | WR | NE | 0.2369 | Free agent |
| 53 | Darius Cooper *(starter back)* | WR | PHI | 0.2352 | Free agent |
| 54 | Khalil Herbert | RB | ATL | 0.2351 | Free agent |
| 57 | Tre Harris | WR | LAC | 0.2344 | Free agent |
| 59 | Pierre Strong *(starter back)* *(thin window)* | RB | GB | 0.2335 | Free agent |
| 61 | Mac Jones *(starter back)* | QB | SF | 0.2327 | Free agent |
| 62 | Jonathon Brooks *(thin window)* | RB | CAR | 0.2314 | Free agent |
| 63 | Nicholas Singleton *(thin window)* | RB | TEN | 0.2309 | Free agent |
| 64 | Ladd McConkey | WR | LAC | 0.2303 | Waivers (2026-12-07) |

_Starter back:_
- Kaleb Johnson (#16): usage built while Josh Jacobs missed weeks 10, 12; Josh Jacobs not back yet, available this week
- Kaleb Johnson (#16): usage built while MarShawn Lloyd missed week 9; MarShawn Lloyd back in week 12 at 7% of snaps (Kaleb Johnson 52%)
- Germie Bernard (#27): usage built while Michael Pittman missed weeks 10-11; Michael Pittman back in week 12 at 38% of snaps (Germie Bernard 77%)
- Velus Jones Jr. (#35): usage built while Zach Charbonnet missed weeks 5-7; Zach Charbonnet back in week 12 at 63% of snaps (Velus Jones Jr. did not play)
- Tai Felton (#48): usage built while Jordan Addison missed weeks 10-12; Jordan Addison not back yet, available this week
- Darius Cooper (#53): usage built while DeVonta Smith missed week 9; DeVonta Smith back in week 12 at 73% of snaps (Darius Cooper 83%)
- Pierre Strong (#59): usage built while Josh Jacobs missed week 6; Josh Jacobs back in week 9 at 15% of snaps (Pierre Strong 45%)
- Pierre Strong (#59): usage built while Chris Brooks missed weeks 6, 8-9; Chris Brooks back in week 12 at 41% of snaps (Pierre Strong did not play)
- Mac Jones (#61): usage built while Brock Purdy missed week 12; Brock Purdy not back yet, available this week

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Velus Jones Jr. (#35): played 0 of SEA's last 3 games (missed weeks 9-10, 12); the model's 3-game window is weeks 5-7
- Jordan Addison (#46): played 0 of MIN's last 3 games (missed weeks 10-12); the model's 3-game window is weeks 7-9
- Pierre Strong (#59): played 1 of GB's last 3 games (missed weeks 10, 12); the model's 3-game window is weeks 6, 8-9
- Jonathon Brooks (#62): played 0 of CAR's last 3 games (missed weeks 10-12); the model's 3-game window is 2024 week 14 and weeks 1-2
- Nicholas Singleton (#63): played 1 of TEN's last 3 games (missed weeks 10-11); the model's 3-game window is weeks 2, 4, 12
