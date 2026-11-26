"""Build logo variants from the official lockup and illustrate their use."""
from copy import deepcopy
from hashlib import sha256
from html import escape
import json
import xml.etree.ElementTree as ET

SVG = '{http://www.w3.org/2000/svg}'


def one_ink_logo(logo, ink):
    ET.register_namespace('', SVG[1:-1])
    official = ET.fromstring(logo)
    body = deepcopy(official[0])
    body.set('fill', ink)
    eye = official.find(f'{SVG}mask/{SVG}g/{SVG}path').get('d')
    pupil = deepcopy(official.find(f'{SVG}g')[1])
    pupil.set('fill', ink)
    pupil.set('clip-path', 'url(#eye-outline)')
    body.set('mask', 'url(#eye-cutout)')
    variant = ET.Element(SVG+'svg', official.attrib)
    defs = ET.SubElement(variant, SVG+'defs')
    eye_clip = ET.SubElement(defs, SVG+'clipPath', {'id': 'eye-outline'})
    ET.SubElement(eye_clip, SVG+'path', {'d': eye})
    cutout = ET.SubElement(defs, SVG+'mask', {'id': 'eye-cutout', 'maskUnits': 'userSpaceOnUse',
                                               'x': '0', 'y': '16', 'width': '30', 'height': '32'})
    ET.SubElement(cutout, SVG+'rect', {'y': '16', 'width': '30', 'height': '32', 'fill': '#FFFFFF'})
    ET.SubElement(cutout, SVG+'path', {'d': eye, 'fill': '#000000'})
    variant.extend((body, pupil))
    for glyph in official.findall(SVG+'path')[1:]:
        path = deepcopy(glyph)
        path.set('fill', ink)
        variant.append(path)
    return ET.tostring(variant, encoding='unicode')


def logo_standards(root, files, data):
    original = (root/'v5-2/assets/brand-foundations/standard-logo.svg').read_text()
    variants = (
        ('brand-standard-logo', '标准组合', '白色或浅色底使用标准组合。', 'light'),
        ('brand-logo-mono', '墨黑单色', '黑白印刷或单色工艺使用墨黑版。', 'light'),
        ('brand-logo-reverse', '反白版', '深色背景或暗色照片上使用反白版。', 'dark'),
    )
    asset_root = root/'v5-2/assets/brand-foundations'
    manifest_path = asset_root/'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    for asset, ink in (('brand-logo-mono', '#111111'), ('brand-logo-reverse', '#FFFFFF')):
        svg = one_ink_logo(original, ink)
        files[asset] = {'svg': data(svg)}
        path = asset_root/f'{asset}.svg'
        path.write_text(svg)
        manifest.append({'file': path.name, 'source': 'standard-logo.svg',
                         'method': f'one-ink variant {ink}; transparent eye cutout',
                         'sha256': sha256(path.read_bytes()).hexdigest()})
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2))

    cards = ''.join(
        f'<figure><div class="logo-rule-art {tone}"><img data-asset-preview="{asset}" width="142" height="64" alt="{name}"></div>'
        f'<figcaption><strong>{name}</strong><p>{rule}</p>'
        '</figcaption></figure>'
        for asset, name, rule, tone in variants
    )
    examples = ''.join(
        f'<figure><div class="logo-rule-art logo-misuse-{effect}"><img data-asset-preview="brand-standard-logo" width="142" height="64" alt=""></div>'
        f'<figcaption>{escape(label)}</figcaption></figure>'
        for effect, label in (('stretch', '禁止拉伸'), ('tilt', '禁止旋转'),
                              ('tint', '禁止自行改色'), ('busy', '禁止放在干扰识别的背景上'))
    )
    diagram = '''<figure class="logo-clearspace">
      <div class="logo-clearspace-plate">
        <div class="logo-clearspace-box">
          <i aria-hidden="true">1X</i><i aria-hidden="true">1X</i><i aria-hidden="true">1X</i><i aria-hidden="true">1X</i>
          <img data-asset-preview="brand-standard-logo" width="142" height="64" alt="组合标志四边各保留 X 的安全空间">
        </div>
        <p class="logo-clearspace-size">X = 单眼图形宽度 ÷ 2（图中为 15 SVG 单位）</p>
      </div>
      <figcaption>以标志可见外沿为基准，四边各保留至少 1X，文字、图案及裁切线置于安全区外。</figcaption>
    </figure>'''
    return (
        '<div class="subsection logo-guidelines"><h3>安全空间与最小尺寸</h3>' + diagram +
        '<dl><div><dt>完整组合标志</dt><dd>数字最小宽度 96 px，印刷最小宽度 25 mm。</dd></div>'
        '<div><dt>独立图形</dt><dd>数字最小宽度 20 px，印刷最小宽度 5 mm。空间不足时优先使用独立图形。</dd></div></dl>'
        '<h3>标准版、单色版与反白版</h3><div class="logo-rule-grid">' + cards + '</div>'
        '<p><a href="#chapter-14">前往第 14 章下载素材</a></p>'
        '<h3>错误用法</h3><div class="logo-rule-grid logo-misuse">' + examples + '</div></div>'
    )
