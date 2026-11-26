"""Graduate and warm-drink poses with fixed body proportions and clear grip points."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_sproutgreen_graduate_coffee_pair(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    source = root/'v5-2/review/character-svg/avatar-d3f6a8-painter-review.svg'
    tree = ET.parse(source)
    body = tree.find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    defs = ET.tostring(tree.find('.//s:defs', ns), encoding='unicode')
    specs = {
        'graduate': ('小小毕业生', (151, 101),
            '<g id="graduate-cap" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path id="cap-band" d="M112 48 H168 V64 Q140 78 112 64Z" fill="#8D57EA"/>'
            '<path id="cap-board" d="M92 47 L140 30 L188 47 L140 64Z" fill="#4353FF"/>'
            '<path d="M140 47 L100 61 V86" fill="none" stroke-width="4.5" stroke-linecap="round"/>'
            '<path d="M140 47 L100 61 V86" fill="none" stroke="#FFE253" stroke-width="2.1" stroke-linecap="round"/>'
            '<circle cx="140" cy="47" r="3.2" fill="#FFE253"/>'
            '<circle cx="100" cy="88" r="3.5" fill="#FFE253"/>'
            '<path d="M97 92 L94 104 Q100 108 106 104 L103 92Z" fill="#FFE253"/>'
            '<path d="M100 95 V103" fill="none" stroke-width="1.5"/></g>'
            '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
            '<path d="M198 138 Q218 130 217 113"/></g>'
            '<circle id="hand" cx="217" cy="109.5" r="4.5" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'),
        'coffee': ('暖暖一杯', (153, 105),
            '<path id="cup-arm" d="M198 132 C198 139 204 145 210 142" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'
            '<g id="cup-handle" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
            '<path d="M226 133 C206 126 202 155 226 154 V148 C214 150 214 137 226 139Z" fill="#A7CBF6"/></g>'
            '<g id="cup-layer" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
            '<path d="M225 129 H253 V153 Q253 160 246 160 H232 Q225 160 225 153Z" fill="#FC594C"/>'
            '<ellipse cx="239" cy="129" rx="14" ry="4" fill="#FFFADD"/>'
            '<path d="M239 138 L241 142 L246 143 L242 147 L243 152 L239 149 L235 152 L236 147 L232 143 L237 142Z" fill="#FFE253" stroke-width="1.6"/></g>'
            '<circle id="cup-hand" cx="210" cy="142" r="4.3" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'
            '<g id="steam" fill="none" stroke="#111111" stroke-width="1.8" stroke-linecap="round">'
            '<path d="M235 119 C229 115 240 111 235 107 M246 119 C240 115 251 111 246 107"/></g>'),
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
            '<desc>保持浅芽绿身体路径、颜色、身高和基线，配饰参考 See Crew 毕业帽与咖啡杯动作；手臂、道具及圆球手按遮挡顺序分层。</desc>'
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
            'actionReference': 'User-provided See Crew V3 B22 graduate' if pose=='graduate' else 'User-provided See Crew V3 A16 coffee',
            'accessoryColours': ['#4353FF', '#8D57EA', '#FFE253', '#FC594C', '#A7CBF6'],
            'gripAnchor': [210, 142] if pose=='coffee' else None,
            'revision': 'Symmetric cap board and centered band; cup moved outwards, near-side handle between body and cup, arm extends outward directly to the handle grip',
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
