# Live Handoff

Updated: 2026-12-18 (Asia/Taipei)
Status: Requested training and instructor-aligned report/claim-sheet drafting are complete. All studies verified. Template-based Final PPTX/PDF and notes are complete/verified. Actual rehearsal and reviewer questions remain pending. User explicitly authorized commit/push; a reviewed publication snapshot is being prepared.

## Baseline and Dirty State

Repository /home/karl/mw2026/Multimedia_Wireless2026, existing main. Parent commit 29ab74bee6e7326f74fd36f80f1911aee2fc717e, 2026-11-23 21:02:42 +0800. Tracked changes: AGENTS.md, CONTEXT.md, MEMORY.md, README.md, TODO.md, docs/HANDOFF_PROMPT.md; Final/ untracked. User has now explicitly authorized commit/push on main; no new branch/worktree is authorized. This baseline describes the pre-publication state; resolve the publication commit with git log -1 -- Final/src/train-models.py. Parent is NOT the final experiment revision.

External simulator /home/karl/projects/ns-3.48-nr, recorded revision d2add90b452d600cfb4859baed8e9ea633519447. No tracked simulator/build modifications; prior read-only status showed existing .deps/.tools/.venv only. This report task did not rerun simulator/training or change raw/features/weights.

## Completed Evidence

- maps-100-v1: 100 distinct channel seeds, SetRun1/streams1, 111800 observations, 300 spectrum checks, 5724160000 raw bytes. independent-verification.json passed raw/feature hashes, all covariance recomputations, PSD and pilot/full regression.
- models-interior-100-v2 and models-edge-100-v1 each complete100/100. validation.json formal_complete=true; checkpoint-verification.json passed for environments1/25/50/75/100 with exact RF/MLP/hybrid predictions.
- Mean RF/direct-MLP/hybrid errors: Interior0.4591851/0.1580141/0.4538974 m; Edge0.8412058/0.2641932/0.8474149 m. MLP wins100/100 each. Hybrid has no robust gain; preserve adverse RMSE/tail results.
- sweep-100-v1 complete: 500 paired RF/MLP evaluations, 100 existing full-data references reused and 400 new pairs. validation.json verifies500 tasks,25 checkpoint cases, nested subsets, fixed validation/test, hashes and exact100% reuse. No extension training remains. Prior driver72363 and monitor74080 finished; do not restart.
- Four training fractions25/50/75/100%, counts188/377/565/754: RF/MLP means0.4508/0.1795,0.4673/0.1953,0.4750/0.1764,0.4592/0.1580 m. Frozen TopEdge1.0685/0.5138 m. MLP wins100/100 each case; fraction curves are nonmonotonic.
- Same100 maps across conditions, not500 independent simulations. Pilot sweep-timing-v1 two ten-epoch cases excluded. Original and extension figures inspected; failed evolving-scan evidence preserved separately.

## Report and Claim Sheet

Final/report.md is the established English nine-chapter report. Edit Final/src/report_template.md, not generated prose. New sections: opening claim line10, gap table line28, paper/A4 comparison line50, AI roles line346, rubric alignment line354, actual reviewer placeholders lines377/379. Supplementary edge_report.md/sweep_report.md remain separate.

Primary claim: Under noiseless LOS Edge holdout, replacing RF with a compact MLP reduces mean error from0.8412 to0.2642 m, partly because RF averages are bounded by training coordinates. RF training xmax4.3 m vs Edge test4.5–5.3 m implies0.600 m mean x-error lower bound, checked in stored predictions. This is a partial explanation, not a causal decomposition of the gain. Residual alignment/mismatch diagnostics are descriptive/hypothetical.

Final/claim_sheet.md and claim_sheet.pdf contain the exact eight fields. build-claim-sheet.py derives canonical Edge means and source anchors train-models.py:49/:118, records source/evidence hashes in results/claim-sheet-generation.json, and checks one PDF page. PDF rendered and inspected. Actual slide6 contains the native Edge mean±SD bars; claim sheet updated to this evidence. Final experiment commit pending. Do not present parent29ab as final code revision.

