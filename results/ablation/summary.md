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
