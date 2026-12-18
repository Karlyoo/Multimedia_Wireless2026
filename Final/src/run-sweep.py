import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
import json
import platform
import shutil
import time
import traceback

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import torch

from experiment_common import ROOT, sha
from sweep_common import CASES, MAPS, MODEL, MODEL_SOURCE, REFERENCE, load_channel_data, protocol, save


def splits_file(target, spec):
    np.savez_compressed(target / 'splits.npz', **{key: np.asarray(spec[key], dtype=int)
        for key in ['train', 'validation', 'test', 'excluded', 'unused_training_pool']})


def fit_task(task):
    folder, environment, name, epochs = task
    begin = time.monotonic()
    torch.set_num_threads(1)
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    target = folder / f'environment-{environment:03d}-{name}'
    target.mkdir(exist_ok=False)
    spec = json.loads((folder / 'protocol.json').read_text())['cases'][name]
    train, val, test = [np.array(spec[key], dtype=int) for key in ['train', 'validation', 'test']]
    x, positions, data_path = load_channel_data(environment)
    model_seed = 101 + (environment - 1) % 5
    scaler = StandardScaler().fit(x[train])
    xx = scaler.transform(x).astype(np.float32)
    center, scale = positions[train].mean(axis=0), positions[train].std(axis=0)
    assert (scale > 0).all()
    save(target / 'progress.json', dict(stage='rf', seconds=0))
    clock = time.monotonic()
    forest = RandomForestRegressor(n_estimators=100, max_depth=12, min_samples_split=20,
                                    max_features=1.0, random_state=model_seed, n_jobs=1)
    forest.fit(xx[train], positions[train])
    rf_seconds = time.monotonic() - clock
    save(target / 'progress.json', dict(stage='mlp', seconds=time.monotonic() - begin))
    net, history, mlp_seconds = MODEL['neural_fit'](xx[train], (positions[train] - center) / scale,
        xx[val], (positions[val] - center) / scale, model_seed, epochs,
        target / 'neural-progress.json', [256, 128, 64])
    rf = forest.predict(xx[test])
    with torch.inference_mode():
        mlp = net(torch.as_tensor(xx[test])).numpy() * scale + center
    assert np.isfinite(rf).all() and np.isfinite(mlp).all()
    np.savez_compressed(target / 'predictions.npz', test_indices=test, truth=positions[test], rf=rf, mlp=mlp)
    splits_file(target, spec)
    joblib.dump(dict(forest=forest, scaler=scaler, center=center, scale=scale), target / 'rf-and-preprocessing.joblib')
    torch.save(net.state_dict(), target / 'direct.pt')
    record = dict(environment=environment, case=name, model_seed=model_seed, feature_sha256=sha(data_path),
        reused=False, seconds=time.monotonic() - begin, epochs=len(history), history=history,
        training_seconds=dict(rf=rf_seconds, mlp=mlp_seconds),
        metrics=dict(rf=MODEL['metrics'](rf, positions[test]), mlp=MODEL['metrics'](mlp, positions[test])))
    record['hashes'] = {key: sha(target / key) for key in ['predictions.npz', 'splits.npz', 'rf-and-preprocessing.joblib', 'direct.pt']}
    save(target / 'result.json', record)
    save(target / 'progress.json', dict(stage='complete', seconds=record['seconds']))
    return {key: record[key] for key in ['environment', 'case', 'reused', 'seconds']}


