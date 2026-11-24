# Verification: 2026 week 11

- Week base rate, QB/RB/WR/TE (shared by production and shadow): 40/286 eligible players spiked (0.1399)
- Week base rate, all positions (kept for continuity; pooled lift is measured against the QB/RB/WR/TE rate above): 40/862 (0.0464)
- Cumulative PRODUCTION across 11 verified week(s): P@10 21/110 = 0.1909, P@25 51/275 = 0.1855
- Cumulative head-to-head (precision@10, 9 week(s) with both): production 20/90 = 0.2222, shadow 25/90 = 0.2778
- Cumulative with the v3 candidate (precision@10, 1 week(s) with a candidate file): production 3/10 = 0.3000, shadow 3/10 = 0.3000, candidate 2/10 = 0.2000

## PRODUCTION: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 6/25 = 0.2400  (1.7x QB/RB/WR/TE base rate)
- Of the top 25: 6 actually spiked
- DNP: 1, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 2/10 | 0.2000 | 0.2000 | 1.0x |
| RB | 2/10 | 0.2000 | 0.1200 | 1.7x |
| WR | 3/10 | 0.3000 | 0.1724 | 1.7x |
| TE | 1/10 | 0.1000 | 0.0769 | 1.3x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Jonah Coleman | RB | DEN | 0.7854 | 32.9 | 14.37 | 21.55 | ✓ |
| 2 | Omarion Hampton | RB | LAC | 0.7851 | 9.8 | 8.90 | 13.35 | ✗ |
| 3 | Derrick Henry | RB | BAL | 0.7530 | 17.1 | 11.69 | 17.54 | ✗ |
| 4 | Emmett Johnson | RB | KC | 0.7360 | 22.3 | 21.43 | 32.15 | ✗ |
| 5 | Zay Flowers | WR | BAL | 0.7245 | 12.4 | 4.07 | 10.00 | ✓ |
| 6 | Adonai Mitchell | WR | NYJ | 0.7138 | 4.0 | 10.37 | 15.55 | ✗ |
| 7 | Jonathan Taylor | RB | IND | 0.7043 | 4.7 | 7.63 | 11.45 | ✗ |
| 8 | Mike Washington Jr. | RB | LV | 0.7035 | 4.2 | 3.73 | 10.00 | ✗ |
| 9 | Garrett Wilson | WR | NYJ | 0.6919 | 5.4 | 9.00 | 13.50 | ✗ |
| 10 | Breece Hall | RB | NYJ | 0.6817 | 17.5 | 10.00 | 15.00 | ✓ |
| 11 | Parker Washington | WR | JAX | 0.6786 | 14.3 | 13.63 | 20.45 | ✗ |
| 12 | Tyler Allgeier | RB | ARI | 0.6777 | 2.3 | 13.53 | 20.30 | ✗ |
| 13 | Carnell Tate | WR | TEN | 0.6766 | 12.8 | 8.17 | 12.25 | ✓ |
| 14 | Saquon Barkley | RB | PHI | 0.6737 | 13.5 | 11.40 | 17.10 | ✗ |
| 15 | Elic Ayomanor | WR | TEN | 0.6727 | 4.2 | 7.07 | 10.60 | ✗ |
| 16 | Tetairoa McMillan | WR | CAR | 0.6676 | 16.1 | 9.13 | 13.70 | ✓ |
| 17 | Jaylen Waddle | WR | DEN | 0.6664 | 7.6 | 6.97 | 10.45 | ✗ |
| 18 | Stefon Diggs | WR | WAS | 0.6587 | 6.5 | 11.73 | 17.60 | ✗ |
| 19 | Darius Cooper | WR | PHI | 0.6574 | 7.9 | 2.87 | 10.00 | ✗ |
| 20 | Jakobi Meyers | WR | JAX | 0.6570 | 10.5 | 5.60 | 10.00 | ✓ |
| 21 | Tre Harris | WR | LAC | 0.6559 | 3.8 | 5.93 | 10.00 | ✗ |
| 22 | Braelon Allen | RB | NYJ | 0.6556 | 8.9 | 10.60 | 15.90 | ✗ |
| 23 | Rachaad White | RB | WAS | 0.6556 | 0.0 | 8.87 | 13.30 | ✗ |
| 24 | Dontayvion Wicks | WR | PHI | 0.6542 | -- | 5.17 | 10.00 | DNP |
| 25 | Courtland Sutton | WR | DEN | 0.6535 | 0.0 | 8.77 | 13.15 | ✗ |

