# Final Project: Edge Extrapolation Extension

Date: 2026-12-18 (Asia/Taipei)
Status: Formal Edge study completed and numerical/checkpoint checks passed.

## 1. Problem and Related Work

A1 proposed improving RF localization at unseen coordinates using an MLP. A3 made measured SRS optional; A4 validated channel statistics rather than positioning accuracy. This study retains the spatial-generalization question and compares RF, direct MLP and RF plus MLP residual correction on simulated uplink fingerprints. The modification is the residual processing chain; a positive result or literature-first novelty is not assumed.

Both MLPs use the project-designed compact architecture 1024 → 256 → 128 → 64 → 2, with 303682 trainable parameters each. The user selected this architecture to reduce computation after starting a 4793058-parameter paper-width model. The stopped large-network batch is preserved separately as partial exploratory evidence and is excluded from compact results. We use coordinate outputs and MSE rather than the reference paper's four position/variance outputs, NLL and five-subarray fusion. Neither the paper's measured centimetre accuracy nor A1's real-SRS errors are matched numerical targets. [1]

## 2. System Model and ns-3 Setup

Existing ns-3.48 at /home/karl/projects/ns-3.48-nr, revision d2add90b452d600cfb4859baed8e9ea633519447. Pre-existing untracked .deps/, .tools/ and .venv/ are recorded; external sources/build were not modified. Build configurations preserve exact compiler commands, source/library hashes and source snapshots.

InH-OfficeMixed forced LOS, 3.7 GHz, one UE antenna, 4 by 25 BS array, 100 tones spaced 180 kHz. BS (0,0,2.5) m and UE height 1.73 m are assumptions. The map covers x=[1.1,5.3] and y=[-0.6,1.9] at 0.1 m spacing, 43 by 26 =1118 positions. No measured SRS, actual pilot estimator, receiver noise, path-loss calibration, OAI or packet scheduling is included.

## 3. Generator Feasibility and Adopted Static Convention

An evolving-scan pilot used seed 20261109, channel runs 1/2/3 and streams from 1. Two rectangle routes shared start and target positions and retraced their paths, with 33 paused observations at 1 s intervals and 0.001 s update period. Exact repeat and equal-time endpoints passed; revisits failed the predeclared normalized covariance discrepancy <=0.01 / phase-invariant similarity >=0.99 gate: 38/96 subarray comparisons passed, maximum covariance discrepancy 0.3005113. These are position-only operational criteria, not universal 3GPP requirements.

A stationary control produced three runs plus repeat, 132 unchanged snapshots and eight passing spectrum checks. Elapsed time alone did not change the responses in that test. The revisit result does not uniquely identify a simulator defect or invalidate A4 moving-channel statistics.

The user approved a static common-random-number alternative. Each coordinate initializes a fresh ns-3 channel at t=0 with the same environment seed, SetRun=1 and stream start 1. Thus positions share latent random draws rather than unrelated seeds. This is a statistical surrogate, not proof of fixed physical scatterer coordinates. A pilot with three seeds, both evaluation orders, exact revisits and near/far displacements passed the predeclared operational checks: six exports, 84 observations and 18 spectrum checks. One-millimetre covariance differences were below 0.05 and one-centimetre changes were below far-position changes.

Evidence: [evolving route gate](results/consistency-v2/validation.json), [stationary control](results/stationary-control-v1/validation.json), [static pilot](results/static-pilot-v1/validation.json). The first exporter attempt under consistency-v1 aborted due to incorrect beamforming-vector initialization; explicit unit weights fixed it before the scientific v2 comparisons. The failed attempt is retained and excluded. Gate thresholds were not relaxed.

## 4. Formal Simulation Repetitions and Features

The instructor requires at least 100 repeated simulations starting with random seeds. [simulation-seeds.json](config/simulation-seeds.json) freezes 100 distinct ns-3 seeds, selected without replacement using NumPy PCG64 selection seed 20261217. SetRun=1 and assigned streams start at 1 for each environment. Selection RNG reproducibility does not make the 100 simulation seeds identical. Pilots, exact repeats, folds, positions and model-training seeds do not count toward 100.

Formal generation completed 100 distinct seeds, 111,800 positions, 300 first/middle/last full-array spectrum checks and 5,724,160,000 raw bytes. Raw hashes differ across all 100 environments; the first environment exactly matches its timing-pilot raw hash. Full recomputation verification is recorded in [independent-verification.json](results/maps-100-v1/independent-verification.json). Raw complex float64 responses remain local under results/maps-100-v1; no publication is claimed.

