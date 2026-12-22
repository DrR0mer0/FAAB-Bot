# Verification: 2026 week 15

- Week base rate, QB/RB/WR/TE (shared by production and shadow): 50/351 eligible players spiked (0.1425)
- Week base rate, all positions (kept for continuity; pooled lift is measured against the QB/RB/WR/TE rate above): 50/1064 (0.0470)
- Cumulative 13-feature model (7f21e5c), production 2026 weeks 3-14; shadow 2026 week 15: P@10 30/130 = 0.2308, P@25 60/325 = 0.1846
- Cumulative 10-feature model (262a04f), production 2026 weeks 1-2, 15; shadow 2026 weeks 3-14: P@10 37/150 = 0.2467, P@25 74/375 = 0.1973
- Cumulative v3 candidate (312734a), candidate 2026 weeks 11-15: P@10 14/50 = 0.2800, P@25 27/125 = 0.2160
- Cumulative head-to-head (precision@10, 13 week(s) with both): 13-feature model (7f21e5c) 30/130 = 0.2308, 10-feature model (262a04f) 36/130 = 0.2769
- Cumulative over the 5 week(s) with a candidate file (precision@10): 13-feature model (7f21e5c) 13/50 = 0.2600, 10-feature model (262a04f) 14/50 = 0.2800, v3 candidate (312734a) 14/50 = 0.2800

## PRODUCTION: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

