# Live Handoff

Updated:2026-12-21 (Asia/Taipei).
Status:Experiment revisionc8c1032 and corrected-PDF/document revisionc8b9eb3 were successfully pushed. Current batch only normalizes Final README to A1–A4 checklist style plus memory/handoff. User explicitly authorized commit/push; no experiment or PDF changes.

## Baseline and Dirty State

Repo /home/karl/mw2026/Multimedia_Wireless2026, existing main. Current pre-commit baseline HEAD/origin/main c8b9eb30bc439f77a6da83c9967bbfcec7814bf7,2026-12-21 14:56:36 +0800. This includes the corrected final PDF and version records. Fixed experiment-code/evidence revision remainsc8c1032c26baff72a7c24aff0938d560d21360dd.

Dirty work:README checklist formatting, appended MEMORY.md and refreshed handoff only. Final entries now use the same Assignment Information/Submissions/checkbox list as A1–A4. Sixteen local links exist; whitespace check passed. Prior corrected PDF, claim sheet, report and validations are committed inc8b9eb3. Commit/push explicitly authorized on existing main; no branches/worktrees.

External ns-3 /home/karl/projects/ns-3.48-nr revision d2add90b452d600cfb4859baed8e9ea633519447; unchanged. Previous local status showed preexisting .deps/.tools/.venv only. No new simulation/training.

## Canonical Final Slides

User explicitly selected /home/karl/Downloads/final_TimesNewRoman.pdf as final. Original byte-identical copy is retained at Final/reference/final_TimesNewRoman-original.pdf. Canonical Final/final_TimesNewRoman.pdf now has the student-authorized page4 RMSE correction0.2670→0.1714. SHA25675ca9a2b606418efc7cbc68bec91f3a8689dfe3edcce8b2e66137467807eecb3.14pages:content1–10,references11,backups12–14; main result6. Printed experiment revision alreadyc8c1032. The source PDF is preserved; only canonical page4 numeral text is corrected, using the original embedded font and coordinates.

Final/config/submission-version.json is the single source for experiment revision, final-PDF identity/page mapping and separate local document-edit status. Do not use the latest future docs commit as though it reran the experiment. No matching final PPTX was provided. Old Final-localization-en.pptx/.pdf and presentation.md are superseded generated drafts, not editable source/notes matching this14-page final. Do not relabel the old PPTX as final.

Resolved slide issue:student authorized page4 A4 RMSE correction0.2670(single run1)→0.1714(ten-run LOS mean). correct-final-pdf.py overrides only page4 content stream33 using the original font codes, retaining all original objects/bytes as an incremental PDF revision. All14 pages were compared:other13 pages' text/pixels exactly equal; only page4 numeral-region pixels differ. Correction records at results/presentation/pdf-correction.json, before/after hashes in submission-version.json. Original backup hash remains75ca9a2b606418efc7cbc68bec91f3a8689dfe3edcce8b2e66137467807eecb3; canonical hash now differs intentionally. No model/results changed. New Hsieh manuscript claims remain outside this verification scope.

## Report and Claim Sheet

Final/src/report_template.md is main prose source; report.md generated. Updated date2026-12-21, explicit published c8c1032 revision, final PDF/page6 links, actual14-page order and truthful matching-PPTX/rehearsal/reviewer/48-hour status. Reviewer questions remain not supplied (Section8.3); do not fabricate answers.

build-claim-sheet.py reads submission-version.json instead of inferring HEAD or printing UNCOMMITTED. Eight fields, canonical Edge means, actual source anchors49/118, published revision and final-PDF page6; final chart authoring source was not supplied, so supporting CDF/analyze-results.py provenance is distinguished. Claim sheet is one page and rendered/visually inspected. results/claim-sheet-generation.json hashes final PDF/version record and generated sheet.

Commands, no training:
```bash
python3 Final/src/build-claim-sheet.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 Final/src/write-report.py --folder models-edge-100-v1
python3 Final/src/validate-report.py
env OPENBLAS_NUM_THREADS=1 python3 Final/src/validate-presentation.py
```
Latest report-validation passes6numeric rows,41local links,ordered references1/2/3,generation/sheet hashes and stale-version checks. validate-presentation.py now dispatches to final_presentation.py when submission-version.json exists:checks corrected PDF hash,14pages,printed revision,page6 main/TopEdge text,page4 annotation and recomputed A4 mean-curve RMSE0.1714,plus original backup/correction proof. It does NOT transfer old deck word/font/layout validation to the imported PDF. Historical source-map.json/validation.json/visual-review.md describe the old16-page draft only; results/presentation/README.md makes this explicit. Old draft source hashes may differ after doc edits; do not refresh historical records to claim final-PDF compliance. Compilation and git diff --check passed.

