# Improving Spatial Generalization of Simulated Uplink Channel-Fingerprint Localization With a Compact MLP

**Final Project, Multimedia Wireless Networks (ET5907701)**  
**Student:** Ping-Yu Hsieh (Karl), M11502203, NTUST  
**Report revision date:** 2026-12-21 (Asia/Taipei)  
**Status:** Both 100-seed studies completed; numerical and checkpoint verification passed.

**Supplementary sweep/TopEdge:** 500/500 paired evaluations saved (100 full-data references reused; 400 new pairs planned); final verification passed.

**Published experiment revision:** [c8c1032](https://github.com/Karlyoo/Multimedia_Wireless2026/commit/c8c1032c26baff72a7c24aff0938d560d21360dd), pushed to `main` on 2026-12-18. The [student-supplied final presentation](final_TimesNewRoman.pdf) was received on 2026-12-21. These document updates retain that experiment-code version; they do not denote new simulations or model fitting.

**Primary claim:** Under noiseless LOS Edge holdout, replacing RF with a compact MLP reduces mean error from 0.8412 to 0.2642 m, partly because RF averages are bounded by training coordinates.

This is a claim within the declared static statistical surrogate. The RF range restriction is proved for this estimator and checked against stored predictions; it is a partial explanation, not a causal decomposition of the entire improvement. The [one-page claim sheet](claim_sheet.pdf) and its [editable source](claim_sheet.md) accompany this report.

## Abstract

This project evaluates whether replacing a random forest (RF) with a compact multilayer perceptron (MLP) improves localization at positions excluded from training. A second modification adds an MLP residual correction to RF predictions. An ns-3 indoor line-of-sight channel model supplies complex uplink responses on a 4.2 by 2.5 m region. A fixed 32-antenna subarray produces 1,024 real covariance features per position. Two spatial holdouts test interpolation into an internal unobserved region (Interior) and extrapolation toward a withheld boundary region (Edge). The same 100 distinct simulation seeds, feature definitions and matched test samples are used for all three methods. Mean errors for RF/direct MLP/hybrid are 0.4592/0.1580/0.4539 m on Interior and 0.8412/0.2642/0.8474 m on Edge. Direct MLP reduces RF mean error by 65.6% and 68.6%, respectively, winning all 100 paired realizations per condition. Residual correction provides no robust additional advantage. These results apply to the declared noiseless statistical channel surrogate and finite training budget; they do not establish measured-SRS or cross-environment performance.

## 1. Introduction and Related Work

Indoor channel fingerprints encode a nonlinear relationship between radio observations and position. The research question is whether a learned position map can generalize to coordinates and contiguous regions that were not used for training. The practical motivation is to reduce dependence on collecting training data at every possible position. A spatial holdout is essential here: a low error on familiar coordinates does not by itself answer the unseen-region question.

Tian et al. investigate massive-MIMO localization using covariance and truncated channel impulse-response fingerprints, fully connected networks, uncertainty estimates and fusion. Their subarray method addresses network size, and their sampling analysis motivates examining spatial data coverage. The work provides the physical-observable and feature motivation for this project; its measured localization accuracy is not a matched simulation target. [1]

Random forests combine randomized tree predictors and can be applied to regression. This project retains the RF configuration from the original proposal as the baseline, rather than claiming an exact RF localization reproduction from Tian et al. The implemented baseline uses bootstrap trees with all input features eligible for splitting, as specified by max_features=1.0. [2]

The project evaluates two modifications to that baseline: direct replacement by a compact MLP, and RF followed by an MLP residual correction. The contribution is an implemented and reproducible model comparison under controlled spatial holdouts, with negative results retained. A new neural-network family or literature-first residual-learning algorithm is not claimed.

### 1.1 Opened-paper gap and the implemented change

| Opened paper and scope | What remains open for this project | Change and evidence |
|---|---|---|
| Tian et al., Sections III–V, including covariance features, subarrays, uncertainty/fusion and sampling-density experiments | That measured study does not determine whether our proposal's RF or a compact direct MLP generalizes better under the declared ns-3 surrogate and exact contiguous holdouts. Sampling density itself is already studied in the paper and is not claimed as a new idea. | Replace RF with a compact direct MLP; test Interior/Edge, four fixed-test training budgets and a frozen TopEdge condition. Separately evaluate a residual hybrid and retain its negative result. |

The gap is deliberately conditional and project-specific: a missing controlled comparison in our A3/A4 pipeline, not proof of an unstudied problem throughout the literature. The paper supplies the observable and neural-localization motivation; this report supplies its own RF baseline, compact architecture and run evidence. The formal paper PDF was opened and its architecture table checked; the implemented network differs from that table. [1]

## 2. Connection to A3 and A4

The work follows the sequence in [A3's revised proposal](../A3/proposal.md): define the spatial-generalization question, examine the simulated channel, validate the map-generation procedure, then compare localization models. [A4](../A4/study_note.md) reconstructed Figure 7 spatial channel correlation and added Figure 6 delay/frequency-power observations. Its original measured and simulated curves did not agree exactly, and its limitations remain part of the final project's interpretation.

| Stage | Research role | Evidence carried forward |
|---|---|---|
| A3 proposal | Ask whether a compact MLP improves RF localization at unseen positions; adopt simulation-only uplink fingerprints | Channel/covariance features, spatial holdouts, train-only processing and reproducibility requirements |
| A4 experiments | Examine channel statistics before learned localization | ns-3 channel extraction, spectrum-conversion checks, spatial correlation and documented discrepancies |
| Final project | Build a two-dimensional fingerprint dataset and compare learned position maps | 100 simulation seeds, Interior/Edge tests, RF/direct-MLP/residual-hybrid results and verification |

A4's channel-statistic baseline and this report's localization baseline are different. A4 compares a correlation curve with the paper, using dimensionless discrepancy; this report compares RF and neural position estimates with errors in metres. The Final training dataset is newly generated, not the A4 correlation CSV. A4's moving-link consistency checks do not establish a static two-dimensional map, which is why a separate feasibility gate was required.

The instructor accepted this A4 baseline role during the A4 presentation, as confirmed by the student. The approved continuity is retained while the channel-statistic and positioning metrics remain explicitly distinguished.

### 2.1 Paper baseline beside the A4 reproduction

| Paper Figure 7, attributed reference crop | Own A4 ns-3 reconstruction |
|---|---|
| ![Paper Figure 7](../A4/reference/figure7-source.png) | ![A4 Figure 7 reconstruction](../A4/results/figure7-overlay.png) |

*Baseline comparison. The reference is Tian et al.'s measured spatial correlation; the right panel overlays its extracted curve with ten A4 LOS runs. The shaded range is minimum to maximum, not a confidence interval. Reference extraction and provenance are retained in [A4 provenance](../A4/reference/provenance.json). The measured studio and a statistical indoor channel have different propagation geometry and acquisition conditions, so exact agreement is neither achieved nor assumed. No unique explanation of the measured oscillations is established. [1]*

These are A4 channel-correlation figures, not Final positioning figures. The Final mechanism comparison uses its own matched RF predictions as the baseline in Section 6. The accepted A4 role does not turn correlation-curve discrepancy into localization error or validate the physical realism of the new static surrogate.

### 2.2 Approved scope changes from A3

The implemented scope also differs from the initial A3 configuration:

| A3 plan | Final implementation and reporting boundary |
|---|---|
| 16-antenna covariance, train-only PCA to 32 components | 32-antenna covariance, 1,024 real features, no PCA |
| MLP 32→64→32→2 | Compact MLP 1024→256→128→64→2 |
| RF, MLP and a neighbor/KNN sanity baseline | RF, direct MLP and an added residual hybrid; KNN was not included in the formal comparison |
| Grouped and spatial evaluations, sampling-density study | Interior and Edge completed; Grouped excluded; channel grid fixed at 0.1 m; training-fraction extension in Section 6.4 |
| Candidate run/split/initialization seed pools | 100 distinct channel seeds; split seed 201; model seeds 101–105 cycled across environments |
| Cross-path/revisit validation before a map | Evolving-scan gate failed; the separately declared static surrogate passed its operational gate |

The result is a scoped implementation of the A3 research objective, not a claim that every proposed experiment was completed. The residual hybrid was added during Final planning. The main RF-to-MLP question remains the one posed in A1/A3.

## 3. System Model and ns-3 Setup

One single-antenna UE is observed by a fixed planar BS array. ns-3 produces multipath coefficients and delays; a standalone exporter constructs complex frequency responses. The installed platform is ns-3.48 at source revision `d2add90b452d600cfb4859baed8e9ea633519447`. External simulator sources and libraries were not modified. The standalone build command, linked-library hashes and exact exporter snapshot are recorded in [build.json](results/maps-100-v1/build.json).

| Parameter | Value and interpretation |
|---|---|
| Channel | ThreeGppChannelModel, InH-OfficeMixed, forced LOS |
| Carrier and observed frequencies | 3.7 GHz; 100 tones spaced 180 kHz, 17.82 MHz first-to-last tone span |
| BS array | 4 by 25 elements; half-wavelength spacing; fixed pattern/orientation from exporter |
| UE/BS positions | UE height 1.73 m; BS (0,0,2.5) m |
| Map | x=1.1–5.3 m, y=−0.6–1.9 m; 43 by 26 positions, 0.1 m spacing |
| Learning subarray | Rows 0–3, columns 0–7; 32 elements, index row×25+column |
| Formal observation | Static t=0 per coordinate, zero velocity |
| Noise and RF calibration | No added receiver noise, calibrated path-loss or hardware impairments |
| Platform | GCC 12.3/C++23; Python 3.10.12, NumPy 1.24.4, scikit-learn 1.7.2, PyTorch 2.9.1+cu128 |
| Execution | CPU; CUDA unavailable; 12 model-training workers, one Torch/BLAS thread per worker |

Geometry and the statistical model are project assumptions, not surveyed coordinates or a reconstruction of the measured studio. This is direct channel extraction: no actual NR-SRS waveform estimation, packet scheduler, OAI, RU, E2 interface or xApp is required. Availability of a CUDA-built PyTorch package does not imply GPU execution.

For environment seed s and position p, the response is constructed as

$$
H_{s,m,k}(p)=\sum_{\ell=1}^{L_s(p)} a_{s,m,\ell}(p)\exp[-j2\pi f_k\tau_{s,\ell}(p)],
\qquad f_k=3.7\times10^9+(k-49.5)180\times10^3\;\mathrm{Hz},
$$

with k=0,…,99. The static observation has no explicit motion-Doppler term. The full array is used for spectrum-conversion checks, while the declared subarray response is retained for learning.

### 3.1 Map-generation feasibility and its limit

An initial evolving-scan pilot used two rectangle routes, shared endpoints and retraced returns. Fixed-RNG repeats and equal-time endpoints agreed, but only 38/96 subarray revisit comparisons passed the predeclared covariance/similarity gate. Maximum covariance discrepancy was 0.3005 against a 0.01 threshold. A stationary control retained identical responses across all observation times. These results show that the tested evolving acquisition procedure did not meet the project's position-only map criterion; they do not uniquely diagnose a simulator defect.

The adopted alternative initializes a fresh static ns-3 channel at each coordinate using the same seed, run and assigned streams within an environment. Positions therefore share a common-random-number initialization convention rather than unrelated coordinate seeds. A three-seed pilot passed exact order/revisit invariance, distinct-seed and declared near/far feature-change checks, with 18 spectrum checks. This statistical surrogate is reproducible, but it does not prove that the same physical scatterer coordinates exist across the map.

The failed scan, stationary control and passed static pilot remain separate evidence: [scan validation](results/consistency-v2/validation.json), [stationary validation](results/stationary-control-v1/validation.json), and [static pilot](results/static-pilot-v1/validation.json). Numerical agreement with ns-3 spectrum conversion establishes exporter consistency with the installed implementation, not independent physical validity.

## 4. Fingerprints and Experimental Protocol

### 4.1 Feature construction

At each position, let $H\in\mathbb{C}^{32\times100}$ contain the selected antenna responses. Form the trace-normalized antenna covariance

$$
C=\frac{HH^H}{\operatorname{tr}(HH^H)}.
$$

The feature vector concatenates 32 real diagonal entries, the real parts of 496 unique upper-triangle entries, and their 496 imaginary parts, producing x∈R^1024. The matrix is Hermitian and trace-normalized; the input dimension does not mean that all 1,024 components are unconstrained independent variables. Correlation is computed across the observed tones at one coordinate, without neighborhood averaging across positions.

All methods receive the same features and coordinate partitions. StandardScaler is fitted on the training partition only; validation/test data use the frozen training statistics. Coordinate mean and standard deviation are also fitted on training labels for the neural targets. OOF forests fit their own fold-local feature scalers. No PCA or test-position neighborhood pooling is used.

### 4.2 Repetition and seed policy

The instructor requires at least 100 repeated simulations starting with random seeds. The [frozen schedule](config/simulation-seeds.json) contains 100 distinct channel seeds selected without replacement using PCG64 with selection seed 20261217. For each environment, ns-3 uses the listed SetSeed value, SetRun=1 and channel streams beginning at 1. Each environment contains 1,118 coordinates: 111,800 channel observations in total.

The same 100 maps support both spatial conditions. There are 100 matched RF/MLP/hybrid comparisons for Interior and 100 for Edge, not 200 newly generated channel environments. Position samples, pilot runs, CV folds and neural epochs are not counted as simulation repetitions. Model seeds 101–105 cycle across environments and are shared between methods. Reported variability combines simulation and prescribed initialization variation; training-only variance is not separately identified.

### 4.3 Spatial holdouts

Interior withholds a contiguous internal region with normalized coordinates x_fraction∈[0.35,0.65], y_fraction∈[0.3,0.7]. Edge withholds the rightmost region x_fraction≥0.8. Remaining coordinates within 0.1 m of any test position are excluded before train/validation selection. Validation is 20% of the remaining coordinates, with split seed 201. One observation exists per coordinate, so a separate random-frame split would not be a distinct grouped experiment.

| Condition | Training | Validation | Test | Excluded buffer |
|---|---:|---:|---:|---:|
| Interior | 754 | 188 | 130 | 46 |
| Edge | 687 | 171 | 234 | 26 |

![Actual coordinate partitions](results/report-figures/spatial-splits.png)

*Figure 1. Stored coordinate partitions for environment 1, checked against environments 25/50/75/100. The grey points show the excluded buffer. These plots describe spatial support, not independent physical scatterer locations.*

Interior assesses spatial interpolation into a missing region; Edge assesses spatial extrapolation beyond training coverage. Their locations, support and sample counts differ, so a difference in error cannot be attributed solely to extrapolation. Test labels are reserved for evaluation; preprocessing, stopping and residual targets use training/validation data only.

## 5. RF Baseline and Modifications

### 5.1 Random forest baseline

The RF uses 100 trees, maximum depth 12, minimum samples per split 20 and max_features=1.0. It predicts two coordinates in metres by averaging the tree outputs. Settings are inherited from A1/A3, adapted to the new simulated covariance input. The RF is a localization baseline in this dataset, not reproduction of an error value from a different measured-SRS dataset.

### 5.2 Direct compact MLP

The first modification replaces RF with a fully connected MLP:

`1024 → 256 → 128 → 64 → 2`

Each hidden stage uses LeakyReLU(0.01); the final stage is linear. The network has 303,682 trainable parameters. Training minimizes MSE on training-standardized x/y targets; predictions are transformed back to metres before evaluation. RF trains on coordinates in metres, so the comparison includes the declared target-scaling/optimization choices rather than isolating network architecture alone.

The compact architecture replaced an initially attempted 4,793,058-parameter paper-width network to reduce compute. The incomplete large-model run is retained separately and excluded from these statistics. No original-paper uncertainty output, NLL loss or five-subarray fusion is claimed.

### 5.3 RF plus residual MLP

The second modification adds a same-capacity MLP to predict a correction to RF. Spatial GroupKFold(3), using 1.05 by 0.625 m training-region tiles, creates OOF RF predictions. For a training point i in fold k, the residual target is

$$
r_i=p_i-\hat p_{\mathrm{RF}}^{(-k)}(x_i).
$$

The residual MLP learns r_i divided elementwise by the training-coordinate standard deviation. A separate RF is fitted on all training coordinates for validation and deployment. Final estimates are

$$
\hat p_{\mathrm{hybrid}}(x)=\hat p_{\mathrm{RF}}(x)+\sigma_{p,\mathrm{train}}\odot g_\phi(z),
\qquad z=\operatorname{StandardScaler}_{\mathrm{train}}(x).
$$

OOF targets avoid using a point's own RF fit to define its residual, but RF fitted on all training data can have a different error distribution from the OOF forests. This mismatch is a limitation of the implemented hybrid and a candidate explanation for its results, not a mechanism isolated by an ablation.

### 5.4 Training and processing flow

| Setting | Direct and residual MLP |
|---|---|
| Optimizer / initial learning rate | Adam / 0.0002 |
| Batch size | 64 |
| Learning-rate schedule | Multiply by 0.8 every 10 epochs |
| Budget | Maximum 60 epochs; validation patience 15 |
| Selection | Restore best-validation checkpoint |
| Formal model seeds | 101–105, cycled by environment |

The architectures, split definitions and settings were frozen before the formal evaluation for each condition. Edge was added after Interior results, using unchanged settings and the same seeds. The Edge geometry had also been specified in the earlier three-split design. No model or channel parameters were tuned against the reported test scores.

```mermaid
flowchart TD
    A[100 distinct simulation seeds] --> B[Static channel map and covariance features]
    B --> C[Separate Interior and Edge partitions]
    C --> D[Train-only preprocessing]
    D --> E[RF baseline]
    D --> F[Direct compact MLP]
    D --> G[Training-only spatial OOF RF predictions]
    G --> H[Residual targets and compact MLP]
    E --> I[RF prediction plus residual correction]
    H --> I
    E --> J[Matched test-position errors]
    F --> J
    I --> J
    J --> K[Per-environment metrics and paired verification]
```

## 6. Results vs. Baseline

For each test sample, error is e_i=||p_hat_i−p_i||_2 in metres. Distance RMSE is sqrt(mean(e_i²)), rather than coordinate-wise RMSE. Mean, median, RMSE, P90 and threshold fractions are computed within each environment first. Tables report averages of those environment metrics; SD is across the 100 environment mean errors. It is not a confidence interval over independent positions.

| Split | Method | Mean error ± SD (m) | Median error (m) | Distance RMSE (m) | P90 (m) |
|---|---|---:|---:|---:|---:|
| Interior | RF | 0.4592 ± 0.0636 | 0.4493 | 0.4822 | 0.6544 |
| Interior | Direct MLP | 0.1580 ± 0.0272 | 0.1537 | 0.1716 | 0.2500 |
| Interior | RF + residual MLP | 0.4539 ± 0.0817 | 0.4491 | 0.4848 | 0.6747 |
| Edge | RF | 0.8412 ± 0.0628 | 0.8323 | 0.8836 | 1.2148 |
| Edge | Direct MLP | 0.2642 ± 0.0238 | 0.2537 | 0.2960 | 0.4552 |
| Edge | RF + residual MLP | 0.8474 ± 0.0700 | 0.8441 | 0.8901 | 1.2134 |

| Split | Method | Within 0.5 m | Within 1.0 m |
|---|---|---:|---:|
| Interior | RF | 64.82% | 99.18% |
| Interior | Direct MLP | 100.00% | 100.00% |
| Interior | RF + residual MLP | 63.70% | 98.63% |
| Edge | RF | 12.83% | 68.48% |
| Edge | Direct MLP | 95.54% | 100.00% |
| Edge | RF + residual MLP | 11.66% | 67.82% |

### 6.1 Paired comparison and uncertainty

| Split | Paired difference | Mean difference (m) | Bootstrap 95% interval (m) | First method improved |
|---|---|---:|---|---:|
| Interior | Direct MLP − RF | -0.30117 | [-0.31552, -0.28791] | 100/100 |
| Interior | RF + residual MLP − RF | -0.00529 | [-0.00989, -0.00010] | 67/100 |
| Interior | RF + residual MLP − Direct MLP | +0.29588 | [+0.27954, +0.31396] | 0/100 |
| Edge | Direct MLP − RF | -0.57701 | [-0.58929, -0.56841] | 100/100 |
| Edge | RF + residual MLP − RF | +0.00621 | [+0.00031, +0.01224] | 52/100 |
| Edge | RF + residual MLP − Direct MLP | +0.58322 | [+0.57307, +0.59585] | 0/100 |

Negative paired differences favour the first method. The interval resamples the 100 paired environment mean-error differences, using 10,000 bootstrap replicates and RNG seed 20261218. These are exploratory percentile intervals without multiple-comparison correction. Individual correlated positions are not treated as independent simulation repetitions.

### 6.2 Error distributions

![Interior error CDF](results/models-interior-100-v2/error-cdf.png)

*Figure 2. Interior pooled test-error CDF across 100 environments, each with 130 test coordinates.*

![Edge error CDF](results/models-edge-100-v1/error-cdf.png)

*Figure 3. Edge pooled test-error CDF across 100 environments, each with 234 test coordinates. The two spatial conditions are not pooled together.*

### 6.3 Interpretation

Direct MLP is the best of the three implemented methods on both conditions. Relative to RF, its mean-error reduction is 65.6% on Interior and 68.6% on Edge, with improvements in all 100 paired realizations per split. This supports the RF-to-MLP replacement under the declared data and training protocol.

Residual correction does not yield a robust additional gain. On Interior it lowers mean error by only 0.0053 m while worsening RMSE and P90; on Edge it raises mean error by 0.0062 m and worsens RMSE, with only a marginally lower P90. The count of improved Edge realizations (52/100) does not imply a lower aggregate mean because gain/loss magnitudes differ. The hybrid is worse than direct MLP in all 100 realizations of both conditions.

All three methods have higher error on Edge, consistent with a harder spatial generalization task. This observation does not establish extrapolation as the sole cause: the train/test locations, training support and test sample counts also change. The paired intervals quantify uncertainty over the prescribed simulation/initialization schedule, not over measured buildings or independently randomized split geometries.

### 6.4 Four-point sweep and frozen new condition

The approved extension retains the same 100 maps and compares RF with direct MLP only. Four Interior fractions use 188/377/565/754 training positions (25/50/75/100%), with unchanged validation/test/buffer coordinates and one nested spatially balanced subset schedule (seed 301). Full-data models/predictions are reused only after compatibility/hash checks. The new TopEdge policy holds out y>=1.4 m and was frozen before its condition-specific scores; it is not a new physical environment or a claim that its coordinates were absent from earlier maps.

**Supplementary sweep/TopEdge:** 500/500 paired evaluations saved (100 full-data references reused; 400 new pairs planned); final verification passed.

[Frozen protocol](results/sweep-100-v1/protocol.json), [configuration](results/sweep-100-v1/configuration.json).

| Case | Training positions | Method | Mean error ± SD (m) | P90 (m) |
|---|---:|---|---:|---:|
| interior-025 | 188 | rf | 0.4508 ± 0.0776 | 0.6639 |
| interior-025 | 188 | mlp | 0.1795 ± 0.0422 | 0.3045 |
| interior-050 | 377 | rf | 0.4673 ± 0.0669 | 0.6571 |
| interior-050 | 377 | mlp | 0.1953 ± 0.0324 | 0.3031 |
| interior-075 | 565 | rf | 0.4750 ± 0.0649 | 0.6650 |
| interior-075 | 565 | mlp | 0.1764 ± 0.0262 | 0.2733 |
| interior-100 | 754 | rf | 0.4592 ± 0.0636 | 0.6544 |
| interior-100 | 754 | mlp | 0.1580 ± 0.0272 | 0.2500 |
| topedge-100 | 654 | rf | 1.0685 ± 0.0626 | 1.6050 |
| topedge-100 | 654 | mlp | 0.5138 ± 0.0421 | 0.9028 |

![Four-point sweep](results/sweep-100-v1/training-fraction-sweep.png)

*Error bars are SD across the 100 environment mean errors at each point. The four points are training-data budgets, not four channel-grid spacings.*

![Frozen TopEdge condition](results/sweep-100-v1/topedge-result.png)

TopEdge mean errors are 1.0685 m for RF and 0.5138 m for MLP; MLP improves in 100/100 paired realizations. This condition was not used to change architecture, subset fractions or optimization settings. [Full sweep report and paired comparisons](sweep_report.md).

All fractions use the same maximum 60 epochs. This permits maximum 180/360/540/720 gradient updates, respectively, so data quantity and optimization exposure are not isolated. The subset schedule is fixed across environments; alternate-subset variability is not estimated. Timing pilots are excluded. These 500 evaluations use 100 underlying channel seeds, not 500 independent channel simulations.

## 7. Computational Cost and Reproducibility

| Split | Method | Recorded fit time (s) | Serialized components (MiB) | Mean batch-one median latency (ms) |
|---|---|---:|---:|---:|
| Interior | RF | 111.53 | 0.610 | 19.588 |
| Interior | Direct MLP | 12.47 | 1.161 | 0.529 |
| Interior | RF + residual MLP | 308.36 | 1.772 | 20.275 |
| Edge | RF | 91.51 | 0.554 | 15.663 |
| Edge | Direct MLP | 9.11 | 1.161 | 0.413 |
| Edge | RF + residual MLP | 256.76 | 1.716 | 16.455 |

Epoch-budget observations: Interior: direct MLP 100/100 and residual MLP 0/100 reached the 60-epoch cap. Edge: direct MLP 100/100 and residual MLP 0/100 reached the 60-epoch cap.

Recorded times were measured with concurrent CPU workers. Some RF/OOF timings are inherited from validated earlier fits reused during interrupted/resumed execution, and are not new compute time in the final batch. Serialized RF size includes preprocessing; direct-MLP size is its weights; hybrid size sums RF/preprocessing and residual weights. The batch-one latency statistic averages each environment's median, with ten warm-ups and fifty timings per environment. Feature construction and radio latency are excluded. These figures describe this workload and do not establish an isolated hardware or end-to-end real-time benchmark.

Two required model-verification stages passed for each condition: metric/split/OOF/hash checks over all 100 environments, and checkpoint reloads on environments 1/25/50/75/100. Every reloaded RF/direct/hybrid prediction in those cases matched stored values exactly. Map verification separately recomputed 111,800 covariance fingerprints, checked 100 raw/feature hashes and 300 PSD cases, and verified the timing-pilot/full-run raw hash match.

| Evidence | Artifact |
|---|---|
| Seed schedule and feature/map settings | [seeds](config/simulation-seeds.json), [map configuration](results/maps-100-v1/configuration.json) |
| Independent map verification | [map checks](results/maps-100-v1/independent-verification.json) |
| Interior metrics / predictions / verification | [summary](results/models-interior-100-v2/summary.json), [per-environment CSV](results/models-interior-100-v2/per-environment.csv), [checks](results/models-interior-100-v2/validation.json), [checkpoints](results/models-interior-100-v2/checkpoint-verification.json) |
| Edge metrics / predictions / verification | [summary](results/models-edge-100-v1/summary.json), [per-environment CSV](results/models-edge-100-v1/per-environment.csv), [checks](results/models-edge-100-v1/validation.json), [checkpoints](results/models-edge-100-v1/checkpoint-verification.json) |
| Post-hoc residual diagnostics | [diagnostics](results/residual-diagnostics.json) |
| Flowchart, source and exact commands | [source index](src/README.md) |

Model weights, per-position predictions, OOF/fold assignments, train/validation/test indices and execution records are retained locally. Completed compatible tasks were reused only after configuration, seed, data, split and artifact checks; incomplete or different-architecture runs are not pooled. Large local raw/checkpoint files have not been externally published. Missing files in a downloaded subset must not be described as fully reproduced results.

The reports are generated by [write-report.py](src/write-report.py) and [this template](src/report_template.md). After verification artifacts are available, the following regenerates the Edge supplement and the integrated main report without retraining:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 Final/src/write-report.py --folder models-edge-100-v1
```

## 8. Discussion and Limitations

The direct MLP is the successful RF replacement in these tests. The residual extension was implemented and evaluated as proposed, but it failed to add a robust advantage. This outcome answers both model-comparison questions without selectively reporting successful regions or seeds.

Edge also exposes an RF range limitation. RF coordinate estimates average training-label values, so they cannot exceed the training-coordinate range. Here training x ends at 4.3 m and Edge test x spans 4.5–5.3 m, implying a 0.600 m lower bound on mean x error, and therefore on mean Euclidean error. The stored RF predictions satisfy this bound in all 100 realizations. This specific bound does not apply to the unconstrained neural outputs or necessarily to the hybrid.

Post-hoc correction/error cosine alignment averages only 0.081 on Interior and 0.067 on Edge, despite mean correction magnitudes of 0.120 and 0.102 m. Nonzero corrections therefore do not consistently point in the required direction. This is descriptive evidence. OOF/full-RF distribution mismatch, spatial support and optimization budget are possible explanations; none has been isolated causally.

The following boundaries govern interpretation:

1. **Statistical surrogate:** Common-random-number initialization is not verified fixed-scatterer physical geometry. Operational repeatability is not measurement validation.
2. **Ideal observations:** Forced LOS and noiseless direct channels omit SRS estimation error, calibration drift, hardware effects and dynamic obstructions. A4's noise/geometry studies are separate and were not silently adopted as final settings.
3. **Limited spatial coverage:** One map geometry and one Interior/Edge definition were used. Their different test positions, sample counts and training support prevent attributing all performance differences to extrapolation alone.
4. **Finite model search:** No exhaustive RF/MLP search or uniform-grid-spacing sweep was performed. Section 6.4 separately records the training-fraction extension and its completion status. The 60-epoch budget and target-scaling choices are part of the comparison; changing data quantity also changes optimizer-update count, so model capacity or data density alone is not isolated.
5. **Coupled randomness:** Five model seeds cycle across 100 channel seeds. Training-only variance is not separately estimated; the 100 seeds do not represent 100 measured rooms.
6. **No real-data transfer claim:** Cross-room, cross-device, cross-day, actual SRS and live positioning remain untested. Measured-paper accuracy and A4 dimensionless curve discrepancies are not matched positioning baselines.

Future work should first validate a defensible fixed-environment or measured channel map, then test the existing methods without post-hoc test tuning. Multiple predeclared spatial regions, density controls and a focused residual-distribution ablation would clarify the remaining questions. These are future work, not completed deliverables.

### 8.1 Student and AI contributions

The student supplied the topic and earlier proposals, confirmed the instructor's acceptance of the A4 baseline role, selected the simulation-only scope and compact-model budget, and authorized the spatial conditions, repeated runs and sweep extension. The student also reviewed progress and discussed how the results connect to A3/A4. The student personally executed `python3 Final/src/validate-report.py` and supplied its PASS output: six numerical rows, 35 local links, ordered citations and generation hashes. This was a report-consistency check; it did not regenerate channels or retrain models.

The Codex/ChatGPT assistant helped design and revise the C++/Python implementation, operated the authorized local ns-3 and model-training jobs, generated plots and drafted this report. Numerical evidence comes from those recorded executions, not generated example values. Checks include raw/feature hashes, spectrum conversion, training-only split/scaler/OOF boundaries, recomputed metrics, checkpoint prediction equality and report-to-summary comparisons. These checks establish consistency and reproducibility within their scope; they are not an independent physical validation or a substitute for the student's ability to explain the scripts.

Only papers actually opened are cited as related work. Before presenting, the student must be able to explain the feature construction, RF-to-MLP change, test separation and the failed hybrid result. The AI-use statement describes the recorded division of work without claiming that the student independently implemented or verified every component.

### 8.2 Alignment with the instructor's deliverables

The course handout asks the advanced path for an A4 baseline, a table of gaps in one to three opened papers, a mechanism or policy change, at least four sweep points plus a condition not used in design, spread across seeds, and measured gain and cost. This report follows those evidence requirements; the separately supplied minimum of 100 simulation seeds is stricter than the handout's five per point and governs our protocol. Presentation formatting and submission requirements remain separate from report content. [3]

| Requirement | Evidence or current status |
|---|---|
| One defensible claim and explanation | Opening claim; Edge RF range bound and its limitations in Section 8 |
| Own A4 baseline and opened-paper gap | Sections 1.1 and 2.1; instructor acceptance reported by the student |
| End-to-end modification | Section 5 flowchart, source index, saved configurations, predictions and verification |
| Repeated simulation and spread | 100 paired channel seeds per condition; mean ± SD and paired intervals, Sections 4 and 6 |
| At least four points | 25/50/75/100% training budgets, fixed Interior validation/test/buffer; Section 6.4 |
| Condition not used in design | Frozen TopEdge policy, same maps and model settings; Section 6.4. This is not a new measured room. |
| Gain and cost | Errors in Section 6; fitting time, inference latency and artifact size in Section 7, with measurement caveats |
| One-page claim sheet | Accompanying Markdown/PDF records published experiment commit c8c1032; main-result evidence is on final-PDF slide 6 |
| 12-minute talk plus 8-minute Q&A | [Final PDF](final_TimesNewRoman.pdf): ten content pages, references on page 11 and three backups on pages 12–14. Actual rehearsal timing is unmeasured. The [old PPTX](Final-localization-en.pptx), [old PDF](Final-localization-en.pdf) and [old speaker notes](presentation.md) are superseded drafts; no matching final PPTX was supplied. |
| PPTX/PDF, code/config/seeds/commit pushed 48 hours before talk | Experiment code, configuration, seeds and evidence were pushed on 2026-12-18 as c8c1032. Final PDF supplied on 2026-12-21; its matching PPTX is not available. Talk date is unknown, so 48-hour compliance is unverified. See [version record](config/submission-version.json) for the document-revision lookup. |
| Rehearsal recording and LLM feedback | Actual recording and feedback are not supplied; no rehearsal completion is claimed |
| Responses to both peer reviewers | Questions not supplied; Section 8.3 remains pending |

The experiment has a published code/evidence revision, and the final PDF has been identified explicitly. This does not establish completion of the outstanding final-PPTX, rehearsal or peer-review requirements.

### 8.3 Responses to the two assigned reviewers

**Reviewer 1:** Question not yet supplied. Response and supporting report/figure references pending.

**Reviewer 2:** Question not yet supplied. Response and supporting report/figure references pending.

These entries must be replaced with the actual assigned questions and evidence-based responses before the final-report deadline, 2026-12-22 at 08:00 Asia/Taipei. No hypothetical question is presented as a received peer review.

## 9. Conclusion

The project connects A3's spatial-generalization proposal and A4's channel-statistic experiments to a completed two-dimensional localization study. With the same 100 simulation seeds and matched data, the compact direct MLP reduces RF mean localization error by 65.6% on Interior and 68.6% on Edge. The RF-plus-residual-MLP extension does not provide a robust improvement and is retained as a negative result. The evidence supports model replacement within the declared statistical simulation, while its physical realism and real-SRS transfer remain open.

The final report, flowchart/source and baseline comparisons are available, and the A4 baseline role was accepted by the instructor as confirmed by the student. The final presentation is the student-supplied final_TimesNewRoman.pdf; the earlier generated PPTX/PDF and speaker notes are superseded. Actual rehearsal recording/feedback, peer review and remaining submission requirements are not claimed complete here.

## References

[1] G. Tian, I. Yaman, M. Sandra, X. Cai, L. Liu, and F. Tufvesson, “Deep-Learning-Based High-Precision Localization With Massive MIMO,” *IEEE Transactions on Machine Learning in Communications and Networking*, vol. 2, pp. 19–33, 2024, doi: [10.1109/TMLCN.2023.3334712](https://doi.org/10.1109/TMLCN.2023.3334712). Formal author-supplied PDF checked locally; [university post-print](https://portal.research.lu.se/files/165039395/TMLCN.pdf).

[2] L. Breiman, “Random Forests,” *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001, doi: [10.1023/A:1010933404324](https://doi.org/10.1023/A:1010933404324). [Author-hosted manuscript](https://www.stat.berkeley.edu/~breiman/randomforest2001.pdf).

[3] Ray, “Final Project: Presentation Rules and Peer Review,” Multimedia Wireless Networks, course handout, Dec. 9, 2026, pp. 1–4. User-supplied PDF opened locally; SHA-256: `693616dc350ae5d805d882053dcd7b53f5577f3f4c5f91064fa723eb2cc1fd11`.
