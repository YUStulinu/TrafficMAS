# Experiment `waves`

280 runs, 10 seeds per configuration. Values are means ± 95% confidence interval (Student t).

Do green waves appear from local negotiation alone, without the zone coordinator? A platoon ratio of 1 is what lights that ignore the traffic would give. The last variants switch off what lets a junction look ahead: the platoon messages, the anticipation, and both plus the vehicles about to arrive.

## grid_light

| variant | Arrivals on green (share) | Platoon ratio (1 = random arrivals) | Vehicles in a green wave (share) | Avg. time in system (s) |
|---|---:|---:|---:|---:|
| fixed | 0.46 ± 0.00 | 1.05 ± 0.01 | 0.07 ± 0.00 | 123.1 ± 0.3 |
| actuated | 0.48 ± 0.00 | 1.22 ± 0.00 | 0.18 ± 0.00 | 92.7 ± 0.3 |
| max_pressure | 0.40 ± 0.01 | 0.95 ± 0.02 | 0.06 ± 0.00 | 113.4 ± 0.9 |
| **negotiation** | 0.39 ± 0.00 | 1.21 ± 0.01 | 0.07 ± 0.00 | 90.5 ± 0.2 |
| no_platoons | 0.39 ± 0.00 | 1.21 ± 0.01 | 0.07 ± 0.00 | 90.5 ± 0.2 |
| no_anticipation | 0.41 ± 0.00 | 1.15 ± 0.01 | 0.08 ± 0.00 | 91.2 ± 0.2 |
| queues_only | 0.34 ± 0.00 | 0.99 ± 0.00 | 0.04 ± 0.00 | 93.7 ± 0.3 |

Tests against **negotiation**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs fixed | vs actuated | vs max_pressure | vs no_platoons | vs no_anticipation | vs queues_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | 6.66e-12 | 0.0011 | 0.0011 | 0.0753 | 0.186 | 0.0011 | 0.0011 |
| Platoon ratio (1 = random arrivals) | 7.88e-12 | 0.0011 | 0.178 | 0.0011 | 0.521 | 0.0011 | 0.0011 |
| Vehicles in a green wave (share) | 6.28e-11 | 0.208 | 0.0011 | 0.0138 | 0.427 | 0.0011 | 0.0011 |
| Avg. time in system (s) | 3.03e-12 | 0.0011 | 0.0011 | 0.0011 | 0.85 | 0.00117 | 0.0011 |

Differences from **negotiation**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | fixed | actuated | max_pressure | no_platoons | no_anticipation | queues_only |
|---|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | +0.0732 ± 0.0054 (10↑ 0↓)* | +0.0931 ± 0.0057 (10↑ 0↓)* | +0.0093 ± 0.0080 (9↑ 1↓) | -0.0041 ± 0.0057 (5↑ 5↓) | +0.0228 ± 0.0060 (10↑ 0↓)* | -0.0533 ± 0.0051 (0↑ 10↓)* |
| Platoon ratio (1 = random arrivals) | -0.166 ± 0.015 (0↑ 10↓)* | +0.009 ± 0.015 (6↑ 4↓) | -0.259 ± 0.021 (0↑ 10↓)* | -0.006 ± 0.016 (5↑ 5↓) | -0.061 ± 0.016 (0↑ 10↓)* | -0.219 ± 0.013 (0↑ 10↓)* |
| Vehicles in a green wave (share) | -0.0028 ± 0.0038 (2↑ 8↓) | +0.1110 ± 0.0049 (10↑ 0↓)* | -0.0074 ± 0.0043 (1↑ 9↓) | -0.0007 ± 0.0034 (5↑ 5↓) | +0.0112 ± 0.0038 (10↑ 0↓)* | -0.0273 ± 0.0032 (0↑ 10↓)* |
| Avg. time in system (s) | +32.58 ± 0.25 (10↑ 0↓)* | +2.18 ± 0.15 (10↑ 0↓)* | +22.94 ± 0.82 (10↑ 0↓)* | +0.03 ± 0.15 (5↑ 5↓) | +0.71 ± 0.17 (10↑ 0↓)* | +3.26 ± 0.19 (10↑ 0↓)* |

