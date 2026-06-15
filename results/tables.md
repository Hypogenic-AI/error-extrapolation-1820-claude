## Slope classification (error vs log2 length)

| model             | error_type                          |   slope |    ci_lo |    ci_hi |   p_holm | class   |
|:------------------|:------------------------------------|--------:|---------:|---------:|---------:|:--------|
| claude-sonnet-4.5 | Aggregation (sum of quantity)       |  0.0296 |   0.0204 |   0.0387 |   0      | GROWING |
| claude-sonnet-4.5 | Bounded-set recall (regions) [ctrl] |  0      | nan      | nan      |   1      | STABLE  |
| claude-sonnet-4.5 | Counting (total #)                  |  0.0499 |   0.0374 |   0.0625 |   0      | GROWING |
| claude-sonnet-4.5 | Empty-set fabrication [ctrl]        |  0      | nan      | nan      |   1      | STABLE  |
| claude-sonnet-4.5 | Extremum (global-max needle)        |  0.0067 |  -0.0048 |   0.0182 |   0.764  | STABLE  |
| claude-sonnet-4.5 | Fabrication (needle precision)      |  0.0035 |   0.0013 |   0.0056 |   0.0083 | GROWING |
| claude-sonnet-4.5 | Filtered counting (#returned)       |  0.0129 |   0.0049 |   0.0208 |   0.0083 | GROWING |
| claude-sonnet-4.5 | Omission (multi-needle recall)      |  0.0038 |   0.0018 |   0.0059 |   0.0025 | GROWING |
| gemini-2.5-flash  | Aggregation (sum of quantity)       |  0.0482 |   0.039  |   0.0574 |   0      | GROWING |
| gemini-2.5-flash  | Bounded-set recall (regions) [ctrl] |  0.0001 |  -0.0068 |   0.0069 |   1      | STABLE  |
| gemini-2.5-flash  | Counting (total #)                  |  0.0616 |   0.0511 |   0.0721 |   0      | GROWING |
| gemini-2.5-flash  | Empty-set fabrication [ctrl]        |  0      | nan      | nan      |   1      | STABLE  |
| gemini-2.5-flash  | Extremum (global-max needle)        |  0.0831 |   0.0622 |   0.1039 |   0      | GROWING |
| gemini-2.5-flash  | Fabrication (needle precision)      |  0.0037 |   0.0013 |   0.0062 |   0.0097 | GROWING |
| gemini-2.5-flash  | Filtered counting (#returned)       |  0.1086 |   0.1045 |   0.1128 |   0      | GROWING |
| gemini-2.5-flash  | Omission (multi-needle recall)      |  0.0317 |   0.0237 |   0.0397 |   0      | GROWING |
| gpt-4.1           | Aggregation (sum of quantity)       |  0.0186 |   0.0103 |   0.0269 |   0.0003 | GROWING |
| gpt-4.1           | Bounded-set recall (regions) [ctrl] |  0      | nan      | nan      |   1      | STABLE  |
| gpt-4.1           | Counting (total #)                  |  0      | nan      | nan      |   1      | STABLE  |
| gpt-4.1           | Empty-set fabrication [ctrl]        |  0      | nan      | nan      |   1      | STABLE  |
| gpt-4.1           | Extremum (global-max needle)        |  0.0531 |   0.0014 |   0.1049 |   0.1943 | STABLE  |
| gpt-4.1           | Fabrication (needle precision)      |  0.0089 |   0.004  |   0.0139 |   0.0041 | GROWING |
| gpt-4.1           | Filtered counting (#returned)       |  0.0103 |   0.0039 |   0.0166 |   0.012  | GROWING |
| gpt-4.1           | Omission (multi-needle recall)      |  0.0281 |   0.0181 |   0.0382 |   0      | GROWING |
| gpt-4.1-mini      | Aggregation (sum of quantity)       |  0.0812 |   0.0725 |   0.0898 |   0      | GROWING |
| gpt-4.1-mini      | Bounded-set recall (regions) [ctrl] |  0      | nan      | nan      |   1      | STABLE  |
| gpt-4.1-mini      | Counting (total #)                  |  0.0863 |   0.0744 |   0.0982 |   0      | GROWING |
| gpt-4.1-mini      | Empty-set fabrication [ctrl]        |  0      | nan      | nan      |   1      | STABLE  |
| gpt-4.1-mini      | Extremum (global-max needle)        |  0.1025 |   0.0822 |   0.1229 |   0      | GROWING |
| gpt-4.1-mini      | Fabrication (needle precision)      |  0.0384 |   0.0311 |   0.0456 |   0      | GROWING |
| gpt-4.1-mini      | Filtered counting (#returned)       |  0.062  |   0.0539 |   0.0701 |   0      | GROWING |
| gpt-4.1-mini      | Omission (multi-needle recall)      |  0.0848 |   0.0783 |   0.0912 |   0      | GROWING |

## Error rate by length (mean) — selected error types


### Aggregation (sum of quantity)

| model             |    20 |      40 |    80 |     160 |   320 |     640 |   1280 |    2560 |    5120 |
|:------------------|------:|--------:|------:|--------:|------:|--------:|-------:|--------:|--------:|
| claude-sonnet-4.5 | 0.026 |   0.039 | 0.057 |   0.05  | 0.043 |   0.06  |  0.299 |   0.195 | nan     |
| gemini-2.5-flash  | 0.059 |   0.081 | 0.142 |   0.063 | 0.108 |   0.126 |  0.227 |   0.656 |   0.206 |
| gpt-4.1           | 0.051 | nan     | 0.209 | nan     | 0.131 | nan     |  0.201 | nan     | nan     |
| gpt-4.1-mini      | 0.156 |   0.212 | 0.222 |   0.05  | 0.277 |   0.289 |  0.708 |   0.706 |   0.706 |

### Filtered counting (#returned)

| model             |    20 |      40 |    80 |     160 |   320 |     640 |   1280 |    2560 |    5120 |
|:------------------|------:|--------:|------:|--------:|------:|--------:|-------:|--------:|--------:|
| claude-sonnet-4.5 | 0.031 |   0.131 | 0.17  |   0.189 | 0.176 |   0.133 |  0.186 |   0.164 | nan     |
| gemini-2.5-flash  | 0.019 |   0.043 | 0.092 |   0.23  | 0.388 |   0.482 |  0.623 |   0.774 |   0.736 |
| gpt-4.1           | 0     | nan     | 0.081 | nan     | 0.057 | nan     |  0.077 | nan     | nan     |
| gpt-4.1-mini      | 0.022 |   0.048 | 0.084 |   0.123 | 0.08  |   0.097 |  0.441 |   0.611 |   0.272 |

### Omission (multi-needle recall)

| model             |   20 |      40 |    80 |     160 |   320 |     640 |   1280 |    2560 |    5120 |
|:------------------|-----:|--------:|------:|--------:|------:|--------:|-------:|--------:|--------:|
| claude-sonnet-4.5 |    0 |   0     | 0     |   0     | 0     |   0.008 |  0.016 |   0.031 | nan     |
| gemini-2.5-flash  |    0 |   0.033 | 0.017 |   0.071 | 0.079 |   0.121 |  0.15  |   0.179 |   0.336 |
| gpt-4.1           |    0 | nan     | 0.031 | nan     | 0.102 | nan     |  0.164 | nan     | nan     |
| gpt-4.1-mini      |    0 |   0.004 | 0.038 |   0.2   | 0.275 |   0.342 |  0.492 |   0.571 |   0.555 |

### Extremum (global-max needle)

| model             |    20 |      40 |    80 |   160 |   320 |     640 |   1280 |    2560 |    5120 |
|:------------------|------:|--------:|------:|------:|------:|--------:|-------:|--------:|--------:|
| claude-sonnet-4.5 | 0     |   0     | 0     |   0   | 0     |   0.188 |  0     |   0     | nan     |
| gemini-2.5-flash  | 0.033 |   0.133 | 0.167 |   0.2 | 0.333 |   0.3   |  0.567 |   0.633 |   0.688 |
| gpt-4.1           | 0.25  | nan     | 0.25  | nan   | 0.375 | nan     |  0.562 | nan     | nan     |
| gpt-4.1-mini      | 0.033 |   0.1   | 0.133 |   0.2 | 0.433 |   0.4   |  0.667 |   0.7   |   0.812 |

### Bounded-set recall (regions) [ctrl]

| model             |   20 |      40 |   80 |     160 |   320 |     640 |   1280 |   2560 |   5120 |
|:------------------|-----:|--------:|-----:|--------:|------:|--------:|-------:|-------:|-------:|
| claude-sonnet-4.5 |    0 |   0     |    0 |   0     | 0     |   0     |  0     |      0 |    nan |
| gemini-2.5-flash  |    0 |   0.033 |    0 |   0.033 | 0.033 |   0.033 |  0.033 |      0 |      0 |
| gpt-4.1           |    0 | nan     |    0 | nan     | 0     | nan     |  0     |    nan |    nan |
| gpt-4.1-mini      |    0 |   0     |    0 |   0     | 0     |   0     |  0     |      0 |      0 |

### Empty-set fabrication [ctrl]

| model             |   20 |   40 |   80 |   160 |   320 |   640 |   1280 |   2560 |   5120 |
|:------------------|-----:|-----:|-----:|------:|------:|------:|-------:|-------:|-------:|
| claude-sonnet-4.5 |    0 |    0 |    0 |     0 |     0 |     0 |      0 |      0 |    nan |
| gemini-2.5-flash  |    0 |    0 |    0 |     0 |     0 |     0 |      0 |      0 |      0 |
| gpt-4.1           |    0 |  nan |    0 |   nan |     0 |   nan |      0 |    nan |    nan |
| gpt-4.1-mini      |    0 |    0 |    0 |     0 |     0 |     0 |      0 |      0 |      0 |


## Extrapolation test (fit n<=80, predict beyond-human band)

| model             | error_type                          |   n_records |   predicted |   observed | within_PI   |   excess |
|:------------------|:------------------------------------|------------:|------------:|-----------:|:------------|---------:|
| gpt-4.1           | Empty-set fabrication [ctrl]        |        1280 |       0     |      0     | True        |    0     |
| gpt-4.1           | Counting (total #)                  |        1280 |       0     |      0     | True        |    0     |
| gpt-4.1           | Filtered counting (#returned)       |        1280 |       0.242 |      0.077 | False       |   -0.165 |
| gpt-4.1           | Bounded-set recall (regions) [ctrl] |        1280 |       0     |      0     | True        |    0     |
| gpt-4.1           | Extremum (global-max needle)        |        1280 |       0.25  |      0.562 | True        |    0.312 |
| gpt-4.1           | Fabrication (needle precision)      |        1280 |       0     |      0.053 | False       |    0.053 |
| gpt-4.1           | Omission (multi-needle recall)      |        1280 |       0.094 |      0.164 | True        |    0.07  |
| gpt-4.1           | Aggregation (sum of quantity)       |        1280 |       0.525 |      0.201 | False       |   -0.324 |
| claude-sonnet-4.5 | Filtered counting (#returned)       |        2560 |       0.528 |      0.164 | False       |   -0.364 |
| claude-sonnet-4.5 | Counting (total #)                  |        2560 |       0     |      0.39  | False       |    0.39  |
| claude-sonnet-4.5 | Empty-set fabrication [ctrl]        |        2560 |       0     |      0     | True        |    0     |
| claude-sonnet-4.5 | Bounded-set recall (regions) [ctrl] |        2560 |       0     |      0     | True        |    0     |
| claude-sonnet-4.5 | Omission (multi-needle recall)      |        2560 |       0     |      0.031 | False       |    0.031 |
| claude-sonnet-4.5 | Fabrication (needle precision)      |        2560 |       0     |      0.029 | False       |    0.029 |
| claude-sonnet-4.5 | Aggregation (sum of quantity)       |        2560 |       0.134 |      0.195 | True        |    0.061 |
| claude-sonnet-4.5 | Extremum (global-max needle)        |        2560 |       0     |      0     | True        |    0     |
| gemini-2.5-flash  | Omission (multi-needle recall)      |        5120 |       0.075 |      0.336 | False       |    0.261 |
| gemini-2.5-flash  | Aggregation (sum of quantity)       |        5120 |       0.384 |      0.206 | False       |   -0.178 |
| gemini-2.5-flash  | Extremum (global-max needle)        |        5120 |       0.578 |      0.688 | True        |    0.11  |
| gemini-2.5-flash  | Fabrication (needle precision)      |        5120 |       0.002 |      0.025 | True        |    0.023 |
| gemini-2.5-flash  | Empty-set fabrication [ctrl]        |        5120 |       0     |      0     | True        |    0     |
| gemini-2.5-flash  | Counting (total #)                  |        5120 |       0.003 |      0.196 | False       |    0.193 |
| gemini-2.5-flash  | Bounded-set recall (regions) [ctrl] |        5120 |       0.011 |      0     | True        |   -0.011 |
| gemini-2.5-flash  | Filtered counting (#returned)       |        5120 |       0.306 |      0.736 | False       |    0.43  |
| gpt-4.1-mini      | Empty-set fabrication [ctrl]        |        5120 |       0     |      0     | True        |    0     |
| gpt-4.1-mini      | Counting (total #)                  |        5120 |       0     |      0.192 | False       |    0.192 |
| gpt-4.1-mini      | Bounded-set recall (regions) [ctrl] |        5120 |       0     |      0     | True        |    0     |
| gpt-4.1-mini      | Filtered counting (#returned)       |        5120 |       0.268 |      0.272 | True        |    0.004 |
| gpt-4.1-mini      | Fabrication (needle precision)      |        5120 |       0.03  |      0.219 | False       |    0.189 |
| gpt-4.1-mini      | Extremum (global-max needle)        |        5120 |       0.439 |      0.812 | True        |    0.374 |
| gpt-4.1-mini      | Omission (multi-needle recall)      |        5120 |       0.145 |      0.555 | False       |    0.41  |
| gpt-4.1-mini      | Aggregation (sum of quantity)       |        5120 |       0.427 |      0.706 | False       |    0.28  |
