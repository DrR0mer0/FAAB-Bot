# Verification: 2026 week 14

- Week base rate, QB/RB/WR/TE (shared by production and shadow): 48/338 eligible players spiked (0.1420)
- Week base rate, all positions (kept for continuity; pooled lift is measured against the QB/RB/WR/TE rate above): 48/1010 (0.0475)
- Cumulative PRODUCTION across 14 verified week(s): P@10 28/140 = 0.2000, P@25 63/350 = 0.1800
- Cumulative head-to-head (precision@10, 12 week(s) with both): production 27/120 = 0.2250, shadow 34/120 = 0.2833
- Cumulative with the v3 candidate (precision@10, 4 week(s) with a candidate file): production 10/40 = 0.2500, shadow 12/40 = 0.3000, candidate 11/40 = 0.2750

## PRODUCTION: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

- Precision@10 (pooled): 2/10 = 0.2000  (1.4x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 2/25 = 0.0800  (0.6x QB/RB/WR/TE base rate)
- Of the top 25: 2 actually spiked
- DNP: 3, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 4/10 | 0.4000 | 0.3824 | 1.0x |
| RB | 0/10 | 0.0000 | 0.1222 | n/a |
| WR | 2/10 | 0.2000 | 0.1298 | 1.5x |
| TE | 2/10 | 0.2000 | 0.0843 | 2.4x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Ashton Jeanty | RB | LV | 0.7819 | 10.5 | 15.37 | 23.05 | ✗ |
| 2 | Ollie Gordon II | RB | MIA | 0.7460 | -- | 9.03 | 13.55 | DNP |
| 3 | Audric Estimé | RB | NO | 0.7311 | 0.8 | 4.77 | 10.00 | ✗ |
| 4 | Ladd McConkey | WR | LAC | 0.7307 | 15.0 | 12.40 | 18.60 | ✗ |
| 5 | Saquon Barkley | RB | PHI | 0.7169 | 5.6 | 12.50 | 18.75 | ✗ |
| 6 | Braelon Allen | RB | NYJ | 0.7166 | 7.8 | 7.30 | 10.95 | ✗ |
| 7 | DK Metcalf | WR | PIT | 0.7130 | 10.6 | 6.57 | 10.00 | ✓ |
| 8 | Caleb Douglas | WR | MIA | 0.6934 | 10.9 | 6.47 | 10.00 | ✓ |
| 9 | DeMario Douglas | WR | NE | 0.6891 | 6.6 | 4.67 | 10.00 | ✗ |
| 10 | Jalen Coker | WR | CAR | 0.6822 | 13.0 | 11.13 | 16.70 | ✗ |
| 11 | Breece Hall | RB | NYJ | 0.6781 | 7.1 | 10.87 | 16.30 | ✗ |
| 12 | Samaje Perine | RB | CIN | 0.6765 | 2.6 | 7.93 | 11.90 | ✗ |
| 13 | Rhamondre Stevenson | RB | NE | 0.6756 | 5.5 | 18.20 | 27.30 | ✗ |
| 14 | Will Shipley | RB | PHI | 0.6743 | 0.0 | 2.87 | 10.00 | ✗ |
| 15 | Makai Lemon | WR | PHI | 0.6731 | 6.7 | 6.00 | 10.00 | ✗ |
| 16 | Jordan Mason | RB | MIN | 0.6729 | 10.5 | 9.57 | 14.35 | ✗ |
| 17 | Konata Mumpfield | WR | LA | 0.6704 | 7.2 | 7.77 | 11.65 | ✗ |
| 18 | Mike Washington Jr. | RB | LV | 0.6653 | 5.8 | 3.10 | 10.00 | ✗ |
| 19 | Aaron Jones | RB | MIN | 0.6652 | 8.2 | 13.03 | 19.55 | ✗ |
| 20 | Kimani Vidal | RB | LAC | 0.6652 | -- | 4.73 | 10.00 | DNP |
| 21 | Jacory Croskey-Merritt | RB | WAS | 0.6614 | 13.9 | 13.60 | 20.40 | ✗ |
| 22 | Christian Watson | WR | GB | 0.6614 | 13.8 | 12.67 | 19.00 | ✗ |
| 23 | Quinshon Judkins | RB | CLE | 0.6606 | -- | 10.53 | 15.80 | DNP |
| 24 | Jordan Addison | WR | MIN | 0.6594 | 8.0 | 5.33 | 10.00 | ✗ |
| 25 | Jack Bech | WR | LV | 0.6589 | 6.4 | 7.20 | 10.80 | ✗ |

## SHADOW: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

- Precision@10 (pooled): 2/10 = 0.2000  (1.4x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 5/25 = 0.2000  (1.4x QB/RB/WR/TE base rate)
- Of the top 25: 5 actually spiked
- DNP: 5, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 2/10 | 0.2000 | 0.3824 | 0.5x |
| RB | 1/10 | 0.1000 | 0.1222 | 0.8x |
| WR | 4/10 | 0.4000 | 0.1298 | 3.1x |
| TE | 0/10 | 0.0000 | 0.0843 | n/a |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Ashton Jeanty | RB | LV | 0.3550 | 10.5 | 15.37 | 23.05 | ✗ |
| 2 | Audric Estimé | RB | NO | 0.3207 | 0.8 | 4.77 | 10.00 | ✗ |
| 3 | Braelon Allen | RB | NYJ | 0.3166 | 7.8 | 7.30 | 10.95 | ✗ |
| 4 | Saquon Barkley | RB | PHI | 0.3117 | 5.6 | 12.50 | 18.75 | ✗ |
| 5 | Quinshon Judkins | RB | CLE | 0.3066 | -- | 10.53 | 15.80 | DNP |
| 6 | Jameson Williams | WR | DET | 0.3063 | 28.5 | 10.40 | 15.60 | ✓ |
| 7 | Mike Washington Jr. | RB | LV | 0.3041 | 5.8 | 3.10 | 10.00 | ✗ |
| 8 | Chase Brown | RB | CIN | 0.2996 | 19.0 | 5.97 | 10.00 | ✓ |
| 9 | Aaron Jones | RB | MIN | 0.2980 | 8.2 | 13.03 | 19.55 | ✗ |
| 10 | Samaje Perine | RB | CIN | 0.2973 | 2.6 | 7.93 | 11.90 | ✗ |
| 11 | Amon-Ra St. Brown | WR | DET | 0.2918 | 20.2 | 13.13 | 19.70 | ✓ |
| 12 | Jadarian Price | RB | SEA | 0.2883 | -- | 8.20 | 12.30 | DNP |
| 13 | Will Shipley | RB | PHI | 0.2879 | 0.0 | 2.87 | 10.00 | ✗ |
| 14 | Matthew Golden | WR | GB | 0.2862 | 23.4 | 12.17 | 18.25 | ✓ |
| 15 | Kaleb Johnson | RB | GB | 0.2858 | -- | 3.03 | 10.00 | DNP |
| 16 | Jordan Mason | RB | MIN | 0.2850 | 10.5 | 9.57 | 14.35 | ✗ |
| 17 | Rhamondre Stevenson | RB | NE | 0.2838 | 5.5 | 18.20 | 27.30 | ✗ |
| 18 | Christian Watson | WR | GB | 0.2789 | 13.8 | 12.67 | 19.00 | ✗ |
| 19 | Antonio Williams | WR | WAS | 0.2759 | -- | 11.03 | 16.55 | DNP |
| 20 | Makai Lemon | WR | PHI | 0.2749 | 6.7 | 6.00 | 10.00 | ✗ |
| 21 | Zay Flowers | WR | BAL | 0.2729 | 16.8 | 13.43 | 20.15 | ✗ |
| 22 | Jordan Addison | WR | MIN | 0.2726 | 8.0 | 5.33 | 10.00 | ✗ |
| 23 | Jacory Croskey-Merritt | RB | WAS | 0.2703 | 13.9 | 13.60 | 20.40 | ✗ |
| 24 | DK Metcalf | WR | PIT | 0.2701 | 10.6 | 6.57 | 10.00 | ✓ |
| 25 | Kimani Vidal | RB | LAC | 0.2688 | -- | 4.73 | 10.00 | DNP |

## CANDIDATE: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 5/25 = 0.2000  (1.4x QB/RB/WR/TE base rate)
- Of the top 25: 5 actually spiked
- DNP: 3, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 4/10 | 0.4000 | 0.3824 | 1.0x |
| RB | 0/10 | 0.0000 | 0.1222 | n/a |
| WR | 3/10 | 0.3000 | 0.1298 | 2.3x |
| TE | 2/10 | 0.2000 | 0.0843 | 2.4x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Ashton Jeanty | RB | LV | 0.9129 | 10.5 | 15.37 | 23.05 | ✗ |
| 2 | Ollie Gordon II | RB | MIA | 0.9017 | -- | 9.03 | 13.55 | DNP |
| 3 | Audric Estimé | RB | NO | 0.8929 | 0.8 | 4.77 | 10.00 | ✗ |
| 4 | Braelon Allen | RB | NYJ | 0.8841 | 7.8 | 7.30 | 10.95 | ✗ |
| 5 | Ladd McConkey | WR | LAC | 0.8837 | 15.0 | 12.40 | 18.60 | ✗ |
| 6 | Caleb Douglas | WR | MIA | 0.8830 | 10.9 | 6.47 | 10.00 | ✓ |
| 7 | DK Metcalf | WR | PIT | 0.8819 | 10.6 | 6.57 | 10.00 | ✓ |
| 8 | Saquon Barkley | RB | PHI | 0.8793 | 5.6 | 12.50 | 18.75 | ✗ |
| 9 | Spencer Rattler | QB | NO | 0.8741 | 30.9 | 4.35 | 10.00 | ✓ |
| 10 | Breece Hall | RB | NYJ | 0.8738 | 7.1 | 10.87 | 16.30 | ✗ |
| 11 | Kaleb Johnson | RB | GB | 0.8727 | -- | 3.03 | 10.00 | DNP |
| 12 | Rhamondre Stevenson | RB | NE | 0.8708 | 5.5 | 18.20 | 27.30 | ✗ |
| 13 | DeMario Douglas | WR | NE | 0.8689 | 6.6 | 4.67 | 10.00 | ✗ |
| 14 | Mike Washington Jr. | RB | LV | 0.8668 | 5.8 | 3.10 | 10.00 | ✗ |
| 15 | Tre Tucker | WR | LV | 0.8665 | 17.2 | 3.43 | 10.00 | ✓ |
| 16 | Jalen Coker | WR | CAR | 0.8664 | 13.0 | 11.13 | 16.70 | ✗ |
| 17 | Kenny Pickett | QB | CAR | 0.8644 | -- | 1.79 | 10.00 | DNP |
| 18 | Tanner McKee | QB | PHI | 0.8622 | 1.9 | 10.04 | 15.06 | ✗ |
| 19 | Aaron Jones | RB | MIN | 0.8613 | 8.2 | 13.03 | 19.55 | ✗ |
| 20 | Jordan Addison | WR | MIN | 0.8612 | 8.0 | 5.33 | 10.00 | ✗ |
| 21 | Jacory Croskey-Merritt | RB | WAS | 0.8606 | 13.9 | 13.60 | 20.40 | ✗ |
| 22 | Konata Mumpfield | WR | LA | 0.8598 | 7.2 | 7.77 | 11.65 | ✗ |
| 23 | Malachi Fields | WR | NYG | 0.8588 | 0.0 | 9.63 | 14.45 | ✗ |
| 24 | Kyle Monangai | RB | CHI | 0.8588 | 15.7 | 8.17 | 12.25 | ✓ |
| 25 | Samaje Perine | RB | CIN | 0.8576 | 2.6 | 7.93 | 11.90 | ✗ |
