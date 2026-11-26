"""See Crew surprise-box pose using the exact approved lime body."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_lime_box(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    reference = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    tree = ET.parse(reference)
    body = tree.find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    eye = tree.find('.//s:g[@id="eye-layer"]', ns)
    pupil = eye.find('.//s:circle[@id="wave-pupil"]', ns)
    pupil.set('id', 'box-pupil')
    pupil.set('cx', str(368+(149-140)/8.9))
    pupil.set('cy', str(29.5856+(102-104)/8.9))
    defs = ET.tostring(tree.find('.//s:defs', ns), encoding='unicode')
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
        '<title>柠檬绿小 see · 惊喜开箱 · 审阅稿</title>'
        '<desc>参考 See Crew 惊喜纸箱动作。身体轮廓、颜色和高度不变，以纸箱遮住身体下部，两只圆球手搭在箱沿，视线向右上。</desc>'
        f'{defs}<g id="body-layer"><path d="{body}" fill="#C9FE12"/></g>'
        f'{ET.tostring(eye, encoding="unicode")}'
        '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
        '<path d="M84 130 Q82 137 96 138 M194 130 Q197 137 184 138"/></g>'
        '<g id="box-layer" stroke="#111111" stroke-width="2.8" stroke-linejoin="round">'
        '<path d="M73 141 L143 135 L208 141 L208 176 L73 176Z" fill="#FFFADD"/>'
        '<path d="M73 141 L57 150 L96 160 L112 142Z" fill="#FFFCFA"/>'
        '<path d="M143 135 L208 141 L224 155 L161 151Z" fill="#FFFCFA"/>'
        '<path d="M112 142 L112 176" fill="none"/>'
        '<path d="M161 154 L165 161 L173 162 L167 168 L168 175 L161 171 L154 175 L155 168 L149 162 L157 161Z" fill="#FFE253" stroke-width="2.2" transform="translate(0 -4)"/></g>'
        '<g id="hands-layer" fill="#FFFCFA" stroke="#111111" stroke-width="2.6">'
        '<circle cx="96" cy="139" r="4.3"/><circle cx="184" cy="139" r="4.3"/></g>'
        '<g id="surprise-layer" fill="none" stroke="#111111" stroke-width="2.2" stroke-linecap="round">'
        '<path d="M194 78 L200 72 M204 88 L214 85"/></g></svg>'
    )
    folder = root/'v5-2/review'
    (folder/'character-svg/avatar-c9fe12-box-review.svg').write_text(svg)
    (folder/'avatar-c9fe12-box-source.json').write_text(json.dumps({
        'id': 'avatar-c9fe12-box-review', 'name': '惊喜开箱',
        'status': 'pending-user-review', 'approved': False,
        'colour': '#C9FE12', 'bodyPath': body, 'bodyHeight': 112.5,
        'baseline': 176, 'bodyTransform': 'none',
        'bodyReference': str(reference.relative_to(root)),
        'actionReference': 'User-provided See Crew V3 A21 / B09 surprise-box pose',
        'referenceImage': '/Users/ccbakala/Library/Mobile Documents/com~apple~CloudDocs/eagle文档/我的灵感.library/images/MWDCPAQLLF7NH.info/AISEE See Crew V3 · characters-overview · 20261112-173357 · e87ab7.png',
        'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
        'changes': ['从打开的纸箱探出身体', '两手搭着箱沿', '眼神向右上'],
        'occlusion': 'Box overlays lower body; original body path is preserved without any scaling or deformation',
        'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
    }, ensure_ascii=False, indent=2))
    return svg
