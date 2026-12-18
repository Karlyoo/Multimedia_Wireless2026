# Final Project Source and Experiment Status

Published-file scope and canonical report/CDF links are indexed in [SUBMISSION.md](../SUBMISSION.md). `verify-published-results.py` independently recomputes saved prediction hashes, six error metrics and aggregate mean/SD for 700 paired formal tasks without raw channels/features or trained weights. These small predictions/splits are included in Git; full checkpoint/raw-data checks still require the excluded local artifacts. This is results verification, not retraining.

The RF/direct-MLP/residual-hybrid comparison in [PRD.md](../PRD.md) is complete for all 100 simulation seeds and 100 Interior tasks. Metric/split/OOF verification and five checkpoint reload cases passed; [study status](../results/models-interior-100-v2/study-status.json) is complete. See [report.md](../report.md). Direct MLP has the lowest mean error in this declared statistical simulation; no further training is required for the approved experiment.

## Completed four-point extension

User approved a four-point training-fraction sweep (25/50/75/100%) and a frozen TopEdge holdout y>=1.4 m. [Live status](../results/sweep-100-v1/study-status.json) counts 500 paired evaluations: 100 full-data reference pairs reused and 400 new RF/direct-MLP pairs trained, using the same 100 maps. Fractions have 188/377/565/754 training positions with fixed Interior validation/test/buffer; nested spatial selection uses seed301. No residual networks/OOF forests or new channel simulations are run. TopEdge uses 654/163/258/43 train/validation/test/excluded coordinates and no performance-driven design changes. New-condition-specific scores were not used to select the protocol. This is not a claim of a new physical environment.

Completed and verified: 500 paired evaluations and 25 checkpoint cases passed. Both extension plots were inspected and the results are integrated into the main report. Do not duplicate the completed commands:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLCONFIGDIR=/tmp/final-mpl python3 Final/src/run-sweep.py --output sweep-100-v1 --workers 12
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLCONFIGDIR=/tmp/final-mpl python3 Final/src/finish-sweep.py --folder sweep-100-v1
```

The monitor validates all 500 metric/hash/split/reuse cases and 25 RF/MLP checkpoint cases, creates mean±SD sweep and TopEdge plots, writes sweep_report.md and regenerates/validates the main report. It records failures rather than declaring success. Pilot sweep-timing-v1 has two ten-epoch runtime/checkpoint cases and is excluded from formal results. Fixed epochs change the number of optimizer updates at each fraction; report this limitation. Partial results are not completed four-point evidence.

The requested Edge extension under models-edge-100-v1 is also complete: 100 tasks, final metric/split/OOF verification and five checkpoint reloads passed. Eight compatible old Edge tasks were reused; 92 were trained using the same maps/seeds and settings. See [Edge report](../edge_report.md) and [Edge status](../results/models-edge-100-v1/study-status.json). Both CDFs were inspected. Interior artifacts remain preserved; fitted Interior models were not substituted for Edge. The main report contains a verified, descriptive comparison without pooling scores.

Completed Edge commands, do not duplicate:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLCONFIGDIR=/tmp/final-mpl python3 Final/src/train-models.py --maps maps-100-v1 --output models-edge-100-v1 --limit 100 --workers 12 --epochs 60 --architecture compact --splits edge --reuse-completed-from models-small-100-v1
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLCONFIGDIR=/tmp/final-mpl python3 Final/src/finish-study.py --folder models-edge-100-v1
```

Both active MLPs use 1024→256→128→64→2 (303682 parameters), with unchanged features/RF/splits/seeds. The stopped paper-width batch under models-100-v1 retains 12 completed tasks; its neural results are not pooled with compact results. Compatible RF/OOF artifacts can be reused after hashes/configuration/indices are checked; RF test predictions must be identical. Compact neural checkpoints always train afresh. The report and postprocessing default to models-interior-100-v2; checkpoint loading reads the saved architecture so archived large networks remain readable.

```mermaid
flowchart TD
    A[Freeze simulation assumptions and consistency criteria] --> B[Compile standalone exporter against existing ns-3]
    B --> C[Two routes, three channel runs, exact repeat]
    C --> D[Hashes, finite responses, spectrum cross-checks]
    D --> E[Shared-coordinate covariance and phase-invariant comparison]
    E --> F{Position-only gate passes?}
    F -->|Evolving scan: no| G[Stationary control and generation-method review]
    G --> L[Approved static common-random-number initialization]
    L --> M[Order, revisit, seed and spatial-change gate: passed]
    M --> H
    F -->|Yes| H[Freeze map budget and 100 simulation seeds]
    H --> I[Generate matched maps and spatial splits]
    I --> J[RF, direct MLP, out-of-fold residual MLP]
    J --> K[Paired position errors and total cost]
```

