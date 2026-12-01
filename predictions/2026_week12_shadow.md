# Predictions: 2026 week 12

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-11-25T20:44:22.711425+00:00

- Total eligible: 2212
- After position filter (QB/RB/WR/TE): 679
- Stable scored: 426 (406 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 81
- Not on an NFL roster (released, retired or unsigned), not scored: 71
- Game-status designations (Out/Doubtful/Questionable) at generation time: 11 player(s) on 2 of the 10 teams on this week's report (GB, LA) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 40
- Mixed-team trailing window suppressed: 42
- New-competitor suppressed: 19 (12 via production, 1 via draft, 6 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | David Montgomery *(thin window)* | RB | HOU | 0.3635 |
| 2 | Zach Charbonnet | RB | SEA | 0.3389 |
| 3 | Trey McBride | TE | ARI | 0.3387 |
| 4 | Tyler Allgeier | RB | ARI | 0.3325 |
| 5 | Saquon Barkley | RB | PHI | 0.3213 |
| 6 | Ashton Jeanty | RB | LV | 0.3206 |
| 7 | Jordan Mason | RB | MIN | 0.3158 |
| 8 | Blake Corum | RB | LA | 0.3146 |
| 9 | Jakobi Meyers | WR | JAX | 0.3053 |
| 10 | Seth McGowan | RB | IND | 0.3012 |
| 11 | Aaron Jones | RB | MIN | 0.2988 |
| 12 | Braelon Allen | RB | NYJ | 0.2984 |
| 13 | Tai Felton *(starter back)* | WR | MIN | 0.2935 |
| 14 | Jacory Croskey-Merritt *(thin window)* | RB | WAS | 0.2880 |
| 15 | Chase Brown | RB | CIN | 0.2878 |
| 16 | Rico Dowdle | RB | PIT | 0.2876 |
| 17 | Ladd McConkey *(thin window)* | WR | LAC | 0.2832 |
| 18 | Quinshon Judkins | RB | CLE | 0.2803 |
| 19 | KC Concepcion | WR | CLE | 0.2789 |
| 20 | Antonio Williams | WR | WAS | 0.2786 |
| 21 | Justice Hill | RB | BAL | 0.2774 |
| 22 | Justin Jefferson | WR | MIN | 0.2759 |
| 23 | Myles Price *(starter back)* | WR | MIN | 0.2741 |
| 24 | Samaje Perine | RB | CIN | 0.2712 |
| 25 | Jordan Addison *(thin window)* | WR | MIN | 0.2693 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Tai Felton (#13): usage built while Jordan Addison missed weeks 10-11; Jordan Addison not back yet, available this week
- Myles Price (#23): usage built while Jauan Jennings missed weeks 9-10; Jauan Jennings back in week 11 at 78% of snaps (Myles Price 16%)
- Myles Price (#23): usage built while Jordan Addison missed weeks 10-11; Jordan Addison not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- David Montgomery (#1): played 1 of HOU's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- Jacory Croskey-Merritt (#14): played 1 of WAS's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- Ladd McConkey (#17): played 1 of LAC's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 6, 8, 11
- Jordan Addison (#25): played 1 of MIN's last 3 games (missed weeks 10-11); the model's 3-game window is weeks 7-9

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Saquon Barkley (#5): Full (Neck)

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-11-25 20:43 UTC (298 of the pool's 426 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 903 of the 971 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 12 | Braelon Allen | RB | NYJ | 0.2984 | Free agent |
| 13 | Tai Felton *(starter back)* | WR | MIN | 0.2935 | Free agent |
| 23 | Myles Price *(starter back)* | WR | MIN | 0.2741 | Waivers (2026-11-26) |
| 24 | Samaje Perine | RB | CIN | 0.2712 | Free agent |
| 25 | Jordan Addison *(thin window)* | WR | MIN | 0.2693 | Free agent |
| 26 | Jaylen Wright | RB | MIA | 0.2671 | Free agent |
| 27 | Josh Cameron | WR | JAX | 0.2669 | Free agent |
| 28 | Austin Ekeler | RB | WAS | 0.2659 | Free agent |
| 29 | Malik Washington | WR | MIA | 0.2636 | Free agent |
| 31 | Tre Harris | WR | LAC | 0.2632 | Free agent |
| 32 | Elijah Mitchell | RB | PHI | 0.2621 | Free agent |
| 34 | Darius Cooper *(starter back)* | WR | PHI | 0.2605 | Free agent |
| 35 | Bam Knight | RB | ARI | 0.2604 | Free agent |
| 36 | Corey Kiner | RB | NE | 0.2603 | Free agent |
| 37 | Kaleb Johnson | RB | GB | 0.2602 | Free agent |
| 41 | Mike Washington Jr. | RB | LV | 0.2575 | Waivers (2026-11-27) |
| 42 | Kimani Vidal | RB | LAC | 0.2574 | Free agent |
| 44 | DeMario Douglas | WR | NE | 0.2558 | Free agent |
| 45 | Mack Hollins | WR | NE | 0.2543 | Free agent |
| 46 | Ronnie Rivers | RB | LA | 0.2530 | Free agent |
| 49 | Devaughn Vele | WR | NO | 0.2485 | Free agent |
| 50 | Dylan Sampson | RB | CLE | 0.2476 | Free agent |
| 51 | Ty Johnson | RB | BUF | 0.2472 | Free agent |
| 52 | Makai Lemon | WR | PHI | 0.2472 | Free agent |
| 57 | Jauan Jennings *(thin window)* | WR | MIN | 0.2448 | Free agent |

_Starter back:_
- Tai Felton (#13): usage built while Jordan Addison missed weeks 10-11; Jordan Addison not back yet, available this week
- Myles Price (#23): usage built while Jauan Jennings missed weeks 9-10; Jauan Jennings back in week 11 at 78% of snaps (Myles Price 16%)
- Myles Price (#23): usage built while Jordan Addison missed weeks 10-11; Jordan Addison not back yet, available this week
- Darius Cooper (#34): usage built while DeVonta Smith missed weeks 8-9; DeVonta Smith back in week 11 at 81% of snaps (Darius Cooper 92%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Jordan Addison (#25): played 1 of MIN's last 3 games (missed weeks 10-11); the model's 3-game window is weeks 7-9
- Jauan Jennings (#57): played 1 of MIN's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 7-8, 11
