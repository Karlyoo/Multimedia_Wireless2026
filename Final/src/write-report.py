import argparse
import json
from pathlib import Path
import subprocess
import sys

from experiment_common import ROOT
from runpy import run_path


def read(relative):
    path = ROOT / relative
    return json.loads(path.read_text()) if path.exists() else None


def interpretation(entry):
    models, pairs = entry['models'], entry['paired_differences']
    rf, mlp, hybrid = [models[name]['mean']['mean'] for name in ['rf', 'mlp', 'hybrid']]
    reduction = 100 * (rf - mlp) / rf
    difference = pairs['hybrid_minus_rf']['mean_m']
    verb = 'lower' if difference < 0 else 'higher'
    lines = ['### Results Interpretation', '',
        f'The direct compact MLP reduced mean localization error from {rf:.4f} m to {mlp:.4f} m, a {reduction:.1f}% reduction relative to RF. It outperformed RF in {pairs["mlp_minus_rf"]["improved_environments"]}/100 paired simulation realizations. This supports the A1 model-replacement hypothesis under the declared simulation, features, spatial holdout and finite training budget; it is not evidence of universal superiority or measured SRS performance.', '',
        f'The residual hybrid reached {hybrid:.4f} m, only {abs(difference)*100:.2f} cm {verb} than RF on average, improving over RF in {pairs["hybrid_minus_rf"]["improved_environments"]}/100 realizations. It did not outperform direct MLP in any of the 100 realizations. The added residual chain therefore did not provide a consistent practical advantage over the simpler direct regressor.', '']
    if entry['split'] == 'interior':
        lines.extend(['The small Interior mean-error reduction should not be described as a broad improvement: hybrid distance RMSE and P90 are both worse than RF. The paired bootstrap interval for mean difference is reported above, but its proximity to zero and the adverse tail/RMSE results limit a strong robustness claim.', ''])
    else:
        lines.extend(['On Edge, hybrid mean error and distance RMSE are worse than RF, while P90 is only marginally lower. These mixed results do not establish a robust extrapolation benefit. A modest count of improved realizations does not imply a lower overall mean because the sizes of gains and losses differ.', ''])
    diagnostic = read('results/residual-diagnostics.json')
    if diagnostic:
        item = next(d for d in diagnostic['splits'] if d['split'] == entry['split'])
        counts = item['sample_counts']
        lines.extend([f'This split uses {counts["train"]} training, {counts["validation"]} validation and {counts["test"]} test coordinates per realization. A post-hoc audit of the stored predictions found a mean correction magnitude of {item["mean_correction_norm_m"]:.3f} m and mean cosine alignment with the required RF error correction of {item["mean_correction_error_cosine"]:.3f}. The corrections are weakly aligned on average, so a nonzero correction magnitude alone does not imply useful error reduction. These are descriptive diagnostics, not a causal ablation. [Diagnostic artifact](results/residual-diagnostics.json).', ''])
        if entry['split'] == 'edge':
            lines.extend(['The Edge geometry also creates a structural limitation for the RF baseline. Training x coordinates end at 4.3 m, whereas test x coordinates span 4.5–5.3 m. Standard RF coordinate regression averages training-label values, so its predictions cannot exceed the training-coordinate maximum. This gives a mean x-error lower bound of 0.600 m here; Euclidean mean error cannot be lower. The stored RF predictions satisfy the training-bound constraint in all 100 realizations. This bound does not constrain an unconstrained direct MLP or the residual hybrid and is specific to the chosen split.', ''])
    lines.extend(['A possible explanation for the hybrid limitation is the mismatch between spatial OOF RF errors used for residual training and errors of the RF refitted on all training positions at deployment. Limited spatial support and the finite optimization budget may also matter. These mechanisms have not been isolated experimentally; the results do not prove that residual learning generally fails. No post-test tuning was performed.', ''])
    return '\n'.join(lines)


