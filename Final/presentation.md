# Final Project Presentation and Speaker Notes

Ten content slides, one reference slide, five untimed backups. Planned speaking time 12:00; Q&A 8:00. No actual rehearsal is claimed.

PPTX uses the supplied template theme, dimensions and Advanced sequence. All displayed editable text is at least 24 pt. Plots are editable native shapes derived from verified outputs; no new model fitting.

## 1. One claim

Planned: 0:00–0:30

Displayed text: One claim | 1 | Under noiseless LOS Edge holdout, replacing RF with a compact MLP reduces mean error from 0.8412 to 0.2642 m, partly because RF averages are bounded by training coordinates. | Ping-Yu Hsieh · M11502203

Speaker notes:

My project studies spatial generalization in simulated channel-fingerprint localization. Under the declared noiseless LOS Edge holdout, replacing RF with a compact MLP reduces mean error from 0.8412 to 0.2642 metres. RF averages cannot leave the training-coordinate range; that restriction partly explains the result. I am claiming a result within a statistical simulation, not measured-SRS accuracy.

中文提示：只講一個主張：RF 換小型 MLP。範圍限於這個模擬，RF 範圍限制只是部分解釋。

Sources: results/models-edge-100-v1/summary.json; results/residual-diagnostics.json

## 2. What remains open?

Planned: 0:30–1:30

Displayed text: What remains open? | 2 | Paper [1] | Leaves open | Covariance localization | Our RF/MLP spatial comparison | Missing fingerprints → unseen-region error | Own Edge RF: 0.8412 m; project-specific gap.

Speaker notes:

The practical issue is coverage: collecting fingerprints at every location is expensive. A3 asked whether a small neural position map can infer a region without training labels there. Tian and colleagues provide covariance fingerprints, neural localization, subarrays and sampling-density analysis. I opened that paper; I do not claim that density analysis or neural localization is new. What remains open in our pipeline is the controlled RF-versus-compact-MLP comparison for contiguous spatial holdouts. Our RF Edge error is 0.8412 metres. A4 supplies the accepted channel-statistic baseline, while Final supplies a separate learned-positioning baseline. The gap is project-specific, not a literature-wide novelty claim.

中文提示：不是說論文沒研究密度；缺口是我們的 ns-3 流程尚未公平比較 RF 與小型 MLP 的空間泛化。

Sources: ../A3/proposal.md; ../A4/study_note.md; src/report_template.md

## 3. System and metric

Planned: 1:30–3:00

Displayed text: System and metric | 3 | Training support | Edge | 4.2 × 2.5 m; 100 seeds | 32 antennas | 1024 features | Static LOS; noiseless | e = ‖p̂ − p‖₂ (m); environment mean ± SD

Speaker notes:

One fixed base-station array observes a single-antenna UE over a 4.2 by 2.5 metre region. I select 32 antennas and 100 frequency tones, form H H Hermitian, and normalize by its trace. The diagonal and upper triangle become 1024 real inputs. The map has 1118 coordinates, and 100 distinct random channel seeds generate 100 paired environments. Each point is freshly initialized at time zero with the same environment seed and assigned streams. This is a reproducible common-random-number surrogate, not verified fixed physical scatterers. The model is forced LOS and uses direct channel coefficients without receiver noise or SRS estimation. Edge is the rightmost 20 percent: training, validation and test are separated, with a 0.1 metre buffer. Error is Euclidean distance in metres, averaged over 234 test positions per environment and then 100 environments. Spread is SD across environment means; neural initialization variation is coupled to that schedule.

中文提示：先指圖，再說 32 天線、1024 維 covariance、右側保留。100 seeds 是通道環境，不是 epochs。

Sources: results/maps-100-v1/configuration.json; config/simulation-seeds.json; src/static-map.cc; src/train-models.py

## 4. A4 baseline: agreement has limits

Planned: 3:00–4:30

Displayed text: A4 baseline: agreement has limits | 4 | Paper [1] | 0 | 1 | 2 | .2 | .6 | 1 | Δd/λ | A4 run 1 | 0 | 1 | 2 | .2 | .6 | 1 | Δd/λ | |ρ| | RMSE 0.2670, dimensionless; geometry differs; cause untested.

Speaker notes:

