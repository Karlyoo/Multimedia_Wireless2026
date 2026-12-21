# Final Project Experiment Specification

Date: 2026-12-18 (Asia/Taipei)

## Approved Final Slide and Version Update, 2026-12-21

User now explicitly requests committing/pushing these final-PDF/version corrections and updating the root README. Replace the Final submission entry with clear canonical report, corrected final PDF, claim sheet, source and CDF/sweep links; mark actual rehearsal/reviewer responses and matching final PPTX as outstanding. Remove stale pre-publication status language from active document metadata without claiming a future commit hash. Preserve the experiment revision c8c1032; commit the corrected PDF, retained original, generators/validators, provenance and reconciled project documents on existing main after checks, then push. No additional training or slide redesign.

User subsequently authorized correcting the final PDF's page4 A4 RMSE annotation from0.2670(single run1) to0.1714(ten-run LOS mean curve). Preserve the supplied original under Final/reference, change only the identified page4 text content using its existing embedded font/coordinates, and keep the canonical final filename. Verify every other page's extracted text and rendering is unchanged; on page4 verify only the numeral region changes. Refresh PDF hashes, claim-sheet provenance and obsolete discrepancy notes. No model rerun or commit/push is requested.

User requests replacing stale uncommitted/unpublished labels with the actual published experiment revision and supplies `/home/karl/Downloads/final_TimesNewRoman.pdf` as the final presentation. Preserve that PDF byte-for-byte as Final/final_TimesNewRoman.pdf and use its actual 14-page order: ten content pages, references on page11 and backups on12–14; main result remains page6. Experiment code/evidence was committed and pushed on2026-12-18 as c8c1032c26baff72a7c24aff0938d560d21360dd. Record this fixed experiment revision separately from later document edits, without inventing a hash for uncommitted updates. Update report/claim-sheet generators, submission index and entry links. The final PDF already prints c8c1032 and needs no version-text alteration. Keep the old generated PPTX/PDF and notes explicitly labelled as superseded drafts; no matching PPTX for the supplied final PDF was provided. Validation must distinguish final-PDF version/page/numerical checks from the old editable-deck layout checks. Preserve the experiment data/metrics, pending actual rehearsal/reviewer answers and unknown talk date. No new training, unrelated slide edits, or automatic commit/push is requested in this turn.
Status: User approved RF, direct MLP and RF plus residual MLP experiments, simulation-only inputs, the ns-3 static-evaluation route, and compact MLPs. The user confirms that the instructor accepted the A4 channel-statistic baseline role during the A4 presentation; preserve this approved continuity. This does not imply completion of every Final submission requirement.

## Authorized Repository Publication

User explicitly requested commit and push of the current work. Publish the reports, existing figures/CDFs, sources, configurations, seeds, source snapshots, manifests, metrics, verification records and small saved predictions/split indices on existing main. Exclude channel-response binaries, large map/feature arrays, model weights/serialized estimators and Python caches using scoped ignore rules. Preserve exact CSV bytes. Validate report and presentation, audit all selected files/relative report links and test validation using only a staged-file snapshot before committing. Keep all original experiments unchanged. The user cancelled further slide redesign; preserve the existing deck and canonical result figures. Record the commit as the code/evidence version; full raw-data regeneration/checkpoint reload still requires excluded local artifacts and an external ns-3 installation. Actual rehearsal and reviewer responses remain incomplete. No new branch, worktree, remote repository, LFS migration or external message is authorized.

## Final Report Deliverable

## Approved Presentation Deliverable

User supplied `/home/karl/Downloads/Final Project Slide Template.pptx` and explicitly requested a presentation following the instructor's requirements. Build the established English local PPTX/PDF and speaker notes, using the supplied template's theme and advanced-path sequence. Remove guide/basic/check placeholders. Use ten content slides (nine required plus one extra result sharing the main-result time), one references slide and at most five untimed backups. Target 720 seconds speaking, with 480 seconds Q&A separately; timing is a plan until a real rehearsal is recorded. Keep editable text at least 24 pt and at most 40 displayed words per content slide, counting chart labels; original attributed paper-figure lettering is separately disclosed. Preserve the one scoped Edge claim, actual baseline discrepancy, literature gap, exact RF/MLP change, four-point spread, frozen TopEdge and cost, partial RF-range explanation and negative hybrid result. Cite source/run provenance in embedded notes and a source map. Record AI roles/student validation truthfully without inventing caught mistakes, rejected advice or pre-run quantitative predictions. Update claim sheet/report to actual slide numbers after verification. Final experiment commit/publication, actual rehearsal and reviewer answers remain pending; no simulation/training or commit/push is authorized by this presentation task.