Use a fixed 4 by 8 subarray, indices row*25+column, rows 0–3 and columns 0–7. Form C=H H^H / trace(H H^H). Encode 32 real diagonals then 496 unique upper-triangle real and 496 imaginary values, producing 1024 real features. This differs from A1's measured PDP/phase/power representation. StandardScaler uses training data only, with no PCA. The coarse grid does not reproduce the reference's dense sampling.

## 5. Baseline, Modification and Evaluation

RF: 100 trees, max depth 12, min samples per split 20, max_features=1.0. Direct MLP predicts coordinates. The hybrid predicts RF(X)+residual_MLP(X). Both compact MLPs share hidden widths 256/128/64, LeakyReLU(0.01), Adam 2e-4, batch 64, factor-0.8 learning-rate decay every ten epochs, validation early stopping patience 15 and a 60-epoch maximum. This budget differs from the paper's 200 epochs. No formal test scores are used for tuning. Compatible completed RF/OOF artifacts from the stopped large batch are reused after hash/seed/data/split/configuration checks; both compact neural models train afresh. Per-task provenance records reuse and RF/OOF timings inherited from the original fit separately from new compute time.

Residual targets use spatial GroupKFold(3) RF predictions formed inside training data only, with 1.05 by 0.625 m tiles and fold-local preprocessing. The deployed RF is fitted on the complete training partition; the difference from OOF RF training size/coverage can make residual correction less transferable. Best-validation checkpoints are used for both MLPs.

Every environment supplies matched data to all methods. Edge holds out the rightmost approximately 20% of coordinates, fractional x >=0.8. Split seed 201 is fixed. Exclude remaining coordinates within 0.1 m of test points; validation uses 20% of remaining positions. All coordinate sets are disjoint. This assesses spatial extrapolation beyond training coverage. Completed Interior results remain separate in report.md, with different train/test positions and sample counts; do not pool the scores. Grouped is not part of the formal extension.

Model seeds 101–105 cycle across the 100 environments and are shared between methods. Reported variability combines environment and prescribed initialization variation; training-only variance is not separately estimated. There are 100 Edge paired tasks, one per simulation seed, each comparing all three methods. Compatible completed compact Edge tasks from earlier batches are reused after hash/configuration/seed/split checks, with unchanged predictions and weights and explicit origin provenance. Other splits and all timing pilots are excluded.

## 6. Results vs. Baseline

| Split | Method | Mean error, mean ± SD (m) | Distance RMSE, mean (m) | P90, mean (m) |
|---|---|---:|---:|---:|
| edge | rf | 0.8412 ± 0.0628 | 0.8836 | 1.2148 |
| edge | mlp | 0.2642 ± 0.0238 | 0.2960 | 0.4552 |
| edge | hybrid | 0.8474 ± 0.0700 | 0.8901 | 1.2134 |

Each row aggregates 100 simulation environments; SD includes the prescribed cycling of model initializations. It is not variation over independent test positions.

| Split | Paired difference | Mean difference (m) | Bootstrap 95% interval (m) | Improved environments |
|---|---|---:|---|---:|
| edge | mlp_minus_rf | -0.5770 | [-0.5893, -0.5684] | 100/100 |
| edge | hybrid_minus_rf | +0.0062 | [+0.0003, +0.0122] | 52/100 |
| edge | hybrid_minus_mlp | +0.5832 | [+0.5731, +0.5959] | 0/100 |

Negative paired differences favour the first method. Intervals resample 100 paired environment means, using 10,000 bootstrap draws and seed 20261218. These are exploratory intervals without multiple-comparison correction.

![Localization error CDF](results/models-edge-100-v1/error-cdf.png)

For edge, the residual hybrid increases the mean environment error relative to RF by 0.0062 m; the paired interval and individual-environment counts above define the evidence and its limits.

### Results Interpretation

The direct compact MLP reduced mean localization error from 0.8412 m to 0.2642 m, a 68.6% reduction relative to RF. It outperformed RF in 100/100 paired simulation realizations. This supports the A1 model-replacement hypothesis under the declared simulation, features, spatial holdout and finite training budget; it is not evidence of universal superiority or measured SRS performance.

