import json
import re
import subprocess
import numpy as np

from experiment_common import ROOT, save, sha


def validate_final():
    version = json.loads((ROOT / 'config/submission-version.json').read_text())
    slide = version['final_presentation']
    path = ROOT / slide['path']
    assert sha(path) == slide['sha256']
    assert re.fullmatch(r'[0-9a-f]{40}', version['experiment_commit'])
    info = subprocess.check_output(['pdfinfo', str(path)], text=True)
    assert re.search(r'^Pages:\s+14$', info, re.M)
    text = subprocess.check_output(['pdftotext', '-layout', str(path), '-'], text=True)
    pages = [p for p in text.split('\f') if p.strip()]
    assert len(pages) == slide['pages'] == 14
    for i in [0, 5, 9]:
        assert '0.8412' in pages[i] and '0.2642' in pages[i], i+1
    models = json.loads((ROOT / 'results/models-edge-100-v1/summary.json').read_text())['summaries'][0]['models']
    for m in ['rf', 'mlp']:
        assert f'{models[m]["mean"]["mean"]:.4f}' in pages[5]
    top = json.loads((ROOT / 'results/sweep-100-v1/summary.json').read_text())['summaries'][-1]['models']
    for m in ['rf', 'mlp']:
        assert f'{top[m]["mean"]["mean"]:.4f}' in pages[7]
    assert version['experiment_commit'][:7] in pages[10]
    assert 'REFERENCES' in pages[10] and 'B1' in pages[11] and 'B2' in pages[12]
    assert '0.1714' in pages[3] and '0.2670' not in pages[3]
    ref = np.genfromtxt(ROOT.parent / 'A4/reference/figure7.csv', delimiter=',', names=True)
    aggregate = np.genfromtxt(ROOT.parent / 'A4/results/los-aggregate.csv', delimiter=',', names=True)
    keep = ref['distance_lambda'] <= aggregate['distance_lambda'].max()
    discrepancy = np.interp(ref['distance_lambda'][keep], aggregate['distance_lambda'], aggregate['mean_abs_rho']) - ref['abs_rho'][keep]
    rmse = float(np.sqrt(np.mean(discrepancy**2)))
    assert keep.sum() == 32 and f'{rmse:.4f}' == '0.1714'
    correction = json.loads((ROOT / 'results/presentation/pdf-correction.json').read_text())
    assert correction['passed'] and correction['corrected_pdf_sha256'] == sha(path)
    assert correction['all_other_render_pixels_unchanged']
    assert correction['page4_difference_confined_to_original_numeral_bbox']
    assert sha(ROOT / slide['original_path']) == slide['source_sha256']
    assert not re.search(r'UNCOMMITTED|commit\s*:\s*pending|publication remains pending', text, re.I)
    result = dict(passed=True, artifact=slide['path'], pdf_sha256=sha(path), pages=14,
                  content_pages=10, references_page=11, backup_pages=[12, 13, 14],
                  main_result_page=6, experiment_commit=version['experiment_commit'],
                  original_pdf_preserved_as_backup=True, canonical_pdf_corrected=True, matching_pptx_provided=False,
                  a4_mean_curve_rmse_recomputed=rmse,
                  checked_scope='PDF identity, page/slide references, printed experiment revision, primary/TopEdge numeric text; page6 chart visually checked against summaries',
                  not_checked=['Word/font limits and layout compliance of the imported PDF',
                               'Independent verification of newly added Hsieh manuscript claims',
                               'Actual rehearsal and 48-hour deadline compliance'],
                  resolved_correction='Page4 annotation corrected from single-run0.2670 to ten-run mean-curve0.1714; all other page text and pixels unchanged.',
                  source_sha256=sha(__file__))
    save(ROOT / 'results/presentation/final-pdf-validation.json', result)
    print('PASS final PDF: 14 pages, slide6 evidence, c8c1032, canonical main/TopEdge numbers and corrected page4 RMSE0.1714; other content unchanged')
    return result


if __name__ == '__main__':
    validate_final()
