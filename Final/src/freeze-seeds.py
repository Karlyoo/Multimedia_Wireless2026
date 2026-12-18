import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def main():
    generator = np.random.Generator(np.random.PCG64(20261217))
    seeds = []
    while len(seeds) < 100:
        candidate = int(generator.integers(1, 2**31))
        if candidate not in seeds:
            seeds.append(candidate)
    assert len(set(seeds)) == 100 and all(0 < s < 4294944443 for s in seeds)
    payload = dict(status='Frozen candidate schedule; formal simulations not started',
                   seed_selection_rng='NumPy PCG64', seed_selection_seed=20261217,
                   numpy_version=np.__version__, count=100, simulation_seeds=seeds,
                   simulation_run_id=1, channel_stream_start=1,
                   seed_range_inclusive=[1, 2**31 - 1],
                   ns3_validity='RngStream rejects zero and seeds >=4294944443 in installed src/core/model/rng-stream.cc:368',
                   pairing='Same simulation dataset/splits supplied to all three models',
                   excluded_from_count=['pilots', 'repeats', 'CV folds', 'training seeds'],
                   source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    path = ROOT / 'config/simulation-seeds.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as handle:
        handle.write(json.dumps(payload, indent=2) + '\n')
    print(f'Frozen {len(seeds)} distinct simulation seeds: {path}')


if __name__ == '__main__':
    main()
