import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    records = json.loads((args.folder / 'executions.json').read_text())
    results = []
    for record in records:
        assert record['returncode'] == 0
        name = record['name']
        for ext, expected in record['sha256'].items():
            assert hashlib.sha256((args.folder / (name + ext)).read_bytes()).hexdigest() == expected
        raw = np.fromfile(args.folder / (name + '.bin'), dtype=np.float64).reshape(33, 100, 100, 2)
        meta = np.genfromtxt(args.folder / (name + '.csv'), delimiter=',', names=True)
        assert np.all(meta['x_m'] == 1.1) and np.all(meta['y_m'] == -.6)
        assert np.array_equal(meta['time_s'], np.arange(33))
        assert np.isfinite(raw).all() and (np.sum(raw**2, axis=(1, 2, 3)) > 0).all()
        assert (meta['spectrum_error'][[0, -1]] >= 0).all()
        assert (meta['spectrum_error'][[0, -1]] < 1e-9).all()
        difference = float(np.max(np.abs(raw - raw[0])))
        results.append(dict(name=name, max_component_difference=difference,
                            all_snapshots_identical=bool((raw == raw[0]).all())))
    repeat_pass = records[0]['sha256'] == records[-1]['sha256']
    unique_runs = len({r['sha256']['.bin'] for r in records if not r['repeat']})
    result = dict(exports=len(records), observations=33 * len(records), spectrum_checks=2 * len(records),
                  hash_checks_pass=True, repeat_pass=repeat_pass, distinct_channel_runs=unique_runs,
                  stationary_pass=repeat_pass and unique_runs == 3 and all(r['all_snapshots_identical'] for r in results),
                  results=results)
    (args.folder / 'validation.json').write_text(json.dumps(result, indent=2) + '\n')
    assert result['stationary_pass']
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
