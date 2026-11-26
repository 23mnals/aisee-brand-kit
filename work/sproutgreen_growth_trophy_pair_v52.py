"""Growth and trophy poses with explicit body, arm, prop, and grip ordering."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_sproutgreen_growth_trophy_pair(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    source = root/'v5-2/review/character-svg/avatar-d3f6a8-painter-review.svg'
    tree = ET.parse(source)
    body = tree.find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    defs = ET.tostring(tree.find('.//s:defs', ns), encoding='unicode')
    specs = {
        'growth': ('小芽冒头', (142, 101),
            '<g id="sprout-layer" stroke="#111111" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M139 54 C122 56 107 43 110 33 C124 30 138 40 139 54Z" fill="#43C65D"/>'
            '<path d="M139 52 C137 36 153 29 169 29 C173 43 158 55 139 52Z" fill="#C9FE12"/>'
            '<path d="M139 64 V50 M139 52 L122 41 M139 50 L158 37" fill="none"/></g>'
            '<g id="bow-layer" stroke="#111111" stroke-width="2.2" stroke-linejoin="round">'
            '<path d="M138 135 L125 128 V145 L138 139Z" fill="#FF88B5"/>'
            '<path d="M142 135 L155 128 V145 L142 139Z" fill="#8D57EA"/>'
            '<circle cx="140" cy="137" r="4" fill="#FFE253"/></g>'
            '<g id="arms-layer" stroke="#111111" stroke-width="2.8" stroke-linecap="round" fill="none">'
            '<path d="M82 138 Q63 136 63 120 M198 137 Q219 132 219 116"/></g>'
            '<g id="hands-layer" fill="#FFFCFA" stroke="#111111" stroke-width="2.6">'
            '<circle cx="63" cy="116.5" r="4.5"/><circle cx="219" cy="112.5" r="4.5"/></g>'),
        'trophy': ('捧起奖杯', (154, 105),
            '<path id="trophy-arm" d="M197 136 C215 139 225 124 221 109.3" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'
            '<g id="raised-trophy" transform="translate(0 -56)">'
            '<g id="trophy-layer" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
            '<path d="M205 107 C188 101 185 125 209 128 L210 122 C197 122 195 109 205 113Z" fill="#FFE253"/>'
            '<path d="M237 107 C254 101 257 125 233 128 L232 122 C245 122 247 109 237 113Z" fill="#FFE253"/>'
            '<rect x="217" y="130" width="8" height="24" fill="#8D57EA"/>'
            '<path d="M204 103 H238 L235 123 Q233 134 221 134 Q209 134 207 123Z" fill="#FFE253"/>'
            '<path d="M221 110 L224 116 L230 117 L225 121 L226 127 L221 124 L216 127 L217 121 L212 117 L218 116Z" fill="#FC594C" stroke-width="1.6"/>'
            '<rect x="208" y="153" width="26" height="8" rx="2" fill="#A7CBF6"/></g>'
            '</g><circle id="trophy-hand" cx="221" cy="109.3" r="4.3" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'),
    }
    result = {}
    for pose, (name, (px, py), props) in specs.items():
        eye = tree.find('.//s:g[@id="eye-layer"]', ns)
        pupil = eye.find('.//s:circle', ns)
        pupil.set('id', pose+'-pupil')
        pupil.set('cx', str(560+(px-140)/8.9))
        pupil.set('cy', str(29.5856+(py-104)/8.9))
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>浅芽绿小 see · {name}</title>'
            '<desc>保持浅芽绿身体路径、颜色、身高和基线。小芽款参考 See Crew 新芽动作；奖杯款向上托举，圆球手从下方托住奖杯底座，手臂直接连接支撑点。</desc>'
            f'{defs}<g id="body-layer"><path d="{body}" fill="#D3F6A8"/></g>'
            f'{ET.tostring(eye, encoding="unicode")}{props}</svg>'
        )
        folder = root/'v5-2/review'
        approval_file = folder/f'avatar-d3f6a8-{pose}-approval.json'
        approval = json.loads(approval_file.read_text()) if approval_file.exists() else None
        if approval:
            assert approval['svgSha256'] == hashlib.sha256(svg.encode()).hexdigest(), 'Approved sprout-green pose must not change silently'
        (folder/f'character-svg/avatar-d3f6a8-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-d3f6a8-{pose}-source.json').write_text(json.dumps({
            'id': f'avatar-d3f6a8-{pose}-review', 'name': name,
            'status': 'approved' if approval else 'pending-user-review', 'approved': bool(approval), 'approval': approval, 'colour': '#D3F6A8',
            'bodyPath': body, 'bodyHeight': 112.5, 'baseline': 176, 'bodyTransform': 'none',
            'reference': str(source.relative_to(root)),
            'actionReference': 'User-provided See Crew V3 B12 sprout' if pose=='growth' else 'See Crew raised-prop gesture with a trophy variation',
            'accessoryColours': ['#43C65D', '#C9FE12', '#FF88B5', '#8D57EA', '#FFE253', '#FC594C', '#A7CBF6'],
            'gripAnchor': [221, 109.3] if pose=='trophy' else None,
            'propTransform': 'translate(0 -56)' if pose=='trophy' else None,
            'contact': 'Hand top y105 touches trophy base bottom y105' if pose=='trophy' else None,
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