On the left is the opened paper Figure 7 reference crop. On the right is our preselected A4 LOS run 1, replotted with matching x and y limits. A4 used ten runs overall; this panel deliberately uses the preselected single run rather than the best-fitting one. Its dimensionless correlation-curve RMSE is 0.2670 at the 32 reference vertices inside the simulated domain. The measured studio and a statistical indoor channel do not share known physical geometry and acquisition conditions, so the curves disagree. Those differences are limitations, not a tested unique explanation for the oscillations. The instructor accepted the A4 channel-baseline role, according to my earlier presentation. Final localization does not reuse the A4 correlation samples as training data, and this correlation RMSE is not positioning error. The subsequent evolving map scan also failed its revisit gate, prompting the declared static surrogate.

中文提示：這頁是 A4 的通道 baseline，不是定位 baseline。0.2670 沒有公尺單位；不同原因不能說已確定。

Sources: ../A4/reference/figure7-source.png; ../A4/reference/provenance.json; ../A4/results/full/los/run-01/correlation.csv; ../A4/src/analyze.py; ../A4/study_note.md

## 5. What changed?

Planned: 4:30–6:30

Displayed text: What changed? | 5 | Baseline | Change | RF: 100 trees | MLP: 1024→256→128→64→2 | H → covariance → training scaler → model → (x,y) | Same seeds/partitions; 303,682 parameters | train-models.py:49,118; predicted direction: lower error

Speaker notes:

The primary change replaces the RF coordinate regressor with a direct compact MLP. Both receive the same covariance fingerprints and identical per-environment train, validation and test indices. RF uses 100 trees, depth 12 and minimum split size 20. The MLP maps 1024 inputs through 256, 128 and 64 hidden units to two coordinates, with 303682 parameters. LeakyReLU, Adam and a maximum 60 epochs are frozen. Feature and coordinate scaling use training data only; RF labels remain in metres and neural targets are standardized, so optimization choices are part of this comparison. A worked decision starts with one simulated position, constructs its fingerprint, applies the training scaler and runs either the RF or MLP; predictions are compared to the withheld coordinate in metres. The source anchors are train-models.py lines 49 and 118. A3 predicted a benefit from a compact neural position map, but no numerical gain was preregistered. The RF-bound explanation is a post-hoc structural analysis. An additional residual MLP was trained using three spatial OOF forests; it is a secondary test, not the successful primary change.

中文提示：照流程講一筆樣本怎麼走。沒有事先預測精確數字；RF 範圍解釋是事後分析，不能冒稱先驗。

Sources: src/train-models.py; results/models-edge-100-v1/configuration.json; PRD.md

## 6. Edge error falls by 68.6%

Planned: 6:30–8:00

Displayed text: Edge error falls by 68.6% | 6 | 0 | 0.5 | 1.0 | Mean error (m); ± SD; 100 paired seeds | 0.8412 | RF | 0.2642 | MLP | MLP wins 100/100; identical test positions.

Speaker notes:

This figure compares the baseline and modification under exactly the same Edge observations, partitions and 100 channel seeds. Bar heights are the average of each environment mean error; whiskers show SD across those means. RF is 0.8412 metres and direct MLP is 0.2642 metres, a 68.6 percent reduction. MLP has lower mean error in all 100 paired environments. This is not 100 measured rooms. The paired mean difference is also reported with an exploratory bootstrap interval in the report; correlated positions were not counted as independent repetitions. All formal metric, split and artifact checks passed, and five environments were checked by reloading all model checkpoints with exact prediction agreement. The hybrid is retained in the report and backup, rather than omitted because it underperformed.

中文提示：柱高是 100 個環境的平均，誤差棒是 SD，不是信賴區間。配對比較，100/100 MLP 較低。

Sources: results/models-edge-100-v1/summary.json; results/models-edge-100-v1/per-environment.csv; results/models-edge-100-v1/validation.json

## 7. Four budgets, one fixed test

Planned: 8:00–9:00

Displayed text: Four budgets, one fixed test | 7 | 25% | 50% | 75% | 100% | 0 | 0.3 | 0.6 | Mean error (m); ± SD; 100 seeds | RF | MLP | Training budget; fixed test; nonmonotonic; optimizer-step confound.

Speaker notes:

