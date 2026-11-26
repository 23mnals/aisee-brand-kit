"""Build white-bordered SVG stickers from the current brand character art."""
import base64
import hashlib
import html
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
import vtracer


POSES = {
    'sticker-answers': 'avatar-hotpink-answers',
    'sticker-stamp': 'avatar-paleblue-stamp',
    'sticker-compare': 'avatar-truered-compare',
    'sticker-report': 'avatar-palecyan-report',
    'sticker-ukulele': 'avatar-paleyellow-ukulele',
    'sticker-bubbles': 'avatar-brightyellow-bubbles',
    'sticker-trend': 'avatar-mistgrey-trend',
}

# Filled editorial illustrations with the same rounded, hand-drawn forms as the crew.
PROPS = {
    'sticker-search-lens': ('搜索放大镜', '搜索与可见度诊断',
        '''
        <path d="M150 123Q164 123 173 135L203 163Q222 183 206 196Q194 206 177 189L145 151Q137 139 150 123Z" fill="#FFE253" stroke="#111111" stroke-width="4.50"/>
        <path d="M165 154L174 145" stroke="#111111" stroke-width="3.75"/>
        <path d="M84 29C116 18 153 32 168 60C185 93 172 122 146 143C115 169 72 151 53 125C30 93 43 44 84 29Z" fill="#C9FE12" stroke="#111111" stroke-width="5.25"/>
        <path d="M87 47C113 38 140 51 151 71C164 93 151 117 134 129C111 145 81 133 68 113C54 91 62 56 87 47Z" fill="#F4FAFF" stroke="#111111" stroke-width="3.38"/>
        <path d="M77 84C83 69 95 62 108 61L110 66C98 68 89 75 82 87Z" fill="#A7CBF6"/>
        <path d="M108 72Q109 86 123 88Q108 89 105 103Q103 90 91 89Q105 86 108 72Z" fill="#FFE253" stroke="#111111" stroke-width="2.10"/>
        '''),
    'sticker-source-tag': ('引用书签', '来源标注与引文溯源',
        '''
        <g transform="rotate(-11 126 106)">
        <path d="M62 43Q61 29 77 28H164Q181 28 181 46V171Q181 184 169 178L125 156L78 179Q64 186 64 173Z" fill="#A7CBF6" stroke="#111111" stroke-width="4.50"/>
        <path d="M95 59C84 66 83 77 86 87C92 99 111 94 113 83C114 72 101 70 94 75C94 69 98 64 101 60ZM131 59C120 66 119 77 122 87C128 99 147 94 149 83C150 72 137 70 130 75C130 69 134 64 137 60Z" fill="#111111"/>
        <path d="M91 114H148M91 127H131" stroke="#111111" stroke-width="3.38"/>
        </g>
        <path d="M187 118Q199 125 211 117L227 129Q221 143 228 154L213 166Q198 162 187 169L174 155Q181 141 174 131Z" fill="#FFE253" stroke="#111111" stroke-width="3.00"/>
        <path d="M189 144L198 151L212 135" fill="none" stroke="#111111" stroke-width="3.38"/>
        '''),
    'sticker-growth-chart': ('增长折线卡', '趋势查看与成效追踪',
        '''
        <g transform="rotate(8 140 106)">
        <path d="M57 34Q45 35 43 49L44 162Q44 177 60 178H217Q234 178 235 161L235 48Q234 32 216 32Z" fill="#FFFDF6" stroke="#111111" stroke-width="4.50"/>
        <path d="M47 63H231V47Q231 36 214 36H62Q47 37 47 52Z" fill="#D3F6A8"/>
        <path d="M48 63H230" stroke="#111111" stroke-width="3.00"/>
        <circle cx="62" cy="50" r="3.5" fill="#111111"/><circle cx="74" cy="50" r="3.5" fill="#111111"/><circle cx="86" cy="50" r="3.5" fill="#111111"/>
        <path d="M69 83V153H211M69 128H211M69 103H211" fill="none" stroke="#C9CECF" stroke-width="2.5"/>
        <path d="M80 141L109 121L137 128L175 97L199 88" fill="none" stroke="#111111" stroke-width="6.75"/>
        <path d="M80 141L109 121L137 128L175 97L199 88" fill="none" stroke="#C9FE12" stroke-width="4.2"/>
        <path d="M200 75Q202 87 214 88Q202 91 201 104Q196 91 185 91Q198 87 200 75Z" fill="#FFE253" stroke="#111111" stroke-width="2.62"/>
        </g>
        '''),
    'sticker-signal-radar': ('讨论信号雷达', '发现讨论与提及信号',
        '''
        <path d="M91 26C121 16 162 23 183 46C208 74 209 109 194 133C181 153 164 164 143 170L119 187Q108 194 107 181L102 169C70 164 42 139 35 109C26 72 48 41 91 26Z" fill="#FFE253" stroke="#111111" stroke-width="4.50"/>
        <circle cx="120" cy="95" r="52" fill="#FFFDF6" stroke="#111111" stroke-width="3.38"/>
        <path d="M120 94L164 67A52 52 0 0 1 170 113Z" fill="#C9FE12"/>
        <circle cx="120" cy="95" r="34" fill="none" stroke="#111111" stroke-width="1.88" stroke-dasharray="3 7"/>
        <path d="M120 143V46M72 95H168" stroke="#111111" stroke-width="1.35" opacity=".35"/>
        <path d="M120 95L157 71" stroke="#111111" stroke-width="3.60"/>
        <circle cx="120" cy="95" r="5.3" fill="#111111"/><circle cx="150" cy="111" r="5.2" fill="#FF88B5" stroke="#111111" stroke-width="1.88"/>
        <path d="M186 55Q206 45 229 50Q247 55 246 74Q244 91 224 95L212 102L211 94Q191 93 186 79Q181 69 186 55Z" fill="#FF88B5" stroke="#111111" stroke-width="3.00"/>
        <path d="M199 71H200M214 71H215M228 71H229" stroke="#111111" stroke-width="3.75"/>
        '''),
}

