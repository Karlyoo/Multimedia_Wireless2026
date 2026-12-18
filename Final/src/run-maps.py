import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import subprocess
import time

import numpy as np

from experiment_common import ROOT, build, save, sha


def features(h):
    cov = h @ h.conj().transpose(0, 2, 1)
    cov /= np.trace(cov, axis1=1, axis2=2).real[:, None, None]
    i, j = np.triu_indices(32, 1)
    return np.concatenate([cov.diagonal(axis1=1, axis2=2).real,
                           cov[:, i, j].real, cov[:, i, j].imag], axis=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--limit', type=int, default=100)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    gate_path = ROOT / 'results/static-pilot-v1/validation.json'
    assert json.loads(gate_path.read_text())['passed']
    folder = ROOT / 'results' / args.output
    folder.mkdir(parents=True, exist_ok=False)
    schedule = json.loads((ROOT / 'config/simulation-seeds.json').read_text())
    seeds = schedule['simulation_seeds'][:args.limit]
    assert len(seeds) == args.limit and len(set(seeds)) == len(seeds)
    positions = np.array([[x, y] for y in np.linspace(-.6, 1.9, 26) for x in np.linspace(1.1, 5.3, 43)])
    np.savetxt(folder / 'positions.txt', positions, fmt='%.17g')
    config = dict(seeds=seeds, seed_schedule_sha256=sha(ROOT / 'config/simulation-seeds.json'),
                  positions=len(positions), grid=[43, 26], spacing_m=.1,
                  input_method='fresh static ns-3 channel initialized with common RNG seed per position',
                  run=1, stream_start=1, subarray_indices=[r * 25 + c for r in range(4) for c in range(8)],
                  feature_components=1024, covariance='H H^H / trace(H H^H), averaged frequency factor cancels',
                  feature_order='32 real diagonals; 496 upper-triangle real; 496 upper-triangle imaginary',
                  dtype='float64', runner_sha256=sha(__file__),
                  formal=args.limit == 100, workers=args.workers,
                  static_gate_sha256=sha(gate_path), specification_sha256=sha(ROOT / 'PRD.md'))
    save(folder / 'configuration.json', config)
    executable, provenance = build(folder)
    save(folder / 'build.json', provenance)

    def execute(item):
        index, seed = item
        prefix = folder / f'environment-{index:03d}'
        command = [str(executable), f'--seed={seed}', f'--positions={folder / "positions.txt"}', f'--output={prefix}']
        begin = time.monotonic()
        with prefix.with_suffix('.log').open('w') as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
        record = dict(environment=index, seed=seed, command=command, returncode=result.returncode,
                      seconds=time.monotonic() - begin)
        if result.returncode:
            save(prefix.with_suffix('.execution.json'), record)
            raise RuntimeError(f'Failed environment {index}')
        check = json.loads(prefix.with_suffix('.check.json').read_text())
        assert check['positions'] == len(positions) and check['max_spectrum_error'] < 1e-9
        raw = np.fromfile(prefix.with_suffix('.bin'), dtype=np.float64).reshape(len(positions), 32, 100, 2)
        h = raw[..., 0] + 1j * raw[..., 1]
        assert np.isfinite(h).all() and (np.sum(abs(h)**2, axis=(1, 2)) > 0).all()
        x = features(h)
        assert x.shape == (len(positions), 1024) and np.isfinite(x).all()
        assert np.max(abs(x[:, :32].sum(axis=1) - 1)) < 1e-12
        np.savez_compressed(prefix.with_suffix('.npz'), features=x, positions=positions)
        record.update(raw_sha256=sha(prefix.with_suffix('.bin')), feature_sha256=sha(prefix.with_suffix('.npz')),
                      checks=check, feature_generation_seconds=time.monotonic() - begin,
                      raw_bytes=prefix.with_suffix('.bin').stat().st_size)
        save(prefix.with_suffix('.execution.json'), record)
        return record

    records = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(execute, item) for item in enumerate(seeds, 1)]
        for future in as_completed(futures):
            records.append(future.result())
            save(folder / 'executions.json', sorted(records, key=lambda r: r['environment']))
            print(f'Completed maps {len(records)}/{len(seeds)}', flush=True)
    save(folder / 'validation.json', dict(passed=True, environments=len(records),
         unique_seeds=len(set(r['seed'] for r in records)), positions_per_environment=len(positions),
         spectrum_checks=sum(r['checks']['spectrum_checks'] for r in records),
         formal_requirement_met=len(records) >= 100, raw_hashes_unique=len(set(r['raw_sha256'] for r in records)) == len(records),
         total_raw_bytes=sum(r['raw_bytes'] for r in records)))


if __name__ == '__main__':
    main()
