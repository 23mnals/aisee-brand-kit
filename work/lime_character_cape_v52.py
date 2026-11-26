"""A clear cape pose based on the user's See Crew reference."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_lime_cape(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    reference = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    tree = ET.parse(reference)
    body = tree.find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    eye = tree.find('.//s:g[@id="eye-layer"]', ns)
    pupil = eye.find('.//s:circle[@id="wave-pupil"]', ns)
    pupil.set('id', 'cape-pupil')
    pupil.set('cx', str(368+(154-140)/8.9))
    pupil.set('cy', str(29.5856+(102-104)/8.9))
    defs = ET.tostring(tree.find('.//s:defs', ns), encoding='unicode')
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
        '<title>柠檬绿小 see · 小小超人 · 审阅稿</title>'
        '<desc>参考用户提供的 See Crew 黄色披风动作。柠檬绿身体路径、身高、体型和基线保持一致；黄色披风向后扬，单手叉腰，圆形眼珠看向前方。</desc>'
        f'{defs}'
        '<g id="cape-layer" stroke="#111111" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M88 119 C68 115 53 128 28 138 C20 141 19 150 30 150 C40 146 42 150 44 157 C46 164 54 157 60 164 C65 170 73 163 82 168 C95 158 103 137 88 119Z" fill="#FFE253"/>'
        '<path d="M80 129 C64 132 48 140 36 143 M79 141 C69 146 65 153 61 158" fill="none" stroke="#D9B827" stroke-width="1.6"/></g>'
        f'<g id="body-layer"><path d="{body}" fill="#C9FE12"/></g>'
        f'{ET.tostring(eye, encoding="unicode")}'
        '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M198 134 C220 131 222 152 207 151"/></g>'
        '<g id="hands-and-clasp" fill="#FFFCFA" stroke="#111111" stroke-width="2.6">'
        '<circle id="cape-clasp" cx="83" cy="126" r="4.4"/>'
        '<circle id="hand" cx="206" cy="151" r="4.2"/></g>'
        '<g id="wind" fill="none" stroke="#111111" stroke-width="2.2" stroke-linecap="round">'
        '<path d="M35 109 L19 105 M32 118 L13 118"/></g>'
        '</svg>'
    )
    approval_file = root/'v5-2/review/avatar-c9fe12-cape-approval.json'
    approval = json.loads(approval_file.read_text()) if approval_file.exists() else None
    if approval:
        assert approval['svgSha256'] == hashlib.sha256(svg.encode()).hexdigest(), 'Approved cape must not change silently'
    folder = root/'v5-2/review'
    (folder/'character-svg/avatar-c9fe12-cape-review.svg').write_text(svg)
    (folder/'avatar-c9fe12-cape-source.json').write_text(json.dumps({
        'id': 'avatar-c9fe12-cape-review', 'name': '小小超人',
        'status': 'approved' if approval else 'pending-user-review', 'approved': bool(approval), 'approval': approval,
        'colour': '#C9FE12', 'bodyPath': body, 'bodyHeight': 112.5,
        'baseline': 176, 'bodyTransform': 'none',
        'bodyReference': str(reference.relative_to(root)),
        'actionReference': 'User-provided See Crew V3: B13-hero-cape / yellow cape pose',
        'referenceImages': [
            '/Users/ccbakala/Library/Mobile Documents/com~apple~CloudDocs/eagle文档/我的灵感.library/images/MWDCPAOB54ZFH.info/AISEE See Crew V3 · see-crew-24-pupils-fixed · 20261112-173357 · 4b91c1.png',
            '/Users/ccbakala/Library/Mobile Documents/com~apple~CloudDocs/eagle文档/我的灵感.library/images/MWDCPAQLLF7NH.info/AISEE See Crew V3 · characters-overview · 20261112-173357 · e87ab7.png',
        ],
        'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'], 'visibleArms': 1,
        'changes': ['黄色披风向后扬', '单手叉腰', '眼神向前'],
        'gazeMustMatchAvatar': False,
        'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        'method': 'Exact approved shared body and original vector eye; cape and hand-fitted arm based on supplied pose reference',
    }, ensure_ascii=False, indent=2))
    return svg
