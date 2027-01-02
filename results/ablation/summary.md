# Experiment `ablation`

280 runs, 10 seeds per configuration. Values are means ± 95% confidence interval (Student t).

Remove one mechanism at a time to see what each contributes. In no_traffic_info the drivers hear neither the congestion broadcasts nor each other's intentions, so nobody re-routes and everybody drives the usual free-flow route (closed roads are still announced).

## grid_heavy

| variant | Avg. time in system (s) | Avg. waiting time (s) | Avg. queue per approach (veh) | Spillback (link-seconds) | Fairness (Jain index) | Messages per agent per minute |
|---|---:|---:|---:|---:|---:|---:|
| **full** | 156.5 ± 1.4 | 90.3 ± 1.4 | 6.81 ± 0.13 | 0.00 ± 0.00 | 0.78 ± 0.01 | 20.6 ± 0.1 |
| no_coordinator | 156.4 ± 1.4 | 90.2 ± 1.3 | 6.80 ± 0.12 | 0.00 ± 0.00 | 0.78 ± 0.00 | 20.6 ± 0.1 |
| no_bids | 156.6 ± 1.5 | 90.4 ± 1.5 | 6.82 ± 0.13 | 0.00 ± 0.00 | 0.78 ± 0.00 | 20.4 ± 0.1 |
| no_credits | 156.5 ± 1.4 | 90.3 ± 1.4 | 6.81 ± 0.13 | 0.00 ± 0.00 | 0.78 ± 0.01 | 20.6 ± 0.1 |
| no_platoons | 156.8 ± 1.5 | 90.6 ± 1.5 | 6.82 ± 0.12 | 0.00 ± 0.00 | 0.78 ± 0.01 | 14.4 ± 0.1 |
| no_commitment | 500.1 ± 12.6 | 430.1 ± 12.2 | 20.9 ± 0.3 | 46213 ± 3746 | 0.74 ± 0.02 | 87.2 ± 6.3 |
| no_traffic_info | 1204 ± 27 | 652.5 ± 19.8 | 24.0 ± 0.3 | 102681 ± 1856 | 0.54 ± 0.01 | 15.3 ± 0.2 |

Tests against **full**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs no_coordinator | vs no_bids | vs no_credits | vs no_platoons | vs no_commitment | vs no_traffic_info |
|---|---:|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | 8.02e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Avg. waiting time (s) | 8.13e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Avg. queue per approach (veh) | 8.42e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Spillback (link-seconds) | 8.81e-13 | 1 | 1 | 1 | 1 | 0.000383 | 0.000383 |
| Fairness (Jain index) | 4.79e-07 | 1 | 1 | 1 | 1 | 0.00504 | 0.0011 |
| Messages per agent per minute | 4.08e-11 | 1 | 0.00848 | 1 | 0.0011 | 0.0011 | 0.0011 |

Differences from **full**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | no_coordinator | no_bids | no_credits | no_platoons | no_commitment | no_traffic_info |
|---|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | -0.06 ± 0.14 (0↑ 1↓) | +0.13 ± 0.16 (5↑ 0↓) | identical | +0.31 ± 0.37 (8↑ 2↓) | +344 ± 12 (10↑ 0↓)* | +1048 ± 27 (10↑ 0↓)* |
| Avg. waiting time (s) | -0.06 ± 0.14 (0↑ 1↓) | +0.13 ± 0.16 (5↑ 0↓) | identical | +0.31 ± 0.37 (8↑ 2↓) | +340 ± 11 (10↑ 0↓)* | +562 ± 20 (10↑ 0↓)* |
| Avg. queue per approach (veh) | -0.0034 ± 0.0076 (0↑ 1↓) | +0.011 ± 0.012 (4↑ 1↓) | identical | +0.019 ± 0.025 (8↑ 2↓) | +14.05 ± 0.24 (10↑ 0↓)* | +17.15 ± 0.22 (10↑ 0↓)* |
| Spillback (link-seconds) | identical | identical | identical | identical | +46213 ± 3746 (10↑ 0↓)* | +102681 ± 1856 (10↑ 0↓)* |
| Fairness (Jain index) | +0.0005 ± 0.0011 (1↑ 0↓) | +0.0008 ± 0.0011 (4↑ 1↓) | identical | +0.0007 ± 0.0031 (6↑ 4↓) | -0.038 ± 0.020 (1↑ 9↓)* | -0.245 ± 0.014 (0↑ 10↓)* |
| Messages per agent per minute | -0.008 ± 0.019 (0↑ 1↓) | -0.180 ± 0.053 (0↑ 10↓)* | identical | -6.159 ± 0.056 (0↑ 10↓)* | +66.6 ± 6.3 (10↑ 0↓)* | -5.33 ± 0.19 (0↑ 10↓)* |