To test training-data sensitivity, I reuse the Interior test and validation regions and keep its buffer fixed. Training budgets are 188, 377, 565 and 754 positions, corresponding to 25, 50, 75 and 100 percent. One frozen spatially balanced ranking makes the subsets nested. Each point uses the same 100 channel environments, with SD shown. MLP has lower error at every point and in every paired environment, but the curve is not monotonic. Therefore more training samples did not always reduce error under this budget. Fixed epochs also change maximum optimizer updates from 180 to 720, so data quantity is not isolated from optimization exposure. These four points are training budgets, not four uniform spatial grid spacings.

中文提示：四點是訓練資料比例，不是四種地圖解析度。曲線不是單調，不能說資料越多一定越好。

Sources: results/sweep-100-v1/summary.json; results/sweep-100-v1/protocol.json; src/sweep_common.py; src/analyze-sweep.py

## 8. Elsewhere, and at what cost?

Planned: 9:00–10:30

Displayed text: Elsewhere, and at what cost? | 8 | Error±SD (m) | RF | MLP | Edge | 0.8412±0.0628 | 0.2642±0.0238 | TopEdge | 1.0685±0.0626 | 0.5138±0.0421 | Edge components (MiB) | 0.554 | 1.161 | Frozen TopEdge; same maps. RF bound: B2. | Preprocessing/weights differ; hybrid fails; real-SRS untested.

Speaker notes:

TopEdge holds out the top strip, y at least 1.4 metres. Its policy was frozen before condition-specific scores and did not select the architecture or hyperparameters. It reuses the same maps, so it is a new holdout condition, not an unseen physical environment. RF error is 1.0685 metres and MLP is 0.5138 metres, again lower in all 100 paired cases. Edge component storage increases from 0.554 MiB for RF including preprocessing to 1.161 MiB for MLP weights; these are explicitly different serialized components, not total deployment RAM. Edge batch-one median latencies average 15.663 and 0.413 milliseconds, but concurrent CPU execution makes them indicative. The structural reason is in backup B2: RF coordinate averages stay within training x up to 4.3 metres; tests begin at 4.5, implying a 0.600 metre mean error floor. That is a partial explanation. The residual hybrid fails to improve robustly, and real-SRS/noisy transfer remains untested.

中文提示：TopEdge 事前固定，但不是新房間。MLP 權重較大；延遲在並行負載量，不能當硬體效能定論。

Sources: results/sweep-100-v1/summary.json; results/sweep-100-v1/protocol.json; results/residual-diagnostics.json; results/models-edge-100-v1/summary.json

## 9. Student and AI

Planned: 10:30–11:30

Displayed text: Student and AI | 9 | Task | Student | AI | Design | Scope/budget | Implementation | Execution | Report PASS | Runs/checks | Figures/text | Review | Draft | Check: scan mismatch retained. | Choice: smaller MLP; Grouped excluded.

Speaker notes:

I selected the question, simulation scope, compact model budget and requested conditions, and reviewed the outcomes. Codex and ChatGPT assisted implementation, authorized local executions, figures and writing. The pipeline checked raw hashes, feature reconstruction, split and OOF boundaries, metrics and selected checkpoints. I personally ran validate-report.py and supplied the PASS output, checking six numerical rows, 35 links, citation order and generation hashes. That is report consistency validation, not an independent rerun of all training. A real development failure was the evolving scan failing revisit consistency; the workflow retained the failed evidence and switched to a separately approved static convention. I requested a smaller MLP and excluded the Grouped experiment to limit cost. No unrecorded student-caught AI bug or independent code audit is claimed. I still need to explain the code and limits when asked.

中文提示：自己做的是題目／範圍／取捨、結果檢視，以及親手跑報告驗證。AI 寫碼與操作，照實講。

Sources: src/validate-report.py; results/report-validation.json; results/consistency-v2/validation.json; PRD.md

## 10. Claim and limits

Planned: 11:30–12:00

Displayed text: Claim and limits | 10 | Under noiseless LOS Edge holdout, replacing RF with a compact MLP reduces mean error from 0.8412 to 0.2642 m, partly because RF averages are bounded by training coordinates. | Real-SRS untested; next: measured-map validation.

Speaker notes:

The supported claim is the same as at the start: under noiseless LOS Edge holdout, direct compact MLP reduces RF mean error from 0.8412 to 0.2642 metres, partly because RF cannot leave its training-coordinate range. It also wins the tested Interior budgets and frozen TopEdge condition. Physical map realism and real-SRS transfer remain untested; the next step is validation against measured or defensibly fixed-environment data. This timing plan is not a recorded rehearsal.