- Precision@10 (pooled): 2/10 = 0.2000  (1.4x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 4/25 = 0.1600  (1.1x QB/RB/WR/TE base rate)
- Of the top 25: 4 actually spiked
- DNP: 0, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 2/10 | 0.2000 | 0.2564 | 0.8x |
| RB | 2/10 | 0.2000 | 0.0761 | 2.6x |
| WR | 2/10 | 0.2000 | 0.1644 | 1.2x |
| TE | 4/10 | 0.4000 | 0.1216 | 3.3x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Jacory Croskey-Merritt | RB | WAS | 0.3446 | 1.4 | 13.33 | 20.00 | ✗ |
| 2 | Kaytron Allen | RB | MIA | 0.3435 | 0.7 | 3.20 | 10.00 | ✗ |
| 3 | Josh Jacobs | RB | GB | 0.3360 | 17.0 | 8.77 | 13.15 | ✓ |
| 4 | Josh Downs | WR | KC | 0.3222 | 1.1 | 5.70 | 10.00 | ✗ |
| 5 | Cam Skattebo | RB | NYG | 0.3160 | 18.7 | 5.60 | 10.00 | ✓ |
| 6 | Jaylen Wright | RB | MIA | 0.3062 | 3.6 | 5.07 | 10.00 | ✗ |
| 7 | Saquon Barkley | RB | PHI | 0.3039 | 6.6 | 9.87 | 14.80 | ✗ |
| 8 | Aaron Jones | RB | MIN | 0.3029 | 7.3 | 12.17 | 18.25 | ✗ |
| 9 | Raheim Sanders | RB | CLE | 0.3017 | 11.2 | 8.00 | 12.00 | ✗ |
| 10 | Chase Brown | RB | CIN | 0.3012 | 10.1 | 10.27 | 15.40 | ✗ |
| 11 | Xavier Hutchinson | WR | HOU | 0.2942 | 4.4 | 8.53 | 12.80 | ✗ |
| 12 | Kyle Monangai | RB | CHI | 0.2893 | 12.4 | 12.80 | 19.20 | ✗ |
| 13 | Seth McGowan | RB | IND | 0.2890 | 11.5 | 8.57 | 12.85 | ✗ |
| 14 | Woody Marks | RB | HOU | 0.2886 | 3.1 | 6.90 | 10.35 | ✗ |
| 15 | Kaleb Johnson | RB | GB | 0.2884 | 0.3 | 3.03 | 10.00 | ✗ |
| 16 | Konata Mumpfield | WR | LA | 0.2877 | 13.9 | 6.97 | 10.45 | ✓ |
| 17 | Quentin Johnston | WR | LAC | 0.2842 | 9.2 | 9.23 | 13.85 | ✗ |
| 18 | DK Metcalf | WR | PIT | 0.2793 | 9.7 | 9.87 | 14.80 | ✗ |
| 19 | Jordan Mason | RB | MIN | 0.2783 | 3.3 | 11.67 | 17.50 | ✗ |
| 20 | Tank Dell | WR | HOU | 0.2781 | 9.3 | 5.80 | 10.00 | ✗ |
| 21 | Chris Bell | WR | MIA | 0.2775 | 3.4 | 5.97 | 10.00 | ✗ |
| 22 | Drake London | WR | ATL | 0.2771 | 0.0 | 18.40 | 27.60 | ✗ |
| 23 | Ja'Marr Chase | WR | CIN | 0.2762 | 22.6 | 12.23 | 18.35 | ✓ |
| 24 | Rashee Rice | WR | KC | 0.2751 | 1.7 | 4.70 | 10.00 | ✗ |
| 25 | Devin Singletary | RB | NYG | 0.2746 | 0.0 | 4.80 | 10.00 | ✗ |

## SHADOW: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 6/25 = 0.2400  (1.7x QB/RB/WR/TE base rate)
- Of the top 25: 6 actually spiked
- DNP: 2, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 3/10 | 0.3000 | 0.2564 | 1.2x |
| RB | 2/10 | 0.2000 | 0.0761 | 2.6x |
| WR | 3/10 | 0.3000 | 0.1644 | 1.8x |
| TE | 3/10 | 0.3000 | 0.1216 | 2.5x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Jacory Croskey-Merritt | RB | WAS | 0.7712 | 1.4 | 13.33 | 20.00 | ✗ |
| 2 | Josh Jacobs | RB | GB | 0.7659 | 17.0 | 8.77 | 13.15 | ✓ |
| 3 | DK Metcalf | WR | PIT | 0.7486 | 9.7 | 9.87 | 14.80 | ✗ |
| 4 | Ollie Gordon II | RB | MIA | 0.7402 | -- | 9.03 | 13.55 | DNP |
| 5 | Kyle Monangai | RB | CHI | 0.7325 | 12.4 | 12.80 | 19.20 | ✗ |
| 6 | Raheim Sanders | RB | CLE | 0.7309 | 11.2 | 8.00 | 12.00 | ✗ |
| 7 | Cam Skattebo | RB | NYG | 0.7236 | 18.7 | 5.60 | 10.00 | ✓ |
| 8 | Chase Brown | RB | CIN | 0.7226 | 10.1 | 10.27 | 15.40 | ✗ |
| 9 | Garrett Wilson | WR | NYJ | 0.7207 | 15.7 | 7.30 | 10.95 | ✓ |
| 10 | Josh Downs | WR | KC | 0.7066 | 1.1 | 5.70 | 10.00 | ✗ |
| 11 | Quentin Johnston | WR | LAC | 0.7049 | 9.2 | 9.23 | 13.85 | ✗ |
| 12 | Xavier Hutchinson | WR | HOU | 0.6955 | 4.4 | 8.53 | 12.80 | ✗ |
| 13 | Kalif Raymond | WR | CHI | 0.6891 | 6.1 | 6.27 | 10.00 | ✗ |
| 14 | Jaylen Wright | RB | MIA | 0.6886 | 3.6 | 5.07 | 10.00 | ✗ |
| 15 | Saquon Barkley | RB | PHI | 0.6876 | 6.6 | 9.87 | 14.80 | ✗ |
| 16 | Jordan Mason | RB | MIN | 0.6863 | 3.3 | 11.67 | 17.50 | ✗ |
| 17 | Chig Okonkwo | TE | WAS | 0.6807 | 1.4 | 3.23 | 10.00 | ✗ |
| 18 | Ladd McConkey | WR | LAC | 0.6749 | 2.8 | 11.33 | 17.00 | ✗ |
| 19 | Konata Mumpfield | WR | LA | 0.6748 | 13.9 | 6.97 | 10.45 | ✓ |
| 20 | Mike Evans | WR | SF | 0.6734 | 13.1 | 4.87 | 10.00 | ✓ |
| 21 | Braelon Allen | RB | NYJ | 0.6734 | 17.1 | 8.20 | 12.30 | ✓ |
| 22 | Kaleb Johnson | RB | GB | 0.6726 | 0.3 | 3.03 | 10.00 | ✗ |
| 23 | Tre Harris | WR | LAC | 0.6703 | -- | 4.80 | 10.00 | DNP |
| 24 | Stefon Diggs | WR | WAS | 0.6689 | 9.9 | 7.13 | 10.70 | ✗ |
| 25 | Malachi Fields | WR | NYG | 0.6687 | 1.0 | 8.47 | 12.70 | ✗ |

## CANDIDATE: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

- Precision@10 (pooled): 3/10 = 0.3000  (2.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 4/25 = 0.1600  (1.1x QB/RB/WR/TE base rate)
- Of the top 25: 4 actually spiked
- DNP: 1, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 2/10 | 0.2000 | 0.2564 | 0.8x |
| RB | 2/10 | 0.2000 | 0.0761 | 2.6x |
| WR | 2/10 | 0.2000 | 0.1644 | 1.2x |
| TE | 3/10 | 0.3000 | 0.1216 | 2.5x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Raheim Sanders | RB | CLE | 0.9168 | 11.2 | 8.00 | 12.00 | ✗ |
| 2 | Josh Jacobs | RB | GB | 0.9105 | 17.0 | 8.77 | 13.15 | ✓ |
| 3 | Jacory Croskey-Merritt | RB | WAS | 0.9046 | 1.4 | 13.33 | 20.00 | ✗ |
| 4 | DK Metcalf | WR | PIT | 0.9025 | 9.7 | 9.87 | 14.80 | ✗ |
| 5 | Ollie Gordon II | RB | MIA | 0.8994 | -- | 9.03 | 13.55 | DNP |
| 6 | Chase Brown | RB | CIN | 0.8897 | 10.1 | 10.27 | 15.40 | ✗ |
| 7 | Cam Skattebo | RB | NYG | 0.8868 | 18.7 | 5.60 | 10.00 | ✓ |
| 8 | Garrett Wilson | WR | NYJ | 0.8846 | 15.7 | 7.30 | 10.95 | ✓ |
| 9 | Chig Okonkwo | TE | WAS | 0.8841 | 1.4 | 3.23 | 10.00 | ✗ |
| 10 | Tyler Allgeier | RB | ARI | 0.8840 | 5.9 | 13.23 | 19.85 | ✗ |
| 11 | Saquon Barkley | RB | PHI | 0.8825 | 6.6 | 9.87 | 14.80 | ✗ |
| 12 | Quentin Johnston | WR | LAC | 0.8803 | 9.2 | 9.23 | 13.85 | ✗ |
| 13 | Jaylen Wright | RB | MIA | 0.8799 | 3.6 | 5.07 | 10.00 | ✗ |
| 14 | Josh Downs | WR | KC | 0.8776 | 1.1 | 5.70 | 10.00 | ✗ |
| 15 | Kaleb Johnson | RB | GB | 0.8775 | 0.3 | 3.03 | 10.00 | ✗ |
| 16 | Kyle Monangai | RB | CHI | 0.8772 | 12.4 | 12.80 | 19.20 | ✗ |
| 17 | Xavier Hutchinson | WR | HOU | 0.8723 | 4.4 | 8.53 | 12.80 | ✗ |
| 18 | Tyler Warren | TE | IND | 0.8700 | 8.5 | 5.63 | 10.00 | ✗ |
| 19 | Jordan Mason | RB | MIN | 0.8695 | 3.3 | 11.67 | 17.50 | ✗ |
| 20 | Ladd McConkey | WR | LAC | 0.8695 | 2.8 | 11.33 | 17.00 | ✗ |
| 21 | Kalif Raymond | WR | CHI | 0.8685 | 6.1 | 6.27 | 10.00 | ✗ |
| 22 | Laquon Treadwell | WR | IND | 0.8681 | 1.7 | 3.27 | 10.00 | ✗ |
| 23 | Kaytron Allen | RB | MIA | 0.8679 | 0.7 | 3.20 | 10.00 | ✗ |
| 24 | Konata Mumpfield | WR | LA | 0.8658 | 13.9 | 6.97 | 10.45 | ✓ |
| 25 | Courtland Sutton | WR | DEN | 0.8651 | 3.1 | 1.13 | 10.00 | ✗ |
