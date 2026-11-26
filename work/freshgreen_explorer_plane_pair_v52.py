"""Explorer and paper-plane poses with worn goggles and an explicitly released prop."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_freshgreen_explorer_plane_pair(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    source = root/'v5-2/review/character-svg/avatar-43c65d-announce-review.svg'
    tree = ET.parse(source)
    body = tree.find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    defs = ET.tostring(tree.find('.//s:defs', ns), encoding='unicode')
    specs = {
        'explorer': ('小小探险家', (151, 103),
            '<path id="goggle-arm" d="M198 130 C214 116 201 98 181 85" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'
            '<g id="goggles-layer" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path id="forehead-band" d="M101 81 Q139 62 177 81 L175 89 Q139 70 103 89Z" fill="#FC594C"/>'
            '<path d="M136 78 Q139 75 142 78" fill="none" stroke-width="4"/>'
            '<g transform="rotate(-8 121 78)">'
            '<ellipse cx="121" cy="78" rx="18" ry="10.5" fill="#FFE253"/>'
            '<ellipse cx="121" cy="78" rx="12" ry="6.5" fill="#A7CBF6" stroke-width="1.7"/></g>'
            '<g transform="rotate(8 157 78)">'
            '<ellipse cx="157" cy="78" rx="18" ry="10.5" fill="#FFE253"/>'
            '<ellipse cx="157" cy="78" rx="12" ry="6.5" fill="#A7CBF6" stroke-width="1.7"/></g></g>'
            '<circle id="hand" cx="181" cy="85" r="4.3" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'),
        'plane': ('放飞纸飞机', (153, 100),
            '<path id="launch-arm" d="M198 130 C211 130 225 119 234 114" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'
            '<circle id="launch-hand" cx="238" cy="112" r="4.5" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'
            '<g id="flight-path" fill="#111111"><circle cx="245" cy="104" r="1.1"/><circle cx="249" cy="100" r="1.1"/><circle cx="253" cy="95" r="1.1"/></g>'
            '<g id="paper-plane" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
            '<path d="M221 76 L271 52 L255 92 L245 79Z" fill="#FF88B5"/>'
            '<path d="M245 79 L271 52 L255 92Z" fill="#A7CBF6"/></g>'),
    }
    result = {}
    for pose, (name, (px, py), props) in specs.items():
        eye = tree.find('.//s:g[@id="eye-layer"]', ns)
        pupil = eye.find('.//s:circle', ns)
        pupil.set('id', pose+'-pupil')
        pupil.set('cx', str(800+(px-140)/8.9))
        pupil.set('cy', str(29.5856+(py-104)/8.9))
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>鲜绿小 see · {name}</title>'
            '<desc>保留鲜绿身体路径、身高及基线。探险家将护目镜戴在额头，单手轻扶镜带；纸飞机款是松手后放飞的瞬间，飞机与手留出间距。</desc>'
            f'{defs}<g id="body-layer"><path d="{body}" fill="#43C65D"/></g>'
            f'{ET.tostring(eye, encoding="unicode")}{props}</svg>'
        )
        folder = root/'v5-2/review'
        (folder/f'character-svg/avatar-43c65d-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-43c65d-{pose}-source.json').write_text(json.dumps({
            'id': f'avatar-43c65d-{pose}-review', 'name': name,
            'status': 'pending-user-review', 'approved': False, 'colour': '#43C65D',
            'bodyPath': body, 'bodyHeight': 112.5, 'baseline': 176, 'bodyTransform': 'none',
            'reference': str(source.relative_to(root)),
            'actionReference': 'User-provided See Crew V3 A14 goggles' if pose=='explorer' else 'User-provided See Crew V3 B23 paper plane',
            'accessoryColours': ['#FC594C', '#FFE253', '#A7CBF6', '#FF88B5'],
            'contact': 'Goggle centers y78 sit below head top y63.5, strap follows forehead; hand touches strap at [181,85]' if pose=='explorer' else 'Arm extends outward/up towards [238,112]; released plane is ahead and above the hand',
            'revision': 'Lowered goggles onto forehead with curved band, shorter adjusting arm; forward launch pose with plane ahead of the hand and separate flight dots',
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
