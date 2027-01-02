# Experiment `robustness`

140 runs, 10 seeds per configuration. Values are means ± 95% confidence interval (Student t).

Negotiation over an unreliable radio: message latency and message loss on the bus. Max-pressure needs no messages and is shown as the reference point.

## grid_rush_hour

| variant | Avg. time in system (s) | Avg. waiting time (s) | Spillback (link-seconds) | Ambulance response time (s) | Messages per agent per minute |
|---|---:|---:|---:|---:|---:|
| **ideal** | 141.6 ± 1.9 | 73.5 ± 1.9 | 0.00 ± 0.00 | - | 16.2 ± 0.1 |
| latency_1s | 141.4 ± 1.9 | 73.3 ± 1.9 | 0.00 ± 0.00 | - | 16.2 ± 0.1 |
| latency_3s | 141.6 ± 1.7 | 73.4 ± 1.7 | 0.00 ± 0.00 | - | 16.3 ± 0.1 |
| loss_10pct | 141.4 ± 2.0 | 73.3 ± 1.9 | 3.00 ± 4.83 | - | 16.2 ± 0.1 |
| loss_30pct | 141.8 ± 2.0 | 73.6 ± 1.9 | 2.00 ± 3.02 | - | 16.2 ± 0.1 |
| loss_50pct | 142.4 ± 2.0 | 74.2 ± 2.0 | 2.00 ± 4.52 | - | 16.1 ± 0.1 |
| max_pressure | 152.7 ± 2.2 | 84.5 ± 2.2 | 45.0 ± 45.0 | - | 12.4 ± 0.1 |

Tests against **ideal**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs latency_1s | vs latency_3s | vs loss_10pct | vs loss_30pct | vs loss_50pct | vs max_pressure |
|---|---:|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | 0.000226 | 1 | 1 | 1 | 1 | 1 | 0.0011 |
| Avg. waiting time (s) | 0.000226 | 1 | 1 | 1 | 1 | 1 | 0.0011 |
| Spillback (link-seconds) | 0.0013 | 1 | 1 | 0.837 | 0.837 | 1 | 0.0357 |
| Ambulance response time (s) | - | - | - | - | - | - | - |
| Messages per agent per minute | 9.92e-05 | 1 | 1 | 1 | 1 | 1 | 0.0011 |

Differences from **ideal**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | latency_1s | latency_3s | loss_10pct | loss_30pct | loss_50pct | max_pressure |
|---|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | -0.20 ± 0.50 (6↑ 4↓) | -0.01 ± 0.43 (6↑ 4↓) | -0.20 ± 0.38 (5↑ 5↓) | +0.17 ± 0.58 (6↑ 4↓) | +0.80 ± 0.65 (8↑ 2↓) | +11.08 ± 0.78 (10↑ 0↓)* |
| Avg. waiting time (s) | -0.20 ± 0.49 (6↑ 4↓) | -0.02 ± 0.43 (6↑ 4↓) | -0.20 ± 0.38 (5↑ 5↓) | +0.14 ± 0.57 (6↑ 4↓) | +0.76 ± 0.64 (8↑ 2↓) | +11.01 ± 0.78 (10↑ 0↓)* |
| Spillback (link-seconds) | identical | identical | +3.0 ± 4.8 (2↑ 0↓) | +2.0 ± 3.0 (2↑ 0↓) | +2.0 ± 4.5 (1↑ 0↓) | +45 ± 45 (6↑ 0↓) |
| Ambulance response time (s) | - | - | - | - | - | - |
| Messages per agent per minute | +0.028 ± 0.048 (6↑ 4↓) | +0.084 ± 0.037 (9↑ 1↓)* | +0.002 ± 0.071 (7↑ 3↓) | -0.014 ± 0.049 (4↑ 6↓) | -0.048 ± 0.063 (5↑ 5↓) | -3.81 ± 0.11 (0↑ 10↓)* |

## craiova_center

