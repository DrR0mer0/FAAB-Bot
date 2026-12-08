# Verification: 2026 week 13

- Week base rate, QB/RB/WR/TE (shared by production and shadow): 44/309 eligible players spiked (0.1424)
- Week base rate, all positions (kept for continuity; pooled lift is measured against the QB/RB/WR/TE rate above): 44/917 (0.0480)
- Cumulative PRODUCTION across 13 verified week(s): P@10 26/130 = 0.2000, P@25 61/325 = 0.1877
- Cumulative head-to-head (precision@10, 11 week(s) with both): production 25/110 = 0.2273, shadow 32/110 = 0.2909
- Cumulative with the v3 candidate (precision@10, 3 week(s) with a candidate file): production 8/30 = 0.2667, shadow 10/30 = 0.3333, candidate 8/30 = 0.2667

## PRODUCTION: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 5/25 = 0.2000  (1.4x QB/RB/WR/TE base rate)
- Of the top 25: 5 actually spiked
- DNP: 1, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 3/10 | 0.3000 | 0.2857 | 1.1x |
| RB | 3/10 | 0.3000 | 0.0988 | 3.0x |
| WR | 1/10 | 0.1000 | 0.1667 | 0.6x |
| TE | 1/10 | 0.1000 | 0.0822 | 1.2x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Tyler Allgeier | RB | ARI | 0.7848 | 21.3 | 6.60 | 10.00 | ✓ |
| 2 | Jaylen Warren | RB | PIT | 0.7555 | 10.2 | 5.20 | 10.00 | ✓ |
| 3 | Travis Etienne | RB | NO | 0.7416 | 12.9 | 7.30 | 10.95 | ✓ |
| 4 | Jordan Mason | RB | MIN | 0.7274 | 11.5 | 7.70 | 11.55 | ✗ |
| 5 | David Montgomery | RB | HOU | 0.6967 | 5.9 | 6.97 | 10.45 | ✗ |
| 6 | Ladd McConkey | WR | LAC | 0.6902 | 14.2 | 11.20 | 16.80 | ✗ |
| 7 | Aaron Jones | RB | MIN | 0.6841 | 15.8 | 11.77 | 17.65 | ✗ |
| 8 | Kaleb Johnson | RB | GB | 0.6840 | 1.2 | 6.90 | 10.35 | ✗ |
| 9 | Simi Fehoko | WR | ARI | 0.6765 | 1.1 | 5.63 | 10.00 | ✗ |
| 10 | Rhamondre Stevenson | RB | NE | 0.6752 | 13.6 | 18.10 | 27.15 | ✗ |
| 11 | Jalen Coker | WR | CAR | 0.6745 | 1.5 | 10.73 | 16.10 | ✗ |
| 12 | DK Metcalf | WR | PIT | 0.6737 | 7.9 | 8.07 | 12.10 | ✗ |
| 13 | Harrison Wallace III | WR | ARI | 0.6698 | 16.4 | 4.50 | 10.00 | ✓ |
| 14 | Malachi Fields | WR | NYG | 0.6685 | 3.4 | 11.07 | 16.60 | ✗ |
| 15 | Caleb Douglas | WR | MIA | 0.6672 | 9.0 | 6.33 | 10.00 | ✗ |
| 16 | Ted Hurst III | WR | TB | 0.6603 | 4.7 | 8.73 | 13.10 | ✗ |
| 17 | Germie Bernard | WR | PIT | 0.6597 | 0.8 | 4.77 | 10.00 | ✗ |
| 18 | D'Andre Swift | RB | CHI | 0.6586 | 3.5 | 13.23 | 19.85 | ✗ |
| 19 | Samaje Perine | RB | CIN | 0.6583 | 5.7 | 10.00 | 15.00 | ✗ |
| 20 | Jacory Croskey-Merritt | RB | WAS | 0.6582 | 11.4 | 14.53 | 21.80 | ✗ |
| 21 | Bam Knight | RB | ARI | 0.6581 | -- | 4.10 | 10.00 | DNP |
| 22 | Konata Mumpfield | WR | LA | 0.6545 | 4.8 | 7.17 | 10.75 | ✗ |
| 23 | Saquon Barkley | RB | PHI | 0.6533 | 23.3 | 7.47 | 11.20 | ✓ |
| 24 | Will Shipley | RB | PHI | 0.6521 | 3.1 | 4.43 | 10.00 | ✗ |
| 25 | Quinshon Judkins | RB | CLE | 0.6510 | 9.4 | 9.07 | 13.60 | ✗ |

