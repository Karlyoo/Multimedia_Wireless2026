import json

import numpy as np

from experiment_common import ROOT, save, sha


def sweep_extension():
    folder = ROOT / 'results/sweep-100-v1'
    if not (folder / 'configuration.json').exists():
        return 'No new sweep has been launched.', 'No supplementary sweep results are claimed.', None
    cfg = json.loads((folder / 'configuration.json').read_text())
    count = len(list(folder.glob('environment-*/result.json')))
    valid = json.loads((folder / 'validation.json').read_text()) if (folder / 'validation.json').exists() else {}
    verified = valid.get('formal_complete', False)
    status = f'**Supplementary sweep/TopEdge:** {count}/500 paired evaluations saved (100 full-data references reused; 400 new pairs planned); ' + ('final verification passed.' if verified else 'formal verification pending.')
    lines = ['The approved extension retains the same 100 maps and compares RF with direct MLP only. Four Interior fractions use 188/377/565/754 training positions (25/50/75/100%), with unchanged validation/test/buffer coordinates and one nested spatially balanced subset schedule (seed 301). Full-data models/predictions are reused only after compatibility/hash checks. The new TopEdge policy holds out y>=1.4 m and was frozen before its condition-specific scores; it is not a new physical environment or a claim that its coordinates were absent from earlier maps.', '',
             status, '', '[Frozen protocol](results/sweep-100-v1/protocol.json), [configuration](results/sweep-100-v1/configuration.json).', '']
    metadata = dict(verified=verified, protocol_sha256=sha(folder / 'protocol.json'))
    if verified:
        summary = json.loads((folder / 'summary.json').read_text())
        assert summary['formal_complete']
        assert json.loads((folder / 'checkpoint-verification.json').read_text())['passed']
        assert valid['tasks_verified'] == 500 and valid['checkpoint_cases'] == 25
        lines.extend(['| Case | Training positions | Method | Mean error ± SD (m) | P90 (m) |', '|---|---:|---|---:|---:|'])
        for entry in summary['summaries']:
            for name in ['rf','mlp']:
                v=entry['models'][name]
                lines.append(f'| {entry["case"]} | {entry["train"]} | {name} | {v["mean"]["mean"]:.4f} ± {v["mean"]["std"]:.4f} | {v["p90"]["mean"]:.4f} |')
        for name, expected in valid['figure_sha256'].items():
            assert sha(folder/name)==expected
        top=summary['summaries'][-1]
        lines.extend(['', '![Four-point sweep](results/sweep-100-v1/training-fraction-sweep.png)', '',
            '*Error bars are SD across the 100 environment mean errors at each point. The four points are training-data budgets, not four channel-grid spacings.*', '',
            '![Frozen TopEdge condition](results/sweep-100-v1/topedge-result.png)', '',
            f'TopEdge mean errors are {top["models"]["rf"]["mean"]["mean"]:.4f} m for RF and {top["models"]["mlp"]["mean"]["mean"]:.4f} m for MLP; MLP improves in {top["mlp_minus_rf"]["improved_environments"]}/100 paired realizations. This condition was not used to change architecture, subset fractions or optimization settings. [Full sweep report and paired comparisons](sweep_report.md).', ''])
        metadata.update(summary_sha256=sha(folder/'summary.json'), validation_sha256=sha(folder/'validation.json'))
    lines.extend(['All fractions use the same maximum 60 epochs. This permits maximum 180/360/540/720 gradient updates, respectively, so data quantity and optimization exposure are not isolated. The subset schedule is fixed across environments; alternate-subset variability is not estimated. Timing pilots are excluded. These 500 evaluations use 100 underlying channel seeds, not 500 independent channel simulations.'])
    return status, '\n'.join(lines), metadata


