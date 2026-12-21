# Final Project Claim Sheet | Ping-Yu Hsieh (M11502203)

Updated 2026-12-21. Published experiment: c8c1032; final PDF evidence: slide 6.

**CLAIM**

Under noiseless LOS Edge holdout, replacing RF with a compact MLP reduces mean error from 0.8412 to 0.2642 m, partly because RF averages are bounded by training coordinates.

**PROBLEM**

Fingerprint localization must predict withheld positions without collecting training labels there. Edge tests the rightmost 20% of this static simulation map.

**METRIC**

e(s,p) = sqrt((x_hat-x)^2 + (y_hat-y)^2), in metres. Average over 234 Edge test positions, then 100 environments; SD is across environment means. Also report RMSE, P90 and paired differences.

**BASELINE**

Tian et al., IEEE TMLCN 2, 19-33 (2024), DOI 10.1109/TMLCN.2023.3334712, Figure 7; own A4 correlation reproduction accepted according to the student. Positioning baseline: RF, 100 trees/depth 12. ns-3 revision d2add90b452d600cfb4859baed8e9ea633519447. Published experiment commit: c8c1032c26baff72a7c24aff0938d560d21360dd (2026-12-18).

**CHANGE**

Final/src/train-models.py:49 defines the direct MLP 1024>256>128>64>2 (303,682 parameters); line 118 defines RF. Same features, seeds and partitions; training-only scaling. The evaluated RF-plus-residual variant did not yield a robust gain.

**EVIDENCE**

Slide 6, Final/final_TimesNewRoman.pdf: Interior/Edge mean-error bars use the verified model summaries. The final chart authoring source was not provided. Supporting CDFs were produced by Final/src/analyze-results.py. Seeds: Final/config/simulation-seeds.json, 100 paired channel seeds. Sweep/TopEdge: Final/results/sweep-100-v1/. PDF/source hashes: Final/results/claim-sheet-generation.json.

**LIMIT**

Only the declared noiseless LOS statistical surrogate; not measured SRS or validated fixed-scatterer geometry. RF training xmax 4.3 m vs test 4.5-5.3 m gives a 0.600 m mean-error lower bound, a partial explanation. Sweep is nonmonotonic; fixed epochs confound data budget with optimizer updates.

**AI USE**

Codex/ChatGPT assisted code, authorized local runs, plots and writing. Student selected scope/budget/conditions, reviewed results and supplied the final PDF. Checks recomputed features/metrics, audited splits/OOF/hashes and reloaded checkpoints. Student personally ran validate-report.py and supplied PASS output; this checked report consistency without retraining. Code/evidence published; actual rehearsal and reviewer replies remain pending.
