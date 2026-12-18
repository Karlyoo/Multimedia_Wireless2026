# Final Project Claim Sheet | Ping-Yu Hsieh (M11502203)

Reviewable local draft, 2026-12-18. Slide 6 is prepared; final experiment commit pending.

**CLAIM**

Under noiseless LOS Edge holdout, replacing RF with a compact MLP reduces mean error from 0.8412 to 0.2642 m, partly because RF averages are bounded by training coordinates.

**PROBLEM**

Fingerprint localization must predict withheld positions without collecting training labels there. Edge tests the rightmost 20% of this static simulation map.

**METRIC**

e(s,p) = sqrt((x_hat-x)^2 + (y_hat-y)^2), in metres. Average over 234 Edge test positions, then 100 environments; SD is across environment means. Also report RMSE, P90 and paired differences.

**BASELINE**

Tian et al., IEEE TMLCN 2, 19-33 (2024), DOI 10.1109/TMLCN.2023.3334712, Figure 7; own A4 correlation reproduction accepted according to the student. Final positioning baseline: RF, 100 trees/depth 12. ns-3 revision d2add90b452d600cfb4859baed8e9ea633519447. Repository parent 29ab74bee6e7326f74fd36f80f1911aee2fc717e; Final code is UNCOMMITTED, final experiment commit pending.

**CHANGE**

Final/src/train-models.py:49 defines the direct MLP 1024>256>128>64>2 (303,682 parameters); line 118 defines RF. Same features, seeds and partitions; training-only scaling. The evaluated RF-plus-residual variant did not yield a robust gain.

**EVIDENCE**

Slide 6, Final/Final-localization-en.pptx and PDF: editable mean-error bars produced by Final/src/build-presentation.py from Final/results/models-edge-100-v1/summary.json; validation.json verifies the runs. Error CDF is supplementary. Seeds: Final/config/simulation-seeds.json, 100 paired channel seeds. Four-point sweep and frozen TopEdge: Final/results/sweep-100-v1/. Artifact hashes: Final/results/claim-sheet-generation.json.

**LIMIT**

Only the declared noiseless LOS statistical surrogate; not measured SRS or validated fixed-scatterer geometry. RF training xmax 4.3 m vs test 4.5-5.3 m gives a 0.600 m mean-error lower bound, a partial explanation. Sweep is nonmonotonic; fixed epochs confound data budget with optimizer updates.

**AI USE**

Codex/ChatGPT assisted code, authorized local runs, plots and writing. Student selected scope/budget/conditions and reviewed results. Automated checks recomputed features/metrics, audited splits/OOF/hashes and reloaded checkpoints. Student personally ran validate-report.py and supplied PASS output for numerical rows, links, citations and hashes; this checked report consistency without retraining. Student must explain the scripts. Slides are prepared; actual rehearsal, reviewer replies and publication remain pending.
