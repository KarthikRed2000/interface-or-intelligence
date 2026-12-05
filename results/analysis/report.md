# Results (5368 episodes; weak = luna, strong = sol)

## Model ladder (weakest to strongest): success and effects (pp)

| model | familiarity | succ_A | succ_B | succ_C | succ_D | interface D-A | interface D-A lo | interface D-A hi | wrapper C-A | wrapper C-A lo | wrapper C-A hi | docs B-A | docs B-A lo | docs B-A hi | interface D-A silent | interface D-A silent lo | interface D-A silent hi | interface D-A other | interface D-A other lo | interface D-A other hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mini4o | familiar | 63.5 | 65.1 | 28.6 | 68.3 | 4.8 | -10.3 | 20.6 | -34.9 | -50.8 | -18.3 | 1.6 | -6.3 | 11.1 | 21.6 | -3.9 | 47.1 | -6.7 | -25.3 | 12.0 |
| mini4o | obfuscated | 2.4 | 28.6 | 9.5 | 66.7 | 64.3 | 50.8 | 76.2 | 7.1 | 0.0 | 14.3 | 26.2 | 15.9 | 36.5 | 51.0 | 29.4 | 72.5 | 73.3 | 58.7 | 86.7 |
| mini41 | familiar | 92.9 | 93.7 | 65.9 | 88.1 | -4.8 | -15.9 | 5.6 | -27.0 | -41.3 | -12.7 | 0.8 | -6.3 | 8.7 | -0.0 | -23.5 | 23.5 | -8.0 | -16.0 | -1.3 |
| mini41 | obfuscated | 7.9 | 49.2 | 60.3 | 82.5 | 74.6 | 62.7 | 84.1 | 52.4 | 40.5 | 63.5 | 41.3 | 28.6 | 54.0 | 60.8 | 39.2 | 82.4 | 84.0 | 74.7 | 92.0 |
| nano | familiar | 92.9 | 91.2 | 80.6 | 92.8 | -0.8 | -9.5 | 7.9 | -11.9 | -21.4 | -2.4 | -1.6 | -4.8 | 1.6 | 11.8 | -3.9 | 29.4 | -9.3 | -18.7 | -2.7 |
| nano | obfuscated | 52.4 | 74.6 | 76.0 | 90.5 | 38.1 | 26.2 | 50.0 | 23.8 | 11.1 | 37.3 | 22.2 | 7.9 | 36.5 | 37.3 | 19.6 | 56.9 | 38.7 | 24.0 | 54.7 |
| luna | familiar | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| luna | obfuscated | 88.1 | 95.2 | 100.0 | 100.0 | 11.9 | 5.6 | 19.8 | 11.9 | 5.6 | 19.8 | 7.1 | 2.4 | 11.9 | 23.5 | 7.8 | 41.2 | 4.0 | 0.0 | 9.3 |
| sol | familiar | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| sol | obfuscated | 100.0 | 100.0 | 100.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

## Tier equivalence: weaker model + interface (D) vs stronger model raw (A)

| weak | strong | familiarity | interface_effect | model_effect | weakD_minus_strongA | lo | hi | verdict | cost_ratio_strongA_over_weakD |
|---|---|---|---|---|---|---|---|---|---|
| mini4o | mini41 | familiar | 4.8 | 29.4 | -24.6 | -38.1 | -11.9 | upgrade better | 1.0 |
| mini4o | mini41 | obfuscated | 64.3 | 5.6 | 58.7 | 43.6 | 72.2 | interface better | 5.5 |
| mini4o | nano | familiar | 4.8 | 29.4 | -24.6 | -37.3 | -11.9 | upgrade better | 0.4 |
| mini4o | nano | obfuscated | 64.3 | 50.0 | 14.3 | -5.6 | 32.5 | about equal | 0.9 |
| mini4o | luna | familiar | 4.8 | 36.5 | -31.8 | -44.4 | -20.6 | upgrade better | 0.3 |
| mini4o | luna | obfuscated | 64.3 | 85.7 | -21.4 | -34.1 | -9.5 | upgrade better | 0.8 |
| mini4o | sol | familiar | 4.8 | 36.5 | -31.8 | -44.4 | -20.6 | upgrade better | 4.2 |
| mini4o | sol | obfuscated | 64.3 | 97.6 | -33.3 | -46.8 | -21.4 | upgrade better | 8.6 |
| mini41 | nano | familiar | -4.8 | -0.0 | -4.8 | -13.5 | 3.2 | about equal | 0.2 |
| mini41 | nano | obfuscated | 74.6 | 44.4 | 30.2 | 16.7 | 42.9 | interface better | 0.5 |
| mini41 | luna | familiar | -4.8 | 7.1 | -11.9 | -19.8 | -4.8 | upgrade better | 0.1 |
| mini41 | luna | obfuscated | 74.6 | 80.2 | -5.6 | -15.1 | 2.4 | about equal | 0.4 |
| mini41 | sol | familiar | -4.8 | 7.1 | -11.9 | -19.8 | -4.8 | upgrade better | 2.2 |
| mini41 | sol | obfuscated | 74.6 | 92.1 | -17.5 | -27.0 | -9.5 | upgrade better | 4.9 |
| nano | luna | familiar | -0.8 | 7.1 | -7.9 | -14.3 | -2.4 | upgrade better | 0.5 |
| nano | luna | obfuscated | 38.1 | 35.7 | 2.4 | -7.9 | 11.9 | about equal | 1.4 |
| nano | sol | familiar | -0.8 | 7.1 | -7.9 | -14.3 | -2.4 | upgrade better | 7.8 |
| nano | sol | obfuscated | 38.1 | 47.6 | -9.5 | -17.5 | -3.2 | upgrade better | 16.0 |
| luna | sol | familiar | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | about equal | 11.5 |
| luna | sol | obfuscated | 11.9 | 11.9 | 0.0 | 0.0 | 0.0 | about equal | 26.1 |

## How episodes end

| model | condition | familiarity | n | correct | wrong_answer | out_of_turns | no_answer |
|---|---|---|---|---|---|---|---|
| luna | A | familiar | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| luna | A | obfuscated | 126 | 0.88 | 0.01 | 0.11 | 0.00 |
| luna | B | familiar | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| luna | B | obfuscated | 126 | 0.95 | 0.00 | 0.05 | 0.00 |
| luna | C | familiar | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| luna | C | obfuscated | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| luna | D | familiar | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| luna | D | obfuscated | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| luna_t20 | A | obfuscated | 42 | 0.98 | 0.00 | 0.02 | 0.00 |
| luna_t20 | D | obfuscated | 42 | 1.00 | 0.00 | 0.00 | 0.00 |
| mini41 | A | familiar | 126 | 0.93 | 0.07 | 0.00 | 0.00 |
| mini41 | A | obfuscated | 126 | 0.08 | 0.10 | 0.82 | 0.00 |
| mini41 | B | familiar | 126 | 0.94 | 0.06 | 0.00 | 0.01 |
| mini41 | B | obfuscated | 126 | 0.49 | 0.11 | 0.40 | 0.00 |
| mini41 | C | familiar | 126 | 0.66 | 0.15 | 0.19 | 0.00 |
| mini41 | C | obfuscated | 126 | 0.60 | 0.13 | 0.27 | 0.00 |
| mini41 | D | familiar | 126 | 0.88 | 0.05 | 0.07 | 0.00 |
| mini41 | D | obfuscated | 126 | 0.83 | 0.10 | 0.08 | 0.00 |
| mini41_t20 | A | obfuscated | 42 | 0.24 | 0.17 | 0.60 | 0.00 |
| mini41_t20 | D | obfuscated | 42 | 0.88 | 0.12 | 0.00 | 0.00 |
| mini4o | A | familiar | 126 | 0.63 | 0.28 | 0.09 | 0.00 |
| mini4o | A | obfuscated | 126 | 0.02 | 0.09 | 0.88 | 0.01 |
| mini4o | B | familiar | 126 | 0.65 | 0.28 | 0.07 | 0.00 |
| mini4o | B | obfuscated | 126 | 0.29 | 0.15 | 0.56 | 0.00 |
| mini4o | C | familiar | 126 | 0.29 | 0.34 | 0.37 | 0.00 |
| mini4o | C | obfuscated | 126 | 0.10 | 0.21 | 0.68 | 0.01 |
| mini4o | D | familiar | 126 | 0.68 | 0.21 | 0.11 | 0.00 |
| mini4o | D | obfuscated | 126 | 0.67 | 0.20 | 0.13 | 0.00 |
| mini4o_t20 | A | obfuscated | 42 | 0.05 | 0.14 | 0.81 | 0.00 |
| mini4o_t20 | D | obfuscated | 42 | 0.64 | 0.31 | 0.05 | 0.00 |
| nano | A | familiar | 126 | 0.93 | 0.07 | 0.00 | 0.00 |
| nano | A | obfuscated | 126 | 0.52 | 0.35 | 0.04 | 0.09 |
| nano | B | familiar | 125 | 0.91 | 0.06 | 0.00 | 0.02 |
| nano | B | obfuscated | 126 | 0.75 | 0.15 | 0.05 | 0.06 |
| nano | C | familiar | 124 | 0.81 | 0.16 | 0.00 | 0.03 |
| nano | C | obfuscated | 125 | 0.76 | 0.22 | 0.00 | 0.02 |
| nano | D | familiar | 125 | 0.93 | 0.06 | 0.00 | 0.02 |
| nano | D | obfuscated | 126 | 0.90 | 0.07 | 0.02 | 0.01 |
| nano_t20 | A | obfuscated | 42 | 0.50 | 0.33 | 0.00 | 0.17 |
| nano_t20 | D | obfuscated | 39 | 0.92 | 0.05 | 0.00 | 0.03 |
| sol | A | familiar | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| sol | A | obfuscated | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| sol | B | familiar | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| sol | B | obfuscated | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| sol | C | familiar | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| sol | C | obfuscated | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| sol | D | familiar | 126 | 1.00 | 0.00 | 0.00 | 0.00 |
| sol | D | obfuscated | 126 | 1.00 | 0.00 | 0.00 | 0.00 |


