import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from experiment_common import ROOT, save, sha


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--folder', default='models-interior-100-v2')
    parser.add_argument('--partial', action='store_true')
    args = parser.parse_args()
    folder = ROOT / 'results' / args.folder
    config = json.loads((folder / 'configuration.json').read_text())
    maps = Path(config['maps'])
    simulation = json.loads((maps / 'configuration.json').read_text())
    summaries, rows = [], []
    pooled = {(kind, model): [] for kind in config['splits'] for model in ['rf', 'mlp', 'hybrid']}
    counts = {kind: 0 for kind in config['splits']}
    for path in sorted(folder.glob('environment-*/result.json')):
        result = json.loads(path.read_text())
        if config.get('architecture') == 'compact':
            assert result['hidden_widths'] == [256, 128, 64]
            assert result['parameter_count'] == 303682
        directory = path.parent
        kind, environment = result['split'], result['environment']
        dataset = np.load(maps / f'environment-{environment:03d}.npz')
        assert sha(maps / f'environment-{environment:03d}.npz') == result['feature_sha256']
        split = np.load(directory / 'splits-and-oof.npz')
        train, val, test = [split[k] for k in ['train', 'validation', 'test']]
        assert not (set(train) & set(val) or set(train) & set(test) or set(val) & set(test))
        assert len(np.unique(dataset['positions'], axis=0)) == len(dataset['positions'])
        for group in np.unique(split['oof_groups']):
            assert len(set(split['oof_fold'][split['oof_groups'] == group])) == 1
        assert np.isfinite(split['oof_prediction']).all()
        predictions = np.load(directory / 'predictions.npz')
        assert np.array_equal(predictions['test_indices'], test)
        assert np.array_equal(predictions['truth'], dataset['positions'][test])
        row = dict(environment=environment, simulation_seed=simulation['seeds'][environment - 1],
                   model_seed=result['model_seed'], split=kind)
        for model in ['rf', 'mlp', 'hybrid']:
            error = np.linalg.norm(predictions[model] - predictions['truth'], axis=1)
            expected = result['metrics'][model]
            assert np.isfinite(error).all()
            assert np.isclose(error.mean(), expected['mean'])
            assert np.isclose(np.sqrt(np.mean(error**2)), expected['rmse'])
            assert np.isclose(np.quantile(error, .9), expected['p90'])
            pooled[kind, model].extend(error.tolist())
            row.update({f'{model}_{metric}': value for metric, value in expected.items()})
        rows.append(row)
        counts[kind] += 1
    if not args.partial:
        assert all(value == 100 for value in counts.values()), counts
        for kind in config['splits']:
            selected = [r for r in rows if r['split'] == kind]
            assert len(set(r['simulation_seed'] for r in selected)) == 100
            assert set(r['environment'] for r in selected) == set(range(1, 101))
    if not rows:
        print('No completed model tasks yet')
        return
    with (folder / 'per-environment.csv').open('w') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    rng = np.random.default_rng(20261218)
    for kind in config['splits']:
        selected = [r for r in rows if r['split'] == kind]
        if not selected:
            continue
        entry = dict(split=kind, environments=len(selected), models={}, paired_differences={})
        for model in ['rf', 'mlp', 'hybrid']:
            entry['models'][model] = {metric: dict(mean=float(np.mean([r[f'{model}_{metric}'] for r in selected])),
                                        std=float(np.std([r[f'{model}_{metric}'] for r in selected], ddof=1)) if len(selected) > 1 else 0)
                                      for metric in ['mean', 'median', 'rmse', 'p90', 'within_05', 'within_1']}
        for a, b in [('mlp', 'rf'), ('hybrid', 'rf'), ('hybrid', 'mlp')]:
            difference = np.array([r[f'{a}_mean'] - r[f'{b}_mean'] for r in selected])
            resampled = difference[rng.integers(0, len(selected), size=(10000, len(selected)))].mean(axis=1)
            entry['paired_differences'][f'{a}_minus_{b}'] = dict(mean_m=float(difference.mean()),
                    bootstrap_95_ci_m=np.quantile(resampled, [.025, .975]).tolist(),
                    improved_environments=int(np.sum(difference < 0)), total=len(selected))
        summaries.append(entry)
    save(folder / 'summary.json', dict(formal_complete=not args.partial and all(v == 100 for v in counts.values()),
         bootstrap_unit='environment; paired mean localization errors', bootstrap_replicates=10000,
         bootstrap_seed=20261218, model_seed_variance='not separately identified; five seeds cycle across environments',
         summaries=summaries))
    fig, axes = plt.subplots(1, len(config['splits']), figsize=(5 * len(config['splits']), 4), layout='constrained')
    for ax, kind in zip(np.atleast_1d(axes), config['splits']):
        for model in ['rf', 'mlp', 'hybrid']:
            error = np.sort(pooled[kind, model])
            if len(error):
                ax.plot(error, np.arange(1, len(error) + 1) / len(error), label=model)
        ax.set(title=f'{kind}: {counts[kind]} environments', xlabel='Position error (m)', ylabel='Empirical fraction', ylim=(0, 1))
        ax.grid(alpha=.2)
        ax.legend()
    fig.savefig(folder / 'error-cdf.png', dpi=180)
    save(folder / 'validation.json', dict(formal_complete=not args.partial and all(v == 100 for v in counts.values()),
         tasks_verified=len(rows), environments_per_split=counts, position_split_disjoint=True,
         oof_groups_disjoint=True, finite_predictions=True, saved_metrics_recomputed=True,
         feature_hashes_pass=True, analysis_source_sha256=sha(__file__)))
    print(json.dumps(summaries, indent=2))


if __name__ == '__main__':
    main()