LOGO_ID = 'sticker-12'
STICKER_SEQUENCE = [
    'sticker-answers', 'sticker-search-lens', 'sticker-stamp',
    'sticker-report', 'sticker-source-tag', 'sticker-compare',
    'sticker-ukulele', 'sticker-signal-radar', 'sticker-bubbles',
    'sticker-trend', 'sticker-growth-chart', LOGO_ID,
]
SHEET_IDS = ('sticker-sheet-a5', 'sticker-sheet-cut-guide')
# The silhouette is fitted to the alpha contour of the supplied logo sticker reference.
# Its grid uses a 440px-wide reduction of the reference; the official artwork sits on top.
LOGO_CUT_PATH = (
    'M213 28 C221 28 225 36 225 47 '
    'C251 47 270 50 282 53 C306 50 324 55 343 54 C370 51 395 52 410 65 '
    'C421 74 423 91 421 105 C418 130 402 150 377 149 '
    'C361 150 355 148 348 148 C323 153 302 151 284 147 '
    'C262 152 248 151 228 149 C208 153 191 151 178 147.5 '
    'C159 152 141 152 120 148 C96 153 56 152 37 141 '
    'C21 130 21 115 25 98 C26 65 31 45 51 38 '
    'C72 32 87 34 100 37 C112 40 121 45 124 53 '
    'C146 46 165 48 183 52 C193 49 198 46 203 45 '
    'C202 34 206 28 213 28Z'
)
SCALE = 3
SOURCE_MARGIN = 12
DIE_CUT_MARGIN = 4
# Retain detached notes and bubbles on a single cut piece.
CUT_BRIDGES = {
    'sticker-ukulele': [((184, 96), (207, 78))],
    'sticker-bubbles': [((210, 104), (232, 83)), ((232, 83), (250, 66)), ((250, 66), (229, 57))],
}
SVG_NS = '{http://www.w3.org/2000/svg}'
RENDER = r'''
const fs = require('node:fs');
const path = require('node:path');
const sharp = require(process.argv[1]);
const folder = process.argv[2];
Promise.all(fs.readdirSync(folder).filter(name => name.endsWith('.svg')).map(name =>
  sharp(path.join(folder, name), { density: 216 }).png()
    .toFile(path.join(folder, name.replace(/\.svg$/, '.png')))
)).catch(error => { console.error(error); process.exitCode = 1; });
'''


def render(folder):
    sharp = Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp'
    subprocess.run(['node', '-e', RENDER, str(sharp), str(folder)], check=True)


