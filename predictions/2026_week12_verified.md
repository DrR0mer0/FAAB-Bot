# Verification: 2026 week 12

- Week base rate, QB/RB/WR/TE (shared by production and shadow): 44/340 eligible players spiked (0.1294)
- Week base rate, all positions (kept for continuity; pooled lift is measured against the QB/RB/WR/TE rate above): 44/1070 (0.0411)
- Cumulative PRODUCTION across 12 verified week(s): P@10 23/120 = 0.1917, P@25 56/300 = 0.1867
- Cumulative head-to-head (precision@10, 10 week(s) with both): production 22/100 = 0.2200, shadow 29/100 = 0.2900
- Cumulative with the v3 candidate (precision@10, 2 week(s) with a candidate file): production 5/20 = 0.2500, shadow 7/20 = 0.3500, candidate 5/20 = 0.2500

## PRODUCTION: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

- Precision@10 (pooled): 2/10 = 0.2000  (1.5x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 5/25 = 0.2000  (1.5x QB/RB/WR/TE base rate)
- Of the top 25: 5 actually spiked
- DNP: 1, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 2/10 | 0.2000 | 0.1765 | 1.1x |
| RB | 3/10 | 0.3000 | 0.1538 | 1.9x |
| WR | 2/10 | 0.2000 | 0.1277 | 1.6x |
| TE | 1/10 | 0.1000 | 0.0811 | 1.2x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Zach Charbonnet | RB | SEA | 0.7664 | 8.5 | 7.63 | 11.45 | ✗ |
| 2 | David Montgomery | RB | HOU | 0.7513 | 5.9 | 6.43 | 10.00 | ✗ |
| 3 | Ashton Jeanty | RB | LV | 0.7378 | 12.3 | 12.77 | 19.15 | ✗ |
| 4 | Blake Corum | RB | LA | 0.7312 | 27.5 | 14.83 | 22.25 | ✓ |
| 5 | A.J. Brown | WR | NE | 0.7290 | -- | 4.73 | 10.00 | DNP |
| 6 | Jordan Mason | RB | MIN | 0.7242 | 13.0 | 5.10 | 10.00 | ✓ |
| 7 | Quinshon Judkins | RB | CLE | 0.7059 | 7.6 | 8.50 | 12.75 | ✗ |
| 8 | Braelon Allen | RB | NYJ | 0.6996 | 7.9 | 6.13 | 10.00 | ✗ |
| 9 | Aaron Jones | RB | MIN | 0.6931 | 12.5 | 8.47 | 12.70 | ✗ |
| 10 | Darius Cooper | WR | PHI | 0.6926 | 1.9 | 4.77 | 10.00 | ✗ |
| 11 | Jakobi Meyers | WR | JAX | 0.6925 | 9.0 | 7.97 | 11.95 | ✗ |
| 12 | Tyler Allgeier | RB | ARI | 0.6912 | 16.1 | 3.10 | 10.00 | ✓ |
| 13 | Shedeur Sanders | QB | CLE | 0.6908 | 0.0 | 7.59 | 11.38 | ✗ |
| 14 | Caleb Douglas | WR | MIA | 0.6895 | 6.4 | 7.53 | 11.30 | ✗ |
| 15 | Derrick Henry | RB | BAL | 0.6885 | 9.1 | 13.06 | 19.59 | ✗ |
| 16 | Tai Felton | WR | MIN | 0.6884 | 1.1 | 4.00 | 10.00 | ✗ |
| 17 | Ladd McConkey | WR | LAC | 0.6877 | 4.8 | 10.33 | 15.50 | ✗ |
| 18 | Tre Harris | WR | LAC | 0.6852 | 8.7 | 5.67 | 10.00 | ✗ |
| 19 | Jack Bech | WR | LV | 0.6824 | 0.8 | 7.40 | 11.10 | ✗ |
| 20 | Samaje Perine | RB | CIN | 0.6811 | 6.4 | 9.30 | 13.95 | ✗ |
| 21 | Rico Dowdle | RB | PIT | 0.6801 | 5.9 | 7.13 | 10.70 | ✗ |
| 22 | Drake London | WR | ATL | 0.6801 | 13.8 | 8.17 | 12.25 | ✓ |
| 23 | Kyren Williams | RB | LA | 0.6728 | 14.5 | 8.07 | 12.10 | ✓ |
| 24 | Jacory Croskey-Merritt | RB | WAS | 0.6720 | 14.7 | 11.63 | 17.45 | ✗ |
| 25 | Mike Washington Jr. | RB | LV | 0.6668 | 1.9 | 2.37 | 10.00 | ✗ |

## SHADOW: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

- Precision@10 (pooled): 4/10 = 0.4000  (3.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 4/25 = 0.1600  (1.2x QB/RB/WR/TE base rate)
- Of the top 25: 4 actually spiked
- DNP: 2, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 2/10 | 0.2000 | 0.1765 | 1.1x |
| RB | 3/10 | 0.3000 | 0.1538 | 1.9x |
| WR | 0/10 | 0.0000 | 0.1277 | n/a |
| TE | 2/10 | 0.2000 | 0.0811 | 2.5x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | David Montgomery | RB | HOU | 0.3635 | 5.9 | 6.43 | 10.00 | ✗ |
| 2 | Zach Charbonnet | RB | SEA | 0.3389 | 8.5 | 7.63 | 11.45 | ✗ |
| 3 | Trey McBride | TE | ARI | 0.3387 | 15.7 | 8.47 | 12.70 | ✓ |
| 4 | Tyler Allgeier | RB | ARI | 0.3325 | 16.1 | 3.10 | 10.00 | ✓ |
| 5 | Saquon Barkley | RB | PHI | 0.3213 | 0.7 | 11.20 | 16.80 | ✗ |
| 6 | Ashton Jeanty | RB | LV | 0.3206 | 12.3 | 12.77 | 19.15 | ✗ |
| 7 | Jordan Mason | RB | MIN | 0.3158 | 13.0 | 5.10 | 10.00 | ✓ |
| 8 | Blake Corum | RB | LA | 0.3146 | 27.5 | 14.83 | 22.25 | ✓ |
| 9 | Jakobi Meyers | WR | JAX | 0.3053 | 9.0 | 7.97 | 11.95 | ✗ |
| 10 | Seth McGowan | RB | IND | 0.3012 | -- | 8.57 | 12.85 | DNP |
| 11 | Aaron Jones | RB | MIN | 0.2988 | 12.5 | 8.47 | 12.70 | ✗ |
| 12 | Braelon Allen | RB | NYJ | 0.2984 | 7.9 | 6.13 | 10.00 | ✗ |
| 13 | Tai Felton | WR | MIN | 0.2935 | 1.1 | 4.00 | 10.00 | ✗ |
| 14 | Jacory Croskey-Merritt | RB | WAS | 0.2880 | 14.7 | 11.63 | 17.45 | ✗ |
| 15 | Chase Brown | RB | CIN | 0.2878 | 3.5 | 13.13 | 19.70 | ✗ |
| 16 | Rico Dowdle | RB | PIT | 0.2876 | 5.9 | 7.13 | 10.70 | ✗ |
| 17 | Ladd McConkey | WR | LAC | 0.2832 | 4.8 | 10.33 | 15.50 | ✗ |
| 18 | Quinshon Judkins | RB | CLE | 0.2803 | 7.6 | 8.50 | 12.75 | ✗ |
| 19 | KC Concepcion | WR | CLE | 0.2789 | 8.8 | 10.73 | 16.10 | ✗ |
| 20 | Antonio Williams | WR | WAS | 0.2786 | 5.2 | 10.63 | 15.95 | ✗ |
| 21 | Justice Hill | RB | BAL | 0.2774 | 13.5 | 12.87 | 19.30 | ✗ |
| 22 | Justin Jefferson | WR | MIN | 0.2759 | 11.4 | 9.80 | 14.70 | ✗ |
| 23 | Myles Price | WR | MIN | 0.2741 | 0.0 | 6.27 | 10.00 | ✗ |
| 24 | Samaje Perine | RB | CIN | 0.2712 | 6.4 | 9.30 | 13.95 | ✗ |
| 25 | Jordan Addison | WR | MIN | 0.2693 | -- | 5.07 | 10.00 | DNP |

## CANDIDATE: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.3x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 5/25 = 0.2000  (1.5x QB/RB/WR/TE base rate)
- Of the top 25: 5 actually spiked
- DNP: 2, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 1/10 | 0.1000 | 0.1765 | 0.6x |
| RB | 3/10 | 0.3000 | 0.1538 | 1.9x |
| WR | 2/10 | 0.2000 | 0.1277 | 1.6x |
| TE | 1/10 | 0.1000 | 0.0811 | 1.2x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Zach Charbonnet | RB | SEA | 0.9124 | 8.5 | 7.63 | 11.45 | ✗ |
| 2 | David Montgomery | RB | HOU | 0.9088 | 5.9 | 6.43 | 10.00 | ✗ |
| 3 | Jordan Mason | RB | MIN | 0.8998 | 13.0 | 5.10 | 10.00 | ✓ |
| 4 | Ashton Jeanty | RB | LV | 0.8949 | 12.3 | 12.77 | 19.15 | ✗ |
| 5 | Blake Corum | RB | LA | 0.8933 | 27.5 | 14.83 | 22.25 | ✓ |
| 6 | Shedeur Sanders | QB | CLE | 0.8932 | 0.0 | 7.59 | 11.38 | ✗ |
| 7 | A.J. Brown | WR | NE | 0.8923 | -- | 4.73 | 10.00 | DNP |
| 8 | Aaron Jones | RB | MIN | 0.8860 | 12.5 | 8.47 | 12.70 | ✗ |
| 9 | Drake London | WR | ATL | 0.8810 | 13.8 | 8.17 | 12.25 | ✓ |
| 10 | Samaje Perine | RB | CIN | 0.8807 | 6.4 | 9.30 | 13.95 | ✗ |
| 11 | Ladd McConkey | WR | LAC | 0.8805 | 4.8 | 10.33 | 15.50 | ✗ |
| 12 | Darius Cooper | WR | PHI | 0.8792 | 1.9 | 4.77 | 10.00 | ✗ |
| 13 | Caleb Douglas | WR | MIA | 0.8785 | 6.4 | 7.53 | 11.30 | ✗ |
| 14 | Jakobi Meyers | WR | JAX | 0.8765 | 9.0 | 7.97 | 11.95 | ✗ |
| 15 | Braelon Allen | RB | NYJ | 0.8762 | 7.9 | 6.13 | 10.00 | ✗ |
| 16 | Tre Harris | WR | LAC | 0.8760 | 8.7 | 5.67 | 10.00 | ✗ |
| 17 | Tyler Allgeier | RB | ARI | 0.8721 | 16.1 | 3.10 | 10.00 | ✓ |
| 18 | Derrick Henry | RB | BAL | 0.8712 | 9.1 | 13.06 | 19.59 | ✗ |
| 19 | Jacory Croskey-Merritt | RB | WAS | 0.8697 | 14.7 | 11.63 | 17.45 | ✗ |
| 20 | Tai Felton | WR | MIN | 0.8696 | 1.1 | 4.00 | 10.00 | ✗ |
| 21 | Quinshon Judkins | RB | CLE | 0.8682 | 7.6 | 8.50 | 12.75 | ✗ |
| 22 | Mike Washington Jr. | RB | LV | 0.8673 | 1.9 | 2.37 | 10.00 | ✗ |
| 23 | Jack Bech | WR | LV | 0.8659 | 0.8 | 7.40 | 11.10 | ✗ |
| 24 | Omarion Hampton | RB | LAC | 0.8650 | 18.9 | 10.93 | 16.40 | ✓ |
| 25 | Tanner McKee | QB | PHI | 0.8636 | -- | 10.04 | 15.06 | DNP |
