# Predictions: 2026 week 12

Model: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

Generated: 2026-11-29T15:00:35.590183+00:00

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
| 1 | Zach Charbonnet | RB | SEA | 0.7664 |
| 2 | David Montgomery *(thin window)* | RB | HOU | 0.7513 |
| 3 | Ashton Jeanty | RB | LV | 0.7378 |
| 4 | Jordan Mason | RB | MIN | 0.7242 |
| 5 | Quinshon Judkins | RB | CLE | 0.7059 |
| 6 | Braelon Allen | RB | NYJ | 0.6996 |
| 7 | Aaron Jones | RB | MIN | 0.6931 |
| 8 | Jakobi Meyers | WR | JAX | 0.6925 |
| 9 | Tyler Allgeier | RB | ARI | 0.6912 |
| 10 | Shedeur Sanders *(starter back)* | QB | CLE | 0.6908 |
| 11 | Caleb Douglas | WR | MIA | 0.6895 |
| 12 | Derrick Henry | RB | BAL | 0.6885 |
| 13 | Tai Felton | WR | MIN | 0.6884 |
| 14 | Ladd McConkey *(thin window)* | WR | LAC | 0.6877 |
| 15 | Tre Harris | WR | LAC | 0.6852 |
| 16 | Jack Bech | WR | LV | 0.6824 |
| 17 | Samaje Perine | RB | CIN | 0.6811 |
| 18 | Drake London | WR | ATL | 0.6801 |
| 19 | Jacory Croskey-Merritt *(thin window)* | RB | WAS | 0.6720 |
| 20 | Mike Washington Jr. | RB | LV | 0.6668 |
| 21 | Emeka Egbuka | WR | TB | 0.6621 |
| 22 | DeMario Douglas | WR | NE | 0.6579 |
| 23 | Tetairoa McMillan | WR | CAR | 0.6537 |
| 24 | Rashod Bateman | WR | BAL | 0.6536 |
| 25 | Omarion Hampton | RB | LAC | 0.6534 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Shedeur Sanders (#10): usage built while Deshaun Watson missed week 9; Deshaun Watson back in week 10 at 100% of snaps (Shedeur Sanders did not play)

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- David Montgomery (#2): played 1 of HOU's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11
- Ladd McConkey (#14): played 1 of LAC's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 6, 8, 11
- Jacory Croskey-Merritt (#19): played 1 of WAS's last 3 games (missed weeks 9-10); the model's 3-game window is weeks 4-5, 11

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **David Montgomery (#2): Limited** (Not injury related - resting player)
- Jakobi Meyers (#8): Full (Ankle)
- Derrick Henry (#12): Full (Concussion)
- Tai Felton (#13): Full (Hip)
- **Tetairoa McMillan (#23): Limited** (Foot)
- Rashod Bateman (#24): Full (Groin)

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
| 10 | Shedeur Sanders *(starter back)* | QB | CLE | 0.6908 | Free agent |
| 11 | Caleb Douglas | WR | MIA | 0.6895 | Free agent |
| 13 | Tai Felton | WR | MIN | 0.6884 | Free agent |
| 15 | Tre Harris | WR | LAC | 0.6852 | Free agent |
| 16 | Jack Bech | WR | LV | 0.6824 | Free agent |
| 20 | Mike Washington Jr. | RB | LV | 0.6668 | Free agent |
| 22 | DeMario Douglas | WR | NE | 0.6579 | Free agent |
| 24 | Rashod Bateman | WR | BAL | 0.6536 | Free agent |
| 27 | Malik Washington | WR | MIA | 0.6433 | Free agent |
| 36 | Calvin Ridley *(starter back)* | WR | TEN | 0.6306 | Free agent |
| 38 | Drew Lock | QB | SEA | 0.6286 | Free agent |
| 39 | Ted Hurst III *(starter back)* | WR | TB | 0.6272 | Free agent |
| 40 | Mack Hollins | WR | NE | 0.6262 | Free agent |
| 43 | David Njoku | TE | LAC | 0.6226 | Free agent |
| 44 | Tommy DeVito | QB | NE | 0.6220 | Free agent |
| 45 | Xavier Hutchinson | WR | HOU | 0.6213 | Free agent |
| 46 | Anthony Richardson *(thin window)* | QB | IND | 0.6208 | Free agent |
| 48 | Nick Mullens *(thin window)* | QB | JAX | 0.6205 | Free agent |
| 50 | Davis Mills *(thin window)* | QB | HOU | 0.6200 | Free agent |
| 54 | Kimani Vidal | RB | LAC | 0.6154 | Free agent |
| 55 | Bam Knight | RB | ARI | 0.6142 | Free agent |
| 56 | Carson Wentz | QB | MIN | 0.6142 | Free agent |
| 60 | Malachi Fields | WR | NYG | 0.6066 | Free agent |
| 61 | Simi Fehoko | WR | ARI | 0.6061 | Free agent |
| 62 | Devaughn Vele | WR | NO | 0.6058 | Free agent |

_Starter back:_
- Shedeur Sanders (#10): usage built while Deshaun Watson missed week 9; Deshaun Watson back in week 10 at 100% of snaps (Shedeur Sanders did not play)
- Calvin Ridley (#36): usage built while Carnell Tate missed week 8; Carnell Tate back in week 11 at 90% of snaps (Calvin Ridley 38%)
- Ted Hurst III (#39): usage built while Emeka Egbuka missed week 8; Emeka Egbuka back in week 11 at 71% of snaps (Ted Hurst III 64%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Anthony Richardson (#46): played 1 of IND's last 3 games (missed weeks 9-10); the model's 3-game window is 2025 week 5 and weeks 8, 11
- Nick Mullens (#48): played 0 of JAX's last 3 games (missed weeks 9-11); the model's 3-game window is 2025 weeks 15, 18 and week 1
- Davis Mills (#50): played 1 of HOU's last 3 games (missed weeks 10-11); the model's 3-game window is 2025 weeks 12, 18 and week 9