def document(title, width, height, art):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
            f'height="{height}" viewBox="0 0 {width} {height}">'
            f'<title>{html.escape(title)}</title>{art}</svg>')


def contour(image, bridges):
    alpha = image.getchannel('A').point(lambda value: 255 if value >= 48 else 0)
    # Expand through nearby separate marks and round the corners before tracing.
    expanded = alpha.filter(ImageFilter.MaxFilter(2 * DIE_CUT_MARGIN * SCALE + 1))
    for bridge in bridges:
        points = [((x + SOURCE_MARGIN) * SCALE, (y + SOURCE_MARGIN) * SCALE) for x,y in bridge]
        ImageDraw.Draw(expanded).line(points, fill=255, width=6*SCALE)
    expanded = expanded.filter(ImageFilter.GaussianBlur(2.2))
    mask = expanded.point(lambda value: 255 if value >= 128 else 0)
    assert mask.getpixel((0, 0)) == 0
    ImageDraw.floodfill(mask, (0, 0), 100)
    mask = mask.point(lambda value: 0 if value == 100 else 255)
    pixels = Image.new('RGBA', image.size, 'white')
    pixels.paste('#000000', mask=mask)
    trace = vtracer.convert_pixels_to_svg(
        list(pixels.getdata()), image.size, colormode='binary', mode='spline',
        filter_speckle=16, corner_threshold=68, path_precision=3,
    )
    paths = ET.fromstring(trace).findall(f'{SVG_NS}path')
    assert len(paths) == 1, 'Expected one connected cut contour'
    for path in paths:
        path.tag = 'path'
        path.set('fill', 'inherit')
    return ''.join(ET.tostring(path, encoding='unicode') for path in paths), mask.getbbox()


def fit(art, bounds, width, height):
    left, top, right, bottom = (value / SCALE for value in bounds)
    scale = min(width / (right - left), height / (bottom - top))
    x = width / 2 - (left + right) * scale / 2
    y = height / 2 - (top + bottom) * scale / 2
    return f'<g transform="translate({x:.5f} {y:.5f}) scale({scale:.7f})">{art}</g>'


def prefix_ids(art, prefix):
    art = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}-{m[1]}"', art)
    return re.sub(r'(?<=url\(#)([^)]+)|(?<=href="#)([^"]+)', lambda m: f'{prefix}-{m[0]}', art)


