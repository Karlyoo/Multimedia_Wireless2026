# Four-Point Training-Fraction Sweep and Frozen TopEdge Test

Status: all 500 paired evaluations verified; 100 full-data references reused and 400 new RF/direct-MLP pairs trained. These use the same 100 simulated maps, not 500 independent channel seeds. No residual networks or OOF forests were trained in this extension.

## Frozen protocol

Interior test/validation/buffer coordinates are unchanged. Fractions select nested spatially balanced subsets of the original training pool using subset seed 301, retaining original training-array order. Scaling is fitted separately on each training subset. TopEdge was fixed before these condition-specific results: y>=1.4 m, 0.1 m exclusion buffer, split seed 201; it is a new holdout policy, not a new physical environment. Model/optimizer settings were not tuned after observing the new condition.

| Case | Train | Validation | Test | Excluded | Unused training pool |
|---|---:|---:|---:|---:|---:|
| interior-025 | 188 | 188 | 130 | 46 | 566 |
| interior-050 | 377 | 188 | 130 | 46 | 377 |
| interior-075 | 565 | 188 | 130 | 46 | 189 |
| interior-100 | 754 | 188 | 130 | 46 | 0 |
| topedge-100 | 654 | 163 | 258 | 43 | 0 |

## Results

| Case | Method | Mean error ± SD (m) | RMSE (m) | P90 (m) |
|---|---|---:|---:|---:|
| interior-025 | rf | 0.4508 ± 0.0776 | 0.4777 | 0.6639 |
| interior-025 | mlp | 0.1795 ± 0.0422 | 0.2019 | 0.3045 |
| interior-050 | rf | 0.4673 ± 0.0669 | 0.4891 | 0.6571 |
| interior-050 | mlp | 0.1953 ± 0.0324 | 0.2105 | 0.3031 |
| interior-075 | rf | 0.4750 ± 0.0649 | 0.4975 | 0.6650 |
| interior-075 | mlp | 0.1764 ± 0.0262 | 0.1901 | 0.2733 |
| interior-100 | rf | 0.4592 ± 0.0636 | 0.4822 | 0.6544 |
| interior-100 | mlp | 0.1580 ± 0.0272 | 0.1716 | 0.2500 |
| topedge-100 | rf | 1.0685 ± 0.0626 | 1.1412 | 1.6050 |
| topedge-100 | mlp | 0.5138 ± 0.0421 | 0.6042 | 0.9028 |

![Training-fraction sweep](results/sweep-100-v1/training-fraction-sweep.png)

Error bars are sample SD across environment mean errors, not confidence intervals over positions. The 100% predictions and weights match the completed Interior reference exactly.

![TopEdge geometry and result](results/sweep-100-v1/topedge-result.png)

## Paired comparisons

| Case | MLP minus RF mean (m) | Bootstrap 95% interval (m) | MLP improves |
|---|---:|---|---:|
| interior-025 | -0.27130 | [-0.29044, -0.25299] | 100/100 |
| interior-050 | -0.27199 | [-0.28837, -0.25669] | 100/100 |
| interior-075 | -0.29864 | [-0.31354, -0.28502] | 100/100 |
| interior-100 | -0.30117 | [-0.31581, -0.28819] | 100/100 |
| topedge-100 | -0.55472 | [-0.56765, -0.54115] | 100/100 |

Intervals resample paired environment means 10000 times with seed 20261218; no multiple-comparison correction. Model seeds cycle, so environment and initialization variability are not separated.

## Interpretation boundaries

The training-fraction curve measures this fixed training procedure as data availability changes. Fixed maximum 60 epochs means maximum 180/360/540/720 gradient updates for the four Interior levels, so data quantity and optimization exposure are not isolated. The subset ordering is one fixed spatially balanced schedule; variability from alternative subset selections is not estimated. TopEdge hyperparameters were frozen before its scores and were not selected using them. This does not establish new-room or measured-SRS generalization. No claim that MLP must improve monotonically or win every condition was assumed.

## Evidence

[Protocol](results/sweep-100-v1/protocol.json), [configuration](results/sweep-100-v1/configuration.json), [summary](results/sweep-100-v1/summary.json), [per-environment metrics](results/sweep-100-v1/per-environment.csv), [verification](results/sweep-100-v1/validation.json), [checkpoints](results/sweep-100-v1/checkpoint-verification.json).

Source: src/run-sweep.py, src/sweep_common.py and src/analyze-sweep.py. Initial ten-epoch timing pilots are excluded from formal results. No new channel generation or post-test tuning was performed.
