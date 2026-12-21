# Afham’s forecasting and backend work

**Provisional experiment for CCS4340.** Lecturer approval is unconfirmed. This document records the implementation prepared with Codex for Afham’s assigned scope. It does not certify personal completion or lecturer acceptance.

## Research question

Given the preceding week of hourly electricity readings and the most recent observed outdoor temperature, how accurately can linear regression forecast the next hour for one education building?

## Data and rights

The [Building Data Genome 2 repository](https://github.com/buds-lab/building-data-genome-project-2/tree/9b97ccbe90096aff42ed4fd6493bf7ae692d7118) provides cleaned electricity, site weather and metadata. Cite Miller et al., [The Building Data Genome Project 2](https://doi.org/10.1038/s41597-020-00712-x), Scientific Data (2020). The [source licence](../../datasets/metadata/BDG2-LICENSE.txt) applies to the derived data, including the processed features, replay inputs, statistics and plots, distributed under CC BY-SA 4.0. Modifications include building selection, alignment, limited gap filling, feature extraction, aggregation and splitting.

Wesley is a 6,604.3 m² education building classified as Classroom at the Eagle site. Selection was based on the availability of early readings. This is a single historical US/Eastern building, not an SLTC meter. No student identities or simulation occupancy enter training.

Of 17,544 hourly timestamps in 2016–2017, 179 meter readings and 11 temperature observations were missing. Only past predictor values carry forward for up to three hours. Missing labels are discarded. Requiring a complete 168-hour history leaves 16,191 usable examples. An extended gap can exclude a full week. That biases evaluation toward periods with reliable sensors. Upstream cleaning was performed by the dataset authors, so this is a retrospective benchmark.

| Partition | Hours | First target | Last target |
|---|---:|---|---|
| Train | 9,714 | 2016-01-08 00:00 | 2017-03-29 04:00 |
| Validation | 3,238 | 2017-03-29 05:00 | 2017-08-18 21:00 |
| Test | 3,239 | 2017-08-18 22:00 | 2017-12-31 23:00 |

For Aasim and Simak, use the same target timestamp, building and split in `datasets/splits/afham.csv` after running preparation. Keep independent preprocessing and report coverage differences. Each forecast can use actual earlier readings from its own partition. This tests rolling one-hour forecasts, not a week forecast from one origin.

## Analysis and evaluation

Training consumption averaged 136.22 kWh with standard deviation 24.58 kWh and median 131 kWh. The strongest lag correlations were 0.893 for one hour and 0.808 for one week. See [statistics](../../artifacts/evaluation_reports/afham/statistics.csv) and [correlations](../../artifacts/evaluation_reports/afham/correlations.csv).

![Training distribution, daily profile, forecast and residuals](../../artifacts/evaluation_reports/afham/analysis.png)

Ordinary least squares fits an intercept and coefficients to minimize squared error. Predictions are clipped at zero. Validation MAE selected among seven lag and rolling predictors (10.702 kWh), those plus five calendar terms (10.663), and all 15 features including weather (10.657). The small weather improvement does not establish a causal effect. Temperature and the two degree terms are linearly dependent, so their individual coefficients are not uniquely interpretable. The exported JSON reproduces the fitted model’s clipped predictions on all test examples.

| Held-out model | MAE (kWh) | RMSE (kWh) | R² |
|---|---:|---:|---:|
| Previous hour | 12.774 | 22.153 | 0.762 |
| Same hour yesterday | 12.668 | 18.987 | 0.825 |
| Same hour last week | 13.729 | 20.414 | 0.798 |
| Linear regression | 10.936 | 16.051 | 0.875 |

MAE fell 14.4% relative to the previous hour. This measures accuracy, not energy savings. Training MAE was 6.68 kWh. The higher validation and test errors warrant checks for seasonality and overfitting. Weekday MAE was 11.35 versus 9.95 on weekends. At the 95th percentile the absolute error reached 41.19 kWh. The model can miss unusual peaks and should not drive automatic control. Mean coefficient evaluation took about 3.7 microseconds locally, excluding network and feature preparation. See [metrics](../../artifacts/evaluation_reports/afham/metrics.json).

## Service and operations

The FastAPI process loads numeric coefficients, feature bounds and 168 historical inputs. The wrapper reads elapsed simulation hours, resets with the simulator and loops the historical week. A forecast represents a whole building. The simulator’s instantaneous classroom kW and modeled kWh cannot substitute for that meter. Its controls do not influence replay. Future SLTC deployment needs a matched, validated meter history and local testing.

- GET /health identifies the source and replay length. GET /replay/0 returns the first historical forecast.
- POST /predict accepts target_hour as a local hour without timezone offset, history_kwh as 168 ordered readings ending one hour before that timestamp, and previous_temperature_c. Clients must check continuity and units. WebSocket /ws accepts the same JSON or {"replay":0}.
- GET /monitor counts forecasts and flags review after at least 24 requests if over 20% exceed training bounds. This is an initial diagnostic threshold, not a measured drift rate. Counters are per process and reset on restart. Actual error monitoring requires metered outcomes.
- Run the training workflow manually to generate a candidate. Compare validation results, check data rights and review residuals before copying a bundle with `python mlops/registry/promote.py --reviewed`. Rebuild the image and rerun tests. Roll back using the previous Git revision and image. Avoid repeated tuning on this holdout. Reserve a new period for subsequent evaluations.

## Viva prompts

**Why no random split?** A random split mixes future and past consumption. The production forecast has access only to earlier measurements.

**Why include persistence?** A building changes slowly. A forecast should improve on the most recent reading before additional complexity is justified.

**Why can MAE rise while R² remains high?** R² measures explained variation relative to the partition’s variance. MAE directly reports the magnitude of misses.

**How can the team reproduce results?** The downloader verifies checksums, DVC tracks stage dependencies and outputs, MLflow records candidates, and the API runs a versioned JSON bundle. The other two model families and the RL controller remain outside this experiment.