中文提示：重複同一句主張，最後口頭補：真實 SRS／物理地圖尚未驗證。不要加 thank-you 頁。

Sources: results/models-edge-100-v1/summary.json; results/residual-diagnostics.json; report.md

## 11. References and sources

Untimed reference/backup.

Displayed text: References and sources | 11 | [1] Tian et al., “Deep-Learning-Based High-Precision Localization With Massive MIMO,” IEEE TMLCN 2, 19–33, 2024. Fig. 7; Sections III–V. DOI: 10.1109/TMLCN.2023.3334712. | [2] Breiman, “Random Forests,” Machine Learning 45, 5–32, 2001. DOI: 10.1023/A:1010933404324. | Course rules: Dec. 9, 2026; supplied Advanced slide template. Tools: ns-3.48, sklearn 1.7.2, Torch 2.9.1; Codex/ChatGPT (backend ID unrecorded). | github.com/Karlyoo/Multimedia_Wireless2026 | Final experiment commit: pending. Sources/hashes: results/presentation/source-map.json.

Speaker notes:

Opened sources: Tian et al., IEEE TMLCN 2, pages 19–33, 2024, DOI 10.1109/TMLCN.2023.3334712, Sections III–V and Figure 7. Breiman, Random Forests, Machine Learning 45, pages 5–32, 2001, DOI 10.1023/A:1010933404324. Course handout dated December 9, 2026 and supplied slide template. Formal paper PDF checked locally; A4 numerical reference is university post-print vector extraction, with publisher-version numerical identity unverified. Tool versions and external ns-3 revision are in the source map. AI: Codex/ChatGPT; exact backend model identifier not recorded. Final code is uncommitted and final experiment commit/publication remains pending. The parent revision does not identify this final code.

中文提示：參考文獻不計入 12 分鐘。正式 commit 尚未建立，不能拿舊 parent 當實驗版本。

Sources: ../A4/reference/provenance.json; config/simulation-seeds.json; results/maps-100-v1/build.json

## 12. B1 Parameters and seeds

Untimed reference/backup.

Displayed text: B1 Parameters and seeds | 12 | Parameter | Value | Channel / carrier | InH-OfficeMixed LOS / 3.7 GHz | Antennas / tones | 32 / 100 (180 kHz spacing) | Map / point time | 1118 points / t=0 | Seeds / run / streams | 100 / 1 / begin at 1 | Model / split / subset | 101–105 / 201 / 301

Speaker notes:

The channel seed list contains 100 distinct randomly selected seeds using PCG64 selection seed 20261217. ns-3 SetRun is 1 and assigned channel streams begin at 1. Model seeds 101–105 cycle with the environment; split seed is 201; subset seed is 301. At each static point t=0, the full 4 by 25 array feeds a selected 4 by 8 subarray, indices row*25+column. Channel tone span is 17.82 MHz, not silently equated to nominal bandwidth. Seed lists and all formal configuration files accompany the source map.

中文提示：被問 seeds 時分清楚 channel／model／split／subset，不要全部算成重複模擬次數。

Sources: config/simulation-seeds.json; results/maps-100-v1/configuration.json; results/models-edge-100-v1/configuration.json

## 13. B2 Code and the RF bound

Untimed reference/backup.

Displayed text: B2 Code and the RF bound | 13 | train-models.py:49 | widths = [1024, 256, 128, 64, 2] | layers.append(nn.Linear(a, b)) | layers.append(nn.LeakyReLU(.01)) | RF x̂ ≤ 4.3 m; test x = 4.5–5.3 m | Mean x-error ≥ 4.9 − 4.3 = 0.600 m | Checked in 100/100; partial explanation, no causal ablation.

Speaker notes:

The displayed neural layer construction is the actual source pattern in train-models.py lines 49–56, with hidden widths 256,128,64 and two outputs. The RF constructor is at line 118. A regression tree predicts a mean of training labels in a leaf, and the forest averages those predictions, so every coordinate remains within the training-label range. All stored RF predictions satisfy this. Edge test x averages 4.9 metres, while training xmax is 4.3, giving a mean x-error lower bound of 0.6 metres and therefore a Euclidean mean-error bound. The MLP final linear output has no corresponding coordinate clipping. This does not prove what fraction of its improvement arises from that property.

