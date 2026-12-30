# Experiment `waves`

280 runs, 10 seeds per configuration. Values are means ± 95% confidence interval (Student t).

Do green waves appear from local negotiation alone, without the zone coordinator? A platoon ratio of 1 is what lights that ignore the traffic would give. The last variants switch off what lets a junction look ahead: the platoon messages, the anticipation, and both plus the vehicles about to arrive.

## grid_light

| variant | Arrivals on green (share) | Platoon ratio (1 = random arrivals) | Vehicles in a green wave (share) | Avg. time in system (s) |
|---|---:|---:|---:|---:|
| fixed | 0.45 ± 0.00 | 1.01 ± 0.01 | 0.07 ± 0.00 | 123.1 ± 0.3 |
| actuated | 0.51 ± 0.00 | 1.29 ± 0.00 | 0.18 ± 0.00 | 92.7 ± 0.3 |
| max_pressure | 0.40 ± 0.01 | 0.96 ± 0.02 | 0.06 ± 0.00 | 113.4 ± 0.9 |
| **negotiation** | 0.42 ± 0.00 | 1.31 ± 0.01 | 0.07 ± 0.00 | 90.5 ± 0.2 |
| no_platoons | 0.42 ± 0.00 | 1.30 ± 0.01 | 0.07 ± 0.00 | 90.5 ± 0.2 |
| no_anticipation | 0.45 ± 0.00 | 1.25 ± 0.01 | 0.08 ± 0.00 | 91.2 ± 0.2 |
| queues_only | 0.36 ± 0.00 | 1.06 ± 0.01 | 0.04 ± 0.00 | 93.7 ± 0.3 |

Tests against **negotiation**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs fixed | vs actuated | vs max_pressure | vs no_platoons | vs no_anticipation | vs queues_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | 6.32e-12 | 0.0011 | 0.0011 | 0.00565 | 0.14 | 0.0011 | 0.0011 |
| Platoon ratio (1 = random arrivals) | 8.91e-12 | 0.0011 | 0.028 | 0.0011 | 0.623 | 0.0011 | 0.0011 |
| Vehicles in a green wave (share) | 6.28e-11 | 0.208 | 0.0011 | 0.0138 | 0.427 | 0.0011 | 0.0011 |
| Avg. time in system (s) | 3.03e-12 | 0.0011 | 0.0011 | 0.0011 | 0.85 | 0.00117 | 0.0011 |

## grid_rush_hour

| variant | Arrivals on green (share) | Platoon ratio (1 = random arrivals) | Vehicles in a green wave (share) | Avg. time in system (s) |
|---|---:|---:|---:|---:|
| fixed | 0.45 ± 0.00 | 1.01 ± 0.00 | 0.02 ± 0.00 | 169.2 ± 3.1 |
| actuated | 0.47 ± 0.00 | 1.09 ± 0.01 | 0.04 ± 0.00 | 151.1 ± 2.2 |
| max_pressure | 0.41 ± 0.00 | 0.98 ± 0.01 | 0.01 ± 0.00 | 152.7 ± 2.2 |
| **negotiation** | 0.39 ± 0.00 | 1.06 ± 0.00 | 0.01 ± 0.00 | 141.5 ± 1.9 |
| no_platoons | 0.38 ± 0.00 | 1.05 ± 0.00 | 0.01 ± 0.00 | 141.6 ± 1.8 |
| no_anticipation | 0.39 ± 0.00 | 1.05 ± 0.01 | 0.01 ± 0.00 | 141.6 ± 1.8 |
| queues_only | 0.37 ± 0.00 | 1.01 ± 0.01 | 0.01 ± 0.00 | 142.4 ± 1.9 |

Tests against **negotiation**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs fixed | vs actuated | vs max_pressure | vs no_platoons | vs no_anticipation | vs queues_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | 2.84e-12 | 0.0011 | 0.0011 | 0.0011 | 0.00565 | 0.0452 | 0.0011 |
| Platoon ratio (1 = random arrivals) | 7.25e-12 | 0.0011 | 0.0011 | 0.0011 | 0.00341 | 0.104 | 0.0011 |
| Vehicles in a green wave (share) | 2.23e-11 | 0.0011 | 0.0011 | 0.0011 | 0.97 | 0.0423 | 0.00661 |
| Avg. time in system (s) | 5.9e-10 | 0.0011 | 0.0011 | 0.0011 | 1 | 1 | 1 |

