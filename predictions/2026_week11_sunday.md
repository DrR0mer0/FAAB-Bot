# Predictions: 2026 week 11

Model: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

Generated: 2026-11-22T15:00:41.393324+00:00

- Total eligible: 2192
- After position filter (QB/RB/WR/TE): 673
- Stable scored: 297 (293 released from offseason suppression this week)
- Unavailable (reserve/PUP/NFI/suspended) suppressed: 56
- Long-term roster status overruled by Yahoo's current status (scored): 2
- No game this week (bye), not scored: 121
- Not on an NFL roster (released, retired or unsigned), not scored: 60
  - of them, per Yahoo (NA) while the weekly roster still says active: 1
- Out/Doubtful on the injury report, not ranked: 9
- Game-status designations (Out/Doubtful/Questionable) at generation time: 143 player(s) on 25 of the 26 teams on this week's report -- the week's game statuses were out
- Already played as of this run (not re-scored, rank/score carried forward where available): 41
- Team-changed suppressed: 32
- Mixed-team trailing window suppressed: 40
- New-competitor suppressed: 17 (10 via production, 1 via draft, 6 via both)

| Rank | Name | Pos | Team | Score |
|---:|---|---|---|---:|
| 1 | Jonah Coleman | RB | DEN | 0.7854 |
| 2 | Omarion Hampton | RB | LAC | 0.7851 |
| 3 | Derrick Henry | RB | BAL | 0.7530 |
| 4 | Emmett Johnson | RB | KC | 0.7360 |
| 5 | Zay Flowers | WR | BAL | 0.7245 |
| 6 | Adonai Mitchell *(starter back)* | WR | NYJ | 0.7138 |
| 7 | Mike Washington Jr. | RB | LV | 0.7035 |
| 8 | Garrett Wilson | WR | NYJ | 0.6919 |
| 9 | Breece Hall | RB | NYJ | 0.6817 |
| 10 | Parker Washington | WR | JAX | 0.6786 |
| 11 | Tyler Allgeier | RB | ARI | 0.6777 |
| 12 | Carnell Tate *(thin window)* | WR | TEN | 0.6766 |
| 13 | Saquon Barkley | RB | PHI | 0.6737 |
| 14 | Elic Ayomanor | WR | TEN | 0.6727 |
| 15 | Tetairoa McMillan | WR | CAR | 0.6676 |
| 16 | Jaylen Waddle | WR | DEN | 0.6664 |
| 17 | Stefon Diggs | WR | WAS | 0.6587 |
| 18 | Darius Cooper *(starter back)* | WR | PHI | 0.6574 |
| 19 | Jakobi Meyers | WR | JAX | 0.6570 |
| 20 | Tre Harris | WR | LAC | 0.6559 |
| 21 | Braelon Allen | RB | NYJ | 0.6556 |
| 22 | Rachaad White | RB | WAS | 0.6556 |
| 23 | Courtland Sutton | WR | DEN | 0.6535 |
| 24 | Jordan Mason | RB | MIN | 0.6523 |
| 25 | Austin Ekeler | RB | WAS | 0.6515 |

## Starter back (display only)

_A same-position teammate who out-snapped him before his trailing window missed game(s) in it and is available this week (model/starter_back.py). A game he sat out himself counts as 0% only if he was on the team's practice squad, a healthy inactive or a healthy backup that week. It informs, it doesn't decide: scores, ranks and the tracker's pool are unchanged._