| Source | Role |
|---|---|
| consistency-pilot.cc | Quasi-static route or stationary complex-channel binary/CSV exporter |
| run-consistency.py | Standalone compilation, immutable output directory, provenance and execution records |
| analyze-consistency.py | Hash/dimension/spectrum checks, shared-position comparisons, plot and gate result |
| validate-stationary.py | Independent stationary invariance, distinct-run and repeat checks |
| freeze-seeds.py | Freeze 100 distinct simulation seeds before formal data generation |
| static-map.cc | Fresh static ns-3 initialization at each coordinate, raw 32-antenna response export and full-array spectrum cross-checks |
| experiment_common.py | Standalone static exporter build, source snapshots and linked-library hashes |
| run-static-pilot.py | Approved statistical-surrogate feasibility and runtime pilot |
| run-maps.py | Frozen grid, 100 independent seed realizations and covariance feature encoding |
| verify-maps.py | All raw/feature hashes, full covariance recomputation, PSD and pilot/full regression |
| train-models.py | Matched RF/direct-MLP/residual-MLP training with spatial OOF targets and validation stopping |
| analyze-results.py | Split/OOF/prediction verification, paired bootstrap summaries and CDF |
| verify-checkpoints.py | Reload five predeclared RF/neural checkpoint cases and reproduce predictions |
| write-report.py | Refresh the report from completed artifacts, labeling incomplete work |
| report_template.md | Full English main-report prose and academic structure, with explicit A3/A4 continuity and scope changes |
| render-final-report.py | Populate the main template from verified Interior/Edge summaries and cost records |
| plot-report-splits.py | Draw actual training/validation/test/buffer coordinates, checking representative seed partitions |
| validate-report.py | Check six primary numerical rows, local links, citation order, section coverage and generation hashes |
| sweep_common.py | Nested spatial subset protocol and frozen TopEdge condition |
| run-sweep.py | RF/MLP-only extension and verified 100% artifact reuse |
| analyze-sweep.py | Extension metrics, hashes, split checks, 25 checkpoint reloads, plots and supplement |
| finish-sweep.py | Monitor extension, then postprocess and update/validate the main report |
| analyze-residuals.py | Post-hoc correction-direction and RF training-coordinate-bound audit of stored predictions; no new training |
| finish-study.py | Wait for the configured 100 Interior tasks, then analyze, verify checkpoints and refresh report automatically |