## grid_rush_hour

| variant | Arrivals on green (share) | Platoon ratio (1 = random arrivals) | Vehicles in a green wave (share) | Avg. time in system (s) |
|---|---:|---:|---:|---:|
| fixed | 0.45 ± 0.00 | 1.02 ± 0.00 | 0.02 ± 0.00 | 169.2 ± 3.1 |
| actuated | 0.47 ± 0.00 | 1.08 ± 0.01 | 0.04 ± 0.00 | 151.1 ± 2.2 |
| max_pressure | 0.41 ± 0.00 | 0.98 ± 0.01 | 0.01 ± 0.00 | 152.7 ± 2.2 |
| **negotiation** | 0.38 ± 0.00 | 1.04 ± 0.00 | 0.01 ± 0.00 | 141.5 ± 1.9 |
| no_platoons | 0.37 ± 0.00 | 1.03 ± 0.00 | 0.01 ± 0.00 | 141.6 ± 1.8 |
| no_anticipation | 0.38 ± 0.00 | 1.03 ± 0.01 | 0.01 ± 0.00 | 141.6 ± 1.8 |
| queues_only | 0.36 ± 0.00 | 1.00 ± 0.01 | 0.01 ± 0.00 | 142.4 ± 1.9 |

Tests against **negotiation**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs fixed | vs actuated | vs max_pressure | vs no_platoons | vs no_anticipation | vs queues_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | 3.13e-12 | 0.0011 | 0.0011 | 0.0011 | 0.00565 | 0.104 | 0.0011 |
| Platoon ratio (1 = random arrivals) | 1.01e-11 | 0.0011 | 0.0011 | 0.0011 | 0.0044 | 0.089 | 0.0011 |
| Vehicles in a green wave (share) | 2.23e-11 | 0.0011 | 0.0011 | 0.0011 | 0.97 | 0.0423 | 0.00661 |
| Avg. time in system (s) | 5.9e-10 | 0.0011 | 0.0011 | 0.0011 | 1 | 1 | 1 |

Differences from **negotiation**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | fixed | actuated | max_pressure | no_platoons | no_anticipation | queues_only |
|---|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | +0.0706 ± 0.0015 (10↑ 0↓)* | +0.0874 ± 0.0028 (10↑ 0↓)* | +0.0335 ± 0.0045 (10↑ 0↓)* | -0.0053 ± 0.0022 (1↑ 9↓)* | +0.0021 ± 0.0025 (7↑ 3↓) | -0.0167 ± 0.0028 (0↑ 10↓)* |
| Platoon ratio (1 = random arrivals) | -0.0197 ± 0.0045 (0↑ 10↓)* | +0.0366 ± 0.0051 (10↑ 0↓)* | -0.061 ± 0.011 (0↑ 10↓)* | -0.0110 ± 0.0051 (1↑ 9↓)* | -0.0053 ± 0.0064 (3↑ 7↓) | -0.0436 ± 0.0071 (0↑ 10↓)* |
| Vehicles in a green wave (share) | +0.00973 ± 0.00087 (10↑ 0↓)* | +0.03594 ± 0.00092 (10↑ 0↓)* | +0.0076 ± 0.0011 (10↑ 0↓)* | +0.00011 ± 0.00072 (5↑ 5↓) | +0.00092 ± 0.00048 (9↑ 1↓)* | -0.00133 ± 0.00062 (0↑ 10↓)* |
| Avg. time in system (s) | +27.7 ± 2.7 (10↑ 0↓)* | +9.5 ± 1.6 (10↑ 0↓)* | +11.18 ± 0.77 (10↑ 0↓)* | +0.02 ± 0.40 (6↑ 4↓) | +0.08 ± 0.31 (6↑ 4↓) | +0.87 ± 0.41 (10↑ 0↓)* |