## SHADOW: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 3/25 = 0.1200  (0.8x QB/RB/WR/TE base rate)
- Of the top 25: 3 actually spiked
- DNP: 3, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 4/10 | 0.4000 | 0.2857 | 1.4x |
| RB | 3/10 | 0.3000 | 0.0988 | 3.0x |
| WR | 0/10 | 0.0000 | 0.1667 | n/a |
| TE | 4/10 | 0.4000 | 0.0822 | 4.9x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Tyler Allgeier | RB | ARI | 0.3380 | 21.3 | 6.60 | 10.00 | ✓ |
| 2 | Jaylen Warren | RB | PIT | 0.3370 | 10.2 | 5.20 | 10.00 | ✓ |
| 3 | Rhamondre Stevenson | RB | NE | 0.3205 | 13.6 | 18.10 | 27.15 | ✗ |
| 4 | Bam Knight | RB | ARI | 0.3127 | -- | 4.10 | 10.00 | DNP |
| 5 | Rico Dowdle | RB | PIT | 0.3036 | -0.2 | 5.23 | 10.00 | ✗ |
| 6 | Travis Etienne | RB | NO | 0.3002 | 12.9 | 7.30 | 10.95 | ✓ |
| 7 | Antonio Williams | WR | WAS | 0.2936 | -- | 11.03 | 16.55 | DNP |
| 8 | Jadarian Price | RB | SEA | 0.2935 | -- | 8.20 | 12.30 | DNP |
| 9 | DeVonta Smith | WR | PHI | 0.2919 | 14.0 | 20.37 | 30.55 | ✗ |
| 10 | Jordan Mason | RB | MIN | 0.2905 | 11.5 | 7.70 | 11.55 | ✗ |
| 11 | Emeka Egbuka | WR | TB | 0.2872 | 8.2 | 8.37 | 12.55 | ✗ |
| 12 | Will Shipley | RB | PHI | 0.2866 | 3.1 | 4.43 | 10.00 | ✗ |
| 13 | Malachi Fields | WR | NYG | 0.2857 | 3.4 | 11.07 | 16.60 | ✗ |
| 14 | Ted Hurst III | WR | TB | 0.2839 | 4.7 | 8.73 | 13.10 | ✗ |
| 15 | Simi Fehoko | WR | ARI | 0.2833 | 1.1 | 5.63 | 10.00 | ✗ |
| 16 | Samaje Perine | RB | CIN | 0.2820 | 5.7 | 10.00 | 15.00 | ✗ |
| 17 | Chris Godwin Jr. | WR | TB | 0.2774 | 3.4 | 4.33 | 10.00 | ✗ |
| 18 | Aaron Jones | RB | MIN | 0.2767 | 15.8 | 11.77 | 17.65 | ✗ |
| 19 | Kaleb Johnson | RB | GB | 0.2753 | 1.2 | 6.90 | 10.35 | ✗ |
| 20 | Jacory Croskey-Merritt | RB | WAS | 0.2720 | 11.4 | 14.53 | 21.80 | ✗ |
| 21 | Cooper Kupp | WR | SEA | 0.2715 | 1.7 | 8.80 | 13.20 | ✗ |
| 22 | David Montgomery | RB | HOU | 0.2715 | 5.9 | 6.97 | 10.45 | ✗ |
| 23 | Quinshon Judkins | RB | CLE | 0.2692 | 9.4 | 9.07 | 13.60 | ✗ |
| 24 | Corey Kiner | RB | NE | 0.2678 | 1.6 | 5.60 | 10.00 | ✗ |
| 25 | D'Andre Swift | RB | CHI | 0.2675 | 3.5 | 13.23 | 19.85 | ✗ |