## SHADOW: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 6/25 = 0.2400  (1.7x QB/RB/WR/TE base rate)
- Of the top 25: 6 actually spiked
- DNP: 1, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 3/10 | 0.3000 | 0.2000 | 1.5x |
| RB | 2/10 | 0.2000 | 0.1200 | 1.7x |
| WR | 2/10 | 0.2000 | 0.1724 | 1.2x |
| TE | 2/10 | 0.2000 | 0.0769 | 2.6x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Emmett Johnson | RB | KC | 0.3819 | 22.3 | 21.43 | 32.15 | ✗ |
| 2 | Omarion Hampton | RB | LAC | 0.3449 | 9.8 | 8.90 | 13.35 | ✗ |
| 3 | Jonah Coleman | RB | DEN | 0.3368 | 32.9 | 14.37 | 21.55 | ✓ |
| 4 | Tyler Allgeier | RB | ARI | 0.3171 | 2.3 | 13.53 | 20.30 | ✗ |
| 5 | Carnell Tate | WR | TEN | 0.3148 | 12.8 | 8.17 | 12.25 | ✓ |
| 6 | Saquon Barkley | RB | PHI | 0.3142 | 13.5 | 11.40 | 17.10 | ✗ |
| 7 | Ashton Jeanty | RB | LV | 0.2993 | 25.4 | 7.23 | 10.85 | ✓ |
| 8 | Ryan Flournoy | WR | DAL | 0.2968 | 1.6 | 11.33 | 17.00 | ✗ |
| 9 | Austin Ekeler | RB | WAS | 0.2945 | 5.4 | 5.07 | 10.00 | ✗ |
| 10 | Rachaad White | RB | WAS | 0.2928 | 0.0 | 8.87 | 13.30 | ✗ |
| 11 | Justin Jefferson | WR | MIN | 0.2892 | 10.2 | 10.33 | 15.50 | ✗ |
| 12 | Derrick Henry | RB | BAL | 0.2824 | 17.1 | 11.69 | 17.54 | ✗ |
| 13 | Kaelon Black | RB | SF | 0.2818 | 2.0 | 10.33 | 15.50 | ✗ |
| 14 | Travis Etienne | RB | NO | 0.2814 | 7.6 | 5.67 | 10.00 | ✗ |
| 15 | Justice Hill | RB | BAL | 0.2809 | 15.6 | 9.50 | 14.25 | ✓ |
| 16 | Jonathan Taylor | RB | IND | 0.2785 | 4.7 | 7.63 | 11.45 | ✗ |
| 17 | Courtland Sutton | WR | DEN | 0.2733 | 0.0 | 8.77 | 13.15 | ✗ |
| 18 | David Montgomery | RB | HOU | 0.2728 | 13.9 | 3.73 | 10.00 | ✓ |
| 19 | Jordan Mason | RB | MIN | 0.2715 | 4.2 | 4.37 | 10.00 | ✗ |
| 20 | Elic Ayomanor | WR | TEN | 0.2696 | 4.2 | 7.07 | 10.60 | ✗ |
| 21 | Zay Flowers | WR | BAL | 0.2678 | 12.4 | 4.07 | 10.00 | ✓ |
| 22 | Malik Washington | WR | MIA | 0.2651 | 5.6 | 9.15 | 13.73 | ✗ |
| 23 | Pat Bryant | WR | DEN | 0.2648 | 4.7 | 10.40 | 15.60 | ✗ |
| 24 | Garrett Wilson | WR | NYJ | 0.2637 | 5.4 | 9.00 | 13.50 | ✗ |
| 25 | Elijah Mitchell | RB | PHI | 0.2630 | -- | 4.90 | 10.00 | DNP |