## Report Scope

Student supplied terminal output confirming a personal execution of `python3 Final/src/validate-report.py` with PASS (six numerical rows, 35 local links, ordered citations and generation hashes). Update AI/student disclosure to record this report-consistency check; do not describe it as retraining, channel regeneration or a full independent experiment reproduction.

User now requests rewriting the report against the supplied instructor requirements. Preserve the established English report and all verified results. Add one defensible claim with a scoped structural explanation, an opened-paper gap table (1–3 papers), explicit A4 baseline/metric bridge and paper-versus-simulation evidence, four-point sweep/TopEdge evidence, gain/cost traceability, truthful AI/human roles and a short two-reviewer response section. Unreceived reviewer questions/answers remain explicitly pending. Also prepare the required one-page claim sheet as reviewable Markdown/PDF with exact fields; missing slide number/final commit/publication/rehearsal must remain marked pending. The PDF is an audit/spec source, not authorization to create commits, publish, fabricate peer feedback or build slides. No new training is requested.

User requested a complete report after results review. Keep the established English repository submission at Final/report.md, generated from its source template and verified artifacts; Final/edge_report.md remains a supplementary single-split report. Include an abstract, problem/related work, A3/A4 continuity and explicit deviations, mathematical channel/feature/estimator definitions, ns-3 settings, RF baseline and both modifications, spatial splits/OOF/seed policy, combined results and paired uncertainty, computational cost, reproducibility, discussion, limitations and conclusion. Document completed versus unperformed A3 items. Preserve negative hybrid results, identify the static-map surrogate, distinguish observations from causal hypotheses and avoid real-SRS/measurement-replication claims. No additional training, tuning, publishing or commit is requested.

## Approved Four-Point Sweep and New Condition

The user now explicitly authorizes running the proposed additional experiments. Preserve the instructor-approved A4 baseline role and all completed Interior/Edge artifacts. Reuse the same 100 verified channel maps, train only RF and direct compact MLP, and do not run residual networks/OOF forests in this extension.

Freeze the Interior test (130), validation (188) and exclusion (46) coordinates from the completed protocol. Sweep 25%, 50%, 75%, 100% of its 754-position training pool, using floor counts 188,377,565,754. Construct one nested, spatially balanced ordering using subset seed 301: partition training positions into a clamped 4 by 4 grid over the declared map, shuffle each tile and the tile order once, then round-robin nonempty tiles until exhausted. Retain the original training-array order within each selected subset. Use the identical subset membership for all 100 environments and both models. The 100% case must preserve the original full training order and reuse only hash/configuration/split-compatible RF/direct-MLP artifacts. The discarded training-pool points are unused, not added to validation or test.

New condition fixed before execution: TopEdge, y >=1.4 m with 1e-12 inclusion tolerance (upper approximately 20% of the map), a 0.1 m spatial exclusion buffer, then validation of floor(20% of remaining positions) using split seed 201. Train on all remaining training coordinates. This is an unevaluated holdout policy with new condition-specific scores, not a new physical environment or a claim that its coordinates never appeared in earlier maps. It is not used to select fractions, models or hyperparameters; no settings change after its results. Preserve both per-model settings: RF 100 trees/depth12/min split20/max_features1.0; MLP1024→256→128→64→2, LeakyReLU0.01, train-only feature/target scaling, Adam2e-4, batch64, decay0.8/10epochs, max60/patience15 and the same cycling model seeds101–105.

Formal budget: 100 simulation seeds per point/condition, 400 Interior sweep pairs (100 reused) plus 100 TopEdge pairs; 400 new RF/MLP paired training tasks total. Start with a one-environment 10-epoch timing pilot for fraction25% and TopEdge, excluded from formal results and used for runtime/invariant checks only. New formal output results/sweep-100-v1, independent immutable protocol/configuration/subset manifest saved before training. No channel simulation reruns. Use 12 CPU workers with one Torch/BLAS thread each, unless measured resource failure requires a documented execution-only adjustment.

