import json
import re
import subprocess
from html import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from experiment_common import ROOT, save, sha


def main():
    folder = ROOT / 'results/models-edge-100-v1'
    summary = json.loads((folder / 'summary.json').read_text())
    assert summary['formal_complete']
    assert json.loads((folder / 'validation.json').read_text())['formal_complete']
    models = summary['summaries'][0]['models']
    rf, mlp = [models[name]['mean']['mean'] for name in ['rf', 'mlp']]
    version = json.loads((ROOT / 'config/submission-version.json').read_text())
    revision = version['experiment_commit']
    presentation = version['final_presentation']
    assert sha(ROOT / presentation['path']) == presentation['sha256']
    source = ROOT / 'src/train-models.py'
    code = source.read_text().splitlines()
    neural_line = next(i for i, line in enumerate(code, 1) if line.startswith('def network('))
    rf_line = next(i for i, line in enumerate(code, 1) if 'forest = lambda: RandomForestRegressor' in line)
    rows = [
        ('CLAIM', f'Under noiseless LOS Edge holdout, replacing RF with a compact MLP reduces mean error from {rf:.4f} to {mlp:.4f} m, partly because RF averages are bounded by training coordinates.'),
        ('PROBLEM', 'Fingerprint localization must predict withheld positions without collecting training labels there. Edge tests the rightmost 20% of this static simulation map.'),
        ('METRIC', 'e(s,p) = sqrt((x_hat-x)^2 + (y_hat-y)^2), in metres. Average over 234 Edge test positions, then 100 environments; SD is across environment means. Also report RMSE, P90 and paired differences.'),
        ('BASELINE', f'Tian et al., IEEE TMLCN 2, 19-33 (2024), DOI 10.1109/TMLCN.2023.3334712, Figure 7; own A4 correlation reproduction accepted according to the student. Positioning baseline: RF, 100 trees/depth 12. ns-3 revision d2add90b452d600cfb4859baed8e9ea633519447. Published experiment commit: {revision} (2026-12-18).'),
        ('CHANGE', f'Final/src/train-models.py:{neural_line} defines the direct MLP 1024>256>128>64>2 (303,682 parameters); line {rf_line} defines RF. Same features, seeds and partitions; training-only scaling. The evaluated RF-plus-residual variant did not yield a robust gain.'),
        ('EVIDENCE', 'Slide 6, Final/final_TimesNewRoman.pdf: Interior/Edge mean-error bars use the verified model summaries. The final chart authoring source was not provided. Supporting CDFs were produced by Final/src/analyze-results.py. Seeds: Final/config/simulation-seeds.json, 100 paired channel seeds. Sweep/TopEdge: Final/results/sweep-100-v1/. PDF/source hashes: Final/results/claim-sheet-generation.json.'),
        ('LIMIT', 'Only the declared noiseless LOS statistical surrogate; not measured SRS or validated fixed-scatterer geometry. RF training xmax 4.3 m vs test 4.5-5.3 m gives a 0.600 m mean-error lower bound, a partial explanation. Sweep is nonmonotonic; fixed epochs confound data budget with optimizer updates.'),
        ('AI USE', 'Codex/ChatGPT assisted code, authorized local runs, plots and writing. Student selected scope/budget/conditions, reviewed results and supplied the final PDF. Checks recomputed features/metrics, audited splits/OOF/hashes and reloaded checkpoints. Student personally ran validate-report.py and supplied PASS output; this checked report consistency without retraining. Code/evidence published; actual rehearsal and reviewer replies remain pending.'),
    ]
    assert len(rows[0][1].split()) <= 40
    title = 'Final Project Claim Sheet | Ping-Yu Hsieh (M11502203)'
    status = f'Updated 2026-12-21. Published experiment: {revision[:7]}; final PDF evidence: slide 6.'
    (ROOT / 'claim_sheet.md').write_text('# ' + title + '\n\n' + status + '\n\n' +
        '\n\n'.join(f'**{name}**\n\n{value}' for name, value in rows) + '\n')
    body = ParagraphStyle('body', fontName='Helvetica', fontSize=9, leading=11)
    heading = ParagraphStyle('heading', fontName='Helvetica-Bold', fontSize=13, leading=16)
    table = Table([[Paragraph(name, body), Paragraph(escape(value), body)] for name, value in rows],
                  colWidths=[64, A4[0] - 136])
    table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#edf2f7')),
        ('LINEBELOW', (0, 0), (-1, -1), .4, colors.HexColor('#cbd5e0')),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    pdf = ROOT / 'claim_sheet.pdf'
    SimpleDocTemplate(str(pdf), pagesize=A4, leftMargin=36, rightMargin=36,
                      topMargin=30, bottomMargin=30, title=title, author='Ping-Yu Hsieh').build([
        Paragraph(escape(title), heading), Spacer(1, 7), Paragraph(status, body), Spacer(1, 10), table])
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    assert re.search(r'^Pages:\s+1$', info, re.M), info
    files = ['src/build-claim-sheet.py', 'src/train-models.py', 'src/analyze-results.py',
             'config/simulation-seeds.json', 'results/models-edge-100-v1/error-cdf.png',
             'results/models-edge-100-v1/summary.json', 'results/models-edge-100-v1/configuration.json',
             'results/sweep-100-v1/protocol.json', 'results/sweep-100-v1/summary.json',
             'results/sweep-100-v1/training-fraction-sweep.png',
             'results/sweep-100-v1/topedge-result.png', 'config/submission-version.json',
             presentation['path'], 'claim_sheet.md', 'claim_sheet.pdf']
    save(ROOT / 'results/claim-sheet-generation.json', dict(passed=True, pages=1,
         final_experiment_commit=revision, final_presentation=presentation['path'],
         fields=[name for name, value in rows], source_line_anchors=dict(mlp=neural_line, rf=rf_line),
         sha256={path: sha(ROOT / path) for path in files}))
    print('PASS claim sheet: eight fields, one PDF page, canonical Edge means and artifact hashes')


if __name__ == '__main__':
    main()
