import argparse
import csv
import json

import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from sklearn.neighbors import KDTree
import torch

from experiment_common import ROOT, sha
from sweep_common import CASES, MAPS, MODEL, REFERENCE, load_channel_data, protocol, save


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--folder', default='sweep-100-v1')
    args = parser.parse_args()
    folder = ROOT / 'results' / args.folder
    cfg = json.loads((folder / 'configuration.json').read_text())
    plan = json.loads((folder / 'protocol.json').read_text())
    assert plan == protocol() and sha(folder / 'protocol.json') == cfg['protocol_sha256']
    positions = np.load(MAPS / 'environment-001.npz')['positions']
    for case, spec in plan['cases'].items():
        parts = [np.array(spec[key], dtype=int) for key in ['train', 'validation', 'test', 'excluded', 'unused_training_pool']]
        assert len(np.unique(np.concatenate(parts))) == sum(map(len, parts)) == 1118
        nearest = KDTree(positions[parts[2]]).query(positions[np.concatenate(parts[:2])], k=1)[0]
        assert nearest.min() > .100000001
    torch.set_num_threads(1)
    rows, errors, checkpoints = [], {}, []
    for case in cfg['cases']:
        spec = plan['cases'][case]
        errors[case] = dict(rf=[], mlp=[])
        for environment in cfg['environments']:
            target = folder / f'environment-{environment:03d}-{case}'
            result = json.loads((target / 'result.json').read_text())
            assert result['case'] == case and result['environment'] == environment
            assert result['model_seed'] == 101 + (environment - 1) % 5
            assert result['feature_sha256'] == sha(MAPS / f'environment-{environment:03d}.npz')
            for key, expected in result['hashes'].items():
                assert sha(target / key) == expected
            split = np.load(target / 'splits.npz')
            for key in ['train', 'validation', 'test', 'excluded', 'unused_training_pool']:
                assert np.array_equal(split[key], spec[key])
            predictions = np.load(target / 'predictions.npz')
            assert np.array_equal(predictions['test_indices'], spec['test'])
            assert np.array_equal(predictions['truth'], positions[spec['test']])
            row = dict(case=case, environment=environment, simulation_seed=cfg['simulation_seeds'][environment-1],
                       model_seed=result['model_seed'], train=len(spec['train']))
            for name in ['rf', 'mlp']:
                error = np.linalg.norm(predictions[name] - predictions['truth'], axis=1)
                assert np.isfinite(error).all()
                actual = dict(mean=float(error.mean()), median=float(np.median(error)), rmse=float(np.sqrt(np.mean(error**2))),
                              p90=float(np.quantile(error, .9)), within_05=float(np.mean(error <= .5)), within_1=float(np.mean(error <= 1)))
                for metric, value in actual.items():
                    assert abs(value - result['metrics'][name][metric]) < 1e-12
                    row[f'{name}_{metric}'] = value
                errors[case][name].extend(error.tolist())
            if result['reused']:
                seed = result['model_seed']
                origin = REFERENCE / f'environment-{environment:03d}-interior-model-{seed}'
                assert sha(origin / 'result.json') == result['origin_result_sha256']
                original = np.load(origin / 'predictions.npz')
                for name in ['rf', 'mlp']:
                    assert np.array_equal(predictions[name], original[name])
                for name in ['direct.pt', 'rf-and-preprocessing.joblib']:
                    assert sha(target / name) == sha(origin / name)
            if environment in ([1] if cfg['pilot'] else [1, 25, 50, 75, 100]):
                x, _, _ = load_channel_data(environment)
                saved = joblib.load(target / 'rf-and-preprocessing.joblib')
                xx = saved['scaler'].transform(x[spec['test'][:5]]).astype(np.float32)
                net = MODEL['network']([256, 128, 64])
                net.load_state_dict(torch.load(target / 'direct.pt', map_location='cpu', weights_only=True))
                net.eval()
                with torch.inference_mode():
                    mlp = net(torch.as_tensor(xx)).numpy() * saved['scale'] + saved['center']
                differences = dict(rf=float(np.max(abs(saved['forest'].predict(xx) - predictions['rf'][:5]))),
                                   mlp=float(np.max(abs(mlp - predictions['mlp'][:5]))))
                assert max(differences.values()) < 1e-5
                checkpoints.append(dict(case=case, environment=environment, max_errors=differences))
            rows.append(row)
    assert len(rows) == cfg['expected_tasks']
    with (folder / 'per-environment.csv').open('w') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    rng = np.random.default_rng(20261218)
    summaries = []
    for case in cfg['cases']:
        selected = [row for row in rows if row['case'] == case]
        assert len({row['simulation_seed'] for row in selected}) == len(cfg['environments'])
        summary = dict(case=case, fraction=plan['cases'][case]['fraction'], train=len(plan['cases'][case]['train']),
                       environments=len(selected), models={})
        for name in ['rf', 'mlp']:
            summary['models'][name] = {metric: dict(mean=float(np.mean([r[f'{name}_{metric}'] for r in selected])),
                std=float(np.std([r[f'{name}_{metric}'] for r in selected], ddof=1)) if len(selected)>1 else 0)
                for metric in ['mean', 'median', 'rmse', 'p90', 'within_05', 'within_1']}
        delta = np.array([row['mlp_mean'] - row['rf_mean'] for row in selected])
        boot = delta[rng.integers(0, len(delta), size=(10000, len(delta)))].mean(axis=1)
        summary['mlp_minus_rf'] = dict(mean=float(delta.mean()), bootstrap_95_ci=np.quantile(boot, [.025,.975]).tolist(),
                                     improved_environments=int(np.sum(delta < 0)))
        summaries.append(summary)
    complete = not cfg['pilot'] and len(rows)==500 and len(cfg['environments'])==100 and cfg['cases']==CASES
    save(folder / 'checkpoint-verification.json', dict(passed=True, pilot=cfg['pilot'], checks=checkpoints, source_sha256=sha(__file__)))
    save(folder / 'summary.json', dict(formal_complete=complete, summaries=summaries,
         bootstrap_unit='paired environment means', bootstrap_replicates=10000, bootstrap_seed=20261218,
         notes='Fixed epoch budget implies different optimizer-update counts as training fraction changes'))
    validation = dict(passed=True, formal_complete=complete, tasks_verified=len(rows),
        protocol_and_nested_subsets_pass=True, frozen_interior_test_validation_pass=True,
        input_and_artifact_hashes_pass=True, full_data_reuse_identical=True, finite_metrics_recomputed=True,
        checkpoint_cases=len(checkpoints), source_sha256=sha(__file__))
    if complete:
        render(folder, plan, summaries, errors, positions)
        validation['figure_sha256']={name:sha(folder/name) for name in ['training-fraction-sweep.png','topedge-result.png']}
    save(folder / 'validation.json', validation)
    print(f'PASS {len(rows)} paired tasks, {len(checkpoints)} RF/MLP checkpoint cases; formal_complete={complete}')