## CANDIDATE: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 8/25 = 0.3200  (2.2x QB/RB/WR/TE base rate)
- Of the top 25: 8 actually spiked
- DNP: 3, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 3/10 | 0.3000 | 0.2857 | 1.1x |
| RB | 3/10 | 0.3000 | 0.0988 | 3.0x |
| WR | 2/10 | 0.2000 | 0.1667 | 1.2x |
| TE | 2/10 | 0.2000 | 0.0822 | 2.4x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Tyler Allgeier | RB | ARI | 0.9316 | 21.3 | 6.60 | 10.00 | ✓ |
| 2 | Jaylen Warren | RB | PIT | 0.9159 | 10.2 | 5.20 | 10.00 | ✓ |
| 3 | Travis Etienne | RB | NO | 0.9148 | 12.9 | 7.30 | 10.95 | ✓ |
| 4 | Jordan Mason | RB | MIN | 0.8876 | 11.5 | 7.70 | 11.55 | ✗ |
| 5 | Ladd McConkey | WR | LAC | 0.8796 | 14.2 | 11.20 | 16.80 | ✗ |
| 6 | Kaleb Johnson | RB | GB | 0.8727 | 1.2 | 6.90 | 10.35 | ✗ |
| 7 | Rico Dowdle | RB | PIT | 0.8723 | -0.2 | 5.23 | 10.00 | ✗ |
| 8 | Aaron Jones | RB | MIN | 0.8716 | 15.8 | 11.77 | 17.65 | ✗ |
| 9 | Caleb Douglas | WR | MIA | 0.8703 | 9.0 | 6.33 | 10.00 | ✗ |
| 10 | Jalen Coker | WR | CAR | 0.8695 | 1.5 | 10.73 | 16.10 | ✗ |
| 11 | Simi Fehoko | WR | ARI | 0.8694 | 1.1 | 5.63 | 10.00 | ✗ |
| 12 | Rhamondre Stevenson | RB | NE | 0.8688 | 13.6 | 18.10 | 27.15 | ✗ |
| 13 | Harrison Wallace III | WR | ARI | 0.8651 | 16.4 | 4.50 | 10.00 | ✓ |
| 14 | Bam Knight | RB | ARI | 0.8598 | -- | 4.10 | 10.00 | DNP |
| 15 | Tanner McKee | QB | PHI | 0.8584 | -- | 10.04 | 15.06 | DNP |
| 16 | Ted Hurst III | WR | TB | 0.8577 | 4.7 | 8.73 | 13.10 | ✗ |
| 17 | Will Shipley | RB | PHI | 0.8571 | 3.1 | 4.43 | 10.00 | ✗ |
| 18 | Spencer Rattler | QB | NO | 0.8571 | 13.1 | 0.88 | 10.00 | ✓ |
| 19 | D'Andre Swift | RB | CHI | 0.8565 | 3.5 | 13.23 | 19.85 | ✗ |
| 20 | Jacory Croskey-Merritt | RB | WAS | 0.8559 | 11.4 | 14.53 | 21.80 | ✗ |
| 21 | Corey Kiner | RB | NE | 0.8554 | 1.6 | 5.60 | 10.00 | ✗ |
| 22 | Shedeur Sanders | QB | CLE | 0.8554 | 21.9 | 7.59 | 11.38 | ✓ |
| 23 | Tyson Bagent | QB | CHI | 0.8552 | -- | 4.05 | 10.00 | DNP |
| 24 | Zach Charbonnet | RB | SEA | 0.8548 | 25.5 | 9.00 | 13.50 | ✓ |
| 25 | Mason Rudolph | QB | PIT | 0.8538 | 13.6 | 3.49 | 10.00 | ✓ |
