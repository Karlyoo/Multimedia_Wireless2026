import json
from pathlib import Path

import numpy as np

from experiment_common import ROOT, save, sha
from runpy import run_path


def main():
    folder = ROOT / 'results/maps-100-v1'
    config = json.loads((folder / 'configuration.json').read_text())
    records = json.loads((folder / 'executions.json').read_text())
    expected_seeds = json.loads((ROOT / 'config/simulation-seeds.json').read_text())['simulation_seeds']
    assert config['seeds'] == expected_seeds and len(records) == len(set(expected_seeds)) == 100
    assert sha(folder / 'exporter-source.cc') == json.loads((folder / 'build.json').read_text())['source_sha256']
    extractor = run_path(str(ROOT / 'src/run-maps.py'))['features']
    max_feature_error = 0
    for record in records:
        prefix = folder / f'environment-{record["environment"]:03d}'
        assert record['returncode'] == 0
        assert record['seed'] == expected_seeds[record['environment'] - 1]
        assert sha(prefix.with_suffix('.bin')) == record['raw_sha256']
        assert sha(prefix.with_suffix('.npz')) == record['feature_sha256']
        data = np.load(prefix.with_suffix('.npz'))
        assert len(np.unique(data['positions'], axis=0)) == 1118
        assert np.allclose(np.diff(np.unique(data['positions'][:, 0])), .1)
        assert np.allclose(np.diff(np.unique(data['positions'][:, 1])), .1)
        raw = np.fromfile(prefix.with_suffix('.bin'), dtype=np.float64).reshape(1118, 32, 100, 2)
        h = raw[..., 0] + 1j * raw[..., 1]
        recomputed = extractor(h)
        assert np.isfinite(h).all() and np.isfinite(recomputed).all()
        difference = float(np.max(abs(data['features'] - recomputed)))
        max_feature_error = max(max_feature_error, difference)
        assert difference < 1e-12
        for index in [0, 559, 1117]:
            covariance = h[index] @ h[index].conj().T
            assert np.linalg.eigvalsh(covariance).min() > -1e-9 * np.trace(covariance).real
    pilot = json.loads((ROOT / 'results/map-timing-v1/environment-001.execution.json').read_text())
    assert pilot['raw_sha256'] == records[0]['raw_sha256']
    save(folder / 'independent-verification.json', dict(passed=True, valid_unique_simulation_seeds=100,
        raw_hashes_checked=100, feature_hashes_checked=100, covariance_recomputations=111800,
        max_feature_error=max_feature_error, covariance_psd_checks=300,
        pilot_formal_raw_regression=True, source_sha256=sha(__file__)))
    print('PASS 100 map hashes, 111800 feature recomputations, 300 PSD checks and pilot regression')


if __name__ == '__main__':
    main()