Regeneration, no retraining:
```bash
python3 Final/src/build-claim-sheet.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 Final/src/write-report.py --folder models-edge-100-v1
python3 Final/src/validate-report.py
```
Latest report-validation.json passes six primary numerical rows,38 local links, citations first appearance1/2/3, nine chapters, required report/sheet fields and recorded hashes. Sheet one-page check and Python compilation passed; git diff --check passed tracked files. This is consistency validation, not instructor acceptance. AI roles explicitly distinguish assistant implementation/run operation from student choices/review; student personally executed validate-report.py and supplied PASS output (six numerical rows,35 local links,citation/hash checks). This was report consistency validation, not channel regeneration or model retraining. Report and claim sheet disclosures updated and regenerated accordingly.

## Completed Template-Based Presentation

Final/Final-localization-en.pptx and .pdf:10 content slides,1 references,5 backups. The user-supplied original is preserved at Final/reference/slide-template.pptx. Original theme/background/dimensions retained; guide/basic/check placeholders removed; Advanced source-template indices4/6/7/8/9/10/11/13/14/15 used for content. Every chart/text is native editable shape geometry/text, not a raster screenshot. A4 paper curve is an attributed vector redraw of the post-print extraction, alongside preselected run1 on identical axes. Original source crop remains in A4.

Planned speaking durations30/60/90/90/120/90/60/90/60/30 seconds sum720; optional sweep shares result time. Main word counts35/26/30/33/29/27/29/34/26/37 including chart labels; all displayed editable text>=24pt. Five backup slides cover parameters, actual code/RF bound, negative hybrid/costs, spatial holdouts and simulator checks. English narration and Chinese delivery cues are embedded in every slide and in Final/presentation.md. Actual timing/rehearsal unmeasured.

Final/src/presentation_content.py is narration/timing/source input; build-presentation.py generates from the preserved template and canonical summaries/CSV/100 cost records. No model training. Source-map.json records all inputs/script/template/output hashes, exact slide sequence and timings; source hashes do not replace a final commit. Local source changes require rebuilding before validation. PDF export used LibreOffice outside sandbox after permission because user-setting directory access was blocked.

```bash
env OPENBLAS_NUM_THREADS=1 python3 Final/src/build-presentation.py
libreoffice -env:UserInstallation=file:///tmp/final-slides-lo --headless --convert-to pdf --outdir Final Final/Final-localization-en.pptx
env OPENBLAS_NUM_THREADS=1 python3 Final/src/validate-presentation.py
```

results/presentation/validation.json passed16-page/16-notes, main words/fonts, exact sequence, PPTX relationships/source hashes, canonical means/SD, paired100/100, cost values, A4 RMSE recomputed0.2670 at32vertices and all PDF words in bounds. All16 pages visually reviewed, sweep tick wrapping and footer clipping fixed; final pages7/10 rechecked after correction. results/presentation/visual-review.md records scope. Python compilation/report validation/whitespace checks passed. No training, commit or publication.

## Approved Decisions: Preserve

- Simulation-only, no student SRS hardware data. Static common-random-number initialization is a statistical surrogate, NOT verified fixed physical scatterers. Evolving scan failed38/96 revisit gate, stationary/static controls separately passed.
- User confirmed instructor accepted A4 channel-statistic baseline at A4 talk. Do not reopen approval or rerun A4. A4 dimensionless correlation discrepancy is not positioning metres; physical measurement fidelity is unproven.
- Compact direct/residual MLP1024>256>128>64>2,303682 parameters. RF100 trees/depth12/min split20/max_features1.0. Train-only feature/target scaling, Adam2e-4,batch64,decay0.8/10epochs,max60/patience15. RF targets physical metres, neural targets standardized. Spatial OOF3 with fold-local scalers for hybrid. Five model seeds101–105 cycle across environments; split201. No test tuning. Grouped excluded. Preserve archived large/paused runs, no architecture/result pooling.
- Interior train754/val188/test130/buffer46. Edge687/171/234/26, rightmost20%. Extension only RF/directMLP; nested4x4 spatial subset schedule seed301, unchanged Interior validation/test/buffer, unused pool points not reassigned. TopEdge y>=1.4-1e-12 with buffer0.1, counts654/163/258/43; frozen before its scores, not a new physical environment or globally untouched locations.
- Fixed60 epochs allow180/360/540/720 maximum updates across fractions, so information budget and optimization exposure are confounded. One subset ranking does not measure subset-seed variance. Channel/training randomness not independently identified. No real-data transfer claim.