中文提示：RF 葉節點均值再平均，不會超出訓練標籤範圍。Edge 的平均 x=4.9，減 4.3 得下界 0.6。

Sources: src/train-models.py; results/residual-diagnostics.json; src/analyze-residuals.py

## 14. B3 Negative hybrid and costs

Untimed reference/backup.

Displayed text: B3 Negative hybrid and costs | 14 | Mean error (m) | RF | MLP | Hybrid | Interior | 0.4592 | 0.1580 | 0.4539 | Edge | 0.8412 | 0.2642 | 0.8474 | Edge fit (s) | 91.51 | 9.11 | 256.76 | Edge batch-one (ms) | 15.663 | 0.413 | 16.455 | Concurrent CPU; inherited RF/OOF times; indicative latency. | OOF/full-RF mismatch remains a hypothesis.

Speaker notes:

Interior RF/direct/hybrid means are 0.4592/0.1580/0.4539 metres. Edge means are 0.8412/0.2642/0.8474. The small Interior hybrid mean gain does not extend to RMSE or P90; Edge mean becomes worse. OOF residuals use three spatial folds with fold-local scalers, while deployment RF is trained on all training positions. That distribution mismatch is a possible explanation, not an isolated causal result. Mean correction/error cosine alignment is only 0.081 Interior and 0.067 Edge. Edge RF/MLP/hybrid fitting times average 91.51/9.11/256.76 seconds, with inherited RF/OOF timings under concurrent CPU workers. Storage and latency component caveats are in report Section 7.

中文提示：Hybrid 是負面結果。OOF mismatch 是可能原因，不能說已證實；成本不是獨立硬體 benchmark。

Sources: results/models-edge-100-v1/summary.json; results/models-interior-100-v2/summary.json; results/residual-diagnostics.json

## 15. B4 Spatial holdouts

Untimed reference/backup.

Displayed text: B4 Spatial holdouts | 15 | Interior | Edge | TopEdge | Grey: training support; orange: test. Buffer omitted. | Different positions/counts; descriptive cross-condition comparison.

Speaker notes:

Interior tests a central contiguous hole, so surrounding training support permits interpolation. Edge tests the right strip beyond training x support. TopEdge tests the top strip. Their training support, test locations and counts differ, so the difference in absolute errors cannot be causally attributed solely to interpolation versus extrapolation. All have a 0.1 metre exclusion buffer. Interior counts are 754/188/130/46; Edge687/171/234/26; TopEdge654/163/258/43 for train/validation/test/excluded. The four Interior budgets preserve the same original validation/test/buffer and do not move unused points into validation.

中文提示：中間挖空和右／上邊保留圖解。不同位置及樣本數，不能只用內插／外推解釋所有差異。

Sources: results/models-interior-100-v2/summary.json; results/models-edge-100-v1/summary.json; results/sweep-100-v1/protocol.json; src/train-models.py; src/sweep_common.py

## 16. B5 Simulator and evidence checks

Untimed reference/backup.

Displayed text: B5 Simulator and evidence checks | 16 | Evidence | Outcome | Evolving scan revisits | 38/96 pass; rejected | Static pilot | Operational gate passed | Covariance recomputations | 111,800 passed | Original checkpoint cases | 5 per condition; exact | Extension checkpoint cases | 25; exact | Consistency ≠ physical validation; raw/checkpoints remain local.

Speaker notes:

Evolving-scan revisit comparisons passed only 38 of 96; maximum covariance relative discrepancy was0.3005113 versus0.01 threshold. Stationary snapshots were unchanged. The static pilot passed order/revisit/seed/near-far checks. Formal maps have111800 independently recomputed covariance fingerprints and300 spectrum/PSD checks. Original models each have100 verified environments and five checkpoint cases. Extension has500 paired evaluations but only100 underlying channel maps;25 checkpoint cases cover five cases and five environments. These establish internal consistency, not physical validation or a unique simulator defect. The full source map records input/output hashes and scripts. Large raw/checkpoint artifacts remain local, and final authorized publication remains pending.

中文提示：一致性檢查通過不等於物理模型真實。保留 failed scan，不把失敗隱藏或宣稱已定位 bug。

Sources: results/consistency-v2/validation.json; results/static-pilot-v1/validation.json; results/maps-100-v1/independent-verification.json; results/models-edge-100-v1/checkpoint-verification.json; results/sweep-100-v1/validation.json

