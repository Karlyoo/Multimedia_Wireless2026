import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import copy
import json
import os
from pathlib import Path
import platform
import shutil
import time

import joblib
import numpy as np
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold
from sklearn.neighbors import KDTree
from sklearn.preprocessing import StandardScaler
import torch
from torch import nn

from experiment_common import ROOT, save, sha


def partitions(positions, kind):
    fraction = (positions - [1.1, -.6]) / [4.2, 2.5]
    rng = np.random.default_rng(201)
    if kind == 'grouped':
        order = rng.permutation(len(positions))
        test = order[:len(order)//5]
        remaining = order[len(order)//5:]
        excluded = np.array([], dtype=int)
    else:
        if kind == 'interior':
            mask = (fraction[:, 0] >= .35) & (fraction[:, 0] <= .65) & (fraction[:, 1] >= .3) & (fraction[:, 1] <= .7)
        else:
            mask = fraction[:, 0] >= .8
        test = np.flatnonzero(mask)
        nearest = KDTree(positions[test]).query(positions, k=1)[0][:, 0]
        remaining = np.flatnonzero(~mask & (nearest > .100000001))
        excluded = np.flatnonzero(~mask & (nearest <= .100000001))
        remaining = rng.permutation(remaining)
    validation = remaining[:len(remaining)//5]
    train = remaining[len(remaining)//5:]
    assert not (set(train) & set(validation) or set(train) & set(test) or set(validation) & set(test))
    assert len(np.unique(positions, axis=0)) == len(positions)
    return train, validation, test, excluded


def network(hidden_widths=None):
    widths = [1024, *(hidden_widths or [256, 128, 64]), 2]
    layers = []
    for i, (a, b) in enumerate(zip(widths, widths[1:])):
        layers.append(nn.Linear(a, b))
        if i < len(widths) - 2:
            layers.append(nn.LeakyReLU(.01))
    return nn.Sequential(*layers)


def neural_fit(x, y, xv, yv, seed, epochs, progress_path, hidden_widths):
    torch.manual_seed(seed)
    model = network(hidden_widths)
    optimizer = torch.optim.Adam(model.parameters(), lr=.0002)
    scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=.8)
    xt, yt, xvt, yvt = [torch.as_tensor(a, dtype=torch.float32) for a in [x, y, xv, yv]]
    generator = torch.Generator().manual_seed(seed)
    best_loss, best_state, bad, history = float('inf'), None, 0, []
    begin = time.monotonic()
    for epoch in range(epochs):
        model.train()
        order = torch.randperm(len(xt), generator=generator)
        for batch in order.split(64):
            optimizer.zero_grad(set_to_none=True)
            loss = nn.functional.mse_loss(model(xt[batch]), yt[batch])
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.no_grad():
            val = float(nn.functional.mse_loss(model(xvt), yvt))
        history.append(dict(epoch=epoch + 1, validation_scaled_mse=val))
        if epoch % 5 == 0:
            save(progress_path, dict(epoch=epoch + 1, max_epochs=epochs, elapsed_seconds=time.monotonic() - begin))
        if val < best_loss - 1e-7:
            best_loss, best_state, bad = val, copy.deepcopy(model.state_dict()), 0
        else:
            bad += 1
        scheduler.step()
        if bad >= 15:
            break
    model.load_state_dict(best_state)
    model.eval()
    return model, history, time.monotonic() - begin


def metrics(prediction, truth):
    error = np.linalg.norm(prediction - truth, axis=1)
    return dict(mean=float(error.mean()), median=float(np.median(error)),
                rmse=float(np.sqrt(np.mean(error**2))), p90=float(np.quantile(error, .9)),
                within_05=float(np.mean(error <= .5)), within_1=float(np.mean(error <= 1)))


def execute(task):
    folder, maps, environment, kind, model_seed, epochs, hidden_widths, reuse_from = task
    torch.set_num_threads(1)
    if torch.get_num_interop_threads() != 1:
        torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    begin = time.monotonic()
    target = folder / f'environment-{environment:03d}-{kind}-model-{model_seed}'
    target.mkdir(exist_ok=False)
    data_path = maps / f'environment-{environment:03d}.npz'
    data = np.load(data_path)
    x, positions = data['features'], data['positions']
    train, val, test, excluded = partitions(positions, kind)
    assert min(len(train), len(val), len(test)) > 0
    scaler = StandardScaler().fit(x[train])
    xx = scaler.transform(x).astype(np.float32)
    center, scale = positions[train].mean(axis=0), positions[train].std(axis=0)
    forest = lambda: RandomForestRegressor(n_estimators=100, max_depth=12, min_samples_split=20,
                                          random_state=model_seed, n_jobs=1)
    tile = np.floor((positions[train] - [1.1, -.6]) / [1.05, .625]).astype(int)
    groups = tile[:, 0] * 10 + tile[:, 1]
    cached = reuse_from / target.name if reuse_from else None
    reused = bool(cached and (cached / 'result.json').exists())
    if reused:
        previous = json.loads((cached / 'result.json').read_text())
        assert previous['feature_sha256'] == sha(data_path) and previous['model_seed'] == model_seed
        for name in ['rf-and-preprocessing.joblib', 'splits-and-oof.npz', 'predictions.npz']:
            assert sha(cached / name) == previous['artifact_sha256'][name]
        old_split = np.load(cached / 'splits-and-oof.npz')
        for name, expected in [('train', train), ('validation', val), ('test', test), ('excluded', excluded), ('oof_groups', groups)]:
            assert np.array_equal(old_split[name], expected)
        artifact = joblib.load(cached / 'rf-and-preprocessing.joblib')
        rf = artifact['forest']
        parameters = rf.get_params()
        assert parameters['n_estimators'] == 100 and parameters['max_depth'] == 12
        assert parameters['min_samples_split'] == 20 and parameters['max_features'] == 1.0
        assert parameters['random_state'] == model_seed
        assert np.array_equal(artifact['scaler'].mean_, scaler.mean_)
        assert np.array_equal(artifact['scaler'].scale_, scaler.scale_)
        assert np.array_equal(artifact['center'], center) and np.array_equal(artifact['scale'], scale)
        oof, fold_id = old_split['oof_prediction'], old_split['oof_fold']
        rf_seconds, oof_seconds = previous['training_seconds']['rf'], previous['training_seconds']['oof_forests']
    else:
        start = time.monotonic()
        rf = forest().fit(xx[train], positions[train])
        rf_seconds = time.monotonic() - start
        save(target / 'progress.json', dict(stage='spatial_oof_forests', elapsed_seconds=time.monotonic() - begin))
        oof, fold_id = np.empty((len(train), 2)), np.full(len(train), -1)
        oof_start = time.monotonic()
        for fold, (fit, held) in enumerate(GroupKFold(3).split(xx[train], positions[train], groups)):
            assert not set(groups[fit]) & set(groups[held])
            fold_scaler = StandardScaler().fit(x[train[fit]])
            fold_rf = forest().fit(fold_scaler.transform(x[train[fit]]), positions[train[fit]])
            oof[held] = fold_rf.predict(fold_scaler.transform(x[train[held]]))
            fold_id[held] = fold
        oof_seconds = time.monotonic() - oof_start
    assert np.all(fold_id >= 0)
    assert np.isfinite(oof).all()
    rf_val, rf_test = rf.predict(xx[val]), rf.predict(xx[test])
    if reused:
        assert np.array_equal(rf_test, np.load(cached / 'predictions.npz')['rf'])
    save(target / 'progress.json', dict(stage='direct_mlp', elapsed_seconds=time.monotonic() - begin))
    direct, direct_history, direct_seconds = neural_fit(xx[train], (positions[train] - center) / scale,
                        xx[val], (positions[val] - center) / scale, model_seed, epochs, target / 'direct-progress.json', hidden_widths)
    save(target / 'progress.json', dict(stage='residual_mlp', elapsed_seconds=time.monotonic() - begin))
    residual, residual_history, residual_seconds = neural_fit(xx[train], (positions[train] - oof) / scale,
                        xx[val], (positions[val] - rf_val) / scale, model_seed, epochs, target / 'residual-progress.json', hidden_widths)
    with torch.inference_mode():
        tx = torch.as_tensor(xx[test])
        direct_prediction = direct(tx).numpy() * scale + center
        hybrid_prediction = rf_test + residual(tx).numpy() * scale
    predictions = dict(rf=rf_test, mlp=direct_prediction, hybrid=hybrid_prediction)
    assert all(np.isfinite(p).all() for p in predictions.values())
    np.savez_compressed(target / 'predictions.npz', test_indices=test, truth=positions[test], **predictions)
    np.savez_compressed(target / 'splits-and-oof.npz', train=train, validation=val, test=test,
                        excluded=excluded, oof_prediction=oof, oof_fold=fold_id, oof_groups=groups,
                        target_center=center, target_scale=scale,
                        nearest_training_distance=KDTree(positions[train]).query(positions[test])[0][:, 0])
    joblib.dump(dict(forest=rf, scaler=scaler, center=center, scale=scale), target / 'rf-and-preprocessing.joblib')
    torch.save(direct.state_dict(), target / 'direct.pt')
    torch.save(residual.state_dict(), target / 'residual.pt')
    latency = {}
    single = torch.as_tensor(xx[test[:1]])
    for name, predict in [('rf', lambda: rf.predict(xx[test[:1]])),
                          ('mlp', lambda: direct(single)),
                          ('hybrid', lambda: (rf.predict(xx[test[:1]]), residual(single)))]:
        with torch.inference_mode():
            for _ in range(10):
                predict()
            samples = []
            for _ in range(50):
                clock = time.perf_counter()
                predict()
                samples.append((time.perf_counter() - clock) * 1e3)
        latency[name] = dict(median_ms=float(np.median(samples)), p95_ms=float(np.quantile(samples, .95)))
    result = dict(environment=environment, split=kind, model_seed=model_seed,
                  hidden_widths=hidden_widths, parameter_count=sum(p.numel() for p in direct.parameters()),
                  reused_forests_from=str(cached) if reused else None,
                  forest_seconds_computed_this_run=0 if reused else rf_seconds + oof_seconds,
                  feature_sha256=sha(data_path), counts=dict(train=len(train), validation=len(val), test=len(test), excluded=len(excluded)),
                  metrics={name: metrics(p, positions[test]) for name, p in predictions.items()},
                  training_seconds=dict(rf=rf_seconds, oof_forests=oof_seconds, mlp=direct_seconds,
                                        residual=residual_seconds, hybrid_total=rf_seconds + oof_seconds + residual_seconds),
                  epochs=dict(mlp=len(direct_history), residual=len(residual_history)),
                  train_history=dict(mlp=direct_history, residual=residual_history),
                  serialized_bytes=dict(rf=(target / 'rf-and-preprocessing.joblib').stat().st_size,
                      mlp=(target / 'direct.pt').stat().st_size, residual=(target / 'residual.pt').stat().st_size),
                  inference_batch1_latency=latency, total_seconds=time.monotonic() - begin)
    result['artifact_sha256'] = {path.name: sha(path) for path in target.iterdir() if path.is_file()}
    save(target / 'result.json', result)
    save(target / 'progress.json', dict(stage='complete', elapsed_seconds=time.monotonic() - begin))
    return {k: result[k] for k in ['environment', 'split', 'model_seed', 'metrics', 'training_seconds', 'epochs', 'total_seconds']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--maps', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--limit', type=int, default=100)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--epochs', type=int, default=100)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--architecture', choices=['compact', 'paper-width'], default='compact')
    parser.add_argument('--reuse-forests-from')
    parser.add_argument('--reuse-completed-from')
    parser.add_argument('--splits', nargs='+', choices=['grouped', 'interior', 'edge'], default=['interior'])
    args = parser.parse_args()
    maps, folder = ROOT / 'results' / args.maps, ROOT / 'results' / args.output
    folder.mkdir(parents=True, exist_ok=False)
    map_config = json.loads((maps / 'configuration.json').read_text())
    assert args.limit <= len(map_config['seeds'])
    if not args.pilot:
        assert json.loads((maps / 'validation.json').read_text())['formal_requirement_met']
    kinds = ['grouped'] if args.pilot else args.splits
    assert len(kinds) == len(set(kinds))
    hidden_widths = [256, 128, 64] if args.architecture == 'compact' else [1024, 1024, 1024, 1024, 512, 128, 32]
    reuse_from = ROOT / 'results' / args.reuse_forests_from if args.reuse_forests_from else None
    if reuse_from:
        old_config = json.loads((reuse_from / 'configuration.json').read_text())
        assert old_config['map_configuration_sha256'] == sha(maps / 'configuration.json')
        assert old_config['split_seed'] == 201 and old_config['spatial_buffer_m'] == .1
    tasks = [(folder, maps, e, kind, 101 + (e - 1) % 5, args.epochs, hidden_widths, reuse_from)
             for e in range(1, args.limit + 1) for kind in kinds]
    config = dict(maps=str(maps), map_configuration_sha256=sha(maps / 'configuration.json'),
                  environments=args.limit, splits=kinds, model_seeds=[101, 102, 103, 104, 105],
                  assignment='cycle model seed by environment, shared between methods; not independent training-only variance estimation',
                  max_epochs=args.epochs, early_stopping_patience=15, batch_size=64, learning_rate=.0002,
                  decay=dict(every_epochs=10, factor=.8), torch_threads_per_worker=1,
                  forest=dict(trees=100, max_depth=12, min_samples_split=20),
                  oof='GroupKFold(3) on training-only 1.05 by 0.625 m spatial tiles, fold-local preprocessing',
                  feature_scaling='train-only StandardScaler; no PCA', activation='LeakyReLU(.01)',
                  architecture=args.architecture, hidden_widths=hidden_widths, output=2, loss='MSE',
                  parameter_count=sum((a + 1) * b for a, b in zip([1024, *hidden_widths], [*hidden_widths, 2])),
                  reuse_forests_from=str(reuse_from) if reuse_from else None,
                  split_seed=201, spatial_buffer_m=.1, pilot=args.pilot,
                  source_sha256=sha(__file__), python=platform.python_version(), numpy=np.__version__,
                  torch=torch.__version__, sklearn=sklearn.__version__, cpu=platform.processor(),
                  cpu_count=os.cpu_count(), workers=args.workers,
                  latency_note='Feature preprocessing and radio pipeline excluded; concurrent CPU load may affect timings')
    save(folder / 'configuration.json', config)
    (folder / 'training-source.py').write_bytes(Path(__file__).read_bytes())
    completed = []
    if args.reuse_completed_from:
        origin = ROOT / 'results' / args.reuse_completed_from
        old_config = json.loads((origin / 'configuration.json').read_text())
        for key in ['map_configuration_sha256', 'hidden_widths', 'max_epochs', 'split_seed', 'spatial_buffer_m',
                    'forest', 'learning_rate', 'batch_size', 'early_stopping_patience', 'decay', 'loss', 'oof']:
            assert old_config[key] == config[key], key
        remaining, imported = [], []
        for task in tasks:
            _, _, environment, kind, model_seed, *_ = task
            source = origin / f'environment-{environment:03d}-{kind}-model-{model_seed}'
            if not (source / 'result.json').exists():
                remaining.append(task)
                continue
            result = json.loads((source / 'result.json').read_text())
            assert result['hidden_widths'] == hidden_widths and result['model_seed'] == model_seed
            assert result['environment'] == environment and result['split'] == kind
            data_path = maps / f'environment-{environment:03d}.npz'
            assert result['feature_sha256'] == sha(data_path)
            for name, expected in result['artifact_sha256'].items():
                if name != 'progress.json':
                    assert sha(source / name) == expected, name
            old_split = np.load(source / 'splits-and-oof.npz')
            for key, expected in zip(['train', 'validation', 'test', 'excluded'], partitions(np.load(data_path)['positions'], kind)):
                assert np.array_equal(old_split[key], expected)
            destination = folder / source.name
            shutil.copytree(source, destination)
            result['reused_completed_task_from'] = str(source)
            result['original_result_sha256'] = sha(source / 'result.json')
            save(destination / 'result.json', result)
            completed.append({key: result[key] for key in ['environment', 'split', 'model_seed', 'metrics', 'training_seconds', 'epochs', 'total_seconds']})
            imported.append(dict(environment=environment, split=kind, source=str(source), original_result_sha256=result['original_result_sha256']))
        tasks = remaining
        save(folder / 'imported-tasks.json', dict(origin_configuration_sha256=sha(origin / 'configuration.json'), tasks=imported))
        save(folder / 'completed.json', completed)
        print(f'Reused {len(imported)} validated completed tasks; {len(tasks)} tasks require training', flush=True)
    total_tasks = args.limit * len(kinds)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(execute, task) for task in tasks]
        for future in as_completed(futures):
            result = future.result()
            completed.append(result)
            save(folder / 'completed.json', completed)
            print(f'Training completed {len(completed)}/{total_tasks} {result["environment"]} {result["split"]} seconds={result["total_seconds"]:.2f}', flush=True)


if __name__ == '__main__':
    main()