## Experiment Evidence and Approved Decisions

- maps-100-v1:100 distinct channel seeds,111800 observations,300spectrum checks,5724160000raw bytes. Independent hash/covariance/PSD/pilot regression passed.
- Interior and Edge each100paired RF/directMLP/hybrid cases; formal metric/split/OOF/hash checks and5checkpoint cases exact.
- Interior RF/MLP/hybrid mean0.4591851/0.1580141/0.4538974m; Edge0.8412058/0.2641932/0.8474149m. DirectMLP wins100/100 each. Hybrid has no robust gain; preserve adverse results.
- sweep-100-v1:500paired evaluations(100full references reused+400new),25checkpoint cases exact. RF/MLP four budgets25/50/75/100%=0.4508/0.1795,0.4673/0.1953,0.4750/0.1764,0.4592/0.1580m; TopEdge1.0685/0.5138m. Curves nonmonotonic.100underlying maps,not500independent channel simulations.
- Compact1024>256>128>64>2,303682parameters. RF100trees/depth12/minsplit20/max_features1.0. Train-only feature/target scaling; RF targets metres; neural targets standardized. Max60epochs,Adam2e-4,batch64,decay.8/10epochs,patience15. Model seeds101–105 cycle; split201; subset301. No test tuning. OOF3spatial folds for hybrid; deployment mismatch is hypothetical.
- Interior train754/val188/test130/buffer46; Edge687/171/234/26; TopEdge654/163/258/43. Four nested Interior training budgets188/377/565/754; same original val/test/buffer. Frozen TopEdge y>=1.4-1e-12,not a new physical room. Fixed epochs change updates180/360/540/720; data quantity and optimization exposure confounded.
- User confirmed instructor accepted A4 channel-baseline role. Do not reopen approval/repeat A4. Correlation discrepancy dimensionless,not positioning metres. Static common-RNG map is a statistical surrogate,not fixed physical scatterers. Evolving scan failed38/96revisits; stationary/static controls separate. No measured-SRS transfer claim.
- Protected experiment sources(train-models/run-sweep/sweep_common/static-map),seeds,canonical summaries and CDF/sweep plots checked byte-identical to publishedc8c1032 during this turn. Do not restart completed jobs.

## Publication Scope and Exact Next Phase

c8c1032 was successfully pushed18Dec; reports,CDFs,source/config/seeds/snapshots/metrics/predictions/splits included. .gitignore keeps large channels/features/weights local; Final CSV-text attributes preserve bytes. verify-published-results.py previously recomputed700paired tasks from published small predictions; staged-only snapshot audit passed. Published subset is not a raw/checkpoint-complete independent rerun.

Next:student may supply matching PPTX (its source should also use corrected0.1714), reviewer questions, rehearsal recording/feedback and actual talk date. Final report reviewer responses due2026-12-22 08:00 Asia/Taipei. Imported final PDF is not a measured12-minute rehearsal. Talk date unknown,48-hour compliance unverified. User has authorized this commit/push batch. It includes the canonical PDF/version record/page index/validators and updated README; fixed experiment revision remainsc8c1032. Resolve the document commit with git log -1 -- Final/config/submission-version.json, and compare HEAD/origin/main before repeating any publication. After publication the exact next work is matching final PPTX, reviewer answers and actual rehearsal; no additional experiments required.

## Safety

No auto-commit/push without applicable explicit instruction, new branches/worktrees, unrelated publication or destructive cleanup. Preserve user-supplied final PDF and previous coursework, external ns-3 and exact binary/CSV bytes. Keep historical memory entries append-only; regenerate this handoff in place. Never invent reviewer questions, rehearsal, work hours, new citation verification, matching PPTX source or physical validation.

## Current Publication Batch

Root README now provides the canonical corrected final PDF, report, claim sheet, source/seeds/version record, and direct Interior/Edge CDF plus sweep/TopEdge links. Rehearsal/reviewer/final-PPTX gaps remain explicit. Metadata uses a Git revision lookup instead of stale not-yet-uploaded text or a self-referential future hash. Remote main fetched successfully and matches baselinec8c1032 before commit; never force-push. Report and final-PDF checks passed, including41 links, fixed experiment version, corrected RMSE0.1714 and saved14-page render-comparison proof. Source PDF backup and experiment artifacts remain intact.

## Latest README Follow-up

Published document revisionc8b9eb3 remains the source for the corrected final PDF and report. This follow-up removes the Final table and restores assignment-style checkbox bullets while retaining canonical artifact/result links and honest pending statuses. No report/PDF/model regeneration required. Next phase remains rehearsal/reviewer answers/matching final PPTX, not new experiments.
