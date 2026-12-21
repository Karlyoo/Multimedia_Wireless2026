import json
import re
from pathlib import Path
from urllib.parse import unquote

from experiment_common import ROOT, save, sha


def main():
    path = ROOT / 'report.md'
    text = path.read_text()
    assert '@@' not in text
    assert len(re.findall(r'^## [1-9]\. ', text, re.M)) == 9
    for phrase in ['## Abstract', 'A3', 'A4', '100 distinct', '303,682',
                   '0.600 m', 'KNN was not included', 'channel grid fixed at 0.1 m',
                   'not verified fixed-scatterer', 'finite training budget']:
        assert phrase in text, phrase
    links = re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', text)
    local = [unquote(link.split('#')[0]) for link in links if not link.startswith(('http://', 'https://', '#'))]
    for link in local:
        assert (ROOT / link).exists(), link
    citations = re.findall(r'\[(\d+)\]', text.split('## References')[0])
    assert list(dict.fromkeys(citations)) == ['1', '2', '3']
    for phrase in ['Primary claim:', 'Opened-paper gap', 'Student and AI contributions',
                   'Responses to the two assigned reviewers', 'Reviewer 1', 'Reviewer 2',
                   '25/50/75/100%', 'not a causal decomposition']:
        assert phrase in text, phrase
    sheet = json.loads((ROOT / 'results/claim-sheet-generation.json').read_text())
    assert sheet['passed'] and sheet['pages'] == 1
    assert sheet['fields'] == ['CLAIM', 'PROBLEM', 'METRIC', 'BASELINE', 'CHANGE', 'EVIDENCE', 'LIMIT', 'AI USE']
    version = json.loads((ROOT / 'config/submission-version.json').read_text())
    assert sheet['final_experiment_commit'] == version['experiment_commit']
    assert version['experiment_commit'][:7] in text
    assert version['final_presentation']['path'] in text
    assert not re.search(r'Final sources are uncommitted|publication is not completed|final experiment commit hash remains pending', text)
    assert 'UNCOMMITTED' not in (ROOT / 'claim_sheet.md').read_text()
    for name, expected in sheet['sha256'].items():
        assert sha(ROOT / name) == expected, name
    section = text.split('## 6. Results vs. Baseline')[1].split('### 6.1')[0]
    rows = []
    for line in section.splitlines():
        values = [value.strip() for value in line.strip('|').split('|')]
        if len(values) == 6 and values[0] in ['Interior', 'Edge']:
            rows.append(values)
    assert len(rows) == 6
    names = {'RF': 'rf', 'Direct MLP': 'mlp', 'RF + residual MLP': 'hybrid'}
    for values in rows:
        folder = 'models-interior-100-v2' if values[0] == 'Interior' else 'models-edge-100-v1'
        source = ROOT / 'results' / folder
        data = json.loads((source / 'summary.json').read_text())['summaries'][0]
        metrics = data['models'][names[values[1]]]
        mean, std = map(float, values[2].split(' ± '))
        assert abs(mean - metrics['mean']['mean']) <= .000051
        assert abs(std - metrics['mean']['std']) <= .000051
        for column, metric in [(3, 'median'), (4, 'rmse'), (5, 'p90')]:
            assert abs(float(values[column]) - metrics[metric]['mean']) <= .000051
        rf, mlp = [data['models'][name]['mean']['mean'] for name in ['rf', 'mlp']]
        assert f'{100*(rf-mlp)/rf:.1f}%' in text
        assert json.loads((source / 'validation.json').read_text())['formal_complete']
        assert json.loads((source / 'checkpoint-verification.json').read_text())['passed']
    generation = json.loads((ROOT / 'results/report-generation.json').read_text())
    assert generation['template_sha256'] == sha(ROOT / 'src/report_template.md')
    assert generation['split_plot_sha256'] == sha(ROOT / 'results/report-figures/spatial-splits.png')
    figures = len(re.findall(r'!\[[^\]]*\]\(', text))
    save(ROOT / 'results/report-validation.json', dict(passed=True, result_rows_verified=len(rows),
         local_links_checked=len(local), citations_first_appearance=['1', '2', '3'], claim_sheet_checked=True,
         required_sections=9, figures=figures, report_sha256=sha(path), source_sha256=sha(__file__)))
    print(f'PASS full report: six numerical rows, {len(local)} local links, ordered citations and generation hashes')


if __name__ == '__main__':
    main()
