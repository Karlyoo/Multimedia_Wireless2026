import argparse
import hashlib
import json
import platform
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ns3', type=Path, default=Path('/home/karl/projects/ns-3.48-nr'))
    parser.add_argument('--output', type=Path, default=ROOT / 'results/consistency-v1')
    parser.add_argument('--stationary', action='store_true')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    source = ROOT / 'src/consistency-pilot.cc'
    executable = Path(tempfile.mkdtemp(prefix='final-consistency-')) / 'consistency-pilot'
    command = ['/usr/bin/g++-12', '-B/usr/bin/', '-std=c++23', '-O2',
               '-DNS3_ASSERT_ENABLE', '-DNS3_LOG_ENABLE', f'-I{args.ns3}/build/include',
               '-I/usr/include/eigen3', str(source), f'-L{args.ns3}/build/lib',
               f'-Wl,-rpath,{args.ns3}/build/lib', '-Wl,-rpath-link,/usr/lib/x86_64-linux-gnu',
               *[f'-lns3.48-{m}-default' for m in ['spectrum', 'propagation', 'mobility', 'network', 'antenna', 'core']],
               '-o', str(executable)]
    revision = lambda path: subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'], text=True).strip()
    status = lambda path: subprocess.check_output(['git', '-C', str(path), 'status', '--short'], text=True)
    ns_source = args.ns3 / 'src/spectrum/model/three-gpp-channel-model.cc'
    config = dict(seed=20261109, runs=[1, 2, 3], stream_start=1,
                  routes=['stationary'] if args.stationary else ['xy', 'yx'], snapshots_per_route=33, time_step_s=1,
                  spatial_step_m=.05, update_period_s=.001, paused_velocity_m_s=[0, 0, 0],
                  start_m=[1.1, -.6, 1.73], target_m=[1.5, -.2, 1.73], bs_m=[0, 0, 2.5],
                  carrier_hz=3.7e9, tones=100, tone_spacing_hz=180000, bs_array=[4, 25],
                  scenario='InH-OfficeMixed', condition='LOS',
                  binary_format='native-endian float64 pairs real,imag; snapshot,antenna,tone order',
                  byteorder=sys.byteorder, thresholds=dict(covariance_relative_error_max=.01, similarity_min=.99),
                  source_sha256=sha(source), runner_sha256=sha(Path(__file__)),
                  specification_sha256=sha(ROOT / 'PRD.md'), compile_command=command,
                  repo_revision=revision(ROOT), repo_dirty=status(ROOT),
                  ns3_revision=revision(args.ns3), ns3_dirty=status(args.ns3),
                  ns3_channel_source_sha256=sha(ns_source),
                  python=platform.python_version(), numpy=np.__version__,
                  compiler=subprocess.check_output(['/usr/bin/g++-12', '--version'], text=True).splitlines()[0])
    for name in ['spectrum', 'propagation', 'mobility', 'network', 'antenna', 'core']:
        library = args.ns3 / f'build/lib/libns3.48-{name}-default.so'
        config.setdefault('library_sha256', {})[name] = sha(library.resolve())
    (args.output / 'configuration.json').write_text(json.dumps(config, indent=2) + '\n')
    with (args.output / 'compile.log').open('w') as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    records = []
    tasks = [(route, run, False) for run in config['runs'] for route in config['routes']]
    tasks.append((config['routes'][0], 1, True))
    for route, run, repeat in tasks:
        name = f'{route}-run-{run}' + ('-repeat' if repeat else '')
        prefix = args.output / name
        command = [str(executable), f'--route={route}', f'--run={run}', f'--output={prefix}']
        begin = time.monotonic()
        with prefix.with_suffix('.log').open('w') as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
        record = dict(name=name, route=route, run=run, repeat=repeat, command=command,
                      returncode=result.returncode, wall_seconds=time.monotonic() - begin)
        if result.returncode == 0:
            record['sha256'] = {ext: sha(prefix.with_suffix(ext)) for ext in ['.bin', '.csv']}
        records.append(record)
        (args.output / 'executions.json').write_text(json.dumps(records, indent=2) + '\n')
        print(json.dumps(record), flush=True)
        if result.returncode:
            raise RuntimeError(f'Export failed: {name}; see log')
    if not args.stationary:
        subprocess.run([sys.executable, str(ROOT / 'src/analyze-consistency.py'), str(args.output)], check=True)


if __name__ == '__main__':
    main()