## grid_rush_hour

| variant | Avg. time in system (s) | Avg. waiting time (s) | Avg. queue per approach (veh) | Spillback (link-seconds) | Fairness (Jain index) | Messages per agent per minute |
|---|---:|---:|---:|---:|---:|---:|
| **full** | 141.6 ± 1.9 | 73.5 ± 1.9 | 4.07 ± 0.12 | 0.00 ± 0.00 | 0.78 ± 0.01 | 16.2 ± 0.1 |
| no_coordinator | 141.5 ± 1.9 | 73.4 ± 1.9 | 4.06 ± 0.12 | 0.00 ± 0.00 | 0.78 ± 0.01 | 16.2 ± 0.1 |
| no_bids | 141.6 ± 1.9 | 73.4 ± 1.8 | 4.07 ± 0.11 | 0.00 ± 0.00 | 0.78 ± 0.01 | 16.1 ± 0.1 |
| no_credits | 141.6 ± 1.9 | 73.5 ± 1.9 | 4.07 ± 0.12 | 0.00 ± 0.00 | 0.78 ± 0.01 | 16.2 ± 0.1 |
| no_platoons | 141.6 ± 1.8 | 73.4 ± 1.8 | 4.07 ± 0.12 | 0.00 ± 0.00 | 0.78 ± 0.01 | 12.1 ± 0.1 |
| no_commitment | 340.9 ± 11.1 | 272.4 ± 11.1 | 10.5 ± 0.2 | 18332 ± 1469 | 0.54 ± 0.01 | 44.1 ± 3.4 |
| no_traffic_info | 625.0 ± 21.3 | 449.1 ± 4.7 | 12.0 ± 0.5 | 40729 ± 2236 | 0.43 ± 0.01 | 11.8 ± 0.2 |

Tests against **full**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs no_coordinator | vs no_bids | vs no_credits | vs no_platoons | vs no_commitment | vs no_traffic_info |
|---|---:|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | 9.08e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Avg. waiting time (s) | 9.08e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Avg. queue per approach (veh) | 9.24e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Spillback (link-seconds) | 8.81e-13 | 1 | 1 | 1 | 1 | 0.000383 | 0.000383 |
| Fairness (Jain index) | 7.93e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Messages per agent per minute | 2.68e-10 | 1 | 0.267 | 1 | 0.0011 | 0.0011 | 0.0011 |

Differences from **full**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | no_coordinator | no_bids | no_credits | no_platoons | no_commitment | no_traffic_info |
|---|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | -0.10 ± 0.14 (0↑ 4↓) | -0.03 ± 0.13 (1↑ 4↓) | identical | -0.05 ± 0.37 (6↑ 4↓) | +199.3 ± 9.5 (10↑ 0↓)* | +483 ± 20 (10↑ 0↓)* |
| Avg. waiting time (s) | -0.10 ± 0.14 (0↑ 4↓) | -0.03 ± 0.13 (1↑ 4↓) | identical | -0.04 ± 0.37 (6↑ 4↓) | +198.9 ± 9.5 (10↑ 0↓)* | +375.6 ± 4.8 (10↑ 0↓)* |
| Avg. queue per approach (veh) | -0.0057 ± 0.0079 (0↑ 3↓) | -0.003 ± 0.010 (3↑ 2↓) | identical | -0.001 ± 0.020 (5↑ 5↓) | +6.46 ± 0.18 (10↑ 0↓)* | +7.91 ± 0.48 (10↑ 0↓)* |
| Spillback (link-seconds) | identical | identical | identical | identical | +18332 ± 1469 (10↑ 0↓)* | +40729 ± 2236 (10↑ 0↓)* |
| Fairness (Jain index) | -0.0004 ± 0.0012 (1↑ 3↓) | -0.00028 ± 0.00060 (2↑ 3↓) | identical | +0.0044 ± 0.0045 (6↑ 4↓) | -0.242 ± 0.016 (0↑ 10↓)* | -0.347 ± 0.014 (0↑ 10↓)* |
| Messages per agent per minute | +0.016 ± 0.020 (4↑ 0↓) | -0.109 ± 0.031 (0↑ 10↓)* | identical | -4.140 ± 0.065 (0↑ 10↓)* | +27.9 ± 3.3 (10↑ 0↓)* | -4.40 ± 0.22 (0↑ 10↓)* |

