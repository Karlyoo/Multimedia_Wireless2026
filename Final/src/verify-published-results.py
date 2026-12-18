import json

import numpy as np

from experiment_common import ROOT, save, sha


def main():
    checked = []
    for study in ['models-interior-100-v2', 'models-edge-100-v1', 'sweep-100-v1']:
        folder = ROOT / 'results' / study
        summary = json.loads((folder / 'summary.json').read_text())
        assert summary['formal_complete']
        results = list(folder.glob('environment-*/result.json'))
        assert len(results) == (500 if study == 'sweep-100-v1' else 100)
        groups = {}
        for path in results:
            result = json.loads(path.read_text())
            case = result.get('case', result.get('split'))
            predictions = path.parent / 'predictions.npz'
            hashes = result.get('hashes', result.get('artifact_sha256'))
            assert hashes['predictions.npz'] == sha(predictions), path
            with np.load(predictions) as data:
                assert len(np.unique(data['test_indices'])) == len(data['truth'])
                for model, expected in result['metrics'].items():
                    error = np.linalg.norm(data[model] - data['truth'], axis=1)
                    assert np.isfinite(error).all()
                    actual = dict(mean=error.mean(), median=np.median(error),
                                  rmse=np.sqrt(np.mean(error**2)), p90=np.quantile(error, .9),
                                  within_05=np.mean(error <= .5), within_1=np.mean(error <= 1))
                    for metric, value in actual.items():
                        assert np.isclose(value, expected[metric], rtol=1e-10, atol=1e-12), (path, model, metric)
                    groups.setdefault((case, model), []).append((result['environment'], actual['mean']))
        for entry in summary['summaries']:
            case = entry.get('case', entry.get('split'))
            for model, metrics in entry['models'].items():
                rows = groups[case, model]
                assert {r[0] for r in rows} == set(range(1, 101))
                values = [r[1] for r in rows]
                assert np.isclose(np.mean(values), metrics['mean']['mean'], rtol=1e-10, atol=1e-12)
                assert np.isclose(np.std(values, ddof=1), metrics['mean']['std'], rtol=1e-10, atol=1e-12)
        checked.append(dict(study=study, paired_tasks=len(results),
                            summary_sha256=sha(folder / 'summary.json')))
    save(ROOT / 'results/published-results-verification.json', dict(
        passed=True, studies=checked, paired_tasks_verified=700,
        scope='Saved prediction hashes, six error metrics per model/task, environment coverage and aggregate mean/SD; no trained-checkpoint or raw-channel audit',
        source_sha256=sha(__file__)))
    print('PASS published results: 700 paired tasks, prediction hashes, six error metrics and aggregate mean/SD; no raw data or weights needed')


if __name__ == '__main__':
    main()