Run from the repository root with the existing ns-3.48 installation. Output directories must not already exist; do not overwrite completed experiments.

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLCONFIGDIR=/tmp/final-mpl python3 Final/src/run-consistency.py --output Final/results/new-consistency-batch
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 Final/src/run-consistency.py --stationary --output Final/results/new-stationary-batch
env OPENBLAS_NUM_THREADS=1 python3 Final/src/validate-stationary.py Final/results/new-stationary-batch
```

Reanalysis of existing route outputs does not rerun simulations:

```bash
env OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/final-mpl python3 Final/src/analyze-consistency.py Final/results/consistency-v2
```

`freeze-seeds.py` created ../config/simulation-seeds.json using exclusive creation and refuses to overwrite it. The file is a seed schedule, not evidence of completed simulations.

The complete main report uses report_template.md for prose and render-final-report.py for verified data tables. write-report.py invokes the renderer when both studies pass and keeps edge_report.md as a supplement. Edit the template for main-report prose changes, regenerate with the documented report command, then run python3 Final/src/validate-report.py. The standalone spatial-split figure can be regenerated with plot-report-splits.py; none of these commands retrains a model.

The instructor-aligned report adds the single claim, opened-paper gap table, attributed A4 side-by-side comparison, AI roles and actual submission status. Reviewer questions remain pending. build-claim-sheet.py reads the verified Edge summary, derives source line anchors, and produces [claim_sheet.md](../claim_sheet.md) and [claim_sheet.pdf](../claim_sheet.pdf). It checks all eight required fields and one PDF page; results/claim-sheet-generation.json records hashes and explicitly marks the final experiment commit pending. After changing source or evidence, regenerate the sheet before report validation:

```bash
python3 Final/src/build-claim-sheet.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 Final/src/write-report.py --folder models-edge-100-v1
python3 Final/src/validate-report.py
```

Report validation checks six primary numerical rows, 38 local links, ordered references, required report/claim-sheet fields and recorded hashes. It is not an instructor acceptance decision. The one-page sheet was also inspected visually. Final sources remain uncommitted; the repository parent hash is not the final experiment commit. Slides are prepared; actual rehearsal, reviewer responses and authorized publication remain separate.

## Final presentation

[PPTX](../Final-localization-en.pptx), [PDF](../Final-localization-en.pdf) and [speaker notes](../presentation.md) follow the supplied instructor template's Advanced sequence. Ten content slides use 26–37 words each, including native chart labels; displayed editable text is at least 24 pt. One references slide and five backups are untimed. English speaker notes with Chinese delivery cues are embedded and exported to Markdown. Twelve minutes is the speaking plan, with eight minutes Q&A separately; no real rehearsal is claimed.

`presentation_content.py` holds narration, timings and source links. `build-presentation.py` reads the preserved template at reference/slide-template.pptx, retains its theme/dimensions, removes guide/basic/check placeholders and constructs editable native shapes and plots. The paper Figure 7 panel is a labelled vector redraw of the recorded post-print extraction, not raw measurements; the original crop/provenance remain in A4. Its neighbouring panel uses preselected A4 run1, with matching limits. Final plot bars/SD/sweep use canonical verified summaries. Costs derive from the 100 Edge result files, with component/timing caveats. No plotting step fits a model.

```bash
env OPENBLAS_NUM_THREADS=1 python3 Final/src/build-presentation.py
libreoffice -env:UserInstallation=file:///tmp/final-slides-lo --headless --convert-to pdf --outdir Final Final/Final-localization-en.pptx
env OPENBLAS_NUM_THREADS=1 python3 Final/src/validate-presentation.py
```

`results/presentation/source-map.json` records template/script/input hashes, each slide's sources, word counts and timings. `validate-presentation.py` checks slide order/counts, editable fonts/words/bounds, package relationships, notes, source hashes, numerical/cost values, A4 RMSE recomputation and rendered PDF word bounds. PDF visual review additionally checks internal layout and legibility. If report or source inputs change, regenerate the deck/source map and re-export PDF before validation. Final commit hash and publication remain pending; source hashes do not replace the instructor's requested final commit.

Formal commands already launched; do not run another copy against existing output directories:

```bash
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 Final/src/run-maps.py --output maps-100-v1 --limit 100 --workers 4
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 Final/src/verify-maps.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLCONFIGDIR=/tmp/final-mpl python3 Final/src/train-models.py --maps maps-100-v1 --output models-interior-100-v2 --limit 100 --workers 12 --epochs 60 --architecture compact --splits interior --reuse-completed-from models-interior-100-v1
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLCONFIGDIR=/tmp/final-mpl python3 Final/src/finish-study.py --folder models-interior-100-v2
```

The active formal scope is Interior only: 100 paired tasks, each comparing RF/direct MLP/hybrid. On 2026-12-18 the user resumed from 80 completed Interior tasks. Active v2 imported those 80 with unchanged weights/predictions and recorded origin hashes; only 20 missing tasks train. The paused v1 remains preserved. The stopped three-split compact run is preserved under models-small-100-v1; other splits are excluded. The training command returns only when the full batch finishes. The finishing process checks every 30 seconds, updates study-status.json/report.md on completed-task counts, and runs final analysis/checkpoint verification after all 100 Interior results exist. It records verification failure or monitor timeout rather than declaring success. Numerical summaries are not formal results until formal_complete is true and checkpoint-verification.json passes. Long-running shell sessions may persist across chat turns; read status before restarting anything. There is no automatic commit or publication.

To inspect progress without starting another run:

```bash
cat Final/results/models-interior-100-v2/study-status.json
```

Binary format: native-endian float64 real/imaginary pairs in snapshot, antenna, tone order. Each completed export contains 33 by 100 by 100 complex responses. Byte order is recorded in configuration.json. CSVs contain positions, times, cluster counts and first/last spectrum cross-check errors. Native channels and exact hashes are retained; values are not normalized in the raw export.

Static-map raw format is native-endian float64 real/imag pairs, position/antenna/tone order, 1118 by 32 by 100 complex responses per environment. Environment .npz files contain 1118 by 1024 covariance features and coordinates. Raw bytes/hashes are preserved locally; several gigabytes of raw responses and checkpoints have not been published.

Dependencies: GCC 12/C++23, existing ns-3 headers/libraries, NumPy, Matplotlib, sklearn 1.7.2 and torch 2.9.1+cu128. CUDA is unavailable; training uses CPU. External simulator source and build were not modified. The 12 concurrent jobs affect cost timings; report them as workload measurements.
