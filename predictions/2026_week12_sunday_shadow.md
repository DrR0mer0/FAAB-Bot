# Predictions: 2026 week 12

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-11-29T15:00:35.626463+00:00

- Total eligible: 2212
- After position filter (QB/RB/WR/TE): 679
- Stable scored: 279 (277 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 52
- Long-term roster status overruled by Yahoo's current status (scored): 2
- Not on an NFL roster (released, retired or unsigned), not scored: 75
  - of them, per Yahoo (NA) while the weekly roster still says active: 3
- Out/Doubtful on the injury report, not ranked: 17
- Game-status designations (Out/Doubtful/Questionable) at generation time: 155 player(s) on 32 of the 32 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 182
- Team-changed suppressed: 33
- Mixed-team trailing window suppressed: 25
  - of the team-changed, on a new team per Yahoo that the weekly roster doesn't show yet: 1
- New-competitor suppressed: 16 (10 via production, 1 via draft, 5 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | David Montgomery *(thin window)* | RB | HOU | 0.3635 |
| 2 | Zach Charbonnet | RB | SEA | 0.3389 |
| 3 | Trey McBride | TE | ARI | 0.3387 |
| 4 | Tyler Allgeier | RB | ARI | 0.3325 |
| 5 | Ashton Jeanty | RB | LV | 0.3206 |
| 6 | Jordan Mason | RB | MIN | 0.3158 |
| 7 | Jakobi Meyers | WR | JAX | 0.3053 |
| 8 | Aaron Jones | RB | MIN | 0.2988 |
| 9 | Braelon Allen | RB | NYJ | 0.2984 |
| 10 | Tai Felton | WR | MIN | 0.2935 |
| 11 | Jacory Croskey-Merritt *(thin window)* | RB | WAS | 0.2880 |
| 12 | Chase Brown | RB | CIN | 0.2878 |
| 13 | Ladd McConkey *(thin window)* | WR | LAC | 0.2832 |
| 14 | Quinshon Judkins | RB | CLE | 0.2803 |
| 15 | KC Concepcion | WR | CLE | 0.2789 |
| 16 | Antonio Williams | WR | WAS | 0.2786 |
| 17 | Justice Hill | RB | BAL | 0.2774 |
| 18 | Justin Jefferson | WR | MIN | 0.2759 |
| 19 | Myles Price *(starter back)* | WR | MIN | 0.2741 |
| 20 | Samaje Perine | RB | CIN | 0.2712 |
| 21 | Jaylen Wright | RB | MIA | 0.2671 |
| 22 | Josh Cameron | WR | JAX | 0.2669 |
| 23 | Austin Ekeler | RB | WAS | 0.2659 |
| 24 | Malik Washington | WR | MIA | 0.2636 |
| 25 | Drake London | WR | ATL | 0.2632 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Myles Price (#19): usage built while Jauan Jennings missed weeks 9-10; Jauan Jennings back in week 11 at 78% of snaps (Myles Price 16%)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- David Montgomery (#1): played 1 of HOU's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- Jacory Croskey-Merritt (#11): played 1 of WAS's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- Ladd McConkey (#13): played 1 of LAC's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 6, 8, 11

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **David Montgomery (#1): Limited** (Not injury related - resting player)
- Jakobi Meyers (#7): Full (Ankle)
- Tai Felton (#10): Full (Hip)
- Myles Price (#19): Full (Knee)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- A.J. Brown (WR, NE): Out
- Bhayshul Tuten (RB, JAX): Out
- Brevin Jordan (TE, HOU): Out
- Brock Purdy (QB, SF): Out
- Drake Maye (QB, NE): Out
- Jahan Dotson (WR, ATL): Out
- Jordan Addison (WR, MIN): Out
- Jordan Watkins (WR, SF): Out
- Justin Herbert (QB, LAC): Out
- Juwan Johnson (TE, NO): Out
- Kayshon Boutte (WR, HOU): Out
- Keaton Mitchell (RB, LAC): Out
- Omar Cooper Jr. (WR, NYJ): Out
- Parker Washington (WR, JAX): Out
- Seth McGowan (RB, IND): Out
- Will Mallory (TE, IND): Out
- Zachariah Branch (WR, ATL): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-11-29 15:00 UTC (199 of the pool's 279 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 902 of the 970 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 10 | Tai Felton | WR | MIN | 0.2935 | Free agent |
| 19 | Myles Price *(starter back)* | WR | MIN | 0.2741 | Free agent |
| 21 | Jaylen Wright | RB | MIA | 0.2671 | Free agent |
| 23 | Austin Ekeler | RB | WAS | 0.2659 | Free agent |
| 24 | Malik Washington | WR | MIA | 0.2636 | Free agent |
| 26 | Tre Harris | WR | LAC | 0.2632 | Free agent |
| 27 | Bam Knight | RB | ARI | 0.2604 | Free agent |
| 28 | Corey Kiner | RB | NE | 0.2603 | Free agent |
| 31 | Mike Washington Jr. | RB | LV | 0.2575 | Free agent |
| 32 | Kimani Vidal | RB | LAC | 0.2574 | Free agent |
| 33 | DeMario Douglas | WR | NE | 0.2558 | Free agent |
| 34 | Mack Hollins | WR | NE | 0.2543 | Free agent |
| 36 | Devaughn Vele | WR | NO | 0.2485 | Free agent |
| 37 | Dylan Sampson | RB | CLE | 0.2476 | Free agent |
| 39 | Jauan Jennings *(thin window)* | WR | MIN | 0.2448 | Free agent |
| 41 | Jack Bech | WR | LV | 0.2429 | Free agent |
| 44 | Emari Demercado | RB | HOU | 0.2405 | Free agent |
| 45 | Efton Chism III *(starter back)* | WR | NE | 0.2394 | Free agent |
| 48 | Drew Lock | QB | SEA | 0.2365 | Free agent |
| 49 | Caleb Douglas | WR | MIA | 0.2363 | Free agent |
| 50 | Velus Jones Jr. *(starter back)* *(thin window)* | RB | SEA | 0.2333 | Free agent |
| 51 | Xavier Hutchinson | WR | HOU | 0.2333 | Free agent |
| 55 | Nick Mullens *(thin window)* | QB | JAX | 0.2305 | Free agent |
| 59 | Chimere Dike *(starter back)* | WR | TEN | 0.2244 | Free agent |
| 61 | Raheim Sanders *(thin window)* | RB | CLE | 0.2237 | Free agent |

_Starter back:_
- Myles Price (#19): usage built while Jauan Jennings missed weeks 9-10; Jauan Jennings back in week 11 at 78% of snaps (Myles Price 16%)
- Efton Chism III (#45): usage built while Mack Hollins missed week 8; Mack Hollins back in week 10 at 92% of snaps (Efton Chism III 14%)
- Velus Jones Jr. (#50): usage built while Zach Charbonnet missed weeks 5-7; Zach Charbonnet back in week 10 at 72% of snaps (Velus Jones Jr. did not play)
- Velus Jones Jr. (#50): usage built while Jadarian Price missed weeks 5-7; Jadarian Price back in week 10 at 28% of snaps (Velus Jones Jr. did not play)
- Chimere Dike (#59): usage built while Carnell Tate missed weeks 8, 10; Carnell Tate back in week 11 at 90% of snaps (Chimere Dike 78%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Jauan Jennings (#39): played 1 of MIN's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 7-8, 11
- Velus Jones Jr. (#50): played 0 of SEA's last 3 games (missed weeks 8-10); the model's 3-game window is weeks 5-7
- Nick Mullens (#55): played 0 of JAX's last 3 games (missed weeks 9-11); the model's 3-game window is 2025 weeks 15, 18 and week 1
- Raheim Sanders (#61): played 0 of CLE's last 3 games (missed weeks 8-10); the model's 3-game window is weeks 3-5
