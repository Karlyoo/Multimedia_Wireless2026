import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

from experiment_common import ROOT, save


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--folder', default='models-interior-100-v2')
    args = parser.parse_args()
    folder = ROOT / 'results' / args.folder
    configuration = json.loads((folder / 'configuration.json').read_text())
    total_tasks = configuration['environments'] * len(configuration['splits'])
    started = time.monotonic()
    previous = -1
    while True:
        completed = 0
        for path in folder.glob('environment-*/result.json'):
            try:
                result = json.loads(path.read_text())
                if 'artifact_sha256' in result:
                    completed += 1
            except json.JSONDecodeError:
                continue
        if completed != previous:
            save(folder / 'study-status.json', dict(stage='training', completed_tasks=completed, total_tasks=total_tasks))
            subprocess.run([sys.executable, str(ROOT / 'src/write-report.py'), '--folder', args.folder], check=True)
            print(f'Completed {completed}/{total_tasks} paired tasks', flush=True)
            previous = completed
        if completed == total_tasks:
            break
        if time.monotonic() - started > 12 * 3600:
            save(folder / 'study-status.json', dict(stage='timed_out', completed_tasks=completed, total_tasks=total_tasks))
            raise TimeoutError('Training did not complete within monitor budget; preserve partial evidence')
        time.sleep(30)
    for name in ['analyze-results.py', 'verify-checkpoints.py', 'write-report.py']:
        save(folder / 'study-status.json', dict(stage=name, completed_tasks=completed, total_tasks=total_tasks))
        with (folder / (name + '.log')).open('w') as log:
            result = subprocess.run([sys.executable, str(ROOT / 'src' / name), '--folder', args.folder], stdout=log, stderr=subprocess.STDOUT)
        if result.returncode:
            save(folder / 'study-status.json', dict(stage='verification_failed', script=name, returncode=result.returncode))
            raise RuntimeError(f'Failed {name}; see log')
    save(folder / 'study-status.json', dict(stage='complete', completed_tasks=completed, total_tasks=total_tasks))
    print('Formal study and verification complete; Final/report.md refreshed', flush=True)


if __name__ == '__main__':
    main()
