import copy
import json
import re
import subprocess
import zipfile
from pathlib import Path

import numpy as np
from lxml import etree as E

from experiment_common import ROOT, save, sha
from presentation_content import slides

NS = dict(a='http://schemas.openxmlformats.org/drawingml/2006/main',
          p='http://schemas.openxmlformats.org/presentationml/2006/main',
          r='http://schemas.openxmlformats.org/officeDocument/2006/relationships')
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
CTYPE = 'http://schemas.openxmlformats.org/package/2006/content-types'
BLUE, BROWN, NAVY, GREY = '1F5FAD', '8F4106', '14213D', '4D576C'
STEM = 'Final-localization-en'
ASSETS = ROOT / 'results/presentation'


def node(parent, tag, **attributes):
    prefix, local = tag.split(':')
    return E.SubElement(parent, '{' + NS[prefix] + '}' + local, {k: str(v) for k, v in attributes.items()})


def xml(element):
    return E.tostring(element, xml_declaration=True, encoding='UTF-8', standalone=True)


def inch(value):
    return round(value * 914400)


class Page:
    def __init__(self, template, title, index):
        self.root = copy.deepcopy(template)
        self.root.set('showMasterSp', '0')
        self.root.find('p:cSld', NS).set('name', title)
        self.tree = self.root.find('p:cSld/p:spTree', NS)
        for child in list(self.tree)[2:]:
            self.tree.remove(child)
        self.ident = 2
        self.rect(.65, .25, .8, .07, BLUE)
        self.text(.65, .55, 12.0, .65, title, 32, bold=True)
        self.text(12.0, 6.9, .7, .45, str(index), 24, color=GREY, align='r')

    def shape(self, x, y, w, h, name='Shape'):
        shape = node(self.tree, 'p:sp')
        nv = node(shape, 'p:nvSpPr')
        node(nv, 'p:cNvPr', id=self.ident, name=f'{name} {self.ident}')
        node(nv, 'p:cNvSpPr')
        node(nv, 'p:nvPr')
        self.ident += 1
        props = node(shape, 'p:spPr')
        transform = node(props, 'a:xfrm')
        node(transform, 'a:off', x=inch(x), y=inch(y))
        node(transform, 'a:ext', cx=max(1, inch(w)), cy=max(1, inch(h)))
        return shape, props

    def rect(self, x, y, w, h, color):
        shape, props = self.shape(x, y, w, h)
        node(node(props, 'a:prstGeom', prst='rect'), 'a:avLst')
        node(node(props, 'a:solidFill'), 'a:srgbClr', val=color)
        node(node(props, 'a:ln'), 'a:noFill')
        return shape

    def text(self, x, y, w, h, value, size=24, color=NAVY, bold=False, align='l', fill=None):
        shape, props = self.shape(x, y, w, h, 'Text')
        node(node(props, 'a:prstGeom', prst='rect'), 'a:avLst')
        node(props, 'a:noFill')
        node(node(props, 'a:ln'), 'a:noFill')
        body = node(shape, 'p:txBody')
        node(body, 'a:bodyPr', wrap='square', lIns=0, rIns=0, tIns=0, bIns=0, anchor='t')
        node(body, 'a:lstStyle')
        for line in value.split('\n'):
            paragraph = node(body, 'a:p')
            pr = node(paragraph, 'a:pPr', algn=align)
            node(node(pr, 'a:lnSpc'), 'a:spcPct', val=115000)
            node(pr, 'a:buNone')
            run = node(paragraph, 'a:r')
            rp = node(run, 'a:rPr', lang='en-US', sz=size * 100, b=int(bold))
            node(node(rp, 'a:solidFill'), 'a:srgbClr', val=color)
            node(rp, 'a:latin', typeface='Inter')
            node(rp, 'a:ea', typeface='Noto Sans CJK TC')
            node(run, 'a:t').text = line
            node(paragraph, 'a:endParaRPr', lang='en-US', sz=size * 100)
        return shape

    def poly(self, points, color=GREY, width=2):
        points = np.asarray(points)
        low, high = points.min(axis=0), points.max(axis=0)
        span = np.maximum(high - low, .0001)
        shape, props = self.shape(*low, *span, name='Trace')
        geom = node(props, 'a:custGeom')
        for name in ['avLst', 'gdLst', 'ahLst', 'cxnLst']:
            node(geom, 'a:' + name)
        node(geom, 'a:rect', l='0', t='0', r='r', b='b')
        path = node(node(geom, 'a:pathLst'), 'a:path', w=100000, h=100000, fill='none')
        for i, point in enumerate(points):
            xy = np.rint((point - low) / span * 100000).astype(int)
            node(node(path, 'a:moveTo' if i == 0 else 'a:lnTo'), 'a:pt', x=xy[0], y=xy[1])
        node(props, 'a:noFill')
        node(node(props, 'a:ln', w=round(width * 12700)), 'a:solidFill').append(
            E.Element('{' + NS['a'] + '}srgbClr', val=color))

    def table(self, rows, widths, y=1.65, rowheight=.85, size=26):
        for i, row in enumerate(rows):
            self.rect(.65, y+i*rowheight, sum(widths), rowheight-.06, 'E0E3E7' if i == 0 else 'FFFFFF')
            x = .85
            for cell, width in zip(row, widths):
                self.text(x, y+i*rowheight+.16, width-.32, rowheight-.15, cell, size, bold=i == 0)
                x += width