## grid_heavy

| variant | Arrivals on green (share) | Platoon ratio (1 = random arrivals) | Vehicles in a green wave (share) | Avg. time in system (s) |
|---|---:|---:|---:|---:|
| fixed | 0.44 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 173.5 ± 2.1 |
| actuated | 0.45 ± 0.00 | 1.03 ± 0.01 | 0.01 ± 0.00 | 166.9 ± 1.7 |
| max_pressure | 0.41 ± 0.00 | 0.98 ± 0.00 | 0.00 ± 0.00 | 163.5 ± 1.7 |
| **negotiation** | 0.39 ± 0.00 | 1.02 ± 0.00 | 0.00 ± 0.00 | 156.4 ± 1.4 |
| no_platoons | 0.39 ± 0.00 | 1.02 ± 0.00 | 0.00 ± 0.00 | 156.8 ± 1.5 |
| no_anticipation | 0.39 ± 0.00 | 1.02 ± 0.00 | 0.00 ± 0.00 | 156.6 ± 1.6 |
| queues_only | 0.39 ± 0.00 | 1.01 ± 0.00 | 0.00 ± 0.00 | 157.1 ± 1.4 |

Tests against **negotiation**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs fixed | vs actuated | vs max_pressure | vs no_platoons | vs no_anticipation | vs queues_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | 3.4e-11 | 0.0011 | 0.0011 | 0.0011 | 0.208 | 0.734 | 0.00394 |
| Platoon ratio (1 = random arrivals) | 6.74e-11 | 0.0011 | 0.0634 | 0.0011 | 0.281 | 0.281 | 0.00307 |
| Vehicles in a green wave (share) | 2.99e-10 | 0.0011 | 0.0011 | 0.0011 | 1 | 0.819 | 1 |
| Avg. time in system (s) | 4.58e-10 | 0.0011 | 0.0011 | 0.0011 | 1 | 1 | 1 |

## craiova_center

| variant | Arrivals on green (share) | Platoon ratio (1 = random arrivals) | Vehicles in a green wave (share) | Avg. time in system (s) |
|---|---:|---:|---:|---:|
| fixed | 0.53 ± 0.02 | 1.20 ± 0.05 | 0.06 ± 0.01 | 322.7 ± 11.7 |
| actuated | 0.62 ± 0.01 | 1.25 ± 0.01 | 0.26 ± 0.01 | 165.1 ± 2.5 |
| max_pressure | 0.38 ± 0.02 | 0.88 ± 0.04 | 0.04 ± 0.00 | 207.9 ± 4.8 |
| **negotiation** | 0.57 ± 0.00 | 1.27 ± 0.01 | 0.19 ± 0.01 | 160.7 ± 1.0 |
| no_platoons | 0.57 ± 0.00 | 1.27 ± 0.01 | 0.19 ± 0.00 | 160.5 ± 1.0 |
| no_anticipation | 0.59 ± 0.00 | 1.20 ± 0.01 | 0.17 ± 0.01 | 166.2 ± 0.9 |
| queues_only | 0.46 ± 0.00 | 0.99 ± 0.01 | 0.10 ± 0.00 | 171.4 ± 1.0 |

Tests against **negotiation**: Mann-Whitney U, two-sided, Holm-corrected per metric; Kruskal-Wallis across all variants.

| metric | Kruskal-Wallis p | vs fixed | vs actuated | vs max_pressure | vs no_platoons | vs no_anticipation | vs queues_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arrivals on green (share) | 6.72e-12 | 0.00565 | 0.0011 | 0.0011 | 0.623 | 0.0011 | 0.0011 |
| Platoon ratio (1 = random arrivals) | 1.05e-10 | 0.0182 | 0.0138 | 0.0011 | 0.97 | 0.0011 | 0.0011 |
| Vehicles in a green wave (share) | 3.76e-12 | 0.0011 | 0.0011 | 0.0011 | 0.734 | 0.00263 | 0.0011 |
| Avg. time in system (s) | 7.53e-12 | 0.0011 | 0.00341 | 0.0011 | 0.791 | 0.0011 | 0.0011 |
