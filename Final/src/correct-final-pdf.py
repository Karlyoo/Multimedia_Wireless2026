import json
import re
import subprocess
import zlib
from tempfile import TemporaryDirectory
from pathlib import Path

from PIL import Image, ImageChops
from lxml import etree as E

from experiment_common import ROOT, save, sha


def main():
    original = ROOT / 'reference/final_TimesNewRoman-original.pdf'
    target = ROOT / 'final_TimesNewRoman.pdf'
    assert sha(original) == '75ca9a2b606418efc7cbc68bec91f3a8689dfe3edcce8b2e66137467807eecb3'
    raw = original.read_bytes()
    previous_xref = int(re.findall(rb'startxref\s+(\d+)', raw)[-1])
    entries = re.findall(rb'(\d{10}) (\d{5}) ([nf])', raw[previous_xref:])
    assert len(entries) == 130
    offset = int(entries[33][0])
    object_bytes = raw[offset:raw.index(b'endobj', offset)]
    assert re.match(rb'33\s+0\s+obj', object_bytes)
    assert b'/FlateDecode' in object_bytes
    start = re.search(rb'stream\r?\n', object_bytes).end()
    content = zlib.decompress(object_bytes[start:object_bytes.rindex(b'endstream')].rstrip(b'\r\n'))
    old = bytes.fromhex('0013001100150019001a0013')
    new = bytes.fromhex('001300110014001a00140017')
    assert content.count(old) == 1
    amended = content.replace(old, new, 1)
    encoded = zlib.compress(amended)
    replacement = b'\n33 0 obj\n<< /Length ' + str(len(encoded)).encode() + b' /Filter /FlateDecode >>\nstream\n' + encoded + b'\nendstream\nendobj\n'
    new_object_offset = len(raw) + 1
    xref_offset = len(raw) + len(replacement)
    xref = (f'xref\n33 1\n{new_object_offset:010d} 00000 n \n'
            f'trailer\n<< /Size 130 /Root 3 0 R /Info 4 0 R /Prev {previous_xref} >>\n'
            f'startxref\n{xref_offset}\n%%EOF\n').encode()
    target.write_bytes(raw + replacement + xref)
    before = subprocess.check_output(['pdftotext', '-layout', str(original), '-'], text=True).split('\f')
    after = subprocess.check_output(['pdftotext', '-layout', str(target), '-'], text=True).split('\f')
    assert len(before) == len(after) == 15
    for i, (a, b) in enumerate(zip(before, after)):
        assert b == (a.replace('0.2670', '0.1714', 1) if i == 3 else a), i+1
    assert '0.1714' in after[3] and '0.2670' not in after[3]
    differences = []
    with TemporaryDirectory(prefix='final-pdf-correction-') as temporary:
        for label, path in [('before', original), ('after', target)]:
            subprocess.run(['pdftoppm', '-r', '72', '-png', str(path), str(Path(temporary) / label)], check=True)
        for page in range(1, 15):
            with Image.open(Path(temporary) / f'before-{page:02d}.png') as a, Image.open(Path(temporary) / f'after-{page:02d}.png') as b:
                assert a.size == b.size
                box = ImageChops.difference(a.convert('RGB'), b.convert('RGB')).getbbox()
                if box:
                    differences.append((page, box))
    assert len(differences) == 1 and differences[0][0] == 4
    bbox_xml = E.fromstring(subprocess.check_output(['pdftotext', '-f', '4', '-l', '4', '-bbox', str(original), '-']))
    word = next(w for w in bbox_xml.findall('.//{http://www.w3.org/1999/xhtml}word') if w.text == '0.2670')
    limits = [float(word.get(k)) for k in ['xMin', 'yMin', 'xMax', 'yMax']]
    box = differences[0][1]
    assert box[0] >= limits[0]-2 and box[1] >= limits[1]-2
    assert box[2] <= limits[2]+2 and box[3] <= limits[3]+2
    version_file = ROOT / 'config/submission-version.json'
    version = json.loads(version_file.read_text())
    slide = version['final_presentation']
    slide.update(sha256=sha(target), source_sha256=sha(original),
                 original_path=str(original.relative_to(ROOT)),
                 correction=dict(page=4, old='0.2670', new='0.1714', date='2026-12-21',
                                 reason='A4 ten-run LOS mean-curve RMSE; single-run1 RMSE was previously annotated',
                                 method='Incremental replacement of content stream33; original font, geometry and all other objects unchanged'))
    save(version_file, version)
    save(ROOT / 'results/presentation/pdf-correction.json', dict(passed=True,
         original_pdf_sha256=sha(original), corrected_pdf_sha256=sha(target),
         page=4, content_stream_object=33, old='0.2670', new='0.1714',
         original_bytes_retained_as_prefix=target.read_bytes().startswith(raw),
         original_content_sha256=__import__('hashlib').sha256(content).hexdigest(),
         corrected_content_sha256=__import__('hashlib').sha256(amended).hexdigest(),
         single_encoded_text_replacement=True, all_other_page_text_unchanged=True,
         render_dpi=72, unchanged_render_pages=[i for i in range(1, 15) if i != 4],
         page4_changed_pixel_bbox=box, original_word_bbox_pdf_points=limits,
         bbox_render_rounding_margin_pixels=2,
         page4_difference_confined_to_original_numeral_bbox=True,
         all_other_render_pixels_unchanged=True,
         source_sha256=sha(__file__)))
    print('PASS PDF correction: page4 0.2670 -> 0.1714; original fonts/positions retained; all other page text unchanged')


if __name__ == '__main__':
    main()
