# Project Context

## Repository

Course: Multimedia Wireless Networks (ET5907701), NTUST. Student: Ping-Yu Hsieh, M11502203. Repository: Karlyoo/Multimedia_Wireless2026. Existing branch: main.

## File Index

| Path | Role |
|---|---|
| README.md | Course submission links |
| A1/ | Original proposal and background notes |
| A2/ | Previous ns-3 scenario and evidence |
| A3/proposal.md | Revised all-simulation uplink localization proposal |
| A3/src/ | Original channel exporter used by A4 |
| A4/PRD.md | Approved experiment and presentation specifications |
| A4/study_note.md | Figure 7 baseline, settings, results and limitations |
| A4/src/README.md | Flowcharts, source index and rebuild commands |
| A4/*_study.md | Noise, geometry, small sensitivity tests and Figure 6 |
| A4/results/ | Raw CSVs, manifests, validation records and figures |
| A4/reference/ | Attributed reference crops, Figure 7 points and provenance |
| A4/A4-baseline-reproduction-en.pptx | English presentation; PDF/ODP alongside it |
| A4/presentation.md | English speaker notes and timings |
| A4/presentation_karl_notes.md | Notes matching Karl's revised 15-page PDF, review suggestions and Chinese delivery cues |
| Final/PRD.md | Approved RF/direct-MLP/residual-hybrid configuration, 100 distinct simulation seeds, static-map convention and frozen training budget |
| Final/src/ | Pilot/static exporter, map/features, OOF residual training, analysis, verification and automatic report completion |
| Final/results/consistency-v2/ | Seven completed evolving-scan exports and failed revisit gate, retained separately |
| Final/results/maps-100-v1/ | 100 valid static simulation environments, 111800 positions, raw responses/features, manifests and independent verification |
| Final/results/models-interior-100-v2/ | Completed 100-seed Interior study; metrics, CDF, predictions, checkpoints and final verification |
| Final/results/models-edge-100-v1/ | Completed 100-seed Edge extension, final metrics/CDF and five verified checkpoint cases |
| Final/edge_report.md | Verified Edge report with interpretation; main report includes separate-split comparison |
| Final/results/residual-diagnostics.json | Post-hoc correction alignment and RF coordinate-bound audit, no retraining |
| Final/results/models-interior-100-v1/ | Preserved paused batch with 80 completed Interior tasks, source of validated resume |
| Final/results/models-small-100-v1/ | Stopped three-split compact batch: 24 completed tasks, eight compatible Interior tasks reused |
| Final/results/models-100-v1/ | Stopped large-network batch, 12 completed exploratory tasks; preserved separately |
| Final/report.md | Complete English final report: abstract, nine chapters, A3/A4 continuity, both spatial studies and limitations |
| Final/src/report_template.md | Main report prose source; render-final-report.py fills verified data tables |
| Final/results/report-validation.json | Six numerical rows, 41 local links, three-reference order and generation/claim-sheet hash checks |
| Final/claim_sheet.md and Final/claim_sheet.pdf | Instructor's eight-field one-page claim sheet; final-PDF slide6, published experiment c8c1032 |
| Final/final_TimesNewRoman.pdf | Student-supplied final presentation received2026-12-21;14 pages, main evidence page6, references11, backups12–14; authorized page4 RMSE correction to0.1714; original retained under reference/ |
| Final/config/submission-version.json | Fixed published experiment revision c8c1032, final-PDF hash/page mapping and separate document-revision lookup |
| Final/presentation_final.md | Actual final-page index and version/validation caveats; no matching final PPTX supplied |
| Final/Final-localization-en.pptx and .pdf | Superseded generated drafts; do not present them as a matching source for the final PDF |
| Final/presentation.md | English speaker notes, Chinese delivery cues, planned timing and sources; also embedded in PPTX |
| Final/src/presentation_content.py, build-presentation.py, validate-presentation.py | Template-based native editable slides/charts; source/hash/word/font/metric/PDF validation |
| Final/src/build-claim-sheet.py | Derives sheet from canonical Edge summary and source anchors; records evidence hashes and checks one PDF page |
| Final/results/sweep-100-v1/ | Completed/verified five-case extension: 500 paired evaluations, 400 new pairs, 25 checkpoint cases |
| Final/sweep_report.md | Completed four-point training-fraction sweep and TopEdge report; integrated in main Section 6.4 |
| Final/src/sweep_common.py | Frozen nested spatial subset plan and new-condition geometry; imports unchanged model functions |
| Final/src/run-sweep.py | RF/direct-MLP-only training; no residual networks or OOF forests |
| docs/HANDOFF_PROMPT.md | Detailed live handoff and unresolved limitations |

## Architecture and Dependencies

A4 uses an existing ns-3.48 build at `/home/karl/projects/ns-3.48-nr`. Exporters generate uplink complex channels; Python computes channel correlation, delay/frequency power and comparison figures. The baseline entry point includes A3 source, so A4 is not an isolated standalone download. GCC 12, NumPy, Matplotlib and Poppler support the workflow; LibreOffice exports presentation files. No hardware, OAI, packet scheduler or actual NR-SRS estimator is required by these channel-level experiments.

External service: the existing GitHub origin. External simulator source is not part of this repository and was not modified. The user-supplied formal paper PDF remains outside the repository; attributed excerpts and provenance are included.

## Decision Boundaries

The user confirms that the instructor accepted the A4 channel-statistic baseline role during the A4 presentation. Treat that project-continuity decision as settled; do not require repeat approval or redo A4. Remaining Final rubric/submission requirements are separate.

Figure 7 is a channel-statistic baseline, not a learned-positioning baseline. Figure 6 is a qualitative heatmap reconstruction at an approximate point A with explicit dB/delay-grid conventions. Five-run and ten-run summaries must remain distinct. No exact measurement match or unique cause of oscillations is established. Final's evolving scan failed revisits; the user approved the static common-random-number alternative, which passed its declared operational gate. Do not describe it as fixed physical scatterer geometry or measured SRS. All three methods use identical per-environment data/splits; residual labels are training-only spatial OOF predictions.

Current direct/residual MLP architecture is 1024→256→128→64→2 (303682 parameters), approved by the user to replace the large paper-width network. The same 100 simulation maps, RF, folds, splits and 60-epoch budget are retained. Compatible completed RF/OOF artifacts may be reused after hash/configuration checks, but compact neural weights train afresh. Do not pool large and compact model results. Final/config/active-study.json identifies the current batch.

Interior completed with 100 tasks and five verified checkpoint cases. User then explicitly requested Edge as a separate 100-seed extension, using the same maps, compact models and frozen optimizer/RF/OOF settings. Edge holds out fractional x>=0.8, with the same buffer/validation policy; completed compact Edge artifacts may be imported after full compatibility checks. Never reuse Interior fitted models for Edge or pool their errors. Each split has checkpoint cases 1/25/50/75/100. Grouped is excluded. Interior and Edge differ in test positions/training coverage/sample counts, so their comparison is descriptive rather than an isolated causal estimate.

User now authorized four Interior training fractions (25/50/75/100% of 754, counts188/377/565/754) and a new TopEdge holdout y>=1.4 m. Existing Interior validation/test/buffer stay fixed; one nested spatially balanced schedule uses subset seed301 and preserves original row order. All five cases use the same 100 channel seeds and frozen RF/direct-MLP settings; no residual fits. Full-data models are verified/reused, 400 new pairs train. TopEdge is a new condition-specific policy, not a new physical environment or globally untouched positions. Fixed epochs imply different optimizer-step counts; do not claim data quantity is isolated from optimization exposure.

## Repository publication

User authorized committing and pushing the existing main branch. Final/SUBMISSION.md indexes the canonical report/CDFs and documents the published subset. Scoped .gitignore keeps raw channels, map/feature arrays, trained estimators/weights and caches local; small prediction/split NPZ files are included. Final CSVs have -text attributes to preserve bytes. Further slide redesign was cancelled; retain the current deck and existing result figures. Experiment version labels now identify published c8c1032. The student supplied final_TimesNewRoman.pdf on2026-12-21; it is canonical, with the subsequently authorized page4 RMSE correction0.2670→0.1714. All other page text/pixels are unchanged; original is retained under reference/. User authorized publication of the corrected final PDF and document update; root README now indexes canonical artifacts and result figures. The document revision is resolved from Git separately from experimentc8c1032. Matching final PPTX, rehearsal and reviewer answers remain outstanding.