- Adonai Mitchell (#6): usage built while Garrett Wilson missed week 9; Garrett Wilson back in week 10 at 94% of snaps (Adonai Mitchell 87%)
- Darius Cooper (#18): usage built while DeVonta Smith missed weeks 7-9; DeVonta Smith not back yet, available this week

## Thin window (display only)

_He played fewer than 2 of his team's last 3 games, so the 3 games his score is built on reach further back (model/thin_window.py). Display only: scores and ranks are unchanged._

- Carnell Tate (#12): played 1 of TEN's last 3 games (missed weeks 8, 10); the model's 3-game window is weeks 5-7

## Practice report (display only)

_Latest practice participation on the NFL injury report (nflverse) when this was generated, for ranked players with no game status yet. **DNP** (did not participate) and **Limited** are highlighted. Display only: scores and ranks are unchanged._

- Saquon Barkley (#13): Full (Hamstring)
- Jaylen Waddle (#16): Full (Concussion)
- **Stefon Diggs (#17): DNP** (Not injury related - resting player)
- **Jakobi Meyers (#19): Limited** (Ankle)
- Courtland Sutton (#23): Full (Not injury related - resting player)

## Out/Doubtful (not ranked)

_Designated on the NFL injury report (nflverse) when this was generated; Questionable players are ranked as usual._

- Dalton Kincaid (TE, BUF): Doubtful
- Dontayvion Wicks (WR, PHI): Out
- Isaiah Williams (WR, NYJ): Out
- Jake Ferguson (TE, DAL): Out
- Jonathan Mingo (WR, DAL): Out
- Jordan Addison (WR, MIN): Out
- Kenneth Walker III (RB, KC): Out
- Kyler Murray (QB, MIN): Out
- Omar Cooper Jr. (WR, NYJ): Out

## Available in my league

The 25 highest-ranked players of this run's pool who were free agents or on waivers in my Yahoo league at 2026-11-22 15:00 UTC (198 of the pool's 297 were). Rank and score are this model's, as in the table above; a waiver date is when Yahoo processes claims on that player. Display only -- scores, ranks and the tracker's pool are unchanged. 902 of the 970 players Yahoo lists as available could be matched to a player id; one that couldn't be cannot appear here.

| Rank | Name | Pos | Team | Score | Status |
|---:|---|---|---|---:|---|
| 18 | Darius Cooper *(starter back)* | WR | PHI | 0.6574 | Free agent |
| 20 | Tre Harris | WR | LAC | 0.6559 | Free agent |
| 21 | Braelon Allen | RB | NYJ | 0.6556 | Free agent |
| 22 | Rachaad White | RB | WAS | 0.6556 | Waivers (2026-11-23) |
| 26 | Xavier Worthy | WR | KC | 0.6514 | Free agent |
| 27 | Antonio Williams | WR | WAS | 0.6486 | Free agent |
| 30 | Tyjae Spears *(thin window)* | RB | TEN | 0.6383 | Free agent |
| 31 | Tyson Bagent *(starter back)* *(thin window)* | QB | CHI | 0.6376 | Free agent |
| 32 | Germie Bernard | WR | PIT | 0.6371 | Free agent |
| 35 | Malachi Fields | WR | NYG | 0.6305 | Free agent |
| 36 | Justin Herbert | QB | LAC | 0.6292 | Free agent |
| 39 | Caleb Douglas | WR | MIA | 0.6241 | Free agent |
| 40 | Malik Washington | WR | MIA | 0.6235 | Waivers (2026-11-23) |
| 41 | Tanner McKee | QB | PHI | 0.6206 | Free agent |
| 42 | Kenny Pickett *(thin window)* | QB | CAR | 0.6201 | Free agent |
| 43 | J.J. McCarthy | QB | NYG | 0.6159 | Free agent |
| 46 | Kyle Allen | QB | BUF | 0.6149 | Free agent |
| 47 | Mac Jones *(thin window)* | QB | SF | 0.6140 | Free agent |
| 52 | Cam Ward | QB | TEN | 0.6091 | Free agent |
| 53 | Darnell Mooney | WR | NYG | 0.6088 | Free agent |
| 54 | Marcus Mariota *(starter back)* *(thin window)* | QB | WAS | 0.6073 | Free agent |
| 56 | Treylon Burks | WR | WAS | 0.6069 | Free agent |
| 58 | Kimani Vidal | RB | LAC | 0.6045 | Free agent |
| 59 | Jalen Nailor | WR | LV | 0.6029 | Free agent |
| 60 | Jordan Watkins *(starter back)* | WR | SF | 0.6027 | Free agent |

_Starter back:_
- Darius Cooper (#18): usage built while DeVonta Smith missed weeks 7-9; DeVonta Smith not back yet, available this week
- Tyson Bagent (#31): usage built while Caleb Williams missed weeks 4-5; Caleb Williams back in week 9 at 100% of snaps (Tyson Bagent did not play)
- Marcus Mariota (#54): usage built while Jayden Daniels missed weeks 3-4; Jayden Daniels back in week 10 at 100% of snaps (Marcus Mariota did not play)
- Jordan Watkins (#60): usage built while Demarcus Robinson missed week 7; Demarcus Robinson back in week 10 at 32% of snaps (Jordan Watkins 68%)

_Thin window (he missed most of his team's recent games, so the games his score is built on reach further back; see the main report's section):_
- Tyjae Spears (#30): played 1 of TEN's last 3 games (missed weeks 7-8); the model's 3-game window is weeks 5-6, 10
- Tyson Bagent (#31): played 0 of CHI's last 3 games (missed weeks 7-9); the model's 3-game window is weeks 2, 4-5
- Kenny Pickett (#42): played 0 of CAR's last 3 games (missed weeks 8-10); the model's 3-game window is weeks 1-2, 7
- Mac Jones (#47): played 1 of SF's last 3 games (missed weeks 7, 10); the model's 3-game window is 2025 week 16 and weeks 2, 9
- Marcus Mariota (#54): played 0 of WAS's last 3 games (missed weeks 8-10); the model's 3-game window is weeks 2-4
