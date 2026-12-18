import json
from pathlib import Path
import subprocess
import time

import numpy as np

from experiment_common import ROOT, build, save, sha


def distance(a, b):
    ca, cb = a @ a.conj().T, b @ b.conj().T
    ca, cb = ca / np.trace(ca).real, cb / np.trace(cb).real
    return float(np.linalg.norm(ca - cb) / np.linalg.norm(ca))


def main():
    folder = ROOT / 'results/static-pilot-v1'
    folder.mkdir(parents=True, exist_ok=False)
    points = [[1.1, -.6]]
    for delta in [.001, .01, .05, .1, .4]:
        points.extend([[1.1 + delta, -.6], [1.1, -.6 + delta]])
    points.extend([[3.2, .65], [5.3, 1.9], [1.1, -.6]])
    points = np.array(points)
    seeds = [20261109, *json.loads((ROOT / 'config/simulation-seeds.json').read_text())['simulation_seeds'][:2]]
    config = dict(method='common-random-number static initialization at each coordinate',
                  seeds=seeds, run=1, stream_start=1, points_m=points.tolist(),
                  thresholds=dict(order_and_revisit_exact=True, max_1mm_covariance_error=.05,
                                  median_1cm_error_below_far=True),
                  note='Statistical surrogate; does not establish fixed physical scatterer coordinates.')
    save(folder / 'configuration.json', config)
    executable, provenance = build(folder)
    save(folder / 'build.json', provenance)
    np.savetxt(folder / 'forward.txt', points, fmt='%.17g')
    np.savetxt(folder / 'reverse.txt', points[::-1], fmt='%.17g')
    records, summaries, channels = [], [], []
    for seed in seeds:
        arrays = []
        for order in ['forward', 'reverse']:
            prefix = folder / f'seed-{seed}-{order}'
            command = [str(executable), f'--seed={seed}', f'--positions={folder / (order + ".txt")}', f'--output={prefix}']
            begin = time.monotonic()
            with prefix.with_suffix('.log').open('w') as log:
                result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
            record = dict(seed=seed, order=order, command=command, returncode=result.returncode,
                          seconds=time.monotonic() - begin)
            if result.returncode == 0:
                record['sha256'] = sha(prefix.with_suffix('.bin'))
            records.append(record)
            save(folder / 'executions.json', records)
            assert result.returncode == 0
            check = json.loads(prefix.with_suffix('.check.json').read_text())
            assert check['max_spectrum_error'] < 1e-9
            data = np.fromfile(prefix.with_suffix('.bin'), dtype=np.float64).reshape(len(points), 32, 100, 2)
            h = data[..., 0] + 1j * data[..., 1]
            assert np.isfinite(h).all() and (np.sum(abs(h)**2, axis=(1, 2)) > 0).all()
            arrays.append(h if order == 'forward' else h[::-1])
        exact_order = bool(np.array_equal(*arrays))
        exact_revisit = bool(np.array_equal(arrays[0][0], arrays[0][-1]))
        errors = [distance(arrays[0][0], value) for value in arrays[0]]
        gate_pass = exact_order and exact_revisit and max(errors[1:3]) < .05 and np.median(errors[3:5]) < min(errors[11:13]) and min(errors[11:13]) > 1e-6
        summaries.append(dict(seed=seed, exact_order=exact_order, exact_revisit=exact_revisit,
                              covariance_errors_from_anchor=errors, passed=bool(gate_pass)))
        channels.append(arrays[0][0])
    distinct = all(not np.array_equal(channels[i], channels[j]) for i in range(3) for j in range(i))
    validation = dict(passed=distinct and all(s['passed'] for s in summaries), distinct_seeds=distinct,
                      exports=6, observations=6 * len(points), spectrum_checks=18, summaries=summaries,
                      mean_seconds_per_point=sum(r['seconds'] for r in records) / (6 * len(points)))
    save(folder / 'validation.json', validation)
    print(json.dumps(validation, indent=2))


if __name__ == '__main__':
    main()
