# Predictions: 2026 week 14

Model: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

Generated: 2026-12-13T17:14:39.581835+00:00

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
| 1 | Ashton Jeanty | RB | LV | 0.3550 |
| 2 | Audric Estimé | RB | NO | 0.3207 |
| 3 | Braelon Allen | RB | NYJ | 0.3166 |
| 4 | Saquon Barkley | RB | PHI | 0.3117 |
| 5 | Jameson Williams | WR | DET | 0.3063 |
| 6 | Mike Washington Jr. | RB | LV | 0.3041 |
| 7 | Chase Brown | RB | CIN | 0.2996 |
| 8 | Samaje Perine | RB | CIN | 0.2973 |
| 9 | Amon-Ra St. Brown | WR | DET | 0.2918 |
| 10 | Tank Bigsby *(thin window)* | RB | PHI | 0.2916 |
| 11 | Will Shipley | RB | PHI | 0.2879 |
| 12 | Matthew Golden | WR | GB | 0.2862 |
| 13 | Kaleb Johnson *(starter back)* | RB | GB | 0.2858 |
| 14 | Christian Watson | WR | GB | 0.2789 |
| 15 | Makai Lemon | WR | PHI | 0.2749 |
| 16 | Zay Flowers | WR | BAL | 0.2729 |
| 17 | Jacory Croskey-Merritt | RB | WAS | 0.2703 |
| 18 | DK Metcalf | WR | PIT | 0.2701 |
| 19 | Anthony Richardson | QB | IND | 0.2663 |
| 20 | Woody Marks | RB | HOU | 0.2662 |
| 21 | Drake London | WR | ATL | 0.2645 |
| 22 | Tre Harris | WR | LAC | 0.2642 |
| 23 | Deebo Samuel Sr. | WR | SF | 0.2632 |
| 24 | D'Andre Swift *(ESPN Out)* | RB | CHI | 0.2629 |
| 25 | Chris Rodriguez Jr. | RB | JAX | 0.2602 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Kaleb Johnson (#13): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Tank Bigsby (#10): played 0 of PHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 2-4

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Saquon Barkley (#4): Full (Neck)
- Will Shipley (#11): Full (Foot)
- **Matthew Golden (#12): Limited** (Ankle)
- **Christian Watson (#14): Limited** (Rib)
- Makai Lemon (#15): Full (Hip)

## Unofficial game status (display only)

_ESPN's or Yahoo's game status was more severe than the official NFL injury report (nflverse) when this was generated: ESPN from the run's roster-% snapshot, Yahoo from the run's own league read (free agents and waivers) or the morning's league roster snapshot (rostered players). The official report alone decides the Out/Doubtful pool rule. Display only: scores, ranks and the tracker's pool are unchanged._

- D'Andre Swift (#24): ESPN Out, Yahoo O; official report: Questionable (latest practice: Limited)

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
| 6 | Mike Washington Jr. | RB | LV | 0.3041 | Free agent |
| 10 | Tank Bigsby *(thin window)* | RB | PHI | 0.2916 | Free agent |
| 11 | Will Shipley | RB | PHI | 0.2879 | Free agent |
| 13 | Kaleb Johnson *(starter back)* | RB | GB | 0.2858 | Free agent |
| 15 | Makai Lemon | WR | PHI | 0.2749 | Free agent |
| 22 | Tre Harris | WR | LAC | 0.2642 | Free agent |
| 25 | Chris Rodriguez Jr. | RB | JAX | 0.2602 | Free agent |
| 28 | Germie Bernard *(starter back)* | WR | PIT | 0.2579 | Free agent |
| 31 | Darius Cooper | WR | PHI | 0.2576 | Free agent |
| 34 | Jerry Jeudy | WR | CLE | 0.2528 | Free agent |
| 39 | Chris Brooks | RB | GB | 0.2495 | Free agent |
| 44 | Josh Cameron | WR | JAX | 0.2484 | Free agent |
| 45 | Chris Bell | WR | MIA | 0.2484 | Free agent |
| 47 | Greg Dulcich | TE | MIA | 0.2464 | Free agent |
| 48 | Ted Hurst III | WR | TB | 0.2452 | Free agent |
| 51 | Jack Bech | WR | LV | 0.2440 | Free agent |
| 54 | Marvin Harrison Jr. | WR | HOU | 0.2408 | Free agent |
| 59 | Austin Ekeler | RB | WAS | 0.2373 | Free agent |
| 61 | Xavier Restrepo | WR | TEN | 0.2334 | Free agent |
| 65 | Omar Cooper Jr. *(starter back)* *(thin window)* | WR | NYJ | 0.2310 | Free agent |
| 66 | Mac Jones *(starter back)* | QB | SF | 0.2309 | Free agent |
| 67 | Jonathon Brooks *(thin window)* | RB | CAR | 0.2308 | Free agent |
| 70 | Pierre Strong *(starter back)* *(thin window)* | RB | GB | 0.2278 | Free agent |
| 71 | Savion Williams | WR | GB | 0.2276 | Free agent |
| 74 | Marcus Mariota *(starter back)* | QB | WAS | 0.2259 | Free agent |

_Starter back:_
- Kaleb Johnson (#13): usage built while MarShawn Lloyd missed week 13; MarShawn Lloyd not back yet, available this week
- Germie Bernard (#28): usage built while Michael Pittman missed week 11; Michael Pittman back in week 13 at 26% of snaps (Germie Bernard 72%)
- Omar Cooper Jr. (#65): usage built while Adonai Mitchell missed week 6; Adonai Mitchell back in week 12 at 65% of snaps (Omar Cooper Jr. did not play)
- Mac Jones (#66): usage built while Brock Purdy missed week 12; Brock Purdy back in week 13 at 100% of snaps (Mac Jones did not play)
- Pierre Strong (#70): usage built while Josh Jacobs missed week 6; Josh Jacobs back in week 13 at 65% of snaps (Pierre Strong did not play)
- Pierre Strong (#70): usage built while Chris Brooks missed weeks 6, 8-9; Chris Brooks back in week 13 at 25% of snaps (Pierre Strong did not play)
- Marcus Mariota (#74): usage built while Jayden Daniels missed week 4; Jayden Daniels back in week 13 at 17% of snaps (Marcus Mariota 83%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Tank Bigsby (#10): played 0 of PHI's last 3 games (missed weeks 11-13); the model's 3-game window is weeks 2-4
- Omar Cooper Jr. (#65): played 1 of NYJ's last 3 games (missed weeks 11-12); the model's 3-game window is weeks 6-7, 9
- Jonathon Brooks (#67): played 1 of CAR's last 3 games (missed weeks 11-12); the model's 3-game window is weeks 1-2, 13
- Pierre Strong (#70): played 0 of GB's last 3 games (missed weeks 10, 12-13); the model's 3-game window is weeks 6, 8-9