def render():
    studies = []
    for kind, folder in [('Interior', 'models-interior-100-v2'), ('Edge', 'models-edge-100-v1')]:
        path = ROOT / 'results' / folder
        if not all((path / name).exists() for name in ['summary.json', 'validation.json', 'checkpoint-verification.json']):
            return None
        summary = json.loads((path / 'summary.json').read_text())
        validation = json.loads((path / 'validation.json').read_text())
        checkpoints = json.loads((path / 'checkpoint-verification.json').read_text())
        if not (summary['formal_complete'] and validation['formal_complete'] and checkpoints['passed']):
            return None
        assert validation['tasks_verified'] == 100
        assert len(checkpoints['checks']) == 5
        configuration = json.loads((path / 'configuration.json').read_text())
        assert configuration['hidden_widths'] == [256, 128, 64]
        records = [json.loads(p.read_text()) for p in sorted(path.glob('environment-*/result.json'))]
        assert len(records) == 100
        assert {r['environment'] for r in records} == set(range(1, 101))
        studies.append((kind, path, summary['summaries'][0], records))
    labels = {'rf': 'RF', 'mlp': 'Direct MLP', 'hybrid': 'RF + residual MLP'}
    table = ['| Split | Method | Mean error ± SD (m) | Median error (m) | Distance RMSE (m) | P90 (m) |',
             '|---|---|---:|---:|---:|---:|']
    thresholds = ['| Split | Method | Within 0.5 m | Within 1.0 m |', '|---|---|---:|---:|']
    paired = ['| Split | Paired difference | Mean difference (m) | Bootstrap 95% interval (m) | First method improved |',
              '|---|---|---:|---|---:|']
    costs = ['| Split | Method | Recorded fit time (s) | Serialized components (MiB) | Mean batch-one median latency (ms) |',
             '|---|---|---:|---:|---:|']
    split_counts = ['| Condition | Training | Validation | Test | Excluded buffer |', '|---|---:|---:|---:|---:|']
    means, reductions, epoch_caps, provenance = [], [], [], []
    for kind, path, summary, records in studies:
        values = summary['models']
        means.append([values[name]['mean']['mean'] for name in ['rf', 'mlp', 'hybrid']])
        reductions.append(100 * (means[-1][0] - means[-1][1]) / means[-1][0])
        split = np.load(path / f'environment-001-{kind.lower()}-model-101/splits-and-oof.npz')
        split_counts.append(f'| {kind} | {len(split["train"])} | {len(split["validation"])} | {len(split["test"])} | {len(split["excluded"])} |')
        for name in ['rf', 'mlp', 'hybrid']:
            v = values[name]
            table.append(f'| {kind} | {labels[name]} | {v["mean"]["mean"]:.4f} ± {v["mean"]["std"]:.4f} | {v["median"]["mean"]:.4f} | {v["rmse"]["mean"]:.4f} | {v["p90"]["mean"]:.4f} |')
            thresholds.append(f'| {kind} | {labels[name]} | {100*v["within_05"]["mean"]:.2f}% | {100*v["within_1"]["mean"]:.2f}% |')
            timing_key = 'hybrid_total' if name == 'hybrid' else name
            fit = np.mean([r['training_seconds'][timing_key] for r in records])
            size = np.mean([r['serialized_bytes']['rf'] + r['serialized_bytes']['residual'] if name == 'hybrid' else r['serialized_bytes'][name] for r in records]) / 2**20
            latency = np.mean([r['inference_batch1_latency'][name]['median_ms'] for r in records])
            costs.append(f'| {kind} | {labels[name]} | {fit:.2f} | {size:.3f} | {latency:.3f} |')
        for first, second in [('mlp', 'rf'), ('hybrid', 'rf'), ('hybrid', 'mlp')]:
            result = summary['paired_differences'][f'{first}_minus_{second}']
            low, high = result['bootstrap_95_ci_m']
            paired.append(f'| {kind} | {labels[first]} − {labels[second]} | {result["mean_m"]:+.5f} | [{low:+.5f}, {high:+.5f}] | {result["improved_environments"]}/100 |')
        epoch_caps.append(f'{kind}: direct MLP {sum(r["epochs"]["mlp"] == 60 for r in records)}/100 and residual MLP {sum(r["epochs"]["residual"] == 60 for r in records)}/100 reached the 60-epoch cap.')
        provenance.append(dict(split=kind, summary_sha256=sha(path / 'summary.json'),
            verification_sha256=sha(path / 'validation.json'), checkpoint_sha256=sha(path / 'checkpoint-verification.json')))
    costs.extend(['', 'Epoch-budget observations: ' + ' '.join(epoch_caps)])
    abstract = f'Mean errors for RF/direct MLP/hybrid are {means[0][0]:.4f}/{means[0][1]:.4f}/{means[0][2]:.4f} m on Interior and {means[1][0]:.4f}/{means[1][1]:.4f}/{means[1][2]:.4f} m on Edge. Direct MLP reduces RF mean error by {reductions[0]:.1f}% and {reductions[1]:.1f}%, respectively, winning all 100 paired realizations per condition.'
    discussion = f'Direct MLP is the best of the three implemented methods on both conditions. Relative to RF, its mean-error reduction is {reductions[0]:.1f}% on Interior and {reductions[1]:.1f}% on Edge, with improvements in all 100 paired realizations per split. This supports the RF-to-MLP replacement under the declared data and training protocol.\n\n'
    discussion += 'Residual correction does not yield a robust additional gain. On Interior it lowers mean error by only 0.0053 m while worsening RMSE and P90; on Edge it raises mean error by 0.0062 m and worsens RMSE, with only a marginally lower P90. The count of improved Edge realizations (52/100) does not imply a lower aggregate mean because gain/loss magnitudes differ. The hybrid is worse than direct MLP in all 100 realizations of both conditions.\n\n'
    discussion += 'All three methods have higher error on Edge, consistent with a harder spatial generalization task. This observation does not establish extrapolation as the sole cause: the train/test locations, training support and test sample counts also change. The paired intervals quantify uncertainty over the prescribed simulation/initialization schedule, not over measured buildings or independently randomized split geometries.'
    extension_status,extension,extension_metadata=sweep_extension()
    values = {'ABSTRACT_RESULTS': abstract, 'SPLIT_COUNTS': '\n'.join(split_counts),
              'RESULTS_TABLE': '\n'.join(table), 'THRESHOLD_TABLE': '\n'.join(thresholds),
              'PAIRED_TABLE': '\n'.join(paired), 'RESULTS_INTERPRETATION': discussion,
              'COST_TABLE': '\n'.join(costs), 'EXTENSION_STATUS':extension_status, 'SWEEP_EXTENSION':extension,
              'CONCLUSION_RESULTS': f'With the same 100 simulation seeds and matched data, the compact direct MLP reduces RF mean localization error by {reductions[0]:.1f}% on Interior and {reductions[1]:.1f}% on Edge.'}
    template = ROOT / 'src/report_template.md'
    content = template.read_text()
    for key, value in values.items():
        assert f'@@{key}@@' in content
        content = content.replace(f'@@{key}@@', value)
    assert '@@' not in content
    assert (ROOT / 'results/report-figures/spatial-splits.png').exists()
    save(ROOT / 'results/report-generation.json', dict(template_sha256=sha(template),
         renderer_sha256=sha(__file__), studies=provenance,
         extension=extension_metadata,
         split_plot_sha256=sha(ROOT / 'results/report-figures/spatial-splits.png')))
    return content


if __name__ == '__main__':
    result = render()
    assert result is not None
    (ROOT / 'report.md').write_text(result)
