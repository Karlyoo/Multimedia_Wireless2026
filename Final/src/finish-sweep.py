import argparse
from datetime import datetime, timedelta, timezone
import json
import subprocess
import sys
import time

from experiment_common import ROOT
from sweep_common import save


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--folder',default='sweep-100-v1')
    args=parser.parse_args()
    folder=ROOT/'results'/args.folder
    cfg=json.loads((folder/'configuration.json').read_text())
    assert not cfg['pilot']
    total=cfg['expected_tasks']
    start=time.monotonic(); previous=-1
    while True:
        paths=list(folder.glob('environment-*/result.json'))
        count=len(paths)
        if count!=previous:
            by_case={name:len(list(folder.glob(f'environment-*-{name}/result.json'))) for name in cfg['cases']}
            save(folder/'study-status.json',dict(stage='training',completed=count,total=total,by_case=by_case,
                 reused_full_data=by_case.get('interior-100',0),new_pairs_completed=count-by_case.get('interior-100',0)))
            subprocess.run([sys.executable,str(ROOT/'src/write-report.py'),'--folder','models-interior-100-v2'],check=True)
            print(f'Progress {count}/{total}: {by_case}',flush=True)
            previous=count
        driver=folder/'driver-status.json'
        if driver.exists() and json.loads(driver.read_text())['stage']=='failed':
            save(folder/'study-status.json',dict(stage='training_failed',completed=count,total=total))
            raise RuntimeError('Training failed; see driver-status.json')
        if count==total: break
        if time.monotonic()-start>12*3600: raise TimeoutError('Monitor budget expired')
        time.sleep(30)
    for name,argv in [('analyze-sweep.py',['--folder',args.folder]),
                      ('write-report.py',['--folder','models-interior-100-v2']),
                      ('validate-report.py',[])]:
        save(folder/'study-status.json',dict(stage=name,completed=total,total=total))
        with (folder/(name+'.log')).open('w') as log:
            result=subprocess.run([sys.executable,str(ROOT/'src'/name),*argv],stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:
            save(folder/'study-status.json',dict(stage='verification_failed',script=name,returncode=result.returncode))
            raise RuntimeError(f'Failed {name}; see log')
    save(folder/'study-status.json',dict(stage='complete',completed=total,total=total))
    memory=ROOT.parent/'MEMORY.md'
    marker=f'[formal-{args.folder} complete]'
    if marker not in memory.read_text():
        with memory.open('a') as handle:
            handle.write(f'\n- {marker} Completed at {datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")}: four Interior training fractions and frozen TopEdge, 100 seeds each, 500 paired RF/MLP evaluations (100 reused plus 400 new). All metric/hash/nested-subset/full-data-reuse checks and 25 checkpoint cases passed. Final/sweep_report.md and main report refreshed and validated. No commit/push.\n')
    print('Sweep and TopEdge complete, verified and reported',flush=True)


if __name__=='__main__': main()