def chart(page, box, xmax, ymax, xticks, yticks, xmin=0, ymin=0):
    x, y, w, h = box
    def point(a, b):
        return (x+(a-xmin)/(xmax-xmin)*w, y+h-(b-ymin)/(ymax-ymin)*h)
    page.poly([point(xmin, ymax), point(xmin, ymin), point(xmax, ymin)], GREY, 1.4)
    for v, label in xticks:
        px, py = point(v, ymin)
        page.text(px-.625, py+.12, 1.25, .45, label, 24, align='ctr')
    for v, label in yticks:
        px, py = point(xmin, v)
        page.poly([(px, py), (x+w, py)], 'E0E3E7', .8)
        page.text(px-.7, py-.17, .6, .4, label, 24, align='r')
    return point


def costs():
    records = [json.loads(p.read_text()) for p in (ROOT / 'results/models-edge-100-v1').glob('environment-*/result.json')]
    assert len(records) == 100
    values = {}
    for model in ['rf', 'mlp', 'hybrid']:
        values[model] = dict(
            fit=np.mean([r['training_seconds']['hybrid_total' if model == 'hybrid' else model] for r in records]),
            latency=np.mean([r['inference_batch1_latency'][model]['median_ms'] for r in records]))
        if model != 'hybrid':
            values[model]['size'] = np.mean([r['serialized_bytes'][model]/2**20 for r in records])
    return values


