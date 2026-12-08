# Predictions: 2026 week 13

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-12-03T15:00:39.252933+00:00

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
| 1 | Tyler Allgeier | RB | ARI | 0.3380 |
| 2 | Jaylen Warren | RB | PIT | 0.3370 |
| 3 | Rhamondre Stevenson | RB | NE | 0.3205 |
| 4 | Bam Knight | RB | ARI | 0.3127 |
| 5 | Rico Dowdle | RB | PIT | 0.3036 |
| 6 | Travis Etienne | RB | NO | 0.3002 |
| 7 | Antonio Williams | WR | WAS | 0.2936 |
| 8 | Jadarian Price | RB | SEA | 0.2935 |
| 9 | DeVonta Smith | WR | PHI | 0.2919 |
| 10 | Jordan Mason | RB | MIN | 0.2905 |
| 11 | Emeka Egbuka | WR | TB | 0.2872 |
| 12 | Will Shipley | RB | PHI | 0.2866 |
| 13 | Malachi Fields | WR | NYG | 0.2857 |
| 14 | Ted Hurst III | WR | TB | 0.2839 |
| 15 | Simi Fehoko | WR | ARI | 0.2833 |
| 16 | Samaje Perine | RB | CIN | 0.2820 |
| 17 | Chris Godwin Jr. | WR | TB | 0.2774 |
| 18 | Aaron Jones | RB | MIN | 0.2767 |
| 19 | Kaleb Johnson *(starter back)* | RB | GB | 0.2753 |
| 20 | Jacory Croskey-Merritt | RB | WAS | 0.2720 |
| 21 | Cooper Kupp | WR | SEA | 0.2715 |
| 22 | David Montgomery | RB | HOU | 0.2715 |
| 23 | Quinshon Judkins | RB | CLE | 0.2692 |
| 24 | Corey Kiner | RB | NE | 0.2678 |
| 25 | D'Andre Swift | RB | CHI | 0.2675 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#19): usage built while Josh Jacobs missed weeks 10, 12; Josh Jacobs not back yet, available this week
- Kaleb Johnson (#19): usage built while MarShawn Lloyd missed week 9; MarShawn Lloyd back in week 12 at 7% of snaps (Kaleb Johnson 52%)

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Bam Knight (#4): DNP** (Back)
- **Antonio Williams (#7): DNP** (Knee)
- **DeVonta Smith (#9): DNP** (Glute)
- **Will Shipley (#12): Limited** (Foot)
- **David Montgomery (#22): Limited** (Foot)

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-12-03 15:00 UTC (262 of the pool's 379 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 902 of the 970 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 4 | Bam Knight | RB | ARI | 0.3127 | Free agent |
| 7 | Antonio Williams | WR | WAS | 0.2936 | Free agent |
| 12 | Will Shipley | RB | PHI | 0.2866 | Free agent |
| 13 | Malachi Fields | WR | NYG | 0.2857 | Free agent |
| 14 | Ted Hurst III | WR | TB | 0.2839 | Free agent |
| 15 | Simi Fehoko | WR | ARI | 0.2833 | Free agent |
| 19 | Kaleb Johnson *(starter back)* | RB | GB | 0.2753 | Free agent |
| 21 | Cooper Kupp | WR | SEA | 0.2715 | Free agent |
| 24 | Corey Kiner | RB | NE | 0.2678 | Free agent |
| 27 | Devaughn Vele | WR | NO | 0.2665 | Free agent |
| 28 | Makai Lemon | WR | PHI | 0.2653 | Free agent |
| 32 | Germie Bernard *(starter back)* | WR | PIT | 0.2609 | Free agent |
| 41 | Velus Jones Jr. *(starter back)* *(thin window)* | RB | SEA | 0.2521 | Free agent |
| 42 | Harrison Wallace III | WR | ARI | 0.2511 | Free agent |
| 46 | Jahan Dotson | WR | ATL | 0.2469 | Free agent |
| 47 | DeMario Douglas | WR | NE | 0.2466 | Free agent |
| 48 | Audric Estimé | RB | NO | 0.2456 | Free agent |
| 49 | Kimani Vidal | RB | LAC | 0.2455 | Free agent |
| 52 | Jerry Jeudy | WR | CLE | 0.2432 | Free agent |
| 54 | Jordan Addison *(thin window)* | WR | MIN | 0.2407 | Free agent |
| 56 | Tai Felton *(starter back)* | WR | MIN | 0.2392 | Free agent |
| 58 | Cam Ward | QB | TEN | 0.2381 | Free agent |
| 59 | Mack Hollins | WR | NE | 0.2369 | Free agent |
| 62 | Darius Cooper *(starter back)* | WR | PHI | 0.2352 | Free agent |
| 63 | Khalil Herbert | RB | ATL | 0.2351 | Free agent |

_Starter back:_
- Kaleb Johnson (#19): usage built while Josh Jacobs missed weeks 10, 12; Josh Jacobs not back yet, available this week
- Kaleb Johnson (#19): usage built while MarShawn Lloyd missed week 9; MarShawn Lloyd back in week 12 at 7% of snaps (Kaleb Johnson 52%)
- Germie Bernard (#32): usage built while Michael Pittman missed weeks 10-11; Michael Pittman back in week 12 at 38% of snaps (Germie Bernard 77%)
- Velus Jones Jr. (#41): usage built while Zach Charbonnet missed weeks 5-7; Zach Charbonnet back in week 12 at 63% of snaps (Velus Jones Jr. did not play)
- Velus Jones Jr. (#41): usage built while Jadarian Price missed weeks 5-7; Jadarian Price back in week 12 at 33% of snaps (Velus Jones Jr. did not play)
- Tai Felton (#56): usage built while Jordan Addison missed weeks 10-12; Jordan Addison not back yet, available this week
- Darius Cooper (#62): usage built while DeVonta Smith missed week 9; DeVonta Smith back in week 12 at 73% of snaps (Darius Cooper 83%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Velus Jones Jr. (#41): played 0 of SEA's last 3 games (missed weeks 9-10, 12); the model's 3-game window is weeks 5-7
- Jordan Addison (#54): played 0 of MIN's last 3 games (missed weeks 10-12); the model's 3-game window is weeks 7-9