## grid_heavy

| variant | Arrivals on green (share) | Platoon ratio (1 = random arrivals) | Vehicles in a green wave (share) | Avg. time in system (s) |
|---|---:|---:|---:|---:|
| fixed | 0.45 ± 0.00 | 1.01 ± 0.00 | 0.00 ± 0.00 | 173.5 ± 2.1 |
| actuated | 0.45 ± 0.00 | 1.03 ± 0.01 | 0.01 ± 0.00 | 166.9 ± 1.7 |
| max_pressure | 0.41 ± 0.00 | 0.98 ± 0.00 | 0.00 ± 0.00 | 163.5 ± 1.7 |
| **negotiation** | 0.39 ± 0.00 | 1.02 ± 0.00 | 0.00 ± 0.00 | 156.4 ± 1.4 |
| no_platoons | 0.39 ± 0.00 | 1.01 ± 0.00 | 0.00 ± 0.00 | 156.8 ± 1.5 |
| no_anticipation | 0.39 ± 0.00 | 1.01 ± 0.00 | 0.00 ± 0.00 | 156.6 ± 1.6 |
| queues_only | 0.39 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 157.1 ± 1.4 |

Tests against **negotiation**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs fixed | vs actuated | vs max_pressure | vs no_platoons | vs no_anticipation | vs queues_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | 3.59e-11 | 0.0011 | 0.0011 | 0.0011 | 0.108 | 0.91 | 0.00175 |
| Platoon ratio (1 = random arrivals) | 9.1e-10 | 0.0219 | 0.0144 | 0.0011 | 0.0903 | 0.427 | 0.00165 |
| Vehicles in a green wave (share) | 2.99e-10 | 0.0011 | 0.0011 | 0.0011 | 1 | 0.819 | 1 |
| Avg. time in system (s) | 4.58e-10 | 0.0011 | 0.0011 | 0.0011 | 1 | 1 | 1 |

Differences from **negotiation**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | fixed | actuated | max_pressure | no_platoons | no_anticipation | queues_only |
|---|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | +0.0557 ± 0.0012 (10↑ 0↓)* | +0.0627 ± 0.0033 (10↑ 0↓)* | +0.0223 ± 0.0022 (10↑ 0↓)* | -0.0022 ± 0.0023 (2↑ 8↓) | -0.0002 ± 0.0026 (6↑ 4↓) | -0.0052 ± 0.0017 (0↑ 10↓)* |
| Platoon ratio (1 = random arrivals) | -0.0066 ± 0.0037 (2↑ 8↓)* | +0.0121 ± 0.0066 (9↑ 1↓)* | -0.0353 ± 0.0061 (0↑ 10↓)* | -0.0051 ± 0.0053 (2↑ 8↓) | -0.0026 ± 0.0063 (5↑ 5↓) | -0.0143 ± 0.0042 (0↑ 10↓)* |
| Vehicles in a green wave (share) | +0.00384 ± 0.00029 (10↑ 0↓)* | +0.01118 ± 0.00082 (10↑ 0↓)* | +0.00259 ± 0.00060 (10↑ 0↓)* | +0.00009 ± 0.00015 (7↑ 3↓) | +0.00013 ± 0.00024 (6↑ 4↓) | -0.00006 ± 0.00025 (5↑ 5↓) |
| Avg. time in system (s) | +17.1 ± 1.1 (10↑ 0↓)* | +10.55 ± 0.68 (10↑ 0↓)* | +7.14 ± 0.63 (10↑ 0↓)* | +0.38 ± 0.40 (8↑ 2↓) | +0.16 ± 0.38 (6↑ 4↓) | +0.73 ± 0.47 (8↑ 2↓) |

## craiova_center

