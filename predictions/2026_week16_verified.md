# Verification: 2026 week 16

- Week base rate, QB/RB/WR/TE (shared by production and shadow): 30/336 eligible players spiked (0.0893)
- Week base rate, all positions (kept for continuity; pooled lift is measured against the QB/RB/WR/TE rate above): 30/1062 (0.0282)
- Cumulative 13-feature model (7f21e5c), production 2026 weeks 3-14; shadow 2026 weeks 15-16: P@10 33/140 = 0.2357, P@25 63/350 = 0.1800
- Cumulative 10-feature model (262a04f), production 2026 weeks 1-2, 15-16; shadow 2026 weeks 3-14: P@10 38/160 = 0.2375, P@25 75/400 = 0.1875
- Cumulative v3 candidate (312734a), candidate 2026 weeks 11-16: P@10 16/60 = 0.2667, P@25 31/150 = 0.2067
- Cumulative head-to-head (precision@10, 14 week(s) with both): 13-feature model (7f21e5c) 33/140 = 0.2357, 10-feature model (262a04f) 37/140 = 0.2643
- Cumulative over the 6 week(s) with a candidate file (precision@10): 13-feature model (7f21e5c) 16/60 = 0.2667, 10-feature model (262a04f) 15/60 = 0.2500, v3 candidate (312734a) 16/60 = 0.2667

## PRODUCTION: `odds_xgb_model_production_10feature.joblib` (commit `262a04fda4a39cb4c16e568f1d28034a399169e7`)

