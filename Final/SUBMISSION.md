# Final Project Artifacts

The main experiment report is [report.md](report.md), not the presentation speaker notes. It embeds the complete result tables and figures:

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

The last command identifies the committed experiment-code version without embedding a self-referential commit hash in its own contents. The pre-publication claim sheet/slides record their generation-time status and source hashes; final version-label updates and actual rehearsal/reviewer replies are separate remaining submission work. A published code snapshot alone is not proof of full independent reproduction or compliance with the talk's 48-hour deadline; the talk date has not been supplied.
