# Predictions: 2026 week 15

Model: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

Generated: 2026-12-17T15:00:43.641523+00:00

- Total eligible: 2257
- After position filter (QB/RB/WR/TE): 694
- Stable scored: 445 (430 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 89
- Not on an NFL roster (released, retired or unsigned), not scored: 66
- Out/Doubtful on the injury report, not ranked: 1
- Game-status designations (Out/Doubtful/Questionable) at generation time: 10 player(s) on 2 of the 30 teams on this week's report (LAC, SF) -- a midweek run: most teams publish game statuses on Friday (practice report below)
- Already played as of this run (not re-scored, rank/score carried forward where available): 0
- Team-changed suppressed: 47
- Mixed-team trailing window suppressed: 32
- New-competitor suppressed: 14 (8 via production, 2 via draft, 4 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Jacory Croskey-Merritt | RB | WAS | 0.7712 |
| 2 | Josh Jacobs *(ESPN Questionable)* | RB | GB | 0.7659 |
| 3 | DK Metcalf | WR | PIT | 0.7486 |
| 4 | Ollie Gordon II *(ESPN Questionable)* | RB | MIA | 0.7402 |
| 5 | Kyle Monangai | RB | CHI | 0.7325 |
| 6 | Raheim Sanders | RB | CLE | 0.7309 |
| 7 | Cam Skattebo | RB | NYG | 0.7236 |
| 8 | Chase Brown | RB | CIN | 0.7226 |
| 9 | Garrett Wilson | WR | NYJ | 0.7207 |
| 10 | Josh Downs | WR | KC | 0.7066 |
| 11 | Quentin Johnston | WR | LAC | 0.7049 |
| 12 | Xavier Hutchinson *(ESPN Questionable)* | WR | HOU | 0.6955 |
| 13 | Kalif Raymond | WR | CHI | 0.6891 |
| 14 | Jaylen Wright *(starter back)* | RB | MIA | 0.6886 |
| 15 | Saquon Barkley | RB | PHI | 0.6876 |
| 16 | Jordan Mason | RB | MIN | 0.6863 |
| 17 | Chig Okonkwo | TE | WAS | 0.6807 |
| 18 | Ladd McConkey | WR | LAC | 0.6749 |
| 19 | Konata Mumpfield *(ESPN Questionable)* | WR | LA | 0.6748 |
| 20 | Mike Evans | WR | SF | 0.6734 |
| 21 | Braelon Allen | RB | NYJ | 0.6734 |
| 22 | Kaleb Johnson *(starter back)* | RB | GB | 0.6726 |
| 23 | Tre Harris | WR | LAC | 0.6703 |
| 24 | Stefon Diggs | WR | WAS | 0.6689 |
| 25 | Malachi Fields | WR | NYG | 0.6687 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Jaylen Wright (#14): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Kaleb Johnson (#22): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- **Josh Jacobs (#2): Limited** (Finger)
- **Ollie Gordon II (#4): DNP** (Ankle)
- **Xavier Hutchinson (#12): Limited** (Hip)
- **Konata Mumpfield (#19): Limited** (Chest)
- **Stefon Diggs (#24): DNP** (Not injury related - resting player)
- Malachi Fields (#25): Full (Quadricep)

## Unofficial game status (display only)

_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._

- Josh Jacobs (#2): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Ollie Gordon II (#4): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: DNP)
- Xavier Hutchinson (#12): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Konata Mumpfield (#19): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Kimani Vidal (RB, LAC): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-12-17 15:00 UTC (313 of the pool's 445 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 905 of the 972 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 6 | Raheim Sanders | RB | CLE | 0.7309 | Free agent |
| 11 | Quentin Johnston | WR | LAC | 0.7049 | Free agent |
| 12 | Xavier Hutchinson *(ESPN Questionable)* | WR | HOU | 0.6955 | Free agent |
| 14 | Jaylen Wright *(starter back)* | RB | MIA | 0.6886 | Free agent |
| 17 | Chig Okonkwo | TE | WAS | 0.6807 | Free agent |
| 22 | Kaleb Johnson *(starter back)* | RB | GB | 0.6726 | Free agent |
| 23 | Tre Harris | WR | LAC | 0.6703 | Free agent |
| 27 | Josh Cameron *(starter back)* | WR | JAX | 0.6630 | Free agent |
| 29 | Chris Bell | WR | MIA | 0.6595 | Free agent |
| 30 | Tre Tucker | WR | LV | 0.6583 | Free agent |
| 34 | Mike Washington Jr. | RB | LV | 0.6528 | Free agent |
| 35 | Bo Nix | QB | DEN | 0.6518 | Free agent |
| 37 | Courtland Sutton | WR | DEN | 0.6482 | Free agent |
| 38 | Xavier Restrepo | WR | TEN | 0.6474 | Free agent |
| 42 | Tommy Tremble | TE | CAR | 0.6454 | Free agent |
| 43 | Mack Hollins | WR | NE | 0.6450 | Free agent |
| 44 | Michael Mayer | TE | LV | 0.6422 | Free agent |
| 45 | DeMario Douglas | WR | NE | 0.6417 | Free agent |
| 46 | Marvin Harrison Jr. | WR | HOU | 0.6406 | Free agent |
| 48 | Bam Knight *(ESPN Questionable)* | RB | ARI | 0.6397 | Free agent |
| 50 | Ted Hurst III *(starter back)* | WR | TB | 0.6381 | Free agent |
| 54 | Omar Cooper Jr. *(thin window)* | WR | NYJ | 0.6338 | Free agent |
| 62 | Jerry Jeudy | WR | CLE | 0.6293 | Free agent |
| 69 | Mac Jones *(starter back)* *(thin window)* | QB | SF | 0.6222 | Free agent |
| 71 | Antonio Williams *(thin window)* *(ESPN Questionable)* | WR | WAS | 0.6213 | Free agent |

_Starter back:_
- Jaylen Wright (#14): usage built while Ollie Gordon II missed week 14; Ollie Gordon II not back yet, available this week
- Kaleb Johnson (#22): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Josh Cameron (#27): usage built while Parker Washington missed weeks 12-14; Parker Washington not back yet, available this week
- Ted Hurst III (#50): usage built while Chris Godwin Jr. missed week 14; Chris Godwin Jr. not back yet, available this week
- Mac Jones (#69): usage built while Brock Purdy missed week 12; Brock Purdy back in week 14 at 100% of snaps (Mac Jones did not play)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Omar Cooper Jr. (#54): played 1 of NYJ's last 3 games (missed weeks 11-12); the model's 3-game window is weeks 7, 9, 14
- Mac Jones (#69): played 1 of SF's last 3 games (missed weeks 13-14); the model's 3-game window is weeks 9, 11-12
- Antonio Williams (#71): played 1 of WAS's last 3 games (missed weeks 13-14); the model's 3-game window is weeks 10-12

_Unofficial game status (ESPN or Yahoo more severe than the official report; see the main report's section):_
- Xavier Hutchinson (#12): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Bam Knight (#48): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
- Antonio Williams (#71): ESPN Questionable, Yahoo Q; official report: no game status yet (latest practice: Limited)