## grid_incident

| variant | Avg. time in system (s) | Avg. waiting time (s) | Avg. queue per approach (veh) | Spillback (link-seconds) | Fairness (Jain index) | Messages per agent per minute |
|---|---:|---:|---:|---:|---:|---:|
| **full** | 113.5 ± 1.1 | 47.5 ± 1.0 | 2.29 ± 0.06 | 0.00 ± 0.00 | 0.65 ± 0.04 | 13.9 ± 0.1 |
| no_coordinator | 113.5 ± 1.1 | 47.4 ± 1.0 | 2.29 ± 0.06 | 0.00 ± 0.00 | 0.65 ± 0.04 | 13.9 ± 0.1 |
| no_bids | 113.5 ± 1.1 | 47.5 ± 1.0 | 2.29 ± 0.06 | 0.00 ± 0.00 | 0.65 ± 0.04 | 13.8 ± 0.1 |
| no_credits | 113.5 ± 1.1 | 47.5 ± 1.0 | 2.29 ± 0.06 | 0.00 ± 0.00 | 0.65 ± 0.04 | 13.9 ± 0.1 |
| no_platoons | 114.0 ± 1.2 | 47.9 ± 1.2 | 2.31 ± 0.06 | 0.00 ± 0.00 | 0.65 ± 0.04 | 10.8 ± 0.1 |
| no_commitment | 150.4 ± 3.6 | 84.0 ± 3.5 | 3.91 ± 0.16 | 1642 ± 122 | 0.28 ± 0.02 | 14.6 ± 0.2 |
| no_traffic_info | 297.2 ± 11.9 | 232.1 ± 11.8 | 7.64 ± 0.19 | 19306 ± 1144 | 0.33 ± 0.00 | 9.68 ± 0.11 |

Tests against **full**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs no_coordinator | vs no_bids | vs no_credits | vs no_platoons | vs no_commitment | vs no_traffic_info |
|---|---:|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | 6.3e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Avg. waiting time (s) | 6.3e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Avg. queue per approach (veh) | 7.25e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Spillback (link-seconds) | 8.81e-13 | 1 | 1 | 1 | 1 | 0.000383 | 0.000383 |
| Fairness (Jain index) | 9.12e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Messages per agent per minute | 3.27e-10 | 1 | 1 | 1 | 0.0011 | 0.0011 | 0.0011 |

Differences from **full**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | no_coordinator | no_bids | no_credits | no_platoons | no_commitment | no_traffic_info |
|---|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | -0.035 ± 0.080 (0↑ 1↓) | identical | identical | +0.49 ± 0.22 (10↑ 0↓)* | +36.9 ± 2.7 (10↑ 0↓)* | +184 ± 11 (10↑ 0↓)* |
| Avg. waiting time (s) | -0.034 ± 0.077 (0↑ 1↓) | identical | identical | +0.48 ± 0.21 (10↑ 0↓)* | +36.6 ± 2.7 (10↑ 0↓)* | +185 ± 11 (10↑ 0↓)* |
| Avg. queue per approach (veh) | -0.0010 ± 0.0022 (0↑ 1↓) | identical | identical | +0.022 ± 0.011 (9↑ 1↓)* | +1.62 ± 0.12 (10↑ 0↓)* | +5.35 ± 0.17 (10↑ 0↓)* |
| Spillback (link-seconds) | identical | identical | identical | identical | +1642 ± 122 (10↑ 0↓)* | +19306 ± 1144 (10↑ 0↓)* |
| Fairness (Jain index) | -0.0005 ± 0.0012 (0↑ 1↓) | identical | identical | -0.003 ± 0.012 (5↑ 5↓) | -0.366 ± 0.045 (0↑ 10↓)* | -0.315 ± 0.037 (0↑ 10↓)* |
| Messages per agent per minute | +0.0035 ± 0.0084 (1↑ 1↓) | -0.023 ± 0.012 (0↑ 9↓)* | identical | -3.041 ± 0.053 (0↑ 10↓)* | +0.71 ± 0.16 (10↑ 0↓)* | -4.20 ± 0.14 (0↑ 10↓)* |