Retain model/preprocessing/scales, exact splits and unused-pool indices, per-position predictions, metrics, train histories, times and hashes. Verify nested subsets, unchanged Interior test/validation, input/provenance hashes, finite outputs, exact full-data prediction reuse, independent metrics and checkpoint reloads at environments1/25/50/75/100 for all five cases. Plot RF/MLP mean error against training fraction with cross-seed SD; report TopEdge separately. Auto postprocess and refresh report/progress after the full protocol completes, without tuning, committing or publishing. The snapshot protocol and new-condition settings are frozen before viewing any extension test metrics.

## 1. Research Question and Reference

Can RF plus a neural residual correction improve localization at unseen coordinates/regions relative to RF alone and direct MLP regression? Retain A1's spatial-generalization question; A3 permits simulation-only input, and A4 supplies channel-statistic evidence rather than a positioning baseline.

RF: 100 trees, max depth 12, min samples per split 20, max_features=1.0. Direct and residual MLPs both use 1024 → 256 → 128 → 64 → 2 (303682 trainable parameters). Use LeakyReLU(0.01), MSE and no uncertainty fusion. This is a project-designed compact architecture, not the original Table 4 network from Tian et al., DOI 10.1109/TMLCN.2023.3334712. Improvement and literature novelty are not assumed.

Architecture change approved by user after reviewing computational cost: stop the large-network training/monitor, preserve their completed results and source/configuration as a partial exploratory run, and start a separate models-small-100-v1 batch. The large model has 4793058 parameters; the compact model has 15.78 times fewer. Do not pool architectures or present the stopped large batch as 100 repetitions. Reuse the already verified 100 simulation maps, unchanged seeds, features, split indices, RF configuration, OOF rules and training budget. Reusing completed large-batch RF/OOF artifacts is allowed only after checking feature/split/model-seed/configuration compatibility and artifact hashes; compact neural models must train afresh.

Compact timing pilot passed: 303682 parameters, approximately 1.2 MB serialized weights per MLP, direct/residual ten-epoch training 0.220/0.207 s, 1.32 s task time with validated cached RF/OOF artifacts. This pilot is excluded from formal compact results. The large training/monitor both exited with code 130; 12 completed large tasks and their sources/configuration are preserved, with stopped status and a report snapshot.

Hybrid output is RF(X) + residual_MLP(X). Residual labels are true position minus spatially grouped out-of-fold RF prediction, formed within training data only. Refitting RF on the complete training partition introduces an acknowledged residual-distribution difference. Report total hybrid cost including OOF training.

## 2. Instructor's 100-Simulation Requirement

User supplied: "For your simulation, at least 100 repeated simulations starting with a random seeds are required."

Require >=100 distinct simulation seeds and valid completed realizations per reported simulation configuration. Freeze the list in config/simulation-seeds.json before formal generation: NumPy PCG64 selection seed 20261217, 100 distinct draws without replacement from [1, 2147483647]. Installed ns-3 RngStream requires nonzero seed <4294944443. SetSeed is the listed seed, SetRun=1, channel streams from 1.

Each environment supplies identical data/splits to RF, direct MLP and the hybrid. Thus each method and each split has 100 matched simulation results. Pilots, exact repeats, CV folds, coordinate samples and neural training seeds do not count toward 100. Preserve failed attempts and do not select seeds by positioning performance.

## 3. Channel Assumptions and Consistency Gates

Use existing ns-3.48, InH-OfficeMixed forced LOS, 3.7 GHz, 100 tones spaced 180 kHz, one UE antenna, a 4 by 25 BS array with half-wavelength spacing, BS (0,0,2.5) m and UE height 1.73 m. Approximate geometry is a simulator assumption. No actual SRS receiver, measured SRS input, RF/noise/path-loss calibration, OAI or packet scheduler is required.

Original predeclared gate: seed 20261109, runs 1/2/3, streams from 1, two rectangle routes from (1.1,-0.6) to (1.5,-0.2) and retraced returns, 0.05 m steps and 33 paused observations at 1 s intervals. Zero instantaneous velocity, update period 0.001 s. Exact route/run-1 repeat, finite nonzero channels and first/last spectrum checks required. Shared/revisited coordinates require phase-invariant response similarity >=0.99 and relative trace-normalized covariance discrepancy <=0.01. These are position-only map criteria, not universal 3GPP conformance criteria.

