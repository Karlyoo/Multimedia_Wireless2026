import argparse
import json
from pathlib import Path
from runpy import run_path

import joblib
import numpy as np
import torch

from experiment_common import ROOT, save, sha


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--folder', default='models-interior-100-v2')
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    torch.set_num_threads(1)
    folder = ROOT / 'results' / args.folder
    config = json.loads((folder / 'configuration.json').read_text())
    network = run_path(str(ROOT / 'src/train-models.py'))['network']
    checked = []
    cases = [(1, 'grouped')] if args.pilot else [(1, 'grouped'), (1, 'interior'), (1, 'edge'), (50, 'interior'), (100, 'edge')]
    if len(config['splits']) == 1:
        cases = [(e, config['splits'][0]) for e in ([1] if args.pilot else [1, 25, 50, 75, 100])]
    for environment, kind in cases:
        seed = 101 + (environment - 1) % 5
        directory = folder / f'environment-{environment:03d}-{kind}-model-{seed}'
        result = json.loads((directory / 'result.json').read_text())
        for name, expected in result['artifact_sha256'].items():
            if name == 'progress.json':
                continue
            assert sha(directory / name) == expected
        data = np.load(Path(config['maps']) / f'environment-{environment:03d}.npz')
        prediction = np.load(directory / 'predictions.npz')
        artifact = joblib.load(directory / 'rf-and-preprocessing.joblib')
        x = artifact['scaler'].transform(data['features'][prediction['test_indices'][:5]]).astype(np.float32)
        forest = artifact['forest'].predict(x)
        direct, residual = network(config['hidden_widths']), network(config['hidden_widths'])
        direct.load_state_dict(torch.load(directory / 'direct.pt', map_location='cpu', weights_only=True))
        residual.load_state_dict(torch.load(directory / 'residual.pt', map_location='cpu', weights_only=True))
        direct.eval()
        residual.eval()
        with torch.inference_mode():
            tx = torch.as_tensor(x)
            values = dict(rf=forest, mlp=direct(tx).numpy() * artifact['scale'] + artifact['center'],
                          hybrid=forest + residual(tx).numpy() * artifact['scale'])
        discrepancies = {name: float(np.max(abs(value - prediction[name][:5]))) for name, value in values.items()}
        assert max(discrepancies.values()) < 1e-5
        checked.append(dict(environment=environment, split=kind, max_absolute_errors=discrepancies))
    filename = 'checkpoint-pilot-verification.json' if args.pilot else 'checkpoint-verification.json'
    save(folder / filename, dict(passed=True, checks=checked,
         source_sha256=sha(__file__), tolerance_m=1e-5))
    print(json.dumps(checked, indent=2))


if __name__ == '__main__':
    main()