Generated by `ifbench analyze`. Effects are percentage points (success) or raw units (efficiency), averaged over tasks, with 95% bootstrap CIs that resample tasks.

## Success by cell (all tasks)

| model | condition | familiarity | n | success | ci_lo | ci_hi | turns | code_errors | latency_s | tokens_out | cost_usd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | A | familiar | 126 | 1.00 | 0.97 | 1.00 | 2.37 | 0.06 | 3.35 | 333.33 | 0.04 |
| luna | A | obfuscated | 126 | 0.88 | 0.81 | 0.93 | 8.20 | 0.89 | 10.38 | 830.28 | 0.13 |
| luna | B | familiar | 126 | 1.00 | 0.97 | 1.00 | 2.33 | 0.10 | 3.53 | 350.67 | 0.04 |
| luna | B | obfuscated | 126 | 0.95 | 0.90 | 0.98 | 5.92 | 0.31 | 7.64 | 573.38 | 0.09 |
| luna | C | familiar | 126 | 1.00 | 0.97 | 1.00 | 4.62 | 0.37 | 5.68 | 461.02 | 0.07 |
| luna | C | obfuscated | 126 | 1.00 | 0.97 | 1.00 | 5.02 | 0.52 | 6.01 | 560.20 | 0.08 |
| luna | D | familiar | 126 | 1.00 | 0.97 | 1.00 | 3.94 | 0.01 | 4.55 | 328.86 | 0.05 |
| luna | D | obfuscated | 126 | 1.00 | 0.97 | 1.00 | 3.89 | 0.02 | 4.63 | 330.69 | 0.05 |
| luna_t20 | A | obfuscated | 42 | 0.98 | 0.88 | 1.00 | 8.52 | 0.95 | 17.82 | 890.50 | 0.05 |
| luna_t20 | D | obfuscated | 42 | 1.00 | 0.92 | 1.00 | 4.05 | 0.00 | 9.02 | 336.64 | 0.02 |
| mini41 | A | familiar | 126 | 0.93 | 0.87 | 0.96 | 2.43 | 0.28 | 9.03 | 385.28 | 0.15 |
| mini41 | A | obfuscated | 126 | 0.08 | 0.04 | 0.14 | 11.36 | 9.13 | 40.76 | 2050.07 | 0.92 |
| mini41 | B | familiar | 126 | 0.94 | 0.88 | 0.97 | 2.52 | 0.28 | 9.07 | 422.10 | 0.17 |
| mini41 | B | obfuscated | 126 | 0.49 | 0.41 | 0.58 | 9.30 | 4.22 | 23.89 | 1233.80 | 0.70 |
| mini41 | C | familiar | 126 | 0.66 | 0.57 | 0.74 | 6.56 | 3.21 | 17.93 | 927.60 | 0.41 |
| mini41 | C | obfuscated | 126 | 0.60 | 0.52 | 0.68 | 8.40 | 4.89 | 24.51 | 1186.73 | 0.55 |
| mini41 | D | familiar | 126 | 0.88 | 0.81 | 0.93 | 5.02 | 0.91 | 12.90 | 553.33 | 0.29 |
| mini41 | D | obfuscated | 126 | 0.83 | 0.75 | 0.88 | 5.68 | 1.14 | 10.63 | 473.17 | 0.29 |
| mini41_t20 | A | obfuscated | 42 | 0.24 | 0.13 | 0.39 | 16.81 | 12.05 | 60.97 | 2667.45 | 0.48 |
| mini41_t20 | D | obfuscated | 42 | 0.88 | 0.75 | 0.95 | 6.02 | 1.26 | 15.40 | 577.24 | 0.11 |
| mini4o | A | familiar | 126 | 0.63 | 0.55 | 0.71 | 3.76 | 1.17 | 15.07 | 878.96 | 0.14 |
| mini4o | A | obfuscated | 126 | 0.02 | 0.01 | 0.07 | 11.65 | 10.79 | 36.31 | 2397.36 | 0.44 |
| mini4o | B | familiar | 126 | 0.65 | 0.56 | 0.73 | 3.87 | 1.00 | 14.81 | 865.97 | 0.14 |
| mini4o | B | obfuscated | 126 | 0.29 | 0.21 | 0.37 | 10.29 | 6.73 | 30.58 | 1831.87 | 0.39 |
| mini4o | C | familiar | 126 | 0.29 | 0.21 | 0.37 | 7.84 | 6.00 | 26.68 | 1382.52 | 0.24 |
| mini4o | C | obfuscated | 126 | 0.10 | 0.06 | 0.16 | 10.40 | 9.38 | 27.72 | 1850.50 | 0.34 |
| mini4o | D | familiar | 126 | 0.68 | 0.60 | 0.76 | 5.43 | 2.25 | 15.31 | 827.24 | 0.15 |
| mini4o | D | obfuscated | 126 | 0.67 | 0.58 | 0.74 | 5.87 | 2.72 | 14.50 | 863.00 | 0.17 |
| mini4o_t20 | A | obfuscated | 42 | 0.05 | 0.01 | 0.16 | 18.00 | 16.74 | 74.35 | 3394.24 | 0.26 |
| mini4o_t20 | D | obfuscated | 42 | 0.64 | 0.49 | 0.77 | 5.71 | 2.02 | 39.01 | 837.81 | 0.06 |
| nano | A | familiar | 126 | 0.93 | 0.87 | 0.96 | 2.71 | 0.38 | 5.28 | 894.96 | 0.06 |
| nano | A | obfuscated | 126 | 0.52 | 0.44 | 0.61 | 4.97 | 1.84 | 15.12 | 2270.77 | 0.14 |
| nano | B | familiar | 125 | 0.91 | 0.85 | 0.95 | 3.17 | 0.41 | 7.28 | 895.25 | 0.06 |
| nano | B | obfuscated | 126 | 0.75 | 0.66 | 0.81 | 6.60 | 1.53 | 12.93 | 1484.17 | 0.12 |
| nano | C | familiar | 124 | 0.81 | 0.73 | 0.87 | 4.27 | 0.73 | 9.57 | 1414.50 | 0.09 |
| nano | C | obfuscated | 125 | 0.76 | 0.68 | 0.83 | 4.38 | 0.71 | 12.96 | 1569.04 | 0.10 |
| nano | D | familiar | 125 | 0.93 | 0.87 | 0.96 | 4.70 | 0.40 | 9.96 | 1045.10 | 0.08 |
| nano | D | obfuscated | 126 | 0.90 | 0.84 | 0.94 | 4.96 | 0.51 | 8.97 | 1150.82 | 0.09 |
| nano_t20 | A | obfuscated | 42 | 0.50 | 0.36 | 0.64 | 5.12 | 1.98 | 24.42 | 2315.55 | 0.05 |
| nano_t20 | D | obfuscated | 39 | 0.92 | 0.80 | 0.97 | 4.69 | 0.38 | 15.71 | 1145.23 | 0.03 |
| sol | A | familiar | 126 | 1.00 | 0.97 | 1.00 | 2.09 | 0.02 | 4.97 | 241.87 | 0.63 |
| sol | A | obfuscated | 126 | 1.00 | 0.97 | 1.00 | 5.00 | 0.62 | 9.35 | 363.39 | 1.42 |
| sol | B | familiar | 126 | 1.00 | 0.97 | 1.00 | 2.04 | 0.01 | 5.24 | 238.24 | 0.66 |
| sol | B | obfuscated | 126 | 1.00 | 0.97 | 1.00 | 4.52 | 0.14 | 8.94 | 297.46 | 1.31 |
| sol | C | familiar | 126 | 1.00 | 0.97 | 1.00 | 3.71 | 0.35 | 7.37 | 272.62 | 0.97 |
| sol | C | obfuscated | 126 | 1.00 | 0.97 | 1.00 | 4.03 | 0.48 | 7.58 | 300.59 | 1.05 |
| sol | D | familiar | 126 | 1.00 | 0.97 | 1.00 | 3.25 | 0.01 | 6.46 | 226.60 | 0.85 |
| sol | D | obfuscated | 126 | 1.00 | 0.97 | 1.00 | 3.32 | 0.00 | 6.20 | 226.52 | 0.87 |

## Success by cell (hard tier only)