The evolving-scan route failed revisits: subarray32 passed 38/96 comparisons; maximum covariance discrepancy 0.3005113. Equal-time endpoints and exact repeats passed. Stationary control: three runs plus repeat, 132 snapshots unchanged componentwise; eight spectrum checks passed. Preserve this failed map method and stop using it for localization data.

User then approved testing a static common-random-number surrogate: at each coordinate initialize a fresh channel model with the same environment seed/run/streams, query once at t=0, retain zero velocity. Do not claim this preserves fixed physical scatterer coordinates. Predeclared static checks: exact position-order/revisit invariance, distinct channels across three seeds, <=0.05 normalized covariance change at 1 mm, and median 1 cm change below nonzero far-position changes. Static pilot passed all operational checks: six exports, 84 observations, 18 full-array spectrum checks. This does not establish physical measurement realism or universal spatial consistency.

## 4. Frozen Map and Feature Budget

Map timing pilot: 43 by 26 positions at 0.1 m spacing over x=[1.1,5.3], y=[-0.6,1.9], 1118 positions/environment. Extraction plus features took 2.05 s, with 57,241,600 raw bytes/environment.

Formal generation: all 100 seeds regenerated afresh, four workers, 111,800 positions and 5,724,160,000 raw bytes total. Output: results/maps-100-v1. Three first/middle/last full-array spectrum checks per environment; raw first-environment hash must match the timing pilot. This coarse grid does not reproduce the paper's dense spatial sampling.

Keep 32 antennas from rows 0–3 and columns 0–7, array index row*25+column (installed array geometry indexing), and all 100 tones. Form C=H H^H / trace(H H^H). Encode 32 real diagonals then 496 unique upper-triangle real and 496 imaginary components, giving 1024 real features. This is not A1's measured PDP/phase/power feature representation. No PCA. Fit common feature StandardScaler and coordinate scale from training data only.

Record source revisions, dirty state, source/library hashes, exact commands, seeds, positions, feature definitions, execution status and failures. Keep raw complex float64 responses, features, manifests and hashes. Full formal generation has now completed; training remains a separate completion requirement.

## 5. Frozen Splits and Residual Targets

On 2026-12-18, after Interior completion, the user explicitly requested the Edge extension. Interior remains complete and unchanged. Add results/models-edge-100-v1: the same 100 simulation seeds/maps and compact architecture, with right-edge test positions fractional x >=0.8, exclusion of remaining coordinates within 0.1 m of test points, validation from 20% of the remaining positions using split seed 201. Use exactly the frozen RF/OOF/optimizer/60-epoch settings; do not tune against Edge scores. Compare RF/direct MLP/residual hybrid on 100 matched Edge environments. This tests spatial extrapolation; do not pool its scores with Interior. The two conditions reuse the same 100 simulation maps, not 200 newly generated environments.

Reuse eight compatible completed compact Edge tasks from the earlier three-split models-small-100-v1 only after full existing configuration/architecture/data/seed/split/artifact validation; preserve origin hashes and unchanged predictions/weights. Train the remaining 92 Edge tasks. Never reuse Interior fitted models for Edge because training partitions differ. Freeze Edge checkpoint cases to environments 1/25/50/75/100. Keep Final/report.md as the completed Interior report with an extension/comparison section, and generate Final/edge_report.md plus separate Edge metrics/CDF/validation. No further baseline or hyperparameter change is authorized by this extension.

For the completed Interior phase, every environment uses the same coordinate partitions from split seed 201: fractional x in [0.35,0.65] and fractional y in [0.3,0.7] are held out as a contiguous internal region. Grouped remains excluded. Interior alone supports internal-region generalization; the subsequently requested Edge extension above separately assesses spatial extrapolation.

For spatial splits, exclude remaining points within 0.1 m of any test coordinate, then select validation from remaining positions. All coordinate sets are disjoint; one observation per coordinate means a separate random-frame split is inapplicable.

Within the training partition, use GroupKFold(3) with 1.05 by 0.625 m spatial tiles to produce RF OOF predictions. Each OOF fold fits its own feature scaler. Direct/residual MLPs use the complete training partition's common preprocessing. Save fold IDs, group IDs, targets and split indices. No test labels influence preprocessing, hyperparameters, stopping or residual construction.

