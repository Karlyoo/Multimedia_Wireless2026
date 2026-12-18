import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(a, b):
    ca, cb = a @ a.conj().T, b @ b.conj().T
    ca, cb = ca / np.trace(ca).real, cb / np.trace(cb).real
    covariance_error = np.linalg.norm(ca - cb) / np.linalg.norm(ca)
    similarity = abs(np.vdot(a, b)) / (np.linalg.norm(a) * np.linalg.norm(b))
    return float(covariance_error), float(similarity)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    config = json.loads((args.folder / 'configuration.json').read_text())
    records = json.loads((args.folder / 'executions.json').read_text())
    channels, metadata = {}, {}
    subarray = np.array([row * 25 + col for row in range(4) for col in range(8)])
    for record in records:
        assert record['returncode'] == 0
        name = record['name']
        for ext, expected in record['sha256'].items():
            assert sha(args.folder / (name + ext)) == expected
        raw = np.fromfile(args.folder / (name + '.bin'), dtype=np.float64).reshape(33, 100, 100, 2)
        h = raw[..., 0] + 1j * raw[..., 1]
        assert np.isfinite(h).all() and (np.linalg.norm(h, axis=(1, 2)) > 0).all()
        meta = np.genfromtxt(args.folder / (name + '.csv'), delimiter=',', names=True)
        assert len(meta) == 33 and np.array_equal(meta['time_s'], np.arange(33))
        assert np.array_equal(meta['channel_generation_s'], np.arange(33))
        assert (meta['spectrum_error'][[0, -1]] >= 0).all()
        assert (meta['spectrum_error'][[0, -1]] < 1e-9).all()
        channels[name], metadata[name] = h, meta
    repeat_pass = all(records[0]['sha256'][ext] == records[-1]['sha256'][ext] for ext in ['.bin', '.csv'])
    rows = []

    def add(kind, run, name_a, ia, name_b, ib):
        a, b = metadata[name_a][ia], metadata[name_b][ib]
        assert abs(a['x_m'] - b['x_m']) < 1e-12 and abs(a['y_m'] - b['y_m']) < 1e-12
        for feature, indices in [('full100', np.arange(100)), ('subarray32', subarray)]:
            error, similarity = compare(channels[name_a][ia, indices], channels[name_b][ib, indices])
            passed = error <= config['thresholds']['covariance_relative_error_max'] and similarity >= config['thresholds']['similarity_min']
            rows.append(dict(kind=kind, run=run, feature=feature, name_a=name_a, snapshot_a=ia,
                             name_b=name_b, snapshot_b=ib, x_m=float(a['x_m']), y_m=float(a['y_m']),
                             covariance_relative_error=error, phase_invariant_similarity=similarity, passed=passed))

    movement = []
    for run in config['runs']:
        xy, yx = f'xy-run-{run}', f'yx-run-{run}'
        add('same_initialization', run, xy, 0, yx, 0)
        add('cross_path_equal_time', run, xy, 16, yx, 16)
        for route in [xy, yx]:
            movement.append(compare(channels[route][0], channels[route][16])[0])
            for i in range(16):
                add('revisit', run, route, i, route, 32 - i)
    with (args.folder / 'comparisons.csv').open('w') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summaries = []
    for kind in ['same_initialization', 'cross_path_equal_time', 'revisit']:
        for feature in ['full100', 'subarray32']:
            selected = [r for r in rows if r['kind'] == kind and r['feature'] == feature]
            summaries.append(dict(kind=kind, feature=feature, comparisons=len(selected),
                                  passed=sum(r['passed'] for r in selected),
                                  covariance_error_min=min(r['covariance_relative_error'] for r in selected),
                                  covariance_error_max=max(r['covariance_relative_error'] for r in selected),
                                  similarity_min=min(r['phase_invariant_similarity'] for r in selected),
                                  similarity_max=max(r['phase_invariant_similarity'] for r in selected)))
    gate_pass = repeat_pass and min(movement) > 1e-6 and all(r['passed'] for r in rows)
    validation = dict(gate_pass=gate_pass, repeat_pass=repeat_pass, finite_nonzero_pass=True,
                      hash_checks_pass=True, observations=33 * len(records), exports=len(records),
                      spectrum_checks=2 * len(records), movement_covariance_errors=movement,
                      thresholds=config['thresholds'], summaries=summaries,
                      analysis_source_sha256=sha(Path(__file__)),
                      decision='Proceed to map pilot' if gate_pass else 'STOP map generation and localization training; generator fails position-only consistency gate')
    (args.folder / 'validation.json').write_text(json.dumps(validation, indent=2) + '\n')
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout='constrained')
    for route, color in [('xy', 'tab:blue'), ('yx', 'tab:orange')]:
        meta = metadata[f'{route}-run-1'][:17]
        axes[0].plot(meta['x_m'], meta['y_m'], '.-', label=route, color=color)
    axes[0].set(xlabel='UE x (m)', ylabel='UE y (m)', title='Two routes, same start and target', aspect='equal')
    axes[0].legend()
    for kind in ['cross_path_equal_time', 'revisit']:
        errors = sorted(r['covariance_relative_error'] for r in rows if r['kind'] == kind and r['feature'] == 'subarray32')
        axes[1].plot(errors, np.arange(1, len(errors) + 1) / len(errors), label=kind)
    axes[1].axvline(.01, color='black', linestyle='--', label='Gate threshold')
    axes[1].set(xlabel='Relative covariance discrepancy (32 antennas)', ylabel='Empirical fraction', title='Same-position consistency')
    axes[1].legend(fontsize=8)
    fig.savefig(args.folder / 'consistency.png', dpi=160)
    print(json.dumps(validation, indent=2))


if __name__ == '__main__':
    main()
