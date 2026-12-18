import json
import os
from pathlib import Path
from runpy import run_path

import numpy as np
from sklearn.neighbors import KDTree

from experiment_common import ROOT, sha

MODEL_SOURCE = ROOT / 'src/train-models.py'
MODEL = run_path(str(MODEL_SOURCE))
CASES = ['interior-025', 'interior-050', 'interior-075', 'interior-100', 'topedge-100']
MAPS = ROOT / 'results/maps-100-v1'
REFERENCE = ROOT / 'results/models-interior-100-v2'


def save(path, value):
    path = Path(path)
    temp = path.with_name(path.name + '.tmp')
    temp.write_text(json.dumps(value, indent=2) + '\n')
    os.replace(temp, path)


def protocol():
    positions = np.load(MAPS / 'environment-001.npz')['positions']
    base = np.load(REFERENCE / 'environment-001-interior-model-101/splits-and-oof.npz')
    train = base['train']
    tiles = np.clip(np.floor((positions[train] - [1.1, -.6]) / [4.2, 2.5] * 4), 0, 3).astype(int)
    groups = tiles[:, 0] + 4 * tiles[:, 1]
    rng = np.random.default_rng(301)
    buckets = {int(key): rng.permutation(train[groups == key]) for key in np.unique(groups)}
    keys = rng.permutation(list(buckets))
    rank = np.array([buckets[key][i] for i in range(max(map(len, buckets.values())))
                     for key in keys if i < len(buckets[key])])
    assert len(rank) == len(set(rank)) == len(train)
    result = dict(version=1, subset_seed=301, split_seed=201, model_seeds=[101, 102, 103, 104, 105],
                  method='4x4 spatial tile round-robin ranking; retain original training order within subsets',
                  top_condition='y>=1.4-1e-12; 0.1 m exclusion; validation floor(remaining/5), split seed201',
                  top_note='New condition-specific evaluation, not unseen physical environment or globally untouched coordinates',
                  training_rank=rank.tolist(), cases={})
    for name, fraction in zip(CASES[:4], [.25, .5, .75, 1.0]):
        subset = train[np.isin(train, rank[:int(len(train) * fraction)])]
        result['cases'][name] = dict(fraction=fraction, train=subset.tolist(),
            validation=base['validation'].tolist(), test=base['test'].tolist(),
            excluded=base['excluded'].tolist(), unused_training_pool=train[~np.isin(train, subset)].tolist())
    mask = positions[:, 1] >= 1.4 - 1e-12
    test = np.flatnonzero(mask)
    nearest = KDTree(positions[test]).query(positions, k=1)[0][:, 0]
    remaining = np.flatnonzero(~mask & (nearest > .100000001))
    excluded = np.flatnonzero(~mask & (nearest <= .100000001))
    order = np.random.default_rng(201).permutation(remaining)
    val = order[:len(order)//5]
    top_train = order[len(order)//5:]
    result['cases']['topedge-100'] = dict(fraction=1.0, train=top_train.tolist(), validation=val.tolist(),
        test=test.tolist(), excluded=excluded.tolist(), unused_training_pool=[])
    for name in CASES:
        values = result['cases'][name]
        sets = [set(values[key]) for key in ['train', 'validation', 'test', 'excluded', 'unused_training_pool']]
        assert sum(map(len, sets)) == len(set().union(*sets)) == len(positions)
    for first, second in zip(CASES[:3], CASES[1:4]):
        assert set(result['cases'][first]['train']) < set(result['cases'][second]['train'])
    assert result['cases']['interior-100']['train'] == train.tolist()
    assert [len(result['cases'][name]['train']) for name in CASES[:4]] == [188, 377, 565, 754]
    return result


def load_channel_data(environment):
    path = MAPS / f'environment-{environment:03d}.npz'
    data = np.load(path)
    return data['features'], data['positions'], path