## 6. Frozen Training and Cost Budget

Timing pilot: one environment/grouped split, 10 neural epochs, 43.63 s total; RF 12.77 s, OOF forests 22.53 s, direct MLP 3.58 s, residual 3.39 s.

Formal compact run: 100 environments times one Interior split =100 paired tasks, each fitting RF, direct MLP and residual MLP, with 12 CPU workers and one Torch/BLAS thread per worker. Maximum 60 neural epochs, validation early stopping patience 15, batch 64, Adam 2e-4, learning-rate factor 0.8 every ten epochs. Store best-validation checkpoints. The same per-model budget is retained; this is not the paper's 200-epoch full method. Do not tune after formal test scores. Timing pilots and stopped large-network/other-split results are excluded from formal statistics.

Active output is results/models-interior-100-v1. Reuse completed compact Interior tasks from models-small-100-v1 only after checking configuration, architecture, simulation-data hash, split/model seeds, coordinate indices and immutable artifact hashes. Copy their artifacts unchanged and record origin/result hashes; do not retrain valid completed tasks. Stopped three-split compact run contains 24 completed tasks, including 8 Interior tasks, and both its trainer/monitor exited with code 130. Preserve it separately. Checkpoint verification cases are environments 1,25,50,75,100, all Interior; freeze these before full-study results.

Resume authorized on 2026-12-18 after the user-requested pause at 80/100 Interior tasks. New active output: results/models-interior-100-v2. Validate/import the 80 completed tasks from models-interior-100-v1, preserve the original paused batch, and train only the remaining 20 with unchanged maps, seeds, split, architecture, RF/OOF rules and epoch budget. Run full analysis and five-case checkpoint verification against the resumed folder. Discussion of Edge does not authorize adding it back to the formal scope.

Model seeds 101–105 cycle by environment and are shared between methods. This uses five initialization seeds across the 100 matched environments without a Cartesian sweep. Aggregate variability includes environment and prescribed initialization variation; training-only variance is not separately identified. Timing pilots are excluded from formal results.

Retain RF/preprocessing, neural weights, all test predictions, target scales, OOF records, training histories, timing and hashes. No completed task is evidence of full-study completion until all 100 environments in each split pass verification.

## 7. Results and Verification

After both 100-seed studies complete, the user requested results review and report wording. Refresh the report generator and regenerated reports with the verified mean/SD, RMSE/P90, paired reductions and an honest discussion: direct MLP is the successful RF replacement; the residual hybrid is an evaluated extension, not the best model. Report negligible Interior mean improvement and worse Edge mean error without hiding adverse RMSE/P90. Distinguish observed evidence, mathematical RF prediction-range limitations and untested explanations for residual failure. No retraining or post-test hyperparameter tuning is part of this reporting task.

Per-position error is Euclidean distance in metres. Report mean, median, sqrt(mean(squared Euclidean error)), P90, fractions within 0.5/1 m and error CDF. Report paired differences on matched environments. Bootstrap the mean paired-error differences across environments, 10,000 resamples, RNG seed 20261218; never bootstrap correlated positions as independent simulation repetitions.

Verify map hashes, unique seeds, pilot/full regression, split disjointness, groupwise OOF separation, finite predictions and independently recomputed saved metrics. Checkpoint reloads must reproduce stored predictions on a predeclared subset. Record cost with batch size and warm-up; concurrent-load latency is indicative and excludes feature extraction/radio latency. Include model size and total hybrid training cost.

## 8. Deliverables, Limits and Safety

Deliver Final/report.md, Final/src/README.md with flowchart/commands, source code, configuration/seed schedule, per-environment predictions/metrics, plots and numerical verification. Report negative hybrid results honestly. Presentation and actual rehearsal feedback are later deliverables.

Keep A4 dimensionless correlation error separate from positioning error. Do not claim reproduction of A1 real-data error values, paper centimetre performance, a fixed physical studio, uncertainty fusion, real-time radio latency or cross-room/device/day generalization. Never silently fit channel parameters to reference results.

Preserve earlier coursework, exact CSV bytes/hashes and external ns-3 source/build. No automatic commit/push, branch/worktree creation, external publication or destructive cleanup. Write new artifacts under Final/ and update the live handoff in place.