| variant | Arrivals on green (share) | Platoon ratio (1 = random arrivals) | Vehicles in a green wave (share) | Avg. time in system (s) |
|---|---:|---:|---:|---:|
| fixed | 0.53 ± 0.02 | 1.21 ± 0.05 | 0.06 ± 0.01 | 322.7 ± 11.7 |
| actuated | 0.60 ± 0.01 | 1.21 ± 0.01 | 0.26 ± 0.01 | 165.1 ± 2.5 |
| max_pressure | 0.38 ± 0.02 | 0.86 ± 0.04 | 0.04 ± 0.00 | 207.9 ± 4.8 |
| **negotiation** | 0.54 ± 0.01 | 1.19 ± 0.01 | 0.19 ± 0.01 | 160.7 ± 1.0 |
| no_platoons | 0.54 ± 0.00 | 1.19 ± 0.01 | 0.19 ± 0.00 | 160.5 ± 1.0 |
| no_anticipation | 0.55 ± 0.00 | 1.11 ± 0.01 | 0.17 ± 0.01 | 166.2 ± 0.9 |
| queues_only | 0.44 ± 0.00 | 0.94 ± 0.01 | 0.10 ± 0.00 | 171.4 ± 1.0 |

Tests against **negotiation**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs fixed | vs actuated | vs max_pressure | vs no_platoons | vs no_anticipation | vs queues_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | 1.15e-10 | 0.689 | 0.0011 | 0.0011 | 0.689 | 0.0634 | 0.0011 |
| Platoon ratio (1 = random arrivals) | 3.01e-10 | 1 | 0.312 | 0.0011 | 1 | 0.0011 | 0.0011 |
| Vehicles in a green wave (share) | 3.76e-12 | 0.0011 | 0.0011 | 0.0011 | 0.734 | 0.00263 | 0.0011 |
| Avg. time in system (s) | 7.53e-12 | 0.0011 | 0.00341 | 0.0011 | 0.791 | 0.0011 | 0.0011 |

Differences from **negotiation**, seed by seed: a seed gives every variant the same traffic, so each run is compared with the reference run of its own seed. Mean difference ± 95% confidence interval, then the number of seeds in which the variant is higher (↑) and lower (↓). * p < 0.01 (paired t-test, Holm-corrected per metric).

| metric | fixed | actuated | max_pressure | no_platoons | no_anticipation | queues_only |
|---|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | -0.005 ± 0.022 (5↑ 5↓) | +0.0567 ± 0.0058 (10↑ 0↓)* | -0.164 ± 0.019 (0↑ 10↓)* | -0.0020 ± 0.0029 (3↑ 7↓) | +0.0077 ± 0.0035 (9↑ 1↓)* | -0.1030 ± 0.0071 (0↑ 10↓)* |
| Platoon ratio (1 = random arrivals) | +0.015 ± 0.049 (6↑ 4↓) | +0.011 ± 0.011 (8↑ 2↓) | -0.332 ± 0.047 (0↑ 10↓)* | -0.0021 ± 0.0069 (4↑ 6↓) | -0.085 ± 0.011 (0↑ 10↓)* | -0.258 ± 0.014 (0↑ 10↓)* |
| Vehicles in a green wave (share) | -0.135 ± 0.010 (0↑ 10↓)* | +0.0659 ± 0.0090 (10↑ 0↓)* | -0.1505 ± 0.0093 (0↑ 10↓)* | +0.0018 ± 0.0077 (7↑ 3↓) | -0.0200 ± 0.0052 (0↑ 10↓)* | -0.0894 ± 0.0056 (0↑ 10↓)* |
| Avg. time in system (s) | +162 ± 11 (10↑ 0↓)* | +4.4 ± 2.1 (10↑ 0↓)* | +47.2 ± 4.4 (10↑ 0↓)* | -0.14 ± 0.40 (3↑ 7↓) | +5.46 ± 0.21 (10↑ 0↓)* | +10.71 ± 0.28 (10↑ 0↓)* |