def draw(page, item):
    kind = item['kind']
    if kind == 'claim':
        page.text(.8, 1.85, 11.7, 4.65, item['claim'], 34)
        if item['title'] == 'One claim':
            page.text(.8, 6.55, 10.5, .45, 'Ping-Yu Hsieh · M11502203', 24, color=GREY)
        else:
            page.text(.8, 6.55, 11.2, .45, 'Real-SRS untested; next: measured-map validation.', 24, color=GREY)
    elif kind == 'gap':
        page.table([['Paper [1]', 'Leaves open'], ['Covariance localization', 'Our RF/MLP spatial comparison']], [5.8, 6.1], rowheight=1.2)
        page.text(.85, 4.55, 11.4, 1.1, 'Missing fingerprints → unseen-region error', 30, bold=True)
        page.text(.85, 5.85, 11.3, .7, 'Own Edge RF: 0.8412 m; project-specific gap.', 26)
    elif kind == 'system':
        page.rect(.8, 1.9, 7.0, 3.2, 'E0E3E7')
        page.rect(6.5, 1.9, 1.3, 3.2, 'F2DCCB')
        page.rect(6.28, 1.9, .2, 3.2, 'FFFFFF')
        page.text(1.15, 2.2, 4.8, .6, 'Training support', 28)
        page.text(6.65, 3.2, 1.0, 1.3, 'Edge', 24)
        page.text(.8, 5.4, 7.1, .6, '4.2 × 2.5 m; 100 seeds', 26)
        page.text(8.35, 1.85, 4.2, 1.8, '32 antennas\n1024 features\nStatic LOS; noiseless', 26)
        page.text(.85, 6.25, 11.6, .65, 'e = ‖p̂ − p‖₂ (m); environment mean ± SD', 26)
    elif kind == 'baseline':
        ref = np.genfromtxt(ROOT.parent / 'A4/reference/figure7.csv', delimiter=',', names=True)
        own = np.genfromtxt(ROOT.parent / 'A4/results/full/los/run-01/correlation.csv', delimiter=',', names=True)
        for left, title, xvalues, yvalues, color in [(1.35, 'Paper [1]', ref['distance_lambda'], ref['abs_rho'], BLUE),
                                                  (7.3, 'A4 run 1', own['distance_lambda'], own['abs_rho'], BROWN)]:
            page.text(left, 1.5, 4.6, .5, title, 28, bold=True)
            point = chart(page, (left, 2.25, 4.5, 3.3), 2.187524022303169, 1,
                          [(0, '0'), (1, '1'), (2, '2')], [(.2, '.2'), (.6, '.6'), (1, '1')], ymin=.2)
            page.poly([point(x, y) for x, y in zip(xvalues, yvalues)], color, 2.5)
            page.text(left+1.8, 6.05, 2, .45, 'Δd/λ', 24)
        page.text(.7, 1.8, .7, .5, '|ρ|', 24)
        page.text(.85, 6.65, 11.2, .45, 'RMSE 0.2670, dimensionless; geometry differs; cause untested.', 24)
    elif kind == 'change':
        page.table([['Baseline', 'Change'], ['RF: 100 trees', 'MLP: 1024→256→128→64→2']], [5.0, 6.9], rowheight=1.0)
        page.text(.85, 4.2, 11.6, .65, 'H → covariance → training scaler → model → (x,y)', 28, bold=True)
        page.text(.85, 5.35, 11.5, .6, 'Same seeds/partitions; 303,682 parameters', 26)
        page.text(.85, 6.3, 11.3, .6, 'train-models.py:49,118; predicted direction: lower error', 24)
    elif kind == 'edge':
        point = chart(page, (2.0, 2.1, 8.9, 3.9), 3, 1, [], [(0, '0'), (.5, '0.5'), (1, '1.0')])
        page.text(.85, 1.5, 10.8, .5, 'Mean error (m); ± SD; 100 paired seeds', 26)
        for x, model, label, color in [(1, 'rf', 'RF', BROWN), (2.2, 'mlp', 'MLP', BLUE)]:
            v = item['data']['models'][model]['mean']
            px, py = point(x, v['mean'])
            bottom = point(x, 0)[1]
            page.rect(px-.6, py, 1.2, bottom-py, color)
            hi, lo = point(x, v['mean']+v['std']), point(x, v['mean']-v['std'])
            page.poly([hi, lo], NAVY, 2)
            for q in [hi, lo]:
                page.poly([(q[0]-.18, q[1]), (q[0]+.18, q[1])], NAVY, 2)
            page.text(px-.85, py-.75, 1.7, .5, f'{v["mean"]:.4f}', 28, bold=True, align='ctr')
            page.text(px-.8, 6.2, 1.6, .5, label, 28, align='ctr')
        page.text(.85, 6.8, 10.5, .45, 'MLP wins 100/100; identical test positions.', 24)
    elif kind == 'sweep':
        point = chart(page, (1.8, 2.1, 9.5, 3.85), 100, .6,
                      [(25, '25%'), (50, '50%'), (75, '75%'), (100, '100%')], [(0, '0'), (.3, '0.3'), (.6, '0.6')], xmin=25)
        page.text(.85, 1.5, 9, .5, 'Mean error (m); ± SD; 100 seeds', 26)
        for model, color in [('rf', BROWN), ('mlp', BLUE)]:
            points = []
            for case in item['data']:
                v = case['models'][model]['mean']; x = case['fraction']*100
                points.append(point(x, v['mean']))
                page.poly([point(x, v['mean']-v['std']), point(x, v['mean']+v['std'])], color, 2)
            page.poly(points, color, 3)
        page.text(10.0, 1.5, 1.0, .4, 'RF', 24, color=BROWN)
        page.text(11.0, 1.5, 1.3, .4, 'MLP', 24, color=BLUE)
        page.text(.85, 6.55, 11.2, .65, 'Training budget; fixed test; nonmonotonic; optimizer-step confound.', 24)
    elif kind == 'generalize':
        top = item['data']['models']
        budget = costs()
        edge = json.loads((ROOT / 'results/models-edge-100-v1/summary.json').read_text())['summaries'][0]['models']
        def spread(model):
            return f'{model["mean"]["mean"]:.4f}±{model["mean"]["std"]:.4f}'
        page.table([['Error±SD (m)', 'RF', 'MLP'],
                    ['Edge', spread(edge['rf']), spread(edge['mlp'])],
                    ['TopEdge', spread(top['rf']), spread(top['mlp'])],
                    ['Edge components (MiB)', f'{budget["rf"]["size"]:.3f}', f'{budget["mlp"]["size"]:.3f}']],
                   [5.6, 3.15, 3.15], rowheight=.85, size=24)
        page.text(.85, 5.35, 11.2, .6, 'Frozen TopEdge; same maps. RF bound: B2.', 26)
        page.text(.85, 6.35, 11.3, .6, 'Preprocessing/weights differ; hybrid fails; real-SRS untested.', 24)
    elif kind == 'ai':
        page.table([['Task', 'Student', 'AI'], ['Design', 'Scope/budget', 'Implementation'],
                    ['Execution', 'Report PASS', 'Runs/checks'], ['Figures/text', 'Review', 'Draft']], [4.0, 3.9, 4.0], rowheight=.9)
        page.text(.85, 5.7, 11.3, .6, 'Check: scan mismatch retained.', 28)
        page.text(.85, 6.4, 11.2, .6, 'Choice: smaller MLP; Grouped excluded.', 26)
    elif kind == 'references':
        lines = [
            '[1] Tian et al., “Deep-Learning-Based High-Precision Localization With Massive MIMO,” IEEE TMLCN 2, 19–33, 2024. Fig. 7; Sections III–V. DOI: 10.1109/TMLCN.2023.3334712.',
            '[2] Breiman, “Random Forests,” Machine Learning 45, 5–32, 2001. DOI: 10.1023/A:1010933404324.',
            'Course rules: Dec. 9, 2026; supplied Advanced slide template. Tools: ns-3.48, sklearn 1.7.2, Torch 2.9.1; Codex/ChatGPT (backend ID unrecorded).',
            'github.com/Karlyoo/Multimedia_Wireless2026\nFinal experiment commit: pending. Sources/hashes: results/presentation/source-map.json.',
        ]
        for i, line in enumerate(lines):
            page.text(.8, 1.6+i*1.3, 11.7, 1.2, line, 24)
    elif kind == 'parameters':
        page.table([['Parameter', 'Value'], ['Channel / carrier', 'InH-OfficeMixed LOS / 3.7 GHz'],
                    ['Antennas / tones', '32 / 100 (180 kHz spacing)'], ['Map / point time', '1118 points / t=0'],
                    ['Seeds / run / streams', '100 / 1 / begin at 1'], ['Model / split / subset', '101–105 / 201 / 301']], [5.4, 6.5], rowheight=.78, size=24)
    elif kind == 'code':
        page.text(.85, 1.6, 11.6, 2.25, 'train-models.py:49\nwidths = [1024, 256, 128, 64, 2]\nlayers.append(nn.Linear(a, b))\nlayers.append(nn.LeakyReLU(.01))', 26)
        page.text(.85, 4.25, 11.5, .7, 'RF x̂ ≤ 4.3 m; test x = 4.5–5.3 m', 30, bold=True)
        page.text(.85, 5.4, 11.5, .7, 'Mean x-error ≥ 4.9 − 4.3 = 0.600 m', 30)
        page.text(.85, 6.4, 11.2, .6, 'Checked in 100/100; partial explanation, no causal ablation.', 24)
    elif kind == 'hybrid':
        budget = costs()
        page.table([['Mean error (m)', 'RF', 'MLP', 'Hybrid'], ['Interior', '0.4592', '0.1580', '0.4539'],
                    ['Edge', '0.8412', '0.2642', '0.8474'], ['Edge fit (s)', *[f'{budget[m]["fit"]:.2f}' for m in ['rf', 'mlp', 'hybrid']]],
                    ['Edge batch-one (ms)', *[f'{budget[m]["latency"]:.3f}' for m in ['rf', 'mlp', 'hybrid']]]], [5.0, 2.3, 2.3, 2.3], rowheight=.82, size=24)
        page.text(.85, 6.05, 11.4, .8, 'Concurrent CPU; inherited RF/OOF times; indicative latency.\nOOF/full-RF mismatch remains a hypothesis.', 24)
    elif kind == 'holdouts':
        for x, label in [(1.0, 'Interior'), (5.15, 'Edge'), (9.3, 'TopEdge')]:
            page.text(x, 1.65, 3.1, .6, label, 28, bold=True)
            page.rect(x, 2.5, 3.1, 2.4, 'E0E3E7')
            if label == 'Interior':
                page.rect(x+1.08, 3.22, .93, .96, 'F2DCCB')
            elif label == 'Edge':
                page.rect(x+2.48, 2.5, .62, 2.4, 'F2DCCB')
            else:
                page.rect(x, 2.5, 3.1, .58, 'F2DCCB')
        page.text(.85, 5.4, 11.5, 1.3, 'Grey: training support; orange: test. Buffer omitted.\nDifferent positions/counts; descriptive cross-condition comparison.', 26)
    elif kind == 'checks':
        page.table([['Evidence', 'Outcome'], ['Evolving scan revisits', '38/96 pass; rejected'], ['Static pilot', 'Operational gate passed'],
                    ['Covariance recomputations', '111,800 passed'], ['Original checkpoint cases', '5 per condition; exact'],
                    ['Extension checkpoint cases', '25; exact']], [6.4, 5.5], rowheight=.75, size=24)
        page.text(.85, 6.35, 11.4, .6, 'Consistency ≠ physical validation; raw/checkpoints remain local.', 24)


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    template = ROOT / 'reference/slide-template.pptx'
    content = slides(ROOT)
    assert len(content) == 16 and sum(s['seconds'] for s in content) == 720
    with zipfile.ZipFile(template) as z:
        archive = {n: z.read(n) for n in z.namelist() if not n.startswith(('ppt/slides/', 'ppt/notesSlides/'))}
        bases = {i: E.fromstring(z.read(f'ppt/slides/slide{i}.xml')) for i in [s['template'] for s in content]}
        note_base = E.fromstring(z.read('ppt/notesSlides/notesSlide4.xml'))
    presentation = E.fromstring(archive['ppt/presentation.xml'])
    ids = presentation.find('p:sldIdLst', NS)
    ids.clear()
    rels = E.fromstring(archive['ppt/_rels/presentation.xml.rels'])
    for child in list(rels):
        if child.get('Type').endswith('/slide'):
            rels.remove(child)
    types = E.fromstring(archive['[Content_Types].xml'])
    for child in list(types):
        if child.get('PartName', '').startswith(('/ppt/slides/', '/ppt/notesSlides/')):
            types.remove(child)
    outline = ['# Final Project Presentation and Speaker Notes', '',
               'Ten content slides, one reference slide, five untimed backups. Planned speaking time 12:00; Q&A 8:00. No actual rehearsal is claimed.', '',
               'PPTX uses the supplied template theme, dimensions and Advanced sequence. All displayed editable text is at least 24 pt. Plots are editable native shapes derived from verified outputs; no new model fitting.', '']
    elapsed = 0
    manifest = []
    for i, item in enumerate(content, 1):
        page = Page(bases[item['template']], item['title'], i)
        draw(page, item)
        texts = page.root.xpath('//a:t/text()', namespaces=NS)
        count = len(' '.join(texts).split())
        assert count <= 40 or i > 10, (i, count, texts)
        archive[f'ppt/slides/slide{i}.xml'] = xml(page.root)
        relationships = E.Element('Relationships', nsmap={None: REL})
        for rid, kind, target in [('rId1', 'slideLayout', '../slideLayouts/slideLayout2.xml'), ('rId2', 'notesSlide', f'../notesSlides/notesSlide{i}.xml')]:
            E.SubElement(relationships, '{'+REL+'}Relationship', Id=rid, Type=NS['r']+'/'+kind, Target=target)
        archive[f'ppt/slides/_rels/slide{i}.xml.rels'] = xml(relationships)
        note = copy.deepcopy(note_base)
        body = None
        for shape in note.findall('.//p:sp', NS):
            ph = shape.find('p:nvSpPr/p:nvPr/p:ph', NS)
            if ph is not None and ph.get('type') == 'body':
                body = shape.find('p:txBody', NS)
            elif ph is not None and ph.get('type') == 'sldNum':
                for text in shape.findall('.//a:t', NS):
                    text.text = str(i)
        for child in list(body)[2:]:
            body.remove(child)
        source = '; '.join(item['source'])
        notes = f'Planned speaking time: {item["seconds"]} seconds.\n{item["notes"]}\nChinese delivery cue: {item["cue"]}\nSources: {source}\nFinal experiment commit pending. Numerical values come from verified local runs.'
        for line in notes.split('\n'):
            p = node(body, 'a:p'); r = node(p, 'a:r')
            node(r, 'a:rPr', lang='en-US', sz=1400)
            node(r, 'a:t').text = line
        archive[f'ppt/notesSlides/notesSlide{i}.xml'] = xml(note)
        nr = E.Element('Relationships', nsmap={None: REL})
        for rid, kind, target in [('rId1', 'notesMaster', '../notesMasters/notesMaster1.xml'), ('rId2', 'slide', f'../slides/slide{i}.xml')]:
            E.SubElement(nr, '{'+REL+'}Relationship', Id=rid, Type=NS['r']+'/'+kind, Target=target)
        archive[f'ppt/notesSlides/_rels/notesSlide{i}.xml.rels'] = xml(nr)
        rid = f'rIdFinal{i}'
        node(ids, 'p:sldId', id=255+i).set('{'+NS['r']+'}id', rid)
        E.SubElement(rels, '{'+REL+'}Relationship', Id=rid, Type=NS['r']+'/slide', Target=f'slides/slide{i}.xml')
        for part, kind in [('slides/slide', 'slide'), ('notesSlides/notesSlide', 'notesSlide')]:
            E.SubElement(types, '{'+CTYPE+'}Override', PartName=f'/ppt/{part}{i}.xml', ContentType=f'application/vnd.openxmlformats-officedocument.presentationml.{kind}+xml')
        start = elapsed; elapsed += item['seconds']
        outline.extend([f'## {i}. {item["title"]}', '', f'Planned: {start//60}:{start%60:02d}–{elapsed//60}:{elapsed%60:02d}' if item['seconds'] else 'Untimed reference/backup.', '',
                        'Displayed text: '+ ' | '.join(texts), '', 'Speaker notes:', '', item['notes'], '', '中文提示：'+item['cue'], '', 'Sources: '+source, ''])
        manifest.append(dict(slide=i, title=item['title'], template_slide=item['template'], seconds=item['seconds'],
                             words=count, min_font_pt=24, source_sha256={p: sha(ROOT / p) for p in item['source']},
                             notes_sha256=__import__('hashlib').sha256(notes.encode()).hexdigest()))
    for name, element in [('ppt/presentation.xml', presentation), ('ppt/_rels/presentation.xml.rels', rels), ('[Content_Types].xml', types)]:
        archive[name] = xml(element)
    app = E.fromstring(archive['docProps/app.xml'])
    for el in app:
        if E.QName(el).localname in ['Slides', 'Notes']:
            el.text = '16'
    archive['docProps/app.xml'] = xml(app)
    with zipfile.ZipFile(ROOT / (STEM+'.pptx'), 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in archive.items():
            z.writestr(name, data)
    (ROOT / 'presentation.md').write_text('\n'.join(outline)+'\n')
    parent = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    save(ASSETS / 'source-map.json', dict(template_sha256=sha(template), slides=manifest,
         cost_result_sha256={str(p.relative_to(ROOT)): sha(p) for p in (ROOT/'results/models-edge-100-v1').glob('environment-*/result.json')},
         plot_policy='Editable native lines/bars; all CSV curve points retained; A4 paper figure is a vector redraw of extracted post-print data, not measurement raw data.',
         repository_parent=parent, final_experiment_commit='pending; Final sources uncommitted',
         simulator_revision='d2add90b452d600cfb4859baed8e9ea633519447', speaking_seconds=elapsed,
         timing_status='planned; no recorded rehearsal', main_slides=10, references=1, backups=5,
         builder_sha256=sha(__file__), content_sha256=sha(ROOT/'src/presentation_content.py'),
         pptx_sha256=sha(ROOT/(STEM+'.pptx')), notes_sha256=sha(ROOT/'presentation.md')))
    print('Built 16 slides; 10 content slides, 720 planned seconds; word counts:', [s['words'] for s in manifest[:10]])


if __name__ == '__main__':
    main()