def edge_extension(interior_summary):
    relative = 'results/models-edge-100-v1'
    configuration = read(relative + '/configuration.json')
    if not configuration:
        return ''
    count = len(list((ROOT / relative).glob('environment-*/result.json')))
    summary = read(relative + '/summary.json')
    validation = read(relative + '/validation.json')
    checkpoint = read(relative + '/checkpoint-verification.json')
    verified = bool(summary and summary['formal_complete'] and validation and validation['formal_complete'] and checkpoint and checkpoint['passed'])
    lines = ['## 9. Edge Extrapolation Extension', '',
             'The user requested Edge after completing Interior. All 100 seeds, maps, model settings and the 60-epoch budget are unchanged. Edge holds out the rightmost approximately 20% of positions (fractional x >=0.8), with the same 0.1 m exclusion buffer and training-only processing. Interior and Edge have different train/test positions and sample counts; their error difference is descriptive, not an isolated causal estimate of extrapolation difficulty.', '',
             f'Edge progress: {count}/100 tasks; ' + ('final numerical/checkpoint verification passed.' if verified else 'verification pending; no completed Edge conclusion is made.'), '',
             '[Edge report](edge_report.md). The completed Interior results above remain valid and are not pooled with Edge.', '']
    if verified and interior_summary and interior_summary['formal_complete']:
        lines.extend(['| Split | Method | Mean error (m) | Distance RMSE (m) | P90 (m) |', '|---|---|---:|---:|---:|'])
        for source in [interior_summary, summary]:
            for entry in source['summaries']:
                for model, values in entry['models'].items():
                    lines.append(f'| {entry["split"]} | {model} | {values["mean"]["mean"]:.4f} | {values["rmse"]["mean"]:.4f} | {values["p90"]["mean"]:.4f} |')
        lines.extend(['', '![Edge localization error CDF](results/models-edge-100-v1/error-cdf.png)', ''])
        first, second = interior_summary['summaries'][0], summary['summaries'][0]
        gains = [100 * (entry['models']['rf']['mean']['mean'] - entry['models']['mlp']['mean']['mean']) / entry['models']['rf']['mean']['mean'] for entry in [first, second]]
        lines.extend([f'The direct MLP reduced mean error relative to RF by {gains[0]:.1f}% on Interior and {gains[1]:.1f}% on Edge, winning all 100 paired realizations in each condition. The RF-to-MLP replacement is therefore the successful modification in these experiments. The hybrid remains a transparently reported extension with no robust added benefit: its Interior mean gain is small with worse RMSE/P90, and its Edge mean error increases.', '',
            'All three models have larger error on Edge in this experiment. This is consistent with the distinction between interpolation and extrapolation, but the comparison also changes test locations, coverage and sample counts. It does not isolate extrapolation as the sole cause. The simulation is noiseless LOS and uses common-random-number static initialization, so these gains cannot be transferred directly to measured rooms or live SRS systems.', ''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--folder', default='models-interior-100-v2')
    args = parser.parse_args()
    relative = 'results/' + args.folder
    configuration = read(relative + '/configuration.json')
    if configuration:
        assert configuration['hidden_widths'] == [256, 128, 64], 'Report template describes the compact study only'
        assert configuration['splits'] in [['interior'], ['edge']], 'Report expects a single spatial split'
    split = configuration['splits'][0] if configuration else 'interior'
    split_label = split.capitalize()
    total_tasks = configuration['environments'] * len(configuration['splits']) if configuration else 100
    maps = read('results/maps-100-v1/validation.json')
    summary = read(relative + '/summary.json')
    verification = read(relative + '/validation.json')
    checkpoints = read(relative + '/checkpoint-verification.json')
    independent = read('results/maps-100-v1/independent-verification.json')
    files = sorted((ROOT / relative).glob('environment-*/result.json'))
    done = bool(summary and summary['formal_complete'] and verification and verification['formal_complete']
                and checkpoints and checkpoints['passed'] and independent and independent['passed'])
    status = f'Formal {split_label} study completed and numerical/checkpoint checks passed.' if done else f'Formal simulation maps: {maps["environments"] if maps else 0}/100; {split_label} model comparisons: {len(files)}/{total_tasks} complete. Results remain provisional until all checks pass.'
    if split == 'edge':
        evaluation_description = 'Every environment supplies matched data to all methods. Edge holds out the rightmost approximately 20% of coordinates, fractional x >=0.8. Split seed 201 is fixed. Exclude remaining coordinates within 0.1 m of test points; validation uses 20% of remaining positions. All coordinate sets are disjoint. This assesses spatial extrapolation beyond training coverage. Completed Interior results remain separate in report.md, with different train/test positions and sample counts; do not pool the scores. Grouped is not part of the formal extension.'
    else:
        evaluation_description = 'Every environment supplies matched data to all methods. Interior holds out a contiguous internal region with fractional x in [0.35,0.65] and y in [0.3,0.7]. Split seed 201 is fixed. Exclude remaining coordinates within 0.1 m of test points; validation uses 20% of remaining positions. All coordinate sets are disjoint. This assesses generalization into an internal unsampled region. The subsequently requested Edge extension is reported separately in Section 9; Grouped remains excluded.'
    numerical = 'Formal RF/MLP comparisons are still running. No completed-study performance claim is made.'
    if done:
        lines = ['| Split | Method | Mean error, mean ± SD (m) | Distance RMSE, mean (m) | P90, mean (m) |',
                 '|---|---|---:|---:|---:|']
        for entry in summary['summaries']:
            for name, values in entry['models'].items():
                lines.append(f'| {entry["split"]} | {name} | {values["mean"]["mean"]:.4f} ± {values["mean"]["std"]:.4f} | {values["rmse"]["mean"]:.4f} | {values["p90"]["mean"]:.4f} |')
        lines.extend(['', 'Each row aggregates 100 simulation environments; SD includes the prescribed cycling of model initializations. It is not variation over independent test positions.', '',
                      '| Split | Paired difference | Mean difference (m) | Bootstrap 95% interval (m) | Improved environments |',
                      '|---|---|---:|---|---:|'])
        for entry in summary['summaries']:
            for name, value in entry['paired_differences'].items():
                low, high = value['bootstrap_95_ci_m']
                lines.append(f'| {entry["split"]} | {name} | {value["mean_m"]:+.4f} | [{low:+.4f}, {high:+.4f}] | {value["improved_environments"]}/100 |')
        lines.extend(['', 'Negative paired differences favour the first method. Intervals resample 100 paired environment means, using 10,000 bootstrap draws and seed 20261218. These are exploratory intervals without multiple-comparison correction.', '',
                      '![Localization error CDF](results/models-100-v1/error-cdf.png)', ''])
        for entry in summary['summaries']:
            difference = entry['paired_differences']['hybrid_minus_rf']['mean_m']
            verdict = 'reduces' if difference < 0 else 'increases'
            lines.append(f'For {entry["split"]}, the residual hybrid {verdict} the mean environment error relative to RF by {abs(difference):.4f} m; the paired interval and individual-environment counts above define the evidence and its limits.')
        numerical = '\n'.join(lines)
        numerical += '\n\n' + '\n\n'.join(interpretation(entry) for entry in summary['summaries'])
    costs = 'Cost results are pending completion.'
    if done:
        results = [json.loads(path.read_text()) for path in files]
        import numpy as np
        lines = [f'| Quantity | Mean over {total_tasks} tasks |', '|---|---:|']
        for key in ['rf', 'oof_forests', 'mlp', 'residual', 'hybrid_total']:
            lines.append(f'| {key} training seconds | {np.mean([r["training_seconds"][key] for r in results]):.2f} |')
        for key in ['rf', 'mlp', 'residual']:
            lines.append(f'| {key} serialized MiB | {np.mean([r["serialized_bytes"][key] for r in results])/2**20:.3f} |')
        for model in ['mlp', 'residual']:
            capped = sum(r['epochs'][model] == 60 for r in results)
            lines.append(f'| {model} tasks reaching the 60-epoch budget | {capped}/{total_tasks} |')
        lines.extend(['', 'RF serialization includes common preprocessing; neural files contain weights. Hybrid deployment needs RF/preprocessing plus residual weights. Timing includes concurrent CPU load, so it is a workload measurement rather than an isolated hardware benchmark. Per-task batch-one median/P95 latency with ten warm-ups and fifty timings is retained in result.json; feature extraction and radio latency are excluded.'])
        costs = '\n'.join(lines)
    text = f'''# Final Project: Spatial Generalization With RF and Neural Residual Correction

Date: 2026-12-18 (Asia/Taipei)
Status: {status}

## 1. Problem and Related Work

A1 proposed improving RF localization at unseen coordinates using an MLP. A3 made measured SRS optional; A4 validated channel statistics rather than positioning accuracy. This study retains the spatial-generalization question and compares RF, direct MLP and RF plus MLP residual correction on simulated uplink fingerprints. The modification is the residual processing chain; a positive result or literature-first novelty is not assumed.

Both MLPs use the project-designed compact architecture 1024 → 256 → 128 → 64 → 2, with 303682 trainable parameters each. The user selected this architecture to reduce computation after starting a 4793058-parameter paper-width model. The stopped large-network batch is preserved separately as partial exploratory evidence and is excluded from compact results. We use coordinate outputs and MSE rather than the reference paper's four position/variance outputs, NLL and five-subarray fusion. Neither the paper's measured centimetre accuracy nor A1's real-SRS errors are matched numerical targets. [1]

## 2. System Model and ns-3 Setup

Existing ns-3.48 at /home/karl/projects/ns-3.48-nr, revision d2add90b452d600cfb4859baed8e9ea633519447. Pre-existing untracked .deps/, .tools/ and .venv/ are recorded; external sources/build were not modified. Build configurations preserve exact compiler commands, source/library hashes and source snapshots.

InH-OfficeMixed forced LOS, 3.7 GHz, one UE antenna, 4 by 25 BS array, 100 tones spaced 180 kHz. BS (0,0,2.5) m and UE height 1.73 m are assumptions. The map covers x=[1.1,5.3] and y=[-0.6,1.9] at 0.1 m spacing, 43 by 26 =1118 positions. No measured SRS, actual pilot estimator, receiver noise, path-loss calibration, OAI or packet scheduling is included.

## 3. Generator Feasibility and Adopted Static Convention

An evolving-scan pilot used seed 20261109, channel runs 1/2/3 and streams from 1. Two rectangle routes shared start and target positions and retraced their paths, with 33 paused observations at 1 s intervals and 0.001 s update period. Exact repeat and equal-time endpoints passed; revisits failed the predeclared normalized covariance discrepancy <=0.01 / phase-invariant similarity >=0.99 gate: 38/96 subarray comparisons passed, maximum covariance discrepancy 0.3005113. These are position-only operational criteria, not universal 3GPP requirements.

A stationary control produced three runs plus repeat, 132 unchanged snapshots and eight passing spectrum checks. Elapsed time alone did not change the responses in that test. The revisit result does not uniquely identify a simulator defect or invalidate A4 moving-channel statistics.

The user approved a static common-random-number alternative. Each coordinate initializes a fresh ns-3 channel at t=0 with the same environment seed, SetRun=1 and stream start 1. Thus positions share latent random draws rather than unrelated seeds. This is a statistical surrogate, not proof of fixed physical scatterer coordinates. A pilot with three seeds, both evaluation orders, exact revisits and near/far displacements passed the predeclared operational checks: six exports, 84 observations and 18 spectrum checks. One-millimetre covariance differences were below 0.05 and one-centimetre changes were below far-position changes.

Evidence: [evolving route gate](results/consistency-v2/validation.json), [stationary control](results/stationary-control-v1/validation.json), [static pilot](results/static-pilot-v1/validation.json). The first exporter attempt under consistency-v1 aborted due to incorrect beamforming-vector initialization; explicit unit weights fixed it before the scientific v2 comparisons. The failed attempt is retained and excluded. Gate thresholds were not relaxed.

## 4. Formal Simulation Repetitions and Features

The instructor requires at least 100 repeated simulations starting with random seeds. [simulation-seeds.json](config/simulation-seeds.json) freezes 100 distinct ns-3 seeds, selected without replacement using NumPy PCG64 selection seed 20261217. SetRun=1 and assigned streams start at 1 for each environment. Selection RNG reproducibility does not make the 100 simulation seeds identical. Pilots, exact repeats, folds, positions and model-training seeds do not count toward 100.

Formal generation completed 100 distinct seeds, 111,800 positions, 300 first/middle/last full-array spectrum checks and 5,724,160,000 raw bytes. Raw hashes differ across all 100 environments; the first environment exactly matches its timing-pilot raw hash. Full recomputation verification is recorded in [independent-verification.json](results/maps-100-v1/independent-verification.json). Raw complex float64 responses remain local under results/maps-100-v1; no publication is claimed.

Use a fixed 4 by 8 subarray, indices row*25+column, rows 0–3 and columns 0–7. Form C=H H^H / trace(H H^H). Encode 32 real diagonals then 496 unique upper-triangle real and 496 imaginary values, producing 1024 real features. This differs from A1's measured PDP/phase/power representation. StandardScaler uses training data only, with no PCA. The coarse grid does not reproduce the reference's dense sampling.

## 5. Baseline, Modification and Evaluation

RF: 100 trees, max depth 12, min samples per split 20, max_features=1.0. Direct MLP predicts coordinates. The hybrid predicts RF(X)+residual_MLP(X). Both compact MLPs share hidden widths 256/128/64, LeakyReLU(0.01), Adam 2e-4, batch 64, factor-0.8 learning-rate decay every ten epochs, validation early stopping patience 15 and a 60-epoch maximum. This budget differs from the paper's 200 epochs. No formal test scores are used for tuning. Compatible completed RF/OOF artifacts from the stopped large batch are reused after hash/seed/data/split/configuration checks; both compact neural models train afresh. Per-task provenance records reuse and RF/OOF timings inherited from the original fit separately from new compute time.

Residual targets use spatial GroupKFold(3) RF predictions formed inside training data only, with 1.05 by 0.625 m tiles and fold-local preprocessing. The deployed RF is fitted on the complete training partition; the difference from OOF RF training size/coverage can make residual correction less transferable. Best-validation checkpoints are used for both MLPs.

{evaluation_description}

Model seeds 101–105 cycle across the 100 environments and are shared between methods. Reported variability combines environment and prescribed initialization variation; training-only variance is not separately estimated. There are 100 {split_label} paired tasks, one per simulation seed, each comparing all three methods. Compatible completed compact {split_label} tasks from earlier batches are reused after hash/configuration/seed/split checks, with unchanged predictions and weights and explicit origin provenance. Other splits and all timing pilots are excluded.

## 6. Results vs. Baseline

{numerical}

## 7. Computational Cost

{costs}

## 8. Verification and Limitations

Validation checks unique seeds, source/raw/feature hashes, pilot/full regression, finite/nonzero channels, recomputed covariance features and PSD, coordinate disjointness, OOF group separation, finite predictions and recomputed saved metrics. Five predeclared {split_label} checkpoint cases reload RF/preprocessing and neural weights and compare stored predictions within 1e-5 m: environments 1,25,50,75,100. [Model verification](results/models-100-v1/validation.json), [checkpoint verification](results/models-100-v1/checkpoint-verification.json).

Results apply to a noiseless LOS common-random-number statistical channel map and the declared finite training budget. They do not establish physical room realism, fixed scatterer geometry, measured SRS accuracy, cross-room/device/day transfer, globally optimized models or end-to-end radio latency. The evolution/revisit limitation remains documented separately. Simulation seeds do not provide 100 measured rooms. A negative residual result remains useful and must not be hidden by selecting successful seeds or regions. A4 correlation-curve RMSE is dimensionless and is not positioning error.

No commit, push or external publication has been performed. The instructor accepted the A4 baseline role during the A4 presentation, as confirmed by the student; this does not establish full Final rubric compliance. Actual rehearsal recording/feedback remains unverified. [Source, flowchart and commands](src/README.md); [approved specification](PRD.md).

## References

[1] G. Tian et al., “Deep-Learning-Based High-Precision Localization With Massive MIMO,” IEEE Transactions on Machine Learning in Communications and Networking, vol. 2, pp. 19–33, 2024, doi: [10.1109/TMLCN.2023.3334712](https://doi.org/10.1109/TMLCN.2023.3334712). Formal PDF Table 4 inspected locally; [university post-print](https://portal.research.lu.se/files/165039395/TMLCN.pdf).
'''
    text = text.replace('models-100-v1', args.folder)
    if split == 'interior':
        extension = edge_extension(summary)
        if extension:
            text = text.replace('## References\n', extension + '\n\n## References\n')
        full_report = run_path(str(ROOT / 'src/render-final-report.py'))['render']()
        if full_report is not None:
            text = full_report
    else:
        text = text.replace('# Final Project: Spatial Generalization With RF and Neural Residual Correction', '# Final Project: Edge Extrapolation Extension', 1)
    destination = ROOT / ('edge_report.md' if split == 'edge' else 'report.md')
    destination.write_text(text)
    if done:
        memory = ROOT.parent / 'MEMORY.md'
        marker = f'[formal-study-{args.folder} complete]'
        if marker not in memory.read_text():
            from datetime import datetime, timedelta, timezone
            completed_at = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds')
            with memory.open('a') as handle:
                handle.write(f'\n- {marker} Automatic completion at {completed_at}: 100 distinct simulation environments, {total_tasks} {split_label} paired model tasks; final metrics/split/OOF checks and five checkpoint reload cases passed. Evidence: Final/results/{args.folder}/{{summary,validation,checkpoint-verification}}.json and Final/{destination.name}. No commit or publication performed.\n')
    if split == 'edge':
        subprocess.run([sys.executable, str(Path(__file__).resolve()), '--folder', 'models-interior-100-v2'], check=True)
    print(status)


if __name__ == '__main__':
    main()
