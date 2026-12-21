# Final Project Artifacts

The main experiment report is [report.md](report.md), not the presentation speaker notes. It embeds the complete result tables and figures:

Experiment code/evidence was published on 2026-12-18 as [c8c1032](https://github.com/Karlyoo/Multimedia_Wireless2026/commit/c8c1032c26baff72a7c24aff0938d560d21360dd). The [final presentation PDF](final_TimesNewRoman.pdf) is the student's supplied 2026-12-21 version. Its page 6 is the primary claim-sheet evidence.

- [Interior RF/MLP/hybrid CDF](results/models-interior-100-v2/error-cdf.png)
- [Edge RF/MLP/hybrid CDF](results/models-edge-100-v1/error-cdf.png)
- [Four-point training-fraction sweep](results/sweep-100-v1/training-fraction-sweep.png)
- [TopEdge geometry and CDF](results/sweep-100-v1/topedge-result.png)
- [Source, flowcharts and commands](src/README.md)
- [Seed schedule](config/simulation-seeds.json)

## Published and local artifacts

The Git submission includes reports, the existing presentation, plots, source code/snapshots, configurations, seeds, per-environment metrics, verification records, saved test predictions and split/OOF indices. The student cancelled further slide redesign; the existing report CDFs remain canonical.

Large channel-response binaries, map/feature arrays, trained neural weights and serialized forests remain local and are ignored by Git. Nothing was deleted. A clone can inspect the results, recompute errors from saved predictions, and run report/presentation consistency validation. It cannot reload excluded model checkpoints or perform the full raw-channel audit without regenerating or obtaining those artifacts. Full regeneration also requires the recorded external ns-3 installation and Python dependencies.

```bash
python3 Final/src/validate-report.py
env OPENBLAS_NUM_THREADS=1 python3 Final/src/validate-presentation.py
env OPENBLAS_NUM_THREADS=1 python3 Final/src/verify-published-results.py
git log -1 --format='%H' -- Final/src/train-models.py Final/src/run-sweep.py
```

The experiment revision is fixed at `c8c1032c26baff72a7c24aff0938d560d21360dd`; later document revisions do not imply new simulations. The [version record](config/submission-version.json) distinguishes the published experiment from the later document revision and records the final PDF's SHA-256. Actual rehearsal/reviewer replies remain outstanding. A published code snapshot alone is not proof of full independent reproduction or compliance with the talk's 48-hour deadline; the talk date has not been supplied.

## Presentation versions

Use [final_TimesNewRoman.pdf](final_TimesNewRoman.pdf), with the authorized page4 RMSE annotation corrected to0.1714; the supplied original is retained under reference/. It has ten content pages, references on page 11 and three backups on pages 12–14. [Page index and version notes](presentation_final.md).

The [generated PPTX](Final-localization-en.pptx), [generated PDF](Final-localization-en.pdf) and [speaker notes](presentation.md) are superseded drafts. Their historical validation/source map applies to that earlier 16-page deck. They are not a matching editable source or transcript for the final PDF. No final PPTX was supplied; renaming the old one would not make it match.

The final-PDF check verifies identity, page references, the printed experiment revision and primary/TopEdge numerical text. It does not transfer the old deck's font/word-count validation to this PDF. The authorized page4 annotation correction changes `0.2670`(single run1) to `0.1714`(the displayed ten-run LOS mean curve), consistent with A4/study_note.md. The original remains in reference/final_TimesNewRoman-original.pdf. Pixel/text comparisons confirm all other pages unchanged and page4 changes confined to the numeral region. Positioning results are unaffected.
