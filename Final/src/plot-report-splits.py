import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from experiment_common import ROOT, save, sha


def main():
    output = ROOT / 'results/report-figures'
    output.mkdir(exist_ok=True)
    positions = np.load(ROOT / 'results/maps-100-v1/environment-001.npz')['positions']
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5), layout='constrained')
    provenance = []
    for ax, name, title in zip(axes, ['models-interior-100-v2', 'models-edge-100-v1'], ['Interior: interpolation into a spatial hole', 'Edge: extrapolation beyond training coverage']):
        folder = ROOT / 'results' / name
        assert json.loads((folder / 'validation.json').read_text())['formal_complete']
        kind = 'interior' if 'interior' in name else 'edge'
        path = folder / f'environment-001-{kind}-model-101/splits-and-oof.npz'
        split = np.load(path)
        for environment in [25, 50, 75, 100]:
            seed = 101 + (environment - 1) % 5
            other = np.load(folder / f'environment-{environment:03d}-{kind}-model-{seed}/splits-and-oof.npz')
            for key in ['train', 'validation', 'test', 'excluded']:
                assert np.array_equal(split[key], other[key])
        for key, label, color, marker in [('train', 'Training', '#2878b5', '.'),
                                           ('validation', 'Validation', '#e3a018', '^'),
                                           ('excluded', 'Excluded buffer', '#888888', 'x'),
                                           ('test', 'Test', '#d43737', 's')]:
            points = positions[split[key]]
            ax.scatter(points[:, 0], points[:, 1], s=12 if key != 'train' else 10,
                       c=color, marker=marker, label=f'{label} ({len(points)})', linewidths=.5)
        ax.set(title=title, xlabel='UE x (m)', ylabel='UE y (m)', aspect='equal',
               xlim=(.95, 5.45), ylim=(-.75, 2.05))
        ax.legend(loc='upper center', bbox_to_anchor=(.5, -.18), ncol=2, fontsize=8)
        provenance.append(dict(split=kind, environment=1, split_artifact_sha256=sha(path),
                               counts={key: len(split[key]) for key in ['train', 'validation', 'test', 'excluded']}))
    fig.savefig(output / 'spatial-splits.png', dpi=200)
    save(output / 'provenance.json', dict(source_sha256=sha(__file__), splits=provenance,
         geometry_checks='Environment 1 partitions equal environments 25/50/75/100',
         image_sha256=sha(output / 'spatial-splits.png')))


if __name__ == '__main__':
    main()
