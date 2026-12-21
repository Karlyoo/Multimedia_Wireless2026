import importlib.util
import json
import posixpath
import re
import subprocess
import zipfile

import numpy as np
from lxml import etree as E

from experiment_common import ROOT, save, sha
from presentation_content import slides
from final_presentation import validate_final

NS = dict(a='http://schemas.openxmlformats.org/drawingml/2006/main',
          p='http://schemas.openxmlformats.org/presentationml/2006/main',
          r='http://schemas.openxmlformats.org/officeDocument/2006/relationships')
STEM = 'Final-localization-en'


def main():
    content = slides(ROOT)
    source = json.loads((ROOT/'results/presentation/source-map.json').read_text())
    assert source['speaking_seconds'] == sum(s['seconds'] for s in content) == 720
    assert [s['template'] for s in content[:10]] == [4, 6, 7, 8, 9, 10, 11, 13, 14, 15]
    assert source['main_slides'] == 10 and source['backups'] == 5 and source['references'] == 1
    assert sha(ROOT/'reference/slide-template.pptx') == source['template_sha256']
    assert sha(ROOT/'src/build-presentation.py') == source['builder_sha256']
    assert sha(ROOT/'src/presentation_content.py') == source['content_sha256']
    assert sha(ROOT/(STEM+'.pptx')) == source['pptx_sha256']
    assert sha(ROOT/'presentation.md') == source['notes_sha256']
    for p, expected in source['cost_result_sha256'].items():
        assert sha(ROOT/p) == expected, p
    with zipfile.ZipFile(ROOT/(STEM+'.pptx')) as z:
        assert z.testzip() is None
        assert len([p for p in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+.xml', p)]) == 16
        assert len([p for p in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+.xml', p)]) == 16
        minimum = 100
        for item in source['slides']:
            i = item['slide']
            for p, expected in item['source_sha256'].items():
                assert sha(ROOT/p) == expected, (i, p)
            root = E.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
            text = ' '.join(root.xpath('//a:t/text()', namespaces=NS))
            assert len(text.split()) == item['words']
            if i <= 10:
                assert item['words'] <= 40, i
            assert not any(t in text for t in ['GUIDE', '[C]', '[A]', '[B]', 'Thank you', 'Agenda'])
            for run in root.findall('.//a:r', NS):
                assert run.find('a:rPr', NS) is not None
                size = int(run.find('a:rPr', NS).get('sz')) / 100
                assert size >= 24, (i, size)
                minimum = min(minimum, size)
            for xfrm in root.findall('.//p:sp/p:spPr/a:xfrm', NS):
                off, ext = xfrm.find('a:off', NS), xfrm.find('a:ext', NS)
                assert 0 <= int(off.get('x')) <= 12192000
                assert 0 <= int(off.get('y')) <= 6858000
                assert int(off.get('x')) + int(ext.get('cx')) <= 12192000
                assert int(off.get('y')) + int(ext.get('cy')) <= 6858000
            notes = E.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'))
            all_text = '\n'.join(notes.xpath('//a:t/text()', namespaces=NS))
            assert content[i-1]['notes'] in all_text
            assert content[i-1]['cue'] in all_text
        for name in z.namelist():
            if not name.endswith('.rels'):
                continue
            rels = E.fromstring(z.read(name))
            base = posixpath.dirname(posixpath.dirname(name)) if name != '_rels/.rels' else ''
            for rel in rels:
                if rel.get('TargetMode') == 'External':
                    continue
                path = posixpath.normpath(posixpath.join(base, rel.get('Target')))
                assert path in z.namelist(), (name, path)
    pdf = ROOT/(STEM+'.pdf')
    text = subprocess.check_output(['pdftotext', '-layout', str(pdf), '-'], text=True)
    pages = text.split('\f')
    assert len([p for p in pages if p.strip()]) == 16
    for i, s in enumerate(content):
        assert s['title'] in pages[i], (i+1, s['title'])
    assert not re.search(r'^\s*%\s*$', pages[6], re.M), 'Training-budget labels wrapped'
    expected = {'results/models-edge-100-v1/summary.json': [0, 5, 7, 9, 13],
                'results/models-interior-100-v2/summary.json': [13]}
    for p, indices in expected.items():
        d = json.loads((ROOT/p).read_text())['summaries'][0]
        for m in ['rf', 'mlp']:
            value = f'{d["models"][m]["mean"]["mean"]:.4f}'
            for i in indices:
                assert value in pages[i], (i+1, value)
    sweep = json.loads((ROOT/'results/sweep-100-v1/summary.json').read_text())['summaries']
    for m in ['rf', 'mlp']:
        assert f'{sweep[-1]["models"][m]["mean"]["mean"]:.4f}' in pages[7]
        assert f'{sweep[-1]["models"][m]["mean"]["std"]:.4f}' in pages[7]
    rows = np.genfromtxt(ROOT/'results/models-edge-100-v1/per-environment.csv', delimiter=',', names=True)
    assert len(rows) == len(np.unique(rows['simulation_seed'])) == 100
    edge = json.loads((ROOT/'results/models-edge-100-v1/summary.json').read_text())['summaries'][0]
    for m in ['rf', 'mlp']:
        assert np.isclose(rows[m+'_mean'].mean(), edge['models'][m]['mean']['mean'])
        assert np.isclose(rows[m+'_mean'].std(ddof=1), edge['models'][m]['mean']['std'])
    assert int(np.sum(rows['mlp_mean'] < rows['rf_mean'])) == 100
    ref = np.genfromtxt(ROOT.parent/'A4/reference/figure7.csv', delimiter=',', names=True)
    own = np.genfromtxt(ROOT.parent/'A4/results/full/los/run-01/correlation.csv', delimiter=',', names=True)
    keep = ref['distance_lambda'] <= own['distance_lambda'].max()
    rmse = np.sqrt(np.mean((np.interp(ref['distance_lambda'][keep], own['distance_lambda'], own['abs_rho'])-ref['abs_rho'][keep])**2))
    assert keep.sum() == 32 and f'{rmse:.4f}' == '0.2670'
    assert '0.2670' in pages[3]
    spec = importlib.util.spec_from_file_location('deck_builder', ROOT/'src/build-presentation.py')
    builder = importlib.util.module_from_spec(spec); spec.loader.exec_module(builder)
    cost = builder.costs()
    for m in ['rf', 'mlp']:
        assert f'{cost[m]["size"]:.3f}' in pages[7]
    for m in ['rf', 'mlp', 'hybrid']:
        assert f'{cost[m]["fit"]:.2f}' in pages[13]
        assert f'{cost[m]["latency"]:.3f}' in pages[13]
    bbox = E.fromstring(subprocess.check_output(['pdftotext', '-bbox', str(pdf), '-']))
    xn = {'x': 'http://www.w3.org/1999/xhtml'}
    for p in bbox.findall('.//x:page', xn):
        for w in p.findall('.//x:word', xn):
            assert float(w.get('xMin')) >= 0 and float(w.get('yMin')) >= 0
            assert float(w.get('xMax')) <= float(p.get('width'))
            assert float(w.get('yMax')) <= float(p.get('height'))
    save(ROOT/'results/presentation/validation.json', dict(passed=True, content_slides=10, references=1,
         backups=5, pdf_pages=16, embedded_notes=16, native_chart_labels_counted=True,
         main_slide_words=[s['words'] for s in source['slides'][:10]], minimum_font_pt=minimum,
         speaking_seconds=720, timing_status='planned; not a measured rehearsal',
         original_template_theme_preserved=True, source_hashes_checked=True, relationships_valid=True,
         numerical_and_cost_checks=True, a4_single_run_rmse_recomputed=rmse, pdf_words_in_bounds=True,
         pptx_sha256=sha(ROOT/(STEM+'.pptx')), pdf_sha256=sha(pdf),
         source_map_sha256=sha(ROOT/'results/presentation/source-map.json'), validator_sha256=sha(__file__)))
    print('PASS presentation: 10 content + 1 reference + 5 backup; 24 pt minimum; <=40 words; 720 planned seconds; numbers, sources, notes and PDF bounds verified')


if __name__ == '__main__':
    if (ROOT / 'config/submission-version.json').exists():
        validate_final()
    else:
        main()