def import_reference(folder, plan, environment):
    name = 'interior-100'
    model_seed = 101 + (environment - 1) % 5
    origin = REFERENCE / f'environment-{environment:03d}-interior-model-{model_seed}'
    previous = json.loads((origin / 'result.json').read_text())
    x, positions, path = load_channel_data(environment)
    assert previous['feature_sha256'] == sha(path)
    assert previous['model_seed'] == model_seed and previous['parameter_count'] == 303682
    for key in ['predictions.npz', 'splits-and-oof.npz', 'rf-and-preprocessing.joblib', 'direct.pt']:
        assert sha(origin / key) == previous['artifact_sha256'][key]
    old_split = np.load(origin / 'splits-and-oof.npz')
    spec = plan['cases'][name]
    for key in ['train', 'validation', 'test', 'excluded']:
        assert np.array_equal(old_split[key], spec[key])
    artifact = joblib.load(origin / 'rf-and-preprocessing.joblib')
    params = artifact['forest'].get_params()
    assert params['n_estimators'] == 100 and params['max_depth'] == 12 and params['min_samples_split'] == 20
    assert params['max_features'] == 1.0 and params['random_state'] == model_seed
    scaler = StandardScaler().fit(x[spec['train']])
    assert np.array_equal(scaler.mean_, artifact['scaler'].mean_)
    assert np.array_equal(scaler.scale_, artifact['scaler'].scale_)
    assert np.array_equal(artifact['center'], positions[spec['train']].mean(axis=0))
    assert np.array_equal(artifact['scale'], positions[spec['train']].std(axis=0))
    target = folder / f'environment-{environment:03d}-{name}'
    target.mkdir(exist_ok=False)
    for key in ['rf-and-preprocessing.joblib', 'direct.pt']:
        shutil.copyfile(origin / key, target / key)
    pred = np.load(origin / 'predictions.npz')
    np.savez_compressed(target / 'predictions.npz', **{key: pred[key] for key in ['test_indices', 'truth', 'rf', 'mlp']})
    splits_file(target, spec)
    record = dict(environment=environment, case=name, model_seed=model_seed, feature_sha256=sha(path),
        reused=True, seconds=0, origin=str(origin), origin_result_sha256=sha(origin / 'result.json'),
        epochs=previous['epochs']['mlp'], history=previous['train_history']['mlp'],
        training_seconds={key: previous['training_seconds'][key] for key in ['rf', 'mlp']},
        metrics={key: previous['metrics'][key] for key in ['rf', 'mlp']})
    record['hashes'] = {key: sha(target / key) for key in ['predictions.npz', 'splits.npz', 'rf-and-preprocessing.joblib', 'direct.pt']}
    save(target / 'result.json', record)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    torch.set_num_threads(1)
    folder = ROOT / 'results' / args.output
    folder.mkdir(exist_ok=False)
    plan = protocol()
    save(folder / 'protocol.json', plan)
    seeds = json.loads((MAPS / 'configuration.json').read_text())['seeds']
    reference_config = json.loads((REFERENCE / 'configuration.json').read_text())
    assert reference_config['hidden_widths'] == [256, 128, 64] and reference_config['max_epochs'] == 60
    epochs = 10 if args.pilot else 60
    cases = [CASES[0], CASES[-1]] if args.pilot else CASES
    environments = [1] if args.pilot else list(range(1, 101))
    configuration = dict(cases=cases, environments=environments, simulation_seeds=seeds, pilot=args.pilot,
        expected_tasks=len(cases) * len(environments), workers=args.workers, max_epochs=epochs,
        models=['rf', 'mlp'], hidden_widths=[256, 128, 64], parameter_count=303682,
        fixed_settings='Identical to completed Interior RF/direct MLP; no OOF forests or residual model',
        protocol_sha256=sha(folder / 'protocol.json'), source_sha256=sha(__file__),
        common_source_sha256=sha(ROOT / 'src/sweep_common.py'), model_source_sha256=sha(MODEL_SOURCE),
        map_config_sha256=sha(MAPS / 'configuration.json'), reference_config_sha256=sha(REFERENCE / 'configuration.json'),
        preregistered_spec_sha256=sha(ROOT / 'PRD.md'), python=platform.python_version(), numpy=np.__version__,
        torch=torch.__version__, run=1, channel_stream_start=1,
        frozen_at_taipei=datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds'),
        forest=dict(n_estimators=100,max_depth=12,min_samples_split=20,max_features=1.0),
        neural=dict(optimizer='Adam',learning_rate=.0002,batch_size=64,decay_factor=.8,decay_every_epochs=10,
                    patience=15,activation='LeakyReLU(0.01)',loss='MSE on train-standardized coordinates'),
        new_condition='TopEdge holdout frozen before computing condition-specific scores')
    save(folder / 'configuration.json', configuration)
    shutil.copyfile(ROOT / 'PRD.md',folder / 'preregistered-spec.md')
    for source in [__file__, ROOT / 'src/sweep_common.py', MODEL_SOURCE]:
        shutil.copyfile(source, folder / ('source-' + str(source).split('/')[-1]))
    if not args.pilot:
        for environment in environments:
            import_reference(folder, plan, environment)
        print('Imported 100 verified full-data RF/MLP reference pairs', flush=True)
    tasks = [(folder, environment, name, epochs) for environment in environments for name in cases
             if args.pilot or name != 'interior-100']
    done = 0 if args.pilot else 100
    save(folder / 'driver-status.json', dict(stage='training', completed=done, total=configuration['expected_tasks']))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(fit_task, task) for task in tasks]
        try:
            for future in as_completed(futures):
                result = future.result()
                done += 1
                save(folder / 'driver-status.json', dict(stage='training', completed=done, total=configuration['expected_tasks']))
                print(f'Completed {done}/{configuration["expected_tasks"]}: {result["case"]} env={result["environment"]} seconds={result["seconds"]:.2f}', flush=True)
        except Exception:
            save(folder / 'driver-status.json', dict(stage='failed', completed=done, traceback=traceback.format_exc()))
            for future in futures:
                future.cancel()
            raise
    save(folder / 'driver-status.json', dict(stage='training_complete', completed=done, total=configuration['expected_tasks']))


if __name__ == '__main__':
    main()