## CANDIDATE: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

- Precision@10 (pooled): 2/10 = 0.2000  (1.4x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 5/25 = 0.2000  (1.4x QB/RB/WR/TE base rate)
- Of the top 25: 5 actually spiked
- DNP: 3, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 0/10 | 0.0000 | 0.2000 | n/a |
| RB | 2/10 | 0.2000 | 0.1200 | 1.7x |
| WR | 3/10 | 0.3000 | 0.1724 | 1.7x |
| TE | 1/10 | 0.1000 | 0.0769 | 1.3x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Omarion Hampton | RB | LAC | 0.9228 | 9.8 | 8.90 | 13.35 | ✗ |
| 2 | Jonah Coleman | RB | DEN | 0.9211 | 32.9 | 14.37 | 21.55 | ✓ |
| 3 | Emmett Johnson | RB | KC | 0.9010 | 22.3 | 21.43 | 32.15 | ✗ |
| 4 | Zay Flowers | WR | BAL | 0.8979 | 12.4 | 4.07 | 10.00 | ✓ |
| 5 | Adonai Mitchell | WR | NYJ | 0.8885 | 4.0 | 10.37 | 15.55 | ✗ |
| 6 | Derrick Henry | RB | BAL | 0.8860 | 17.1 | 11.69 | 17.54 | ✗ |
| 7 | Jonathan Taylor | RB | IND | 0.8799 | 4.7 | 7.63 | 11.45 | ✗ |
| 8 | Tyler Allgeier | RB | ARI | 0.8729 | 2.3 | 13.53 | 20.30 | ✗ |
| 9 | Mike Washington Jr. | RB | LV | 0.8729 | 4.2 | 3.73 | 10.00 | ✗ |
| 10 | Parker Washington | WR | JAX | 0.8717 | 14.3 | 13.63 | 20.45 | ✗ |
| 11 | Elic Ayomanor | WR | TEN | 0.8698 | 4.2 | 7.07 | 10.60 | ✗ |
| 12 | Jordan Mason | RB | MIN | 0.8686 | 4.2 | 4.37 | 10.00 | ✗ |
| 13 | Carnell Tate | WR | TEN | 0.8675 | 12.8 | 8.17 | 12.25 | ✓ |
| 14 | Saquon Barkley | RB | PHI | 0.8653 | 13.5 | 11.40 | 17.10 | ✗ |
| 15 | Breece Hall | RB | NYJ | 0.8652 | 17.5 | 10.00 | 15.00 | ✓ |
| 16 | Jaylen Waddle | WR | DEN | 0.8649 | 7.6 | 6.97 | 10.45 | ✗ |
| 17 | Davis Mills | QB | HOU | 0.8648 | -- | 5.75 | 10.00 | DNP |
| 18 | Kenny Pickett | QB | CAR | 0.8644 | -- | 1.79 | 10.00 | DNP |
| 19 | Tre Harris | WR | LAC | 0.8636 | 3.8 | 5.93 | 10.00 | ✗ |
| 20 | Garrett Wilson | WR | NYJ | 0.8617 | 5.4 | 9.00 | 13.50 | ✗ |
| 21 | Tyler Warren | TE | IND | 0.8611 | 2.7 | 3.87 | 10.00 | ✗ |
| 22 | Nico Collins | WR | HOU | 0.8584 | 13.3 | 11.67 | 17.50 | ✗ |
| 23 | Tetairoa McMillan | WR | CAR | 0.8580 | 16.1 | 9.13 | 13.70 | ✓ |
| 24 | Tyjae Spears | RB | TEN | 0.8566 | -- | 3.30 | 10.00 | DNP |
| 25 | Courtland Sutton | WR | DEN | 0.8564 | 0.0 | 8.77 | 13.15 | ✗ |
