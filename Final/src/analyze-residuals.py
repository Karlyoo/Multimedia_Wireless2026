import json

import numpy as np

from experiment_common import ROOT, save, sha


def main():
    positions = np.load(ROOT / 'results/maps-100-v1/environment-001.npz')['positions']
    output = dict(kind='post-hoc descriptive diagnostics; no new training or causal ablation', splits=[])
    for folder in ['models-interior-100-v2', 'models-edge-100-v1']:
        directory = ROOT / 'results' / folder
        assert json.loads((directory / 'validation.json').read_text())['formal_complete']
        config = json.loads((directory / 'configuration.json').read_text())
        records = []
        for path in sorted(directory.glob('environment-*/result.json')):
            result = json.loads(path.read_text())
            prediction_path = path.parent / 'predictions.npz'
            split_path = path.parent / 'splits-and-oof.npz'
            assert sha(prediction_path) == result['artifact_sha256']['predictions.npz']
            assert sha(split_path) == result['artifact_sha256']['splits-and-oof.npz']
            data, split = np.load(prediction_path), np.load(split_path)
            training = positions[split['train']]
            xmin, xmax = training[:, 0].min(), training[:, 0].max()
            assert (data['rf'][:, 0] >= xmin - 1e-12).all()
            assert (data['rf'][:, 0] <= xmax + 1e-12).all()
            correction = data['hybrid'] - data['rf']
            error = data['truth'] - data['rf']
            norm = np.linalg.norm(correction, axis=1) * np.linalg.norm(error, axis=1)
            valid = norm > 1e-12
            records.append(dict(environment=result['environment'],
                train=len(split['train']), validation=len(split['validation']), test=len(split['test']),
                train_xmax_m=float(xmax), test_xmin_m=float(data['truth'][:, 0].min()),
                test_xmax_m=float(data['truth'][:, 0].max()),
                mean_x_error_lower_bound_m=float(np.maximum(data['truth'][:, 0] - xmax, 0).mean()),
                mean_correction_norm_m=float(np.linalg.norm(correction, axis=1).mean()),
                mean_correction_error_cosine=float((np.sum(correction[valid] * error[valid], axis=1) / norm[valid]).mean()),
                mlp_above_train_xmax_fraction=float(np.mean(data['mlp'][:, 0] > xmax))))
        assert len(records) == 100
        output['splits'].append(dict(split=config['splits'][0], environments=100,
            summary_sha256=sha(directory / 'summary.json'),
            rf_x_predictions_within_training_bounds=True,
            mean_x_error_lower_bound_m=float(np.mean([r['mean_x_error_lower_bound_m'] for r in records])),
            mean_correction_norm_m=float(np.mean([r['mean_correction_norm_m'] for r in records])),
            mean_correction_error_cosine=float(np.mean([r['mean_correction_error_cosine'] for r in records])),
            sample_counts={key: records[0][key] for key in ['train', 'validation', 'test']},
            records=records))
    output['source_sha256'] = sha(__file__)
    save(ROOT / 'results/residual-diagnostics.json', output)
    print(json.dumps([{k: v for k, v in entry.items() if k != 'records'} for entry in output['splits']], indent=2))


if __name__ == '__main__':
    main()