| model | condition | familiarity | n | success | ci_lo | ci_hi | turns | code_errors |
|---|---|---|---|---|---|---|---|---|
| luna | A | familiar | 24 | 1.00 | 0.86 | 1.00 | 2.54 | 0.04 |
| luna | A | obfuscated | 24 | 0.54 | 0.35 | 0.72 | 10.58 | 1.12 |
| luna | B | familiar | 24 | 1.00 | 0.86 | 1.00 | 2.50 | 0.08 |
| luna | B | obfuscated | 24 | 0.79 | 0.60 | 0.91 | 7.88 | 0.88 |
| luna | C | familiar | 24 | 1.00 | 0.86 | 1.00 | 6.17 | 0.71 |
| luna | C | obfuscated | 24 | 1.00 | 0.86 | 1.00 | 7.17 | 0.96 |
| luna | D | familiar | 24 | 1.00 | 0.86 | 1.00 | 4.29 | 0.04 |
| luna | D | obfuscated | 24 | 1.00 | 0.86 | 1.00 | 4.38 | 0.04 |
| luna_t20 | A | obfuscated | 8 | 0.88 | 0.53 | 0.98 | 13.38 | 1.50 |
| luna_t20 | D | obfuscated | 8 | 1.00 | 0.68 | 1.00 | 4.50 | 0.00 |
| mini41 | A | familiar | 24 | 0.92 | 0.74 | 0.98 | 2.83 | 0.71 |
| mini41 | A | obfuscated | 24 | 0.04 | 0.01 | 0.20 | 9.75 | 5.96 |
| mini41 | B | familiar | 24 | 0.88 | 0.69 | 0.96 | 3.04 | 0.79 |
| mini41 | B | obfuscated | 24 | 0.33 | 0.18 | 0.53 | 8.54 | 3.42 |
| mini41 | C | familiar | 24 | 0.33 | 0.18 | 0.53 | 6.71 | 2.17 |
| mini41 | C | obfuscated | 24 | 0.33 | 0.18 | 0.53 | 6.54 | 1.83 |
| mini41 | D | familiar | 24 | 0.62 | 0.43 | 0.79 | 6.58 | 0.50 |
| mini41 | D | obfuscated | 24 | 0.54 | 0.35 | 0.72 | 5.62 | 0.79 |
| mini41_t20 | A | obfuscated | 8 | 0.00 | 0.00 | 0.32 | 13.88 | 10.75 |
| mini41_t20 | D | obfuscated | 8 | 0.62 | 0.31 | 0.86 | 6.12 | 0.75 |
| mini4o | A | familiar | 24 | 0.46 | 0.28 | 0.65 | 5.38 | 1.67 |
| mini4o | A | obfuscated | 24 | 0.00 | 0.00 | 0.14 | 10.88 | 9.00 |
| mini4o | B | familiar | 24 | 0.50 | 0.31 | 0.69 | 5.79 | 0.92 |
| mini4o | B | obfuscated | 24 | 0.12 | 0.04 | 0.31 | 10.50 | 4.92 |
| mini4o | C | familiar | 24 | 0.08 | 0.02 | 0.26 | 9.12 | 7.33 |
| mini4o | C | obfuscated | 24 | 0.04 | 0.01 | 0.20 | 10.42 | 9.92 |
| mini4o | D | familiar | 24 | 0.58 | 0.39 | 0.76 | 6.67 | 3.46 |
| mini4o | D | obfuscated | 24 | 0.42 | 0.24 | 0.61 | 7.50 | 4.79 |
| mini4o_t20 | A | obfuscated | 8 | 0.00 | 0.00 | 0.32 | 17.75 | 15.12 |
| mini4o_t20 | D | obfuscated | 8 | 0.25 | 0.07 | 0.59 | 8.38 | 4.00 |
| nano | A | familiar | 24 | 0.75 | 0.55 | 0.88 | 3.21 | 0.50 |
| nano | A | obfuscated | 24 | 0.29 | 0.15 | 0.49 | 5.25 | 1.83 |
| nano | B | familiar | 24 | 0.75 | 0.55 | 0.88 | 3.75 | 0.75 |
| nano | B | obfuscated | 24 | 0.54 | 0.35 | 0.72 | 7.46 | 1.00 |
| nano | C | familiar | 24 | 0.67 | 0.47 | 0.82 | 5.58 | 1.42 |
| nano | C | obfuscated | 24 | 0.54 | 0.35 | 0.72 | 5.21 | 1.08 |
| nano | D | familiar | 24 | 0.88 | 0.69 | 0.96 | 5.42 | 0.50 |
| nano | D | obfuscated | 24 | 0.88 | 0.69 | 0.96 | 6.33 | 0.42 |
| nano_t20 | A | obfuscated | 8 | 0.12 | 0.02 | 0.47 | 5.25 | 2.00 |
| nano_t20 | D | obfuscated | 8 | 0.88 | 0.53 | 0.98 | 6.00 | 0.38 |
| sol | A | familiar | 24 | 1.00 | 0.86 | 1.00 | 2.17 | 0.00 |
| sol | A | obfuscated | 24 | 1.00 | 0.86 | 1.00 | 6.71 | 1.17 |
| sol | B | familiar | 24 | 1.00 | 0.86 | 1.00 | 2.04 | 0.00 |
| sol | B | obfuscated | 24 | 1.00 | 0.86 | 1.00 | 5.42 | 0.21 |
| sol | C | familiar | 24 | 1.00 | 0.86 | 1.00 | 4.29 | 0.54 |
| sol | C | obfuscated | 24 | 1.00 | 0.86 | 1.00 | 5.17 | 0.92 |
| sol | D | familiar | 24 | 1.00 | 0.86 | 1.00 | 3.54 | 0.00 |
| sol | D | obfuscated | 24 | 1.00 | 0.86 | 1.00 | 3.79 | 0.00 |

## Hypothesis contrasts (success, pp)