def build_stickers(root, characters, files, data):
    output = root/'v5-2/assets/current-stickers'
    output.mkdir(exist_ok=True)
    by_id = {character['id']: character for character in characters}
    approvals = {row['assetId']: row for row in json.loads(
        (root/'v5-2/review/character-brush-manifest.json').read_text()
    )}
    originals, records = {}, {}
    for sticker_id, character_id in POSES.items():
        character = by_id[character_id]
        source = files[character_id]['svg'].split(',', 1)[1]
        raw = base64.b64decode(source)
        digest = hashlib.sha256(raw).hexdigest()
        assert approvals[character_id]['svgSha256'] == digest
        assert approvals[character_id]['status'] == 'approved', character_id
        originals[sticker_id] = raw.decode()
        records[sticker_id] = {'label': f'{character["name"]} / 人物贴纸', 'character': character_id,
                               'source_sha256': digest}
    for sticker_id, (title, use, art) in PROPS.items():
        originals[sticker_id] = f'<g stroke-linecap="round" stroke-linejoin="round">{art.strip()}</g>'
        records[sticker_id] = {'label': title, 'use': use}

    canvas = (280 + 2 * SOURCE_MARGIN, 211 + 2 * SOURCE_MARGIN)
    artwork, silhouette, bounds = {}, {}, {}
    with tempfile.TemporaryDirectory(prefix='aisee-sticker-render-') as temporary:
        folder = Path(temporary)
        for sticker_id, svg in originals.items():
            artwork[sticker_id] = f'<g transform="translate({SOURCE_MARGIN} {SOURCE_MARGIN})">{svg}</g>'
            (folder/f'{sticker_id}.svg').write_text(document(sticker_id, *canvas, artwork[sticker_id]))
        render(folder)
        for sticker_id in originals:
            with Image.open(folder/f'{sticker_id}.png') as png:
                try:
                    shape, bounds[sticker_id] = contour(png, CUT_BRIDGES.get(sticker_id, ()))
                except AssertionError as error:
                    raise ValueError(f'{sticker_id}: {error}') from error
            silhouette[sticker_id] = f'<g transform="scale({1/SCALE:.10f})">{shape}</g>'

        official_logo = (root/'v5-2/assets/brand-foundations/standard-logo.svg').read_text()
        artwork[LOGO_ID] = f'<g transform="translate(40.4 6.65) scale(2.55)">{official_logo}</g>'
        silhouette[LOGO_ID] = f'<path d="{LOGO_CUT_PATH}"/>'
        bounds[LOGO_ID] = tuple(value*SCALE for value in (24, 28, 422, 152))
        records[LOGO_ID] = {
            'label': '正式 Logo 贴纸', 'outline_reference': 'MWLKL5XI2582M',
            'reference_sha256': 'ca39e14f8564558e7d4bf0b78f2c5d23fa41122a06b60531b4e07f34b8656934',
            'source_sha256': hashlib.sha256(official_logo.encode()).hexdigest(),
        }

        def drawing(sticker_id, guide=False):
            shape = silhouette[sticker_id]
            white = f'<g fill="#FFFFFF">{shape}</g>'
            cut = ''
            if guide:
                width, dashes = ('1.33', '3 2.67') if sticker_id == LOGO_ID else ('4', '9 8')
                cut = f'<g fill="none" stroke="#E93A83" stroke-width="{width}" stroke-dasharray="{dashes}">{shape}</g>'
            return white + artwork[sticker_id] + cut

        for sticker_id in records:
            title = records[sticker_id]['label']
            width, height = (352, 136) if sticker_id == LOGO_ID else (352, 276)
            svg = document(title, width, height, '<g transform="translate(18 18)">' +
                           fit(drawing(sticker_id), bounds[sticker_id], width - 36, height - 36) + '</g>')
            (folder/f'{sticker_id}.svg').write_text(svg)
            records[sticker_id].update(width=width, height=height)

        for sheet in SHEET_IDS:
            guide = sheet == SHEET_IDS[1]
            title = 'A5 贴纸裁切示意' if guide else 'A5 贴纸集合'
            background = '<rect width="740" height="1050" fill="#FAF8EF"/>'
            header = ('<circle cx="47" cy="58" r="13" fill="#C9FE12"/>'
                      '<g fill="#111111" font-family="Arial, sans-serif">'
                      '<text x="72" y="67" font-weight="700" font-size="30">aisee Stickers</text>'
                      f'<text x="38" y="100" font-size="16">{"A5 / CUT GUIDE" if guide else "A5 / SEE CREW &amp; PROPS"}</text></g>')
            pieces = []
            for index, sticker_id in enumerate(STICKER_SEQUENCE):
                x, y = 31 + index % 3 * 233, 133 + index // 3 * 215
                sticker = fit(drawing(sticker_id, guide), bounds[sticker_id], 208, 190)
                pieces.append(f'<g transform="translate({x} {y})">{prefix_ids(sticker, sticker_id)}</g>')
            footer = ('<path d="M38 1009H702" stroke="#111111" stroke-opacity=".2"/>'
                      '<text x="38" y="1033" fill="#111111" font-family="Arial, sans-serif" font-size="14">aisee / aisee.live</text>')
            (folder/f'{sheet}.svg').write_text(document(title, 740, 1050, background+header+''.join(pieces)+footer))
            records[sheet] = {'label': title, 'width': 740, 'height': 1050, 'print_mm': (148, 210),
                              'sheet_members': STICKER_SEQUENCE}
        render(folder)
        for sticker_id, item in records.items():
            svg, png = ((folder/f'{sticker_id}.{fmt}').read_bytes() for fmt in ('svg', 'png'))
            if sticker_id in SHEET_IDS:
                svg = svg.replace(b'width="740" height="1050"', b'width="148mm" height="210mm"', 1)
            ET.fromstring(svg)
            for fmt, contents in (('svg', svg), ('png', png)):
                path = output/f'{sticker_id}.{fmt}'
                if not path.exists() or path.read_bytes() != contents:
                    path.write_bytes(contents)
            files[sticker_id] = {'svg': data(svg), 'png': data(png, 'image/png')}
    (output/'manifest.json').write_text(json.dumps(records, ensure_ascii=False, indent=2)+'\n')
    return records
