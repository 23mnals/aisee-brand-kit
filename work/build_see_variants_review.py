"""Build the V5.2 review with the character outline and head-angle controls."""
from base64 import b64decode, b64encode
from gzip import decompress
from io import BytesIO
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from fontTools.svgLib.path import parse_path
from fontTools import subset
from fontTools.ttLib import TTFont

from character_brush_v52 import ContourPen, SVG, stroke_outline


COPY = {
    '人物造型': 'Character shape',
    '身体描边': 'Body outline',
    '头型': 'Head shape',
    '圆拱': 'Rounded',
    '尖顶': 'Pointed',
    '尖顶角度': 'Apex angle',
    '下载 SVG 失败，请重试。': 'SVG download failed. Try again.',
}
BODY_OUTLINE_WIDTH = 3.4


def asset_svg(source):
    if source.startswith('gzip:'):
        return decompress(b64decode(source[5:]))
    return b64decode(source.split(',', 1)[1])


def see_variants_components(work, registry, asset_ids):
    asset_ids = list(asset_ids)
    if len(asset_ids) != len(set(asset_ids)) or not asset_ids:
        raise ValueError('Expected a unique gallery card for every character')

    outlines = {}
    for asset_id in asset_ids:
        root = ET.fromstring(asset_svg(registry[asset_id]['svg']))
        body = root.find(f'.//*[@id="body-layer"]/{SVG}path')
        if body is None:
            raise ValueError(f'No editable body for {asset_id}')
        path = body.attrib['d']
        if path in outlines:
            continue
        pen = ContourPen()
        parse_path(path, pen)
        (points, closed), = pen.contours
        if not closed:
            raise ValueError(f'Expected a closed body for {asset_id}')
        outlines[path] = stroke_outline(points, closed, BODY_OUTLINE_WIDTH, .72, 'round', 'round', 4)
    css = (work / 'see_variants_v52.css').read_text()
    js = (work / 'see_variants_v52.js').read_text()
    js = js.replace('/* ROUND_OUTLINES */ {}', json.dumps(outlines, separators=(',', ':')), 1)
    js = js.replace('/* BODY_OUTLINE_WIDTH */ 0', str(BODY_OUTLINE_WIDTH), 1)
    return css, js


def extend_offline_font(page, work):
    font_url = re.search(r"font-family:'Noto Sans SC';src:url\(data:font/woff2;base64,([^)]*)", page)
    with TTFont(BytesIO(b64decode(font_url[1]))) as current:
        included = set(current.getBestCmap())
    additional = {ord(char) for label in COPY for char in label if ord(char) > 127}
    if additional <= included:
        return page
    options = subset.Options()
    options.flavor = 'woff2'
    font = subset.load_font(str(work / 'NotoSansSC-VF.ttf'), options)
    builder = subset.Subsetter(options=options)
    builder.populate(unicodes=included | additional)
    builder.subset(font)
    buffer = BytesIO()
    subset.save_font(font, buffer, options)
    encoded = b64encode(buffer.getvalue()).decode('ascii')
    return page[:font_url.start(1)] + encoded + page[font_url.end(1):]


def apply_see_variants(page, work):
    registry_offset = page.index('const files=') + len('const files=')
    registry, _ = json.JSONDecoder().raw_decode(page[registry_offset:])
    cards = re.findall(r'<article\b[^>]*data-category="mascot"[^>]*>', page)
    asset_ids = [re.search(r'data-id="([^"]+)"', card)[1] for card in cards]
    css, js = see_variants_components(work, registry, asset_ids)
    page, styles = re.subn(r'(\.book-sound-toggle,#asset-motion-toggle)\{',
                           r'\1,.see-variants{', page, count=1)
    if styles != 1:
        raise ValueError('Expected the handbook Switch tokens')
    language = page.index('<script id="handbook-language-script">')
    start = page.index('const copy = ', language) + len('const copy = ')
    copy, end = json.JSONDecoder().raw_decode(page[start:])
    copy.update(COPY)
    page = page[:start] + json.dumps(copy, ensure_ascii=False).replace('</script', '<\\/script') + page[start + end:]
    page = extend_offline_font(page, work)
    page = page.replace('</head>', f'<style id="see-variants-style">{css}</style></head>', 1)
    page = page.replace('</body>', f'<script id="see-variants-script">{js}</script></body>', 1)
    return page


def main():
    work = Path(__file__).resolve().parent
    version = work.parent / 'v5-2'
    page = (version / 'AISEE-brand-handbook.html').read_text()
    review = page if 'id="see-variants-script"' in page else apply_see_variants(page, work)
    entry = '''
    <script>
    document.querySelector('#asset-tab-mascots').click();
    document.querySelector('#asset-subtypes [data-asset-subtype="mascot"]').click();
    if (!location.hash) requestAnimationFrame(() => document.querySelector('#chapter-14')
      .scrollIntoView({behavior: 'instant'}));
    </script>'''
    review = review.replace('</body>', entry + '</body>', 1)
    output = version / 'review/预览/AISEE-see-variants-review-v2.html'
    output.write_text(review, encoding='utf-8')
    print(output)


if __name__ == '__main__':
    main()