## craiova_center

| variant | Avg. time in system (s) | Avg. waiting time (s) | Avg. queue per approach (veh) | Spillback (link-seconds) | Fairness (Jain index) | Messages per agent per minute |
|---|---:|---:|---:|---:|---:|---:|
| **full** | 160.7 ± 1.0 | 36.1 ± 0.7 | 0.44 ± 0.01 | 21.0 ± 30.6 | 0.54 ± 0.01 | 6.84 ± 0.01 |
| no_coordinator | 160.7 ± 1.0 | 36.1 ± 0.7 | 0.44 ± 0.01 | 21.0 ± 30.6 | 0.54 ± 0.01 | 6.84 ± 0.01 |
| no_bids | 160.7 ± 1.0 | 36.1 ± 0.7 | 0.44 ± 0.01 | 21.0 ± 30.6 | 0.54 ± 0.01 | 6.84 ± 0.01 |
| no_credits | 160.7 ± 1.0 | 36.1 ± 0.7 | 0.44 ± 0.01 | 21.0 ± 30.6 | 0.54 ± 0.01 | 6.84 ± 0.01 |
| no_platoons | 160.5 ± 1.0 | 35.9 ± 0.8 | 0.44 ± 0.01 | 25.0 ± 31.3 | 0.54 ± 0.01 | 6.54 ± 0.01 |
| no_commitment | 211.9 ± 16.3 | 87.1 ± 16.2 | 0.79 ± 0.10 | 7834 ± 2348 | 0.15 ± 0.04 | 7.42 ± 0.27 |
| no_traffic_info | 176.6 ± 5.3 | 52.7 ± 5.0 | 0.63 ± 0.06 | 183.0 ± 160.6 | 0.29 ± 0.05 | 6.21 ± 0.01 |

Tests against **full**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs no_coordinator | vs no_bids | vs no_credits | vs no_platoons | vs no_commitment | vs no_traffic_info |
|---|---:|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | 9.79e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Avg. waiting time (s) | 9.6e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Avg. queue per approach (veh) | 1.12e-07 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Spillback (link-seconds) | 2.37e-06 | 1 | 1 | 1 | 1 | 0.00079 | 0.119 |
| Fairness (Jain index) | 9.92e-08 | 1 | 1 | 1 | 1 | 0.0011 | 0.0011 |
| Messages per agent per minute | 3.31e-10 | 1 | 1 | 1 | 0.0011 | 0.0011 | 0.0011 |

Differences from **full**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | no_coordinator | no_bids | no_credits | no_platoons | no_commitment | no_traffic_info |
|---|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | identical | identical | identical | -0.14 ± 0.40 (3↑ 7↓) | +51 ± 16 (10↑ 0↓)* | +15.9 ± 4.5 (10↑ 0↓)* |
| Avg. waiting time (s) | identical | identical | identical | -0.15 ± 0.41 (3↑ 7↓) | +51 ± 16 (10↑ 0↓)* | +16.7 ± 4.5 (10↑ 0↓)* |
| Avg. queue per approach (veh) | identical | identical | identical | -0.0017 ± 0.0041 (3↑ 7↓) | +0.352 ± 0.096 (10↑ 0↓)* | +0.188 ± 0.051 (10↑ 0↓)* |
| Spillback (link-seconds) | identical | identical | identical | +4.0 ± 7.7 (3↑ 1↓) | +7813 ± 2343 (10↑ 0↓)* | +162 ± 141 (8↑ 0↓) |
| Fairness (Jain index) | identical | identical | identical | +0.0014 ± 0.0058 (6↑ 4↓) | -0.384 ± 0.040 (0↑ 10↓)* | -0.248 ± 0.049 (0↑ 10↓)* |
| Messages per agent per minute | -0.00032 ± 0.00036 (0↑ 5↓) | -0.0020 ± 0.0017 (0↑ 9↓) | identical | -0.2992 ± 0.0040 (0↑ 10↓)* | +0.58 ± 0.27 (10↑ 0↓)* | -0.6331 ± 0.0100 (0↑ 10↓)* |