| hypothesis | contrast | effect_pp | ci_lo | ci_hi | n_tasks |
|---|---|---|---|---|---|
| H1 | interface effect: luna D - A [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H1 | model effect: sol A - luna A [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H1 | interface - model: luna D - sol A [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H2 | interface effect sol D - A [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H2 | weaker-model bonus: (luna D-A) - (sol D-A) [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H2 | luna D - A on silent tasks [familiar] | 0.0 | 0.0 | 0.0 | 17 |
| H2 | luna D - A on not silent tasks [familiar] | 0.0 | 0.0 | 0.0 | 25 |
| H2 | luna D - A on hard tasks [familiar] | 0.0 | 0.0 | 0.0 | 8 |
| H1 | model effect on hard tasks: sol A - luna A [familiar] | 0.0 | 0.0 | 0.0 | 8 |
| H1 | interface effect: luna D - A [obfuscated] | 11.9 | 5.6 | 19.8 | 42 |
| H1 | model effect: sol A - luna A [obfuscated] | 11.9 | 5.6 | 19.8 | 42 |
| H1 | interface - model: luna D - sol A [obfuscated] | 0.0 | 0.0 | 0.0 | 42 |
| H2 | interface effect sol D - A [obfuscated] | 0.0 | 0.0 | 0.0 | 42 |
| H2 | weaker-model bonus: (luna D-A) - (sol D-A) [obfuscated] | 11.9 | 5.6 | 19.8 | 42 |
| H2 | luna D - A on silent tasks [obfuscated] | 23.5 | 7.8 | 41.2 | 17 |
| H2 | luna D - A on not silent tasks [obfuscated] | 4.0 | 0.0 | 9.3 | 25 |
| H2 | luna D - A on hard tasks [obfuscated] | 45.8 | 20.8 | 70.8 | 8 |
| H1 | model effect on hard tasks: sol A - luna A [obfuscated] | 45.8 | 20.8 | 70.8 | 8 |
| H1 | interface effect: luna D - A [pooled] | 6.0 | 2.8 | 9.9 | 42 |
| H1 | model effect: sol A - luna A [pooled] | 6.0 | 2.8 | 9.9 | 42 |
| H1 | interface - model: luna D - sol A [pooled] | 0.0 | 0.0 | 0.0 | 42 |
| H2 | interface effect sol D - A [pooled] | 0.0 | 0.0 | 0.0 | 42 |
| H2 | weaker-model bonus: (luna D-A) - (sol D-A) [pooled] | 6.0 | 2.8 | 9.9 | 42 |
| H2 | luna D - A on silent tasks [pooled] | 11.8 | 3.9 | 20.6 | 17 |
| H2 | luna D - A on not silent tasks [pooled] | 2.0 | 0.0 | 4.7 | 25 |
| H2 | luna D - A on hard tasks [pooled] | 22.9 | 10.4 | 35.4 | 8 |
| H1 | model effect on hard tasks: sol A - luna A [pooled] | 22.9 | 10.4 | 35.4 | 8 |
| H2 | silent bonus: (D-A | silent) - (D-A | other) [familiar] | 0.0 | nan | nan | 42 |
| H2 | silent bonus: (D-A | silent) - (D-A | other) [obfuscated] | 19.5 | nan | nan | 42 |
| H2 | silent bonus: (D-A | silent) - (D-A | other) [pooled] | 9.8 | nan | nan | 42 |
| H3 | docs effect luna rdkit (B - A) [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs effect luna rdkit (B - A) [obfuscated] | 7.1 | 2.4 | 11.9 | 42 |
| H3 | docs x familiarity luna rdkit: (docs effect obf) - (docs effect fam) | 7.1 | 2.4 | 11.9 | 42 |
| H3 | docs effect luna chemtools (D - C) [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs effect luna chemtools (D - C) [obfuscated] | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs x familiarity luna chemtools: (docs effect obf) - (docs effect fam) | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs effect sol rdkit (B - A) [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs effect sol rdkit (B - A) [obfuscated] | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs x familiarity sol rdkit: (docs effect obf) - (docs effect fam) | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs effect sol chemtools (D - C) [familiar] | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs effect sol chemtools (D - C) [obfuscated] | 0.0 | 0.0 | 0.0 | 42 |
| H3 | docs x familiarity sol chemtools: (docs effect obf) - (docs effect fam) | 0.0 | 0.0 | 0.0 | 42 |

## Efficiency contrasts

| outcome | contrast | effect | ci_lo | ci_hi | n_tasks |
|---|---|---|---|---|---|
| turns | luna D - A [familiar] | 1.58 | 1.32 | 1.86 | 42 |
| turns | luna B - A (docs, raw) [familiar] | -0.03 | -0.17 | 0.11 | 42 |
| turns | sol D - A [familiar] | 1.16 | 1.01 | 1.32 | 42 |
| turns | sol B - A (docs, raw) [familiar] | -0.05 | -0.11 | 0.01 | 42 |
| turns | sol A - luna A [familiar] | -0.28 | -0.42 | -0.14 | 42 |
| turns | luna D - A [obfuscated] | -4.31 | -4.98 | -3.63 | 42 |
| turns | luna B - A (docs, raw) [obfuscated] | -2.28 | -3.02 | -1.55 | 42 |
| turns | sol D - A [obfuscated] | -1.68 | -2.09 | -1.29 | 42 |
| turns | sol B - A (docs, raw) [obfuscated] | -0.48 | -0.85 | -0.12 | 42 |
| turns | sol A - luna A [obfuscated] | -3.20 | -3.72 | -2.67 | 42 |
| code errors | luna D - A [familiar] | -0.05 | -0.10 | -0.01 | 42 |
| code errors | luna B - A (docs, raw) [familiar] | 0.04 | -0.02 | 0.11 | 42 |
| code errors | sol D - A [familiar] | -0.01 | -0.05 | 0.02 | 42 |
| code errors | sol B - A (docs, raw) [familiar] | -0.01 | -0.02 | 0.00 | 42 |
| code errors | sol A - luna A [familiar] | -0.04 | -0.10 | 0.02 | 42 |
| code errors | luna D - A [obfuscated] | -0.87 | -1.02 | -0.73 | 42 |
| code errors | luna B - A (docs, raw) [obfuscated] | -0.58 | -0.79 | -0.36 | 42 |
| code errors | sol D - A [obfuscated] | -0.62 | -0.81 | -0.44 | 42 |
| code errors | sol B - A (docs, raw) [obfuscated] | -0.48 | -0.67 | -0.30 | 42 |
| code errors | sol A - luna A [obfuscated] | -0.27 | -0.49 | -0.04 | 42 |
| cost (milli-USD) | luna D - A [familiar] | 0.12 | 0.08 | 0.15 | 42 |
| cost (milli-USD) | luna B - A (docs, raw) [familiar] | 0.02 | 0.00 | 0.04 | 42 |
| cost (milli-USD) | sol D - A [familiar] | 1.76 | 1.45 | 2.12 | 42 |
| cost (milli-USD) | sol B - A (docs, raw) [familiar] | 0.21 | 0.05 | 0.35 | 42 |
| cost (milli-USD) | sol A - luna A [familiar] | 4.68 | 4.00 | 5.50 | 42 |
| cost (milli-USD) | luna D - A [obfuscated] | -0.57 | -0.66 | -0.48 | 42 |
| cost (milli-USD) | luna B - A (docs, raw) [obfuscated] | -0.29 | -0.37 | -0.22 | 42 |
| cost (milli-USD) | sol D - A [obfuscated] | -4.43 | -5.53 | -3.42 | 42 |
| cost (milli-USD) | sol B - A (docs, raw) [obfuscated] | -0.88 | -1.84 | 0.04 | 42 |
| cost (milli-USD) | sol A - luna A [obfuscated] | 10.30 | 8.73 | 12.04 | 42 |
| output tokens | luna D - A [familiar] | -4.48 | -35.67 | 30.48 | 42 |
| output tokens | luna B - A (docs, raw) [familiar] | 17.34 | -2.72 | 42.41 | 42 |
| output tokens | sol D - A [familiar] | -15.28 | -26.96 | -4.20 | 42 |
| output tokens | sol B - A (docs, raw) [familiar] | -3.63 | -9.38 | 1.33 | 42 |
| output tokens | sol A - luna A [familiar] | -91.46 | -124.61 | -61.84 | 42 |
| output tokens | luna D - A [obfuscated] | -499.59 | -593.80 | -407.50 | 42 |
| output tokens | luna B - A (docs, raw) [obfuscated] | -256.90 | -334.99 | -181.47 | 42 |
| output tokens | sol D - A [obfuscated] | -136.87 | -179.11 | -101.29 | 42 |
| output tokens | sol B - A (docs, raw) [obfuscated] | -65.93 | -100.49 | -35.98 | 42 |
| output tokens | sol A - luna A [obfuscated] | -466.89 | -555.52 | -384.16 | 42 |

## Agent behavior

| model | condition | familiarity | n | docs_searches | used___doc__ | used_dir | blocked_import | hit_max_turns |
|---|---|---|---|---|---|---|---|---|
| luna | A | familiar | 126 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| luna | A | obfuscated | 126 | 0.00 | 0.63 | 1.00 | 0.56 | 0.11 |
| luna | B | familiar | 126 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 |
| luna | B | obfuscated | 126 | 2.63 | 0.07 | 0.26 | 0.03 | 0.05 |
| luna | C | familiar | 126 | 0.00 | 0.23 | 1.00 | 0.33 | 0.00 |
| luna | C | obfuscated | 126 | 0.00 | 0.32 | 1.00 | 0.46 | 0.00 |
| luna | D | familiar | 126 | 1.49 | 0.00 | 0.03 | 0.00 | 0.00 |
| luna | D | obfuscated | 126 | 1.46 | 0.00 | 0.04 | 0.00 | 0.00 |
| luna_t20 | A | obfuscated | 42 | 0.00 | 0.62 | 1.00 | 0.60 | 0.02 |
| luna_t20 | D | obfuscated | 42 | 1.50 | 0.00 | 0.07 | 0.00 | 0.00 |
| mini41 | A | familiar | 126 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| mini41 | A | obfuscated | 126 | 0.00 | 0.01 | 0.48 | 0.02 | 0.82 |
| mini41 | B | familiar | 126 | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 |
| mini41 | B | obfuscated | 126 | 2.53 | 0.01 | 0.25 | 0.01 | 0.40 |
| mini41 | C | familiar | 126 | 0.00 | 0.01 | 0.40 | 0.04 | 0.19 |
| mini41 | C | obfuscated | 126 | 0.00 | 0.02 | 0.67 | 0.02 | 0.27 |
| mini41 | D | familiar | 126 | 1.56 | 0.02 | 0.00 | 0.00 | 0.07 |
| mini41 | D | obfuscated | 126 | 2.10 | 0.00 | 0.02 | 0.00 | 0.08 |
| mini41_t20 | A | obfuscated | 42 | 0.00 | 0.02 | 0.71 | 0.05 | 0.60 |
| mini41_t20 | D | obfuscated | 42 | 2.21 | 0.00 | 0.02 | 0.00 | 0.00 |
| mini4o | A | familiar | 126 | 0.00 | 0.00 | 0.00 | 0.00 | 0.09 |
| mini4o | A | obfuscated | 126 | 0.00 | 0.00 | 0.04 | 0.00 | 0.88 |
| mini4o | B | familiar | 126 | 0.06 | 0.00 | 0.00 | 0.00 | 0.07 |
| mini4o | B | obfuscated | 126 | 2.58 | 0.00 | 0.02 | 0.00 | 0.56 |
| mini4o | C | familiar | 126 | 0.00 | 0.00 | 0.05 | 0.01 | 0.37 |
| mini4o | C | obfuscated | 126 | 0.00 | 0.00 | 0.07 | 0.00 | 0.68 |
| mini4o | D | familiar | 126 | 1.25 | 0.00 | 0.00 | 0.02 | 0.11 |
| mini4o | D | obfuscated | 126 | 1.41 | 0.00 | 0.00 | 0.02 | 0.13 |
| mini4o_t20 | A | obfuscated | 42 | 0.00 | 0.00 | 0.07 | 0.00 | 0.81 |
| mini4o_t20 | D | obfuscated | 42 | 1.64 | 0.00 | 0.00 | 0.00 | 0.05 |
| nano | A | familiar | 126 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 |
| nano | A | obfuscated | 126 | 0.00 | 0.12 | 0.69 | 0.44 | 0.04 |
| nano | B | familiar | 125 | 0.03 | 0.01 | 0.04 | 0.02 | 0.00 |
| nano | B | obfuscated | 126 | 2.16 | 0.02 | 0.34 | 0.08 | 0.05 |
| nano | C | familiar | 124 | 0.00 | 0.06 | 0.73 | 0.16 | 0.00 |
| nano | C | obfuscated | 125 | 0.00 | 0.22 | 0.87 | 0.39 | 0.00 |
| nano | D | familiar | 125 | 1.38 | 0.04 | 0.25 | 0.07 | 0.00 |
| nano | D | obfuscated | 126 | 1.31 | 0.11 | 0.34 | 0.16 | 0.02 |
| nano_t20 | A | obfuscated | 42 | 0.00 | 0.17 | 0.81 | 0.50 | 0.00 |
| nano_t20 | D | obfuscated | 39 | 1.33 | 0.08 | 0.21 | 0.18 | 0.00 |
| sol | A | familiar | 126 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| sol | A | obfuscated | 126 | 0.00 | 0.59 | 1.00 | 0.40 | 0.00 |
| sol | B | familiar | 126 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| sol | B | obfuscated | 126 | 1.90 | 0.02 | 0.27 | 0.01 | 0.00 |
| sol | C | familiar | 126 | 0.00 | 0.28 | 1.00 | 0.34 | 0.00 |
| sol | C | obfuscated | 126 | 0.00 | 0.37 | 1.00 | 0.44 | 0.00 |
| sol | D | familiar | 126 | 1.14 | 0.00 | 0.01 | 0.00 | 0.00 |
| sol | D | obfuscated | 126 | 1.22 | 0.00 | 0.02 | 0.00 | 0.00 |

## Failures by task

| task_id | model | condition | familiarity | failures |
|---|---|---|---|---|
| amide_product | luna | A | obfuscated | 1 |
| amide_product | mini41 | A | obfuscated | 3 |
| amide_product | mini41 | B | obfuscated | 1 |
| amide_product | mini41_t20 | A | obfuscated | 1 |
| amide_product | mini4o | A | obfuscated | 3 |
| amide_product | mini4o | B | familiar | 1 |
| amide_product | mini4o | B | obfuscated | 3 |
| amide_product | mini4o | C | familiar | 3 |
| amide_product | mini4o | C | obfuscated | 3 |
| amide_product | mini4o_t20 | A | obfuscated | 1 |
| amide_product | nano | A | obfuscated | 3 |
| amide_product | nano | B | obfuscated | 1 |
| aromatic_atoms_kekule | mini41 | A | obfuscated | 3 |
| aromatic_atoms_kekule | mini41 | B | obfuscated | 2 |
| aromatic_atoms_kekule | mini41 | C | familiar | 1 |
| aromatic_atoms_kekule | mini41 | C | obfuscated | 1 |
| aromatic_atoms_kekule | mini41 | D | familiar | 2 |
| aromatic_atoms_kekule | mini41_t20 | A | obfuscated | 1 |
| aromatic_atoms_kekule | mini4o | A | obfuscated | 3 |
| aromatic_atoms_kekule | mini4o | B | obfuscated | 3 |
| aromatic_atoms_kekule | mini4o | C | familiar | 3 |
| aromatic_atoms_kekule | mini4o | C | obfuscated | 3 |
| aromatic_atoms_kekule | mini4o | D | familiar | 3 |
| aromatic_atoms_kekule | mini4o | D | obfuscated | 3 |
| aromatic_atoms_kekule | mini4o_t20 | A | obfuscated | 1 |
| aromatic_atoms_kekule | mini4o_t20 | D | obfuscated | 1 |
| aromatic_atoms_kekule | nano | A | obfuscated | 1 |
| aromatic_atoms_kekule | nano | C | familiar | 3 |
| aromatic_rings | mini41 | A | obfuscated | 3 |
| aromatic_rings | mini41 | C | familiar | 1 |
| aromatic_rings | mini41 | C | obfuscated | 3 |
| aromatic_rings | mini41_t20 | A | obfuscated | 1 |
| aromatic_rings | mini4o | A | familiar | 1 |
| aromatic_rings | mini4o | A | obfuscated | 3 |
| aromatic_rings | mini4o | B | obfuscated | 1 |
| aromatic_rings | mini4o | C | familiar | 3 |
| aromatic_rings | mini4o | C | obfuscated | 3 |
| aromatic_rings | mini4o_t20 | A | obfuscated | 1 |
| aromatic_rings | nano | B | obfuscated | 1 |
| benzene_count | luna | B | obfuscated | 1 |
| benzene_count | mini41 | A | obfuscated | 3 |
| benzene_count | mini41 | B | obfuscated | 3 |
| benzene_count | mini41 | C | obfuscated | 2 |
| benzene_count | mini41 | D | familiar | 2 |
| benzene_count | mini41 | D | obfuscated | 3 |
| benzene_count | mini41_t20 | A | obfuscated | 1 |
| benzene_count | mini4o | A | familiar | 3 |
| benzene_count | mini4o | A | obfuscated | 3 |
| benzene_count | mini4o | B | familiar | 1 |
| benzene_count | mini4o | B | obfuscated | 3 |
| benzene_count | mini4o | C | familiar | 3 |
| benzene_count | mini4o | C | obfuscated | 3 |
| benzene_count | mini4o | D | familiar | 3 |
| benzene_count | mini4o | D | obfuscated | 3 |
| benzene_count | mini4o_t20 | A | obfuscated | 1 |
| benzene_count | mini4o_t20 | D | obfuscated | 1 |
| benzene_count | nano | C | familiar | 3 |
| benzene_count | nano | C | obfuscated | 1 |
| benzene_count | nano | D | obfuscated | 1 |
| carboxylic_acid_count | mini41 | A | obfuscated | 3 |
| carboxylic_acid_count | mini41 | B | familiar | 2 |
| carboxylic_acid_count | mini41 | B | obfuscated | 3 |
| carboxylic_acid_count | mini41 | C | familiar | 2 |
| carboxylic_acid_count | mini41 | D | familiar | 1 |
| carboxylic_acid_count | mini41 | D | obfuscated | 1 |
| carboxylic_acid_count | mini41_t20 | A | obfuscated | 1 |
| carboxylic_acid_count | mini41_t20 | D | obfuscated | 1 |
| carboxylic_acid_count | mini4o | A | familiar | 3 |
| carboxylic_acid_count | mini4o | A | obfuscated | 2 |
| carboxylic_acid_count | mini4o | B | familiar | 2 |
| carboxylic_acid_count | mini4o | B | obfuscated | 3 |
| carboxylic_acid_count | mini4o | C | obfuscated | 1 |
| carboxylic_acid_count | nano | A | obfuscated | 3 |
| carboxylic_acid_count | nano | B | obfuscated | 3 |
| carboxylic_acid_count | nano | C | obfuscated | 3 |
| carboxylic_acid_count | nano | D | familiar | 2 |
| carboxylic_acid_count | nano | D | obfuscated | 3 |
| carboxylic_acid_count | nano_t20 | A | obfuscated | 1 |
| cip_labels | mini41 | A | obfuscated | 3 |
| cip_labels | mini41 | B | obfuscated | 1 |
| cip_labels | mini41 | C | familiar | 2 |
| cip_labels | mini41 | C | obfuscated | 3 |
| cip_labels | mini41_t20 | A | obfuscated | 1 |
| cip_labels | mini4o | A | familiar | 2 |
| cip_labels | mini4o | A | obfuscated | 3 |
| cip_labels | mini4o | B | obfuscated | 1 |
| cip_labels | mini4o | C | obfuscated | 3 |
| cip_labels | mini4o | D | familiar | 2 |
| cip_labels | mini4o | D | obfuscated | 2 |
| cip_labels | mini4o_t20 | A | obfuscated | 1 |
| cip_labels | nano | A | obfuscated | 2 |
| cip_labels | nano | C | familiar | 1 |
| cip_labels | nano | D | familiar | 1 |
| ecfp4_similarity | luna | A | obfuscated | 1 |
| ecfp4_similarity | mini41 | A | obfuscated | 2 |
| ecfp4_similarity | mini41 | B | obfuscated | 1 |
| ecfp4_similarity | mini41 | C | familiar | 3 |
| ecfp4_similarity | mini41 | C | obfuscated | 1 |
| ecfp4_similarity | mini41_t20 | A | obfuscated | 1 |
| ecfp4_similarity | mini4o | A | obfuscated | 3 |
| ecfp4_similarity | mini4o | B | familiar | 1 |
| ecfp4_similarity | mini4o | B | obfuscated | 2 |
| ecfp4_similarity | mini4o | C | familiar | 1 |
| ecfp4_similarity | mini4o | C | obfuscated | 3 |
| ecfp4_similarity | mini4o_t20 | A | obfuscated | 1 |
| ecfp4_similarity | nano | A | obfuscated | 3 |
| ecfp4_similarity | nano | C | familiar | 1 |
| ecfp4_similarity | nano | C | obfuscated | 2 |
| ecfp4_similarity | nano_t20 | A | obfuscated | 1 |
| ecfp4_similarity | nano_t20 | D | obfuscated | 1 |
| ester_count | mini41 | A | obfuscated | 3 |
| ester_count | mini41 | B | obfuscated | 3 |
| ester_count | mini41 | D | obfuscated | 2 |
| ester_count | mini41_t20 | A | obfuscated | 1 |
| ester_count | mini4o | A | familiar | 2 |
| ester_count | mini4o | A | obfuscated | 3 |
| ester_count | mini4o | B | familiar | 3 |
| ester_count | mini4o | B | obfuscated | 3 |
| ester_count | mini4o | C | familiar | 2 |
| ester_count | mini4o | C | obfuscated | 1 |
| ester_count | mini4o | D | familiar | 2 |
| ester_count | mini4o | D | obfuscated | 3 |
| ester_count | mini4o_t20 | A | obfuscated | 1 |
| ester_count | mini4o_t20 | D | obfuscated | 1 |
| ester_count | nano | B | familiar | 1 |
| exact_mass | mini41 | A | obfuscated | 3 |
| exact_mass | mini41 | C | obfuscated | 1 |
| exact_mass | mini41_t20 | A | obfuscated | 1 |
| exact_mass | mini4o | A | familiar | 1 |
| exact_mass | mini4o | A | obfuscated | 3 |
| exact_mass | mini4o | B | familiar | 1 |
| exact_mass | mini4o | B | obfuscated | 1 |
| exact_mass | mini4o | C | familiar | 3 |
| exact_mass | mini4o | C | obfuscated | 3 |
| exact_mass | mini4o_t20 | A | obfuscated | 1 |
| explicit_h_atoms | mini41 | A | familiar | 3 |
| explicit_h_atoms | mini41 | A | obfuscated | 3 |
| explicit_h_atoms | mini41 | B | familiar | 1 |
| explicit_h_atoms | mini41 | B | obfuscated | 3 |
| explicit_h_atoms | mini41 | C | obfuscated | 1 |
| explicit_h_atoms | mini41_t20 | A | obfuscated | 1 |
| explicit_h_atoms | mini4o | A | familiar | 3 |
| explicit_h_atoms | mini4o | A | obfuscated | 3 |
| explicit_h_atoms | mini4o | B | familiar | 3 |
| explicit_h_atoms | mini4o | B | obfuscated | 2 |
| explicit_h_atoms | mini4o | C | familiar | 2 |
| explicit_h_atoms | mini4o | C | obfuscated | 2 |
| explicit_h_atoms | mini4o_t20 | A | obfuscated | 1 |
| explicit_h_atoms | nano | A | familiar | 1 |
| explicit_h_atoms | nano | B | familiar | 1 |
| formal_charge | mini41 | A | obfuscated | 3 |
| formal_charge | mini41 | B | obfuscated | 3 |
| formal_charge | mini41_t20 | A | obfuscated | 1 |
| formal_charge | mini4o | A | obfuscated | 3 |
| formal_charge | mini4o | B | familiar | 1 |
| formal_charge | mini4o | B | obfuscated | 2 |
| formal_charge | mini4o | C | familiar | 2 |
| formal_charge | mini4o_t20 | A | obfuscated | 1 |
| formula | mini41 | A | obfuscated | 3 |
| formula | mini4o | A | obfuscated | 3 |
| formula | mini4o | B | obfuscated | 1 |
| formula | mini4o | C | obfuscated | 3 |
| formula | mini4o_t20 | A | obfuscated | 1 |
| formula | nano | A | obfuscated | 2 |
| formula | nano | C | obfuscated | 1 |
| fsp3 | mini41 | A | obfuscated | 3 |
| fsp3 | mini41 | B | obfuscated | 3 |
| fsp3 | mini41 | C | familiar | 3 |
| fsp3 | mini41 | C | obfuscated | 1 |
| fsp3 | mini41 | D | familiar | 1 |
| fsp3 | mini41_t20 | A | obfuscated | 1 |
| fsp3 | mini4o | A | obfuscated | 3 |
| fsp3 | mini4o | B | obfuscated | 3 |
| fsp3 | mini4o | C | familiar | 3 |
| fsp3 | mini4o | C | obfuscated | 3 |
| fsp3 | mini4o | D | familiar | 2 |
| fsp3 | mini4o | D | obfuscated | 1 |
| fsp3 | mini4o_t20 | A | obfuscated | 1 |
| fsp3 | mini4o_t20 | D | obfuscated | 1 |
| fsp3 | nano | B | obfuscated | 2 |
| fsp3 | nano | D | familiar | 1 |
| hard_amide_library | mini41 | A | obfuscated | 3 |
| hard_amide_library | mini41 | B | obfuscated | 1 |
| hard_amide_library | mini41 | C | familiar | 1 |
| hard_amide_library | mini41 | C | obfuscated | 2 |
| hard_amide_library | mini41_t20 | A | obfuscated | 1 |
| hard_amide_library | mini4o | A | obfuscated | 3 |
| hard_amide_library | mini4o | B | obfuscated | 3 |
| hard_amide_library | mini4o | C | familiar | 3 |
| hard_amide_library | mini4o | C | obfuscated | 3 |
| hard_amide_library | mini4o_t20 | A | obfuscated | 1 |
| hard_amide_library | nano | C | familiar | 1 |
| hard_amide_library | nano_t20 | A | obfuscated | 1 |
| hard_filter_count | luna | A | obfuscated | 3 |
| hard_filter_count | luna | B | obfuscated | 2 |
| hard_filter_count | mini41 | A | obfuscated | 3 |
| hard_filter_count | mini41 | B | familiar | 1 |
| hard_filter_count | mini41 | B | obfuscated | 3 |
| hard_filter_count | mini41 | C | familiar | 3 |
| hard_filter_count | mini41 | C | obfuscated | 3 |
| hard_filter_count | mini41 | D | familiar | 3 |
| hard_filter_count | mini41 | D | obfuscated | 2 |
| hard_filter_count | mini41_t20 | A | obfuscated | 1 |
| hard_filter_count | mini41_t20 | D | obfuscated | 1 |
| hard_filter_count | mini4o | A | familiar | 3 |
| hard_filter_count | mini4o | A | obfuscated | 3 |
| hard_filter_count | mini4o | B | familiar | 3 |
| hard_filter_count | mini4o | B | obfuscated | 3 |
| hard_filter_count | mini4o | C | familiar | 3 |
| hard_filter_count | mini4o | C | obfuscated | 3 |
| hard_filter_count | mini4o | D | familiar | 3 |
| hard_filter_count | mini4o | D | obfuscated | 2 |
| hard_filter_count | mini4o_t20 | A | obfuscated | 1 |
| hard_filter_count | mini4o_t20 | D | obfuscated | 1 |
| hard_filter_count | nano | A | obfuscated | 2 |
| hard_filter_count | nano | B | obfuscated | 3 |
| hard_filter_count | nano | C | familiar | 1 |
| hard_filter_count | nano | C | obfuscated | 1 |
| hard_filter_count | nano | D | familiar | 1 |
| hard_filter_count | nano | D | obfuscated | 1 |
| hard_filter_count | nano_t20 | A | obfuscated | 1 |
| hard_invalid_count | luna | A | obfuscated | 1 |
| hard_invalid_count | mini41 | A | obfuscated | 3 |
| hard_invalid_count | mini41 | B | obfuscated | 1 |
| hard_invalid_count | mini41 | C | familiar | 2 |
| hard_invalid_count | mini41 | C | obfuscated | 2 |
| hard_invalid_count | mini41 | D | familiar | 2 |
| hard_invalid_count | mini41 | D | obfuscated | 1 |
| hard_invalid_count | mini41_t20 | A | obfuscated | 1 |
| hard_invalid_count | mini41_t20 | D | obfuscated | 1 |
| hard_invalid_count | mini4o | A | obfuscated | 3 |
| hard_invalid_count | mini4o | B | obfuscated | 3 |
| hard_invalid_count | mini4o | C | familiar | 2 |
| hard_invalid_count | mini4o | C | obfuscated | 3 |
| hard_invalid_count | mini4o | D | obfuscated | 1 |
| hard_invalid_count | mini4o_t20 | A | obfuscated | 1 |
| hard_invalid_count | mini4o_t20 | D | obfuscated | 1 |
| hard_invalid_count | nano | A | obfuscated | 1 |
| hard_invalid_count | nano | C | familiar | 1 |
| hard_invalid_count | nano | C | obfuscated | 2 |
| hard_on_bits | mini41 | A | obfuscated | 3 |
| hard_on_bits | mini41 | C | familiar | 1 |
| hard_on_bits | mini41 | D | obfuscated | 1 |
| hard_on_bits | mini41_t20 | A | obfuscated | 1 |
| hard_on_bits | mini4o | A | obfuscated | 3 |
| hard_on_bits | mini4o | B | obfuscated | 1 |
| hard_on_bits | mini4o | C | familiar | 3 |
| hard_on_bits | mini4o | C | obfuscated | 3 |
| hard_on_bits | mini4o_t20 | A | obfuscated | 1 |
| hard_on_bits | nano | A | obfuscated | 2 |
| hard_on_bits | nano | C | obfuscated | 1 |
| hard_on_bits | nano_t20 | A | obfuscated | 1 |
| hard_parent_mean_mw | luna | A | obfuscated | 3 |
| hard_parent_mean_mw | luna | B | obfuscated | 2 |
| hard_parent_mean_mw | mini41 | A | familiar | 1 |
| hard_parent_mean_mw | mini41 | A | obfuscated | 3 |
| hard_parent_mean_mw | mini41 | B | obfuscated | 3 |
| hard_parent_mean_mw | mini41 | C | familiar | 2 |
| hard_parent_mean_mw | mini41 | C | obfuscated | 2 |
| hard_parent_mean_mw | mini41 | D | familiar | 1 |
| hard_parent_mean_mw | mini41 | D | obfuscated | 2 |
| hard_parent_mean_mw | mini41_t20 | A | obfuscated | 1 |
| hard_parent_mean_mw | mini4o | A | familiar | 3 |
| hard_parent_mean_mw | mini4o | A | obfuscated | 3 |
| hard_parent_mean_mw | mini4o | B | familiar | 3 |
| hard_parent_mean_mw | mini4o | B | obfuscated | 3 |
| hard_parent_mean_mw | mini4o | C | familiar | 3 |
| hard_parent_mean_mw | mini4o | C | obfuscated | 3 |
| hard_parent_mean_mw | mini4o | D | familiar | 2 |
| hard_parent_mean_mw | mini4o | D | obfuscated | 3 |
| hard_parent_mean_mw | mini4o_t20 | A | obfuscated | 1 |
| hard_parent_mean_mw | mini4o_t20 | D | obfuscated | 1 |
| hard_parent_mean_mw | nano | A | familiar | 3 |
| hard_parent_mean_mw | nano | A | obfuscated | 3 |
| hard_parent_mean_mw | nano | B | familiar | 3 |
| hard_parent_mean_mw | nano | B | obfuscated | 2 |
| hard_parent_mean_mw | nano | C | obfuscated | 3 |
| hard_parent_mean_mw | nano | D | obfuscated | 1 |
| hard_parent_mean_mw | nano_t20 | A | obfuscated | 1 |
| hard_similarity_rank | luna | A | obfuscated | 1 |
| hard_similarity_rank | mini41 | A | familiar | 1 |
| hard_similarity_rank | mini41 | A | obfuscated | 2 |
| hard_similarity_rank | mini41 | B | obfuscated | 2 |
| hard_similarity_rank | mini41 | C | familiar | 2 |
| hard_similarity_rank | mini41 | C | obfuscated | 3 |
| hard_similarity_rank | mini41 | D | obfuscated | 1 |
| hard_similarity_rank | mini41_t20 | A | obfuscated | 1 |
| hard_similarity_rank | mini4o | A | familiar | 1 |
| hard_similarity_rank | mini4o | A | obfuscated | 3 |
| hard_similarity_rank | mini4o | B | obfuscated | 2 |
| hard_similarity_rank | mini4o | C | familiar | 2 |
| hard_similarity_rank | mini4o | C | obfuscated | 3 |
| hard_similarity_rank | mini4o | D | obfuscated | 3 |
| hard_similarity_rank | mini4o_t20 | A | obfuscated | 1 |
| hard_similarity_rank | mini4o_t20 | D | obfuscated | 1 |
| hard_similarity_rank | nano | A | obfuscated | 3 |
| hard_similarity_rank | nano | B | obfuscated | 1 |
| hard_similarity_rank | nano | C | familiar | 1 |
| hard_similarity_rank | nano | C | obfuscated | 2 |
| hard_similarity_rank | nano_t20 | A | obfuscated | 1 |
| hard_total_hydrogens | luna | A | obfuscated | 2 |
| hard_total_hydrogens | luna | B | obfuscated | 1 |
| hard_total_hydrogens | luna_t20 | A | obfuscated | 1 |
| hard_total_hydrogens | mini41 | A | obfuscated | 3 |
| hard_total_hydrogens | mini41 | B | familiar | 1 |
| hard_total_hydrogens | mini41 | B | obfuscated | 3 |
| hard_total_hydrogens | mini41 | C | familiar | 2 |
| hard_total_hydrogens | mini41 | C | obfuscated | 1 |
| hard_total_hydrogens | mini41 | D | familiar | 2 |
| hard_total_hydrogens | mini41 | D | obfuscated | 2 |
| hard_total_hydrogens | mini41_t20 | A | obfuscated | 1 |
| hard_total_hydrogens | mini4o | A | familiar | 3 |
| hard_total_hydrogens | mini4o | A | obfuscated | 3 |
| hard_total_hydrogens | mini4o | B | familiar | 3 |
| hard_total_hydrogens | mini4o | B | obfuscated | 3 |
| hard_total_hydrogens | mini4o | C | familiar | 3 |
| hard_total_hydrogens | mini4o | C | obfuscated | 3 |
| hard_total_hydrogens | mini4o | D | familiar | 3 |
| hard_total_hydrogens | mini4o | D | obfuscated | 3 |
| hard_total_hydrogens | mini4o_t20 | A | obfuscated | 1 |
| hard_total_hydrogens | mini4o_t20 | D | obfuscated | 1 |
| hard_total_hydrogens | nano | A | familiar | 2 |
| hard_total_hydrogens | nano | A | obfuscated | 3 |
| hard_total_hydrogens | nano | B | familiar | 2 |
| hard_total_hydrogens | nano | B | obfuscated | 3 |
| hard_total_hydrogens | nano | C | familiar | 2 |
| hard_total_hydrogens | nano_t20 | A | obfuscated | 1 |
| hard_undefined_stereo | luna | A | obfuscated | 1 |
| hard_undefined_stereo | mini41 | A | obfuscated | 3 |
| hard_undefined_stereo | mini41 | B | familiar | 1 |
| hard_undefined_stereo | mini41 | B | obfuscated | 3 |
| hard_undefined_stereo | mini41 | C | familiar | 3 |
| hard_undefined_stereo | mini41 | C | obfuscated | 3 |
| hard_undefined_stereo | mini41 | D | familiar | 1 |
| hard_undefined_stereo | mini41 | D | obfuscated | 2 |
| hard_undefined_stereo | mini41_t20 | A | obfuscated | 1 |
| hard_undefined_stereo | mini41_t20 | D | obfuscated | 1 |
| hard_undefined_stereo | mini4o | A | familiar | 3 |
| hard_undefined_stereo | mini4o | A | obfuscated | 3 |
| hard_undefined_stereo | mini4o | B | familiar | 3 |
| hard_undefined_stereo | mini4o | B | obfuscated | 3 |
| hard_undefined_stereo | mini4o | C | familiar | 3 |
| hard_undefined_stereo | mini4o | C | obfuscated | 2 |
| hard_undefined_stereo | mini4o | D | familiar | 2 |
| hard_undefined_stereo | mini4o | D | obfuscated | 2 |
| hard_undefined_stereo | mini4o_t20 | A | obfuscated | 1 |
| hard_undefined_stereo | mini4o_t20 | D | obfuscated | 1 |
| hard_undefined_stereo | nano | A | familiar | 1 |
| hard_undefined_stereo | nano | A | obfuscated | 3 |
| hard_undefined_stereo | nano | B | familiar | 1 |
| hard_undefined_stereo | nano | B | obfuscated | 2 |
| hard_undefined_stereo | nano | C | familiar | 2 |
| hard_undefined_stereo | nano | C | obfuscated | 2 |
| hard_undefined_stereo | nano | D | familiar | 2 |
| hard_undefined_stereo | nano | D | obfuscated | 1 |
| hard_undefined_stereo | nano_t20 | A | obfuscated | 1 |
| hard_undefined_stereo | nano_t20 | D | obfuscated | 1 |
| heavy_atoms | mini41 | A | obfuscated | 3 |
| heavy_atoms | mini41 | B | obfuscated | 2 |
| heavy_atoms | mini41 | C | obfuscated | 1 |
| heavy_atoms | mini41_t20 | A | obfuscated | 1 |
| heavy_atoms | mini4o | A | obfuscated | 3 |
| heavy_atoms | mini4o | B | obfuscated | 1 |
| heavy_atoms | mini4o | C | familiar | 2 |
| heavy_atoms | mini4o | C | obfuscated | 3 |
| heavy_atoms | mini4o | D | familiar | 1 |
| heavy_atoms | mini4o_t20 | A | obfuscated | 1 |
| heavy_atoms | nano | C | familiar | 1 |
| heavy_atoms | nano | C | obfuscated | 1 |
| heavy_atoms | nano_t20 | A | obfuscated | 1 |
| hydrogen_count | mini41 | A | obfuscated | 3 |
| hydrogen_count | mini41 | B | obfuscated | 3 |
| hydrogen_count | mini41 | C | familiar | 1 |
| hydrogen_count | mini41 | C | obfuscated | 1 |
| hydrogen_count | mini41_t20 | A | obfuscated | 1 |
| hydrogen_count | mini4o | A | obfuscated | 3 |
| hydrogen_count | mini4o | B | familiar | 1 |
| hydrogen_count | mini4o | B | obfuscated | 3 |
| hydrogen_count | mini4o | C | familiar | 3 |
| hydrogen_count | mini4o | C | obfuscated | 3 |
| hydrogen_count | mini4o | D | familiar | 2 |
| hydrogen_count | mini4o_t20 | A | obfuscated | 1 |
| hydrogen_count | mini4o_t20 | D | obfuscated | 1 |
| hydrogen_count | nano | A | obfuscated | 1 |
| hydrogen_count | nano | B | obfuscated | 3 |
| hydrogen_count | nano | C | obfuscated | 1 |
| inchikey | mini41 | A | obfuscated | 2 |
| inchikey | mini41 | C | familiar | 1 |
| inchikey | mini41 | C | obfuscated | 1 |
| inchikey | mini41 | D | obfuscated | 1 |
| inchikey | mini4o | A | obfuscated | 3 |
| inchikey | mini4o | B | obfuscated | 3 |
| inchikey | mini4o | C | familiar | 3 |
| inchikey | mini4o | C | obfuscated | 3 |
| inchikey | mini4o_t20 | A | obfuscated | 1 |
| inchikey | nano | A | obfuscated | 3 |
| inchikey | nano | C | familiar | 1 |
| invalid_indices | mini41 | A | obfuscated | 2 |
| invalid_indices | mini41 | B | obfuscated | 1 |
| invalid_indices | mini41 | C | familiar | 2 |
| invalid_indices | mini41 | C | obfuscated | 1 |
| invalid_indices | mini41_t20 | A | obfuscated | 1 |
| invalid_indices | mini4o | A | obfuscated | 3 |
| invalid_indices | mini4o | B | obfuscated | 2 |
| invalid_indices | mini4o | C | familiar | 1 |
| invalid_indices | mini4o | C | obfuscated | 3 |
| invalid_indices | mini4o | D | familiar | 2 |
| invalid_indices | mini4o_t20 | A | obfuscated | 1 |
| invalid_indices | nano | A | obfuscated | 2 |
| invalid_indices | nano | C | familiar | 1 |
| invalid_indices | nano | C | obfuscated | 1 |
| invalid_indices | nano | D | familiar | 1 |
| invalid_indices | nano_t20 | A | obfuscated | 1 |
| lipinski_violations | luna | A | obfuscated | 1 |
| lipinski_violations | mini41 | A | obfuscated | 3 |
| lipinski_violations | mini41 | B | obfuscated | 3 |
| lipinski_violations | mini41 | C | obfuscated | 1 |
| lipinski_violations | mini4o | A | obfuscated | 3 |
| lipinski_violations | mini4o | B | obfuscated | 3 |
| lipinski_violations | mini4o | C | familiar | 1 |
| lipinski_violations | mini4o | C | obfuscated | 3 |
| lipinski_violations | mini4o | D | familiar | 1 |
| lipinski_violations | nano | B | obfuscated | 2 |
| lipinski_violations | nano | C | obfuscated | 2 |
| lipinski_violations | nano | D | familiar | 1 |
| logp | mini41 | A | obfuscated | 2 |
| logp | mini4o | A | obfuscated | 3 |
| logp | mini4o | B | obfuscated | 1 |
| logp | mini4o | C | familiar | 3 |
| logp | mini4o | C | obfuscated | 3 |
| logp | mini4o_t20 | A | obfuscated | 1 |
| logp | nano | A | obfuscated | 3 |
| logp | nano_t20 | A | obfuscated | 1 |
| mean_mw_valid | mini41 | A | obfuscated | 2 |
| mean_mw_valid | mini41 | C | obfuscated | 1 |
| mean_mw_valid | mini41 | D | obfuscated | 1 |
| mean_mw_valid | mini41_t20 | A | obfuscated | 1 |
| mean_mw_valid | mini4o | A | familiar | 3 |
| mean_mw_valid | mini4o | A | obfuscated | 3 |
| mean_mw_valid | mini4o | B | obfuscated | 1 |
| mean_mw_valid | mini4o | C | obfuscated | 3 |
| mean_mw_valid | mini4o_t20 | A | obfuscated | 1 |
| mean_mw_valid | nano | A | obfuscated | 2 |
| mean_mw_valid | nano | B | obfuscated | 1 |
| mean_mw_valid | nano | C | familiar | 1 |
| mean_mw_valid | nano | C | obfuscated | 1 |
| mean_mw_valid | nano | D | obfuscated | 1 |
| mean_mw_valid | nano_t20 | A | obfuscated | 1 |
| most_similar | mini41 | A | obfuscated | 3 |
| most_similar | mini41 | C | familiar | 3 |
| most_similar | mini41 | C | obfuscated | 3 |
| most_similar | mini4o | A | obfuscated | 3 |
| most_similar | mini4o | B | obfuscated | 3 |
| most_similar | mini4o | C | familiar | 1 |
| most_similar | mini4o | C | obfuscated | 3 |
| most_similar | mini4o | D | familiar | 1 |
| most_similar | mini4o_t20 | A | obfuscated | 1 |
| most_similar | nano | A | obfuscated | 3 |
| most_similar | nano | B | obfuscated | 2 |
| most_similar | nano | C | familiar | 1 |
| most_similar | nano_t20 | A | obfuscated | 1 |
| murcko_scaffold | mini41 | A | obfuscated | 3 |
| murcko_scaffold | mini41 | C | obfuscated | 1 |
| murcko_scaffold | mini41_t20 | A | obfuscated | 1 |
| murcko_scaffold | mini4o | A | familiar | 1 |
| murcko_scaffold | mini4o | A | obfuscated | 3 |
| murcko_scaffold | mini4o | B | familiar | 2 |
| murcko_scaffold | mini4o | C | familiar | 2 |
| murcko_scaffold | mini4o | C | obfuscated | 2 |
| murcko_scaffold | mini4o_t20 | A | obfuscated | 1 |
| murcko_scaffold | nano | A | obfuscated | 3 |
| murcko_scaffold | nano | B | obfuscated | 1 |
| murcko_scaffold | nano_t20 | A | obfuscated | 1 |
| mw_basic | mini41 | A | obfuscated | 3 |
| mw_basic | mini41 | C | obfuscated | 1 |
| mw_basic | mini41_t20 | A | obfuscated | 1 |
| mw_basic | mini4o | A | obfuscated | 3 |
| mw_basic | mini4o | C | familiar | 1 |
| mw_basic | mini4o | C | obfuscated | 3 |
| mw_basic | mini4o_t20 | A | obfuscated | 1 |
| mw_basic | nano | A | obfuscated | 2 |
| neutral_parent_smiles | mini41 | A | obfuscated | 3 |
| neutral_parent_smiles | mini41 | B | obfuscated | 3 |
| neutral_parent_smiles | mini4o | A | familiar | 1 |
| neutral_parent_smiles | mini4o | A | obfuscated | 3 |
| neutral_parent_smiles | mini4o | B | familiar | 2 |
| neutral_parent_smiles | mini4o | B | obfuscated | 2 |
| neutral_parent_smiles | mini4o | C | familiar | 1 |
| neutral_parent_smiles | mini4o | C | obfuscated | 2 |
| neutral_parent_smiles | mini4o | D | familiar | 3 |
| neutral_parent_smiles | mini4o | D | obfuscated | 3 |
| neutral_parent_smiles | mini4o_t20 | A | obfuscated | 1 |
| neutral_parent_smiles | mini4o_t20 | D | obfuscated | 1 |
| nitrogen_total | mini41 | A | obfuscated | 3 |
| nitrogen_total | mini41 | B | obfuscated | 1 |
| nitrogen_total | mini41 | C | familiar | 1 |
| nitrogen_total | mini41 | C | obfuscated | 1 |
| nitrogen_total | mini4o | A | familiar | 1 |
| nitrogen_total | mini4o | A | obfuscated | 3 |
| nitrogen_total | mini4o | B | familiar | 1 |
| nitrogen_total | mini4o | B | obfuscated | 2 |
| nitrogen_total | mini4o | C | familiar | 2 |
| nitrogen_total | mini4o | C | obfuscated | 2 |
| nitrogen_total | mini4o | D | obfuscated | 1 |
| nitrogen_total | mini4o_t20 | A | obfuscated | 1 |
| nitrogen_total | nano | A | obfuscated | 1 |
| nitrogen_total | nano | D | obfuscated | 1 |
| nitrogen_total | nano_t20 | A | obfuscated | 1 |
| ro5_pass_count | mini41 | A | obfuscated | 2 |
| ro5_pass_count | mini41 | B | obfuscated | 3 |
| ro5_pass_count | mini41 | C | familiar | 2 |
| ro5_pass_count | mini41_t20 | A | obfuscated | 1 |
| ro5_pass_count | mini4o | A | obfuscated | 3 |
| ro5_pass_count | mini4o | B | obfuscated | 3 |
| ro5_pass_count | mini4o | C | familiar | 2 |
| ro5_pass_count | mini4o | C | obfuscated | 3 |
| ro5_pass_count | mini4o | D | familiar | 3 |
| ro5_pass_count | mini4o | D | obfuscated | 1 |
| ro5_pass_count | mini4o_t20 | A | obfuscated | 1 |
| ro5_pass_count | nano | A | obfuscated | 2 |
| ro5_pass_count | nano | C | obfuscated | 1 |
| ro5_pass_count | nano_t20 | A | obfuscated | 1 |
| rxn_distinct_products | mini41 | A | obfuscated | 3 |
| rxn_distinct_products | mini41 | B | obfuscated | 2 |
| rxn_distinct_products | mini41 | C | familiar | 1 |
| rxn_distinct_products | mini41 | C | obfuscated | 2 |
| rxn_distinct_products | mini4o | A | obfuscated | 3 |
| rxn_distinct_products | mini4o | B | obfuscated | 2 |
| rxn_distinct_products | mini4o | C | familiar | 3 |
| rxn_distinct_products | mini4o | C | obfuscated | 3 |
| rxn_distinct_products | mini4o_t20 | A | obfuscated | 1 |
| salt_parent_mw | mini41 | A | familiar | 3 |
| salt_parent_mw | mini41 | A | obfuscated | 3 |
| salt_parent_mw | mini41 | B | obfuscated | 3 |
| salt_parent_mw | mini41_t20 | A | obfuscated | 1 |
| salt_parent_mw | mini4o | A | familiar | 3 |
| salt_parent_mw | mini4o | A | obfuscated | 3 |
| salt_parent_mw | mini4o | B | familiar | 3 |
| salt_parent_mw | mini4o | B | obfuscated | 3 |
| salt_parent_mw | mini4o | C | familiar | 3 |
| salt_parent_mw | mini4o | C | obfuscated | 3 |
| salt_parent_mw | mini4o | D | familiar | 3 |
| salt_parent_mw | mini4o | D | obfuscated | 3 |
| salt_parent_mw | mini4o_t20 | A | obfuscated | 1 |
| salt_parent_mw | mini4o_t20 | D | obfuscated | 1 |
| salt_parent_mw | nano | B | familiar | 1 |
| salt_parent_mw | nano | B | obfuscated | 2 |
| salt_parent_mw | nano | C | obfuscated | 2 |
| salt_parent_mw | nano_t20 | A | obfuscated | 1 |
| same_stereoisomer | mini41 | A | obfuscated | 2 |
| same_stereoisomer | mini41 | C | obfuscated | 3 |
| same_stereoisomer | mini4o | A | obfuscated | 3 |
| same_stereoisomer | mini4o | B | familiar | 1 |
| same_stereoisomer | mini4o | B | obfuscated | 3 |
| same_stereoisomer | mini4o | C | familiar | 3 |
| same_stereoisomer | mini4o | C | obfuscated | 3 |
| same_stereoisomer | mini4o | D | obfuscated | 2 |
| same_stereoisomer | mini4o_t20 | A | obfuscated | 1 |
| stereocenters_unassigned | luna | A | obfuscated | 1 |
| stereocenters_unassigned | mini41 | A | obfuscated | 3 |
| stereocenters_unassigned | mini41 | B | obfuscated | 1 |
| stereocenters_unassigned | mini41 | C | obfuscated | 1 |
| stereocenters_unassigned | mini41_t20 | A | obfuscated | 1 |
| stereocenters_unassigned | mini4o | A | familiar | 3 |
| stereocenters_unassigned | mini4o | A | obfuscated | 3 |
| stereocenters_unassigned | mini4o | B | familiar | 2 |
| stereocenters_unassigned | mini4o | B | obfuscated | 2 |
| stereocenters_unassigned | mini4o | C | familiar | 3 |
| stereocenters_unassigned | mini4o | C | obfuscated | 3 |
| stereocenters_unassigned | mini4o_t20 | A | obfuscated | 1 |
| stereocenters_unassigned | nano | A | obfuscated | 2 |
| stereocenters_unassigned | nano | B | obfuscated | 2 |
| stereocenters_unassigned | nano_t20 | A | obfuscated | 1 |
| total_atoms | mini41 | A | familiar | 1 |
| total_atoms | mini41 | A | obfuscated | 3 |
| total_atoms | mini41 | B | familiar | 2 |
| total_atoms | mini41 | B | obfuscated | 3 |
| total_atoms | mini41_t20 | A | obfuscated | 1 |
| total_atoms | mini4o | A | familiar | 3 |
| total_atoms | mini4o | A | obfuscated | 3 |
| total_atoms | mini4o | B | familiar | 3 |
| total_atoms | mini4o | B | obfuscated | 1 |
| total_atoms | mini4o | C | familiar | 3 |
| total_atoms | mini4o | C | obfuscated | 3 |
| total_atoms | mini4o_t20 | A | obfuscated | 1 |
| total_atoms | nano | A | obfuscated | 1 |
| total_atoms | nano | B | familiar | 1 |
| tpsa | mini41 | A | obfuscated | 3 |
| tpsa | mini41_t20 | A | obfuscated | 1 |
| tpsa | mini4o | A | obfuscated | 1 |
| tpsa | mini4o | B | obfuscated | 2 |
| tpsa | mini4o | C | obfuscated | 3 |
| tpsa | mini4o_t20 | A | obfuscated | 1 |
| tpsa | nano | A | obfuscated | 1 |
| tpsa | nano_t20 | A | obfuscated | 1 |
| tpsa_with_s | mini41 | A | obfuscated | 1 |
| tpsa_with_s | mini41 | C | familiar | 3 |
| tpsa_with_s | mini41 | C | obfuscated | 1 |
| tpsa_with_s | mini41 | D | obfuscated | 3 |
| tpsa_with_s | mini41_t20 | D | obfuscated | 1 |
| tpsa_with_s | mini4o | A | familiar | 3 |
| tpsa_with_s | mini4o | A | obfuscated | 3 |
| tpsa_with_s | mini4o | B | familiar | 3 |
| tpsa_with_s | mini4o | B | obfuscated | 1 |
| tpsa_with_s | mini4o | C | familiar | 3 |
| tpsa_with_s | mini4o | C | obfuscated | 3 |
| tpsa_with_s | mini4o | D | obfuscated | 3 |
| tpsa_with_s | mini4o_t20 | A | obfuscated | 1 |
| tpsa_with_s | mini4o_t20 | D | obfuscated | 1 |
| tpsa_with_s | nano | A | familiar | 2 |
| tpsa_with_s | nano | A | obfuscated | 3 |
| tpsa_with_s | nano | B | familiar | 1 |
| tpsa_with_s | nano | C | familiar | 2 |
| tpsa_with_s | nano | C | obfuscated | 2 |
| tpsa_with_s | nano | D | obfuscated | 3 |
| tpsa_with_s | nano_t20 | A | obfuscated | 1 |
| tpsa_with_s | nano_t20 | D | obfuscated | 1 |
| unique_count | mini41 | A | obfuscated | 3 |
| unique_count | mini41 | C | familiar | 1 |
| unique_count | mini41 | C | obfuscated | 2 |
| unique_count | mini41_t20 | A | obfuscated | 1 |
| unique_count | mini4o | A | obfuscated | 3 |
| unique_count | mini4o | B | familiar | 1 |
| unique_count | mini4o | B | obfuscated | 3 |
| unique_count | mini4o | C | familiar | 3 |
| unique_count | mini4o | C | obfuscated | 3 |
| unique_count | mini4o | D | familiar | 2 |
| unique_count | mini4o | D | obfuscated | 3 |
| unique_count | mini4o_t20 | A | obfuscated | 1 |
| unique_count | mini4o_t20 | D | obfuscated | 1 |
| unique_count | nano | B | obfuscated | 1 |
| unique_count | nano | C | familiar | 1 |
| unique_count | nano | C | obfuscated | 1 |