## Exact Next Phase and Open Items

User subsequently supplied Final Project Slide Template.pptx and requested the presentation, then cancelled further redesign after rejecting the simplified plot style. Requested local report/sheet/deck work is finished; no publication was requested. Wait for actual reviewer questions to replace Final/report.md:377/:379 through the template; do not invent questions/responses. Async question was sent; no answer received at handoff. Reviewer responses due2026-12-22 08:00 Asia/Taipei. Talk date unprovided.

Instructor handout: /home/karl/Documents/Final Project Presentation Rules and Peer Review.pdf, SHA256693616dc350ae5d805d882053dcd7b53f5577f3f4c5f91064fa723eb2cc1fd11, opened four pages. One claim;12min speaking+8minQ&A;9 required slides+optional result(max10),<=40words/slide,>=24pt; references and<=5 backups excluded; no agenda/tutorial/thank-you. Final PPTX/PDF and English notes with Chinese cues are prepared. Actual rehearsal recording/feedback, reviewer replies, final commit and authorized push48h before talk remain pending. Claim sheet is a reviewable local draft until the final version is recorded. PDF alone does not authorize publication.

Open implementation limit: Final/src/run-sweep.py has no resume CLI; do not rerun into completed output folders. Methodological limits: Final/src/static-map.cc:22 common-RNG map is statistical only; Final/src/train-models.py:150/:166 OOF/full-RF mismatch is a hypothesis. No required numerical check is failing or pending.

## Safety

The current commit/push is explicitly authorized under daily-log-commit. Never create branches/worktrees, publish elsewhere or destructively clean up. Show proposed commit message for review if later requested; stage named files. Preserve earlier coursework, external simulator and exact CSV/binary bytes/hashes. Large raw data/checkpoints remain local; missing published artifacts must not be called a complete remote reproduction. Never invent work hours, reviewer answers, rehearsal or physical validation. Append MEMORY.md and regenerate this handoff in place.

## Publication Preparation and Next Step

Scope is Final/SUBMISSION.md. .gitignore excludes8.5GB-class raw/features/weights/caches while retaining small predictions/splits and all reports/plots/source/config/seeds/verification. Candidate snapshot is about22MiB before Git compression. Final CSVs use -text. User cancelled slide redesign; existing deck and all report CDFs are preserved. Publication-spec append required refreshing presentation source-map; every PPTX archive member was compared and was byte-identical before/after, so unchanged PDF is still the exact visual content. No plot/model changed.

verify-published-results.py passed700 paired tasks (100Interior+100Edge+500extension), checking saved prediction hashes, six per-model metrics, environment coverage and aggregate mean/SD without excluded raw/model artifacts. Staged-only snapshot checks PASSED: report/presentation/prediction verification, CSV byte identity, excluded-artifact and secret-pattern audit. results/publication-check.json records this proof. Next: show SOP commit message, commit and push existing main using explicit user authorization. This handoff was prepared before the publication commit; git log -1 -- Final/src/train-models.py resolves its identifier after commit. Do not treat a staged snapshot as a fully reproducible raw/checkpoint download.

Workflow read: /home/karl/Documents/GitHub/daily-log/skills/daily-log-commit/SKILL.md. It explicitly permits auto-commit for genuine commit/push intent; no extra confirmation is needed. Graphify and Sonnet are unavailable; direct index/file recall and current model used. Karlyoo/Multimedia_Wireless2026 is outside LAB_ORGS/LAB_REPOS in the LTM configuration, so no LTM session write or lab action-sync is applicable; no issue/calendar messages sent. Per-day transcript windows:17Dec14:52–16:27 and18Dec09:49 through publication preparation; these are recorded session windows, not verified active labor hours.