- Precision@10 (pooled): 1/10 = 0.1000  (1.1x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 1/25 = 0.0400  (0.4x QB/RB/WR/TE base rate)
- Of the top 25: 1 actually spiked
- DNP: 0, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 1/10 | 0.1000 | 0.0303 | 3.3x |
| RB | 1/10 | 0.1000 | 0.0947 | 1.1x |
| WR | 0/10 | 0.0000 | 0.0977 | n/a |
| TE | 0/10 | 0.0000 | 0.0933 | n/a |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Sean Tucker | RB | TB | 0.3790 | 20.4 | 7.90 | 11.85 | ✓ |
| 2 | Jaylen Wright | RB | MIA | 0.3300 | 1.3 | 6.07 | 10.00 | ✗ |
| 3 | Makai Lemon | WR | PHI | 0.3226 | 5.4 | 6.23 | 10.00 | ✗ |
| 4 | Tre Tucker | WR | LV | 0.3190 | 1.3 | 9.53 | 14.30 | ✗ |
| 5 | DK Metcalf | WR | PIT | 0.3130 | 6.7 | 9.40 | 14.10 | ✗ |
| 6 | Breece Hall | RB | NYJ | 0.3123 | 7.0 | 4.93 | 10.00 | ✗ |
| 7 | Germie Bernard | WR | PIT | 0.3115 | 6.8 | 4.17 | 10.00 | ✗ |
| 8 | Elic Ayomanor | WR | TEN | 0.3105 | 5.7 | 10.43 | 15.65 | ✗ |
| 9 | Cam Skattebo | RB | NYG | 0.3087 | 3.3 | 10.40 | 15.60 | ✗ |
| 10 | Kaytron Allen | RB | MIA | 0.3070 | 8.5 | 3.43 | 10.00 | ✗ |
| 11 | Justice Hill | RB | BAL | 0.3045 | 16.8 | 11.63 | 17.45 | ✗ |
| 12 | D'Andre Swift | RB | CHI | 0.2987 | 21.0 | 14.57 | 21.85 | ✗ |
| 13 | Luther Burden III | WR | CHI | 0.2987 | 3.7 | 12.43 | 18.65 | ✗ |
| 14 | Chris Olave | WR | NO | 0.2981 | 15.4 | 14.47 | 21.70 | ✗ |
| 15 | Jaylen Waddle | WR | DEN | 0.2960 | 7.4 | 8.23 | 12.35 | ✗ |
| 16 | Derrick Henry | RB | BAL | 0.2959 | 0.4 | 9.87 | 14.80 | ✗ |
| 17 | Ryan Flournoy | WR | DAL | 0.2946 | 0.0 | 4.20 | 10.00 | ✗ |
| 18 | CeeDee Lamb | WR | DAL | 0.2909 | 9.2 | 12.80 | 19.20 | ✗ |
| 19 | Kyle Monangai | RB | CHI | 0.2899 | 7.3 | 11.80 | 17.70 | ✗ |
| 20 | Jakobi Meyers | WR | JAX | 0.2845 | 13.6 | 10.70 | 16.05 | ✗ |
| 21 | Malik Nabers | WR | NYG | 0.2836 | 5.1 | 10.73 | 16.10 | ✗ |
| 22 | Kalif Raymond | WR | CHI | 0.2835 | 1.7 | 7.13 | 10.70 | ✗ |
| 23 | Emanuel Wilson | RB | SEA | 0.2824 | 12.9 | 9.33 | 14.00 | ✗ |
| 24 | Mike Washington Jr. | RB | LV | 0.2795 | 3.2 | 4.70 | 10.00 | ✗ |
| 25 | Xavier Hutchinson | WR | HOU | 0.2784 | 2.0 | 9.47 | 14.20 | ✗ |

## SHADOW: `odds_xgb_model_production.joblib` (commit `7f21e5c966e0d82d049181e3965d661425e01643`)

- Precision@10 (pooled): 3/10 = 0.3000  (3.4x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 3/25 = 0.1200  (1.3x QB/RB/WR/TE base rate)
- Of the top 25: 3 actually spiked
- DNP: 1, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 0/10 | 0.0000 | 0.0303 | n/a |
| RB | 2/10 | 0.2000 | 0.0947 | 2.1x |
| WR | 1/10 | 0.1000 | 0.0977 | 1.0x |
| TE | 3/10 | 0.3000 | 0.0933 | 3.2x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Chris Olave | WR | NO | 0.7653 | 15.4 | 14.47 | 21.70 | ✗ |
| 2 | Ollie Gordon II | RB | MIA | 0.7633 | 14.3 | 9.03 | 13.55 | ✓ |
| 3 | Cam Skattebo | RB | NYG | 0.7620 | 3.3 | 10.40 | 15.60 | ✗ |
| 4 | Kyle Monangai | RB | CHI | 0.7380 | 7.3 | 11.80 | 17.70 | ✗ |
| 5 | Jaylen Wright | RB | MIA | 0.7266 | 1.3 | 6.07 | 10.00 | ✗ |
| 6 | Jacory Croskey-Merritt | RB | WAS | 0.7200 | 20.7 | 8.90 | 13.35 | ✓ |
| 7 | DeVonta Smith | WR | PHI | 0.7178 | 5.9 | 10.63 | 15.95 | ✗ |
| 8 | Garrett Wilson | WR | NYJ | 0.7150 | 22.1 | 10.73 | 16.10 | ✓ |
| 9 | CeeDee Lamb | WR | DAL | 0.7129 | 9.2 | 12.80 | 19.20 | ✗ |
| 10 | Sam LaPorta | TE | DET | 0.7127 | 4.0 | 3.97 | 10.00 | ✗ |
| 11 | D'Andre Swift | RB | CHI | 0.7124 | 21.0 | 14.57 | 21.85 | ✗ |
| 12 | Makai Lemon | WR | PHI | 0.7079 | 5.4 | 6.23 | 10.00 | ✗ |
| 13 | Chris Bell | WR | MIA | 0.7075 | 8.6 | 5.80 | 10.00 | ✗ |
| 14 | Travis Etienne | RB | NO | 0.7057 | 6.2 | 13.07 | 19.60 | ✗ |
| 15 | Laquon Treadwell | WR | IND | 0.7036 | 4.3 | 3.83 | 10.00 | ✗ |
| 16 | Kaytron Allen | RB | MIA | 0.7029 | 8.5 | 3.43 | 10.00 | ✗ |
| 17 | Luther Burden III | WR | CHI | 0.7019 | 3.7 | 12.43 | 18.65 | ✗ |
| 18 | Ryan Flournoy | WR | DAL | 0.7003 | 0.0 | 4.20 | 10.00 | ✗ |
| 19 | Derrick Henry | RB | BAL | 0.6964 | 0.4 | 9.87 | 14.80 | ✗ |
| 20 | Michael Mayer | TE | LV | 0.6963 | -- | 7.60 | 11.40 | DNP |
| 21 | Kalif Raymond | WR | CHI | 0.6914 | 1.7 | 7.13 | 10.70 | ✗ |
| 22 | Tre Tucker | WR | LV | 0.6906 | 1.3 | 9.53 | 14.30 | ✗ |
| 23 | Germie Bernard | WR | PIT | 0.6869 | 6.8 | 4.17 | 10.00 | ✗ |
| 24 | Raheim Sanders | RB | CLE | 0.6858 | 0.9 | 11.73 | 17.60 | ✗ |
| 25 | Rico Dowdle | RB | PIT | 0.6830 | 3.6 | 2.70 | 10.00 | ✗ |

## CANDIDATE: `odds_xgb_model_candidate_v3.joblib` (commit `312734a51c2919bd1a67f70c411c765d97d110cb`)

- Precision@10 (pooled): 2/10 = 0.2000  (2.2x QB/RB/WR/TE base rate)
- Precision@25 (pooled): 4/25 = 0.1600  (1.8x QB/RB/WR/TE base rate)
- Of the top 25: 4 actually spiked
- DNP: 1, no label produced: 0 -- both counted as non-hits above, not dropped from the denominator

*Per-position base rate is each position's own spike rate among all eligible players at that position -- a different, position-specific denominator from the pooled base rate above. Not directly comparable across positions or against the pooled figure; each row's lift is only meaningful against that row's own base rate.*

| Pos | Hits/N | Precision | Base rate | Lift |
|---|---:|---:|---:|---:|
| QB | 0/10 | 0.0000 | 0.0303 | n/a |
| RB | 3/10 | 0.3000 | 0.0947 | 3.2x |
| WR | 1/10 | 0.1000 | 0.0977 | 1.0x |
| TE | 3/10 | 0.3000 | 0.0933 | 3.2x |

| Rank | Name | Pos | Team | Predicted | Actual | Baseline | Threshold | Status |
|---:|---|---|---|---:|---:|---:|---:|:---:|
| 1 | Ollie Gordon II | RB | MIA | 0.9100 | 14.3 | 9.03 | 13.55 | ✓ |
| 2 | Cam Skattebo | RB | NYG | 0.9017 | 3.3 | 10.40 | 15.60 | ✗ |
| 3 | Raheim Sanders | RB | CLE | 0.8995 | 0.9 | 11.73 | 17.60 | ✗ |
| 4 | Chris Olave | WR | NO | 0.8973 | 15.4 | 14.47 | 21.70 | ✗ |
| 5 | Jaylen Wright | RB | MIA | 0.8972 | 1.3 | 6.07 | 10.00 | ✗ |
| 6 | DeVonta Smith | WR | PHI | 0.8954 | 5.9 | 10.63 | 15.95 | ✗ |
| 7 | Kyle Monangai | RB | CHI | 0.8948 | 7.3 | 11.80 | 17.70 | ✗ |
| 8 | Sean Tucker | RB | TB | 0.8942 | 20.4 | 7.90 | 11.85 | ✓ |
| 9 | Omarion Hampton | RB | LAC | 0.8873 | 9.8 | 7.97 | 11.95 | ✗ |
| 10 | CeeDee Lamb | WR | DAL | 0.8863 | 9.2 | 12.80 | 19.20 | ✗ |
| 11 | Michael Mayer | TE | LV | 0.8854 | -- | 7.60 | 11.40 | DNP |
| 12 | Kalif Raymond | WR | CHI | 0.8851 | 1.7 | 7.13 | 10.70 | ✗ |
| 13 | Jacory Croskey-Merritt | RB | WAS | 0.8847 | 20.7 | 8.90 | 13.35 | ✓ |
| 14 | Luther Burden III | WR | CHI | 0.8847 | 3.7 | 12.43 | 18.65 | ✗ |
| 15 | Sam LaPorta | TE | DET | 0.8842 | 4.0 | 3.97 | 10.00 | ✗ |
| 16 | Bhayshul Tuten | RB | JAX | 0.8836 | 11.5 | 11.37 | 17.05 | ✗ |
| 17 | Rico Dowdle | RB | PIT | 0.8823 | 3.6 | 2.70 | 10.00 | ✗ |
| 18 | Chris Bell | WR | MIA | 0.8811 | 8.6 | 5.80 | 10.00 | ✗ |
| 19 | Kaytron Allen | RB | MIA | 0.8804 | 8.5 | 3.43 | 10.00 | ✗ |
| 20 | Travis Etienne | RB | NO | 0.8778 | 6.2 | 13.07 | 19.60 | ✗ |
| 21 | Ryan Flournoy | WR | DAL | 0.8763 | 0.0 | 4.20 | 10.00 | ✗ |
| 22 | Garrett Wilson | WR | NYJ | 0.8762 | 22.1 | 10.73 | 16.10 | ✓ |
| 23 | Makai Lemon | WR | PHI | 0.8737 | 5.4 | 6.23 | 10.00 | ✗ |
| 24 | Derrick Henry | RB | BAL | 0.8725 | 0.4 | 9.87 | 14.80 | ✗ |
| 25 | Laquon Treadwell | WR | IND | 0.8704 | 4.3 | 3.83 | 10.00 | ✗ |