def render(folder, plan, summaries, errors, positions):
    fig, ax = plt.subplots(figsize=(7,4.5), layout='constrained')
    first = summaries[:4]
    for name, color in [('rf','tab:blue'),('mlp','tab:orange')]:
        ax.errorbar([s['fraction']*100 for s in first], [s['models'][name]['mean']['mean'] for s in first],
            yerr=[s['models'][name]['mean']['std'] for s in first], marker='o', capsize=4, label=name, color=color)
    ax.set(xlabel='Available Interior training pool used (%)', ylabel='Mean localization error (m)',
           title='Four-point data-budget sweep: 100 seeds per point', xticks=[25,50,75,100])
    ax.legend(title='Bars: across-seed SD')
    ax.grid(alpha=.2)
    fig.savefig(folder / 'training-fraction-sweep.png', dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(1,2,figsize=(11,4),layout='constrained')
    spec = plan['cases']['topedge-100']
    for key,color in [('train','tab:blue'),('validation','goldenrod'),('excluded','grey'),('test','tab:red')]:
        points=positions[spec[key]]
        axes[0].scatter(points[:,0],points[:,1],s=8,c=color,label=f'{key} ({len(points)})')
    axes[0].set(xlabel='UE x (m)',ylabel='UE y (m)',title='Frozen new TopEdge holdout',aspect='equal')
    axes[0].legend(fontsize=7)
    for name in ['rf','mlp']:
        values=np.sort(errors['topedge-100'][name])
        axes[1].plot(values,np.arange(1,len(values)+1)/len(values),label=name)
    axes[1].set(xlabel='Position error (m)',ylabel='Empirical fraction',title='TopEdge: 100 environments')
    axes[1].legend()
    fig.savefig(folder / 'topedge-result.png',dpi=180)
    plt.close(fig)
    lines=['# Four-Point Training-Fraction Sweep and Frozen TopEdge Test','',
        'Status: all 500 paired evaluations verified; 100 full-data references reused and 400 new RF/direct-MLP pairs trained. These use the same 100 simulated maps, not 500 independent channel seeds. No residual networks or OOF forests were trained in this extension.','',
        '## Frozen protocol','',
        'Interior test/validation/buffer coordinates are unchanged. Fractions select nested spatially balanced subsets of the original training pool using subset seed 301, retaining original training-array order. Scaling is fitted separately on each training subset. TopEdge was fixed before these condition-specific results: y>=1.4 m, 0.1 m exclusion buffer, split seed 201; it is a new holdout policy, not a new physical environment. Model/optimizer settings were not tuned after observing the new condition.','',
        '| Case | Train | Validation | Test | Excluded | Unused training pool |','|---|---:|---:|---:|---:|---:|']
    for name in CASES:
        s=plan['cases'][name]
        lines.append('| '+name+' | '+' | '.join(str(len(s[k])) for k in ['train','validation','test','excluded','unused_training_pool'])+' |')
    lines.extend(['','## Results','', '| Case | Method | Mean error ± SD (m) | RMSE (m) | P90 (m) |','|---|---|---:|---:|---:|'])
    for s in summaries:
        for name in ['rf','mlp']:
            v=s['models'][name]
            lines.append(f'| {s["case"]} | {name} | {v["mean"]["mean"]:.4f} ± {v["mean"]["std"]:.4f} | {v["rmse"]["mean"]:.4f} | {v["p90"]["mean"]:.4f} |')
    lines.extend(['','![Training-fraction sweep](results/sweep-100-v1/training-fraction-sweep.png)','',
        'Error bars are sample SD across environment mean errors, not confidence intervals over positions. The 100% predictions and weights match the completed Interior reference exactly.','',
        '![TopEdge geometry and result](results/sweep-100-v1/topedge-result.png)','',
        '## Paired comparisons','', '| Case | MLP minus RF mean (m) | Bootstrap 95% interval (m) | MLP improves |','|---|---:|---|---:|'])
    for s in summaries:
        p=s['mlp_minus_rf']; low,high=p['bootstrap_95_ci']
        lines.append(f'| {s["case"]} | {p["mean"]:+.5f} | [{low:+.5f}, {high:+.5f}] | {p["improved_environments"]}/100 |')
    lines.extend(['','Intervals resample paired environment means 10000 times with seed 20261218; no multiple-comparison correction. Model seeds cycle, so environment and initialization variability are not separated.','',
        '## Interpretation boundaries','',
        'The training-fraction curve measures this fixed training procedure as data availability changes. Fixed maximum 60 epochs means maximum 180/360/540/720 gradient updates for the four Interior levels, so data quantity and optimization exposure are not isolated. The subset ordering is one fixed spatially balanced schedule; variability from alternative subset selections is not estimated. TopEdge hyperparameters were frozen before its scores and were not selected using them. This does not establish new-room or measured-SRS generalization. No claim that MLP must improve monotonically or win every condition was assumed.','',
        '## Evidence','',
        '[Protocol](results/sweep-100-v1/protocol.json), [configuration](results/sweep-100-v1/configuration.json), [summary](results/sweep-100-v1/summary.json), [per-environment metrics](results/sweep-100-v1/per-environment.csv), [verification](results/sweep-100-v1/validation.json), [checkpoints](results/sweep-100-v1/checkpoint-verification.json).', '',
        'Source: src/run-sweep.py, src/sweep_common.py and src/analyze-sweep.py. Initial ten-epoch timing pilots are excluded from formal results. No new channel generation or post-test tuning was performed.'])
    (ROOT / 'sweep_report.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