| variant | Avg. time in system (s) | Avg. waiting time (s) | Spillback (link-seconds) | Ambulance response time (s) | Messages per agent per minute |
|---|---:|---:|---:|---:|---:|
| **ideal** | 160.7 ± 1.0 | 36.1 ± 0.7 | 21.0 ± 30.6 | 102.8 ± 13.9 | 6.84 ± 0.01 |
| latency_1s | 160.8 ± 1.1 | 36.2 ± 0.8 | 20.0 ± 26.8 | 102.0 ± 13.7 | 6.85 ± 0.01 |
| latency_3s | 160.9 ± 1.1 | 36.3 ± 0.8 | 27.0 ± 40.2 | 102.6 ± 13.8 | 6.85 ± 0.01 |
| loss_10pct | 160.9 ± 0.9 | 36.3 ± 0.7 | 35.0 ± 56.3 | 102.4 ± 13.7 | 6.84 ± 0.01 |
| loss_30pct | 161.1 ± 1.0 | 36.5 ± 0.8 | 26.0 ± 37.0 | 102.1 ± 13.8 | 6.84 ± 0.01 |
| loss_50pct | 161.4 ± 1.1 | 36.9 ± 0.8 | 24.0 ± 30.0 | 102.4 ± 14.0 | 6.83 ± 0.01 |
| max_pressure | 207.9 ± 4.8 | 82.8 ± 4.7 | 2697 ± 933 | 109.7 ± 15.1 | 6.62 ± 0.05 |

Tests against **ideal**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs latency_1s | vs latency_3s | vs loss_10pct | vs loss_30pct | vs loss_50pct | vs max_pressure |
|---|---:|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | 0.000136 | 1 | 1 | 1 | 1 | 0.81 | 0.0011 |
| Avg. waiting time (s) | 0.000117 | 1 | 1 | 1 | 1 | 0.606 | 0.0011 |
| Spillback (link-seconds) | 2.38e-05 | 1 | 1 | 1 | 1 | 1 | 0.00079 |
| Ambulance response time (s) | 0.863 | 1 | 1 | 1 | 1 | 1 | 1 |
| Messages per agent per minute | 2.77e-05 | 1 | 1 | 1 | 1 | 1 | 0.0011 |

Differences from **ideal**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | latency_1s | latency_3s | loss_10pct | loss_30pct | loss_50pct | max_pressure |
|---|---:|---:|---:|---:|---:|---:|
| Avg. time in system (s) | +0.13 ± 0.41 (5↑ 5↓) | +0.20 ± 0.34 (6↑ 4↓) | +0.24 ± 0.31 (8↑ 2↓) | +0.37 ± 0.39 (7↑ 3↓) | +0.73 ± 0.32 (10↑ 0↓)* | +47.2 ± 4.4 (10↑ 0↓)* |
| Avg. waiting time (s) | +0.12 ± 0.40 (5↑ 5↓) | +0.20 ± 0.34 (6↑ 4↓) | +0.25 ± 0.32 (8↑ 2↓) | +0.40 ± 0.41 (7↑ 3↓) | +0.81 ± 0.31 (10↑ 0↓)* | +46.8 ± 4.4 (10↑ 0↓)* |
| Spillback (link-seconds) | -1.0 ± 7.9 (2↑ 1↓) | +6 ± 11 (2↑ 0↓) | +14 ± 29 (3↑ 1↓) | +5 ± 12 (2↑ 1↓) | +3.0 ± 7.6 (4↑ 1↓) | +2676 ± 930 (10↑ 0↓)* |
| Ambulance response time (s) | -0.82 ± 0.97 (2↑ 8↓) | -0.18 ± 0.97 (4↑ 6↓) | -0.43 ± 0.84 (4↑ 6↓) | -0.7 ± 1.1 (4↑ 6↓) | -0.4 ± 2.0 (4↑ 6↓) | +6.9 ± 3.2 (10↑ 0↓)* |
| Messages per agent per minute | +0.0047 ± 0.0025 (9↑ 1↓) | +0.0074 ± 0.0039 (9↑ 1↓) | +0.0010 ± 0.0053 (5↑ 5↓) | -0.0037 ± 0.0059 (4↑ 6↓) | -0.0074 ± 0.0057 (1↑ 9↓) | -0.225 ± 0.048 (0↑ 10↓)* |