The residual hybrid reached 0.8474 m, only 0.62 cm higher than RF on average, improving over RF in 52/100 realizations. It did not outperform direct MLP in any of the 100 realizations. The added residual chain therefore did not provide a consistent practical advantage over the simpler direct regressor.

On Edge, hybrid mean error and distance RMSE are worse than RF, while P90 is only marginally lower. These mixed results do not establish a robust extrapolation benefit. A modest count of improved realizations does not imply a lower overall mean because the sizes of gains and losses differ.

This split uses 687 training, 171 validation and 234 test coordinates per realization. A post-hoc audit of the stored predictions found a mean correction magnitude of 0.102 m and mean cosine alignment with the required RF error correction of 0.067. The corrections are weakly aligned on average, so a nonzero correction magnitude alone does not imply useful error reduction. These are descriptive diagnostics, not a causal ablation. [Diagnostic artifact](results/residual-diagnostics.json).

The Edge geometry also creates a structural limitation for the RF baseline. Training x coordinates end at 4.3 m, whereas test x coordinates span 4.5–5.3 m. Standard RF coordinate regression averages training-label values, so its predictions cannot exceed the training-coordinate maximum. This gives a mean x-error lower bound of 0.600 m here; Euclidean mean error cannot be lower. The stored RF predictions satisfy the training-bound constraint in all 100 realizations. This bound does not constrain an unconstrained direct MLP or the residual hybrid and is specific to the chosen split.

A possible explanation for the hybrid limitation is the mismatch between spatial OOF RF errors used for residual training and errors of the RF refitted on all training positions at deployment. Limited spatial support and the finite optimization budget may also matter. These mechanisms have not been isolated experimentally; the results do not prove that residual learning generally fails. No post-test tuning was performed.


## 7. Computational Cost

| Quantity | Mean over 100 tasks |
|---|---:|
| rf training seconds | 91.51 |
| oof_forests training seconds | 162.87 |
| mlp training seconds | 9.11 |
| residual training seconds | 2.39 |
| hybrid_total training seconds | 256.76 |
| rf serialized MiB | 0.554 |
| mlp serialized MiB | 1.161 |
| residual serialized MiB | 1.162 |
| mlp tasks reaching the 60-epoch budget | 100/100 |
| residual tasks reaching the 60-epoch budget | 0/100 |

RF serialization includes common preprocessing; neural files contain weights. Hybrid deployment needs RF/preprocessing plus residual weights. Timing includes concurrent CPU load, so it is a workload measurement rather than an isolated hardware benchmark. Per-task batch-one median/P95 latency with ten warm-ups and fifty timings is retained in result.json; feature extraction and radio latency are excluded.

## 8. Verification and Limitations

Validation checks unique seeds, source/raw/feature hashes, pilot/full regression, finite/nonzero channels, recomputed covariance features and PSD, coordinate disjointness, OOF group separation, finite predictions and recomputed saved metrics. Five predeclared Edge checkpoint cases reload RF/preprocessing and neural weights and compare stored predictions within 1e-5 m: environments 1,25,50,75,100. [Model verification](results/models-edge-100-v1/validation.json), [checkpoint verification](results/models-edge-100-v1/checkpoint-verification.json).

Results apply to a noiseless LOS common-random-number statistical channel map and the declared finite training budget. They do not establish physical room realism, fixed scatterer geometry, measured SRS accuracy, cross-room/device/day transfer, globally optimized models or end-to-end radio latency. The evolution/revisit limitation remains documented separately. Simulation seeds do not provide 100 measured rooms. A negative residual result remains useful and must not be hidden by selecting successful seeds or regions. A4 correlation-curve RMSE is dimensionless and is not positioning error.

No commit, push or external publication has been performed. The instructor accepted the A4 baseline role during the A4 presentation, as confirmed by the student; this does not establish full Final rubric compliance. Actual rehearsal recording/feedback remains unverified. [Source, flowchart and commands](src/README.md); [approved specification](PRD.md).

## References

[1] G. Tian et al., “Deep-Learning-Based High-Precision Localization With Massive MIMO,” IEEE Transactions on Machine Learning in Communications and Networking, vol. 2, pp. 19–33, 2024, doi: [10.1109/TMLCN.2023.3334712](https://doi.org/10.1109/TMLCN.2023.3334712). Formal PDF Table 4 inspected locally; [university post-print](https://portal.research.lu.se/files/165039395/TMLCN.pdf).
