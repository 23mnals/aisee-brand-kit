"""Camera and astronaut variants with explicit prop layers and fixed body geometry."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_limegreen_camera_space_pair(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    source = root/'v5-2/review/character-svg/avatar-a5d500-magnifier-review.svg'
    tree = ET.parse(source)
    body = tree.find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    defs = ET.tostring(tree.find('.//s:defs', ns), encoding='unicode')
    helmet = 'M64 168 C43 101 72 40 137 39 C202 38 235 102 218 168 L208 168 C223 106 195 49 137 49 C80 50 55 106 74 168Z'
    rear = {
        'camera': '',
        'space': '<g id="helmet-shell" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
                 f'<path d="{helmet}" fill="#A7CBF6"/>'
                 '<path d="M79 75 Q98 49 125 47 M72 87 L75 81" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/></g>',
    }
    specs = {
        'camera': ('咔嚓一下', (151, 106),
            '<g id="camera-strap" fill="none" stroke-linecap="round">'
            '<path d="M82 130 Q137 170 196 130" stroke="#111111" stroke-width="5"/>'
            '<path d="M82 130 Q137 170 196 130" stroke="#FF88B5" stroke-width="2.5"/></g>'
            '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
            '<path d="M82 145 Q98 160 116 146 M197 141 Q208 150 194 152"/></g>'
            '<g id="camera-layer" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<rect x="125" y="125" width="22" height="12" rx="3" fill="#FF88B5"/>'
            '<rect x="114" y="132" width="82" height="44" rx="6" fill="#8D57EA"/>'
            '<rect x="122" y="139" width="11" height="7" rx="1.5" fill="#A7CBF6" stroke-width="1.6"/>'
            '<circle cx="159" cy="154" r="16" fill="#FFE253"/>'
            '<circle cx="159" cy="154" r="10" fill="#111111" stroke-width="1.6"/>'
            '<circle cx="156" cy="151" r="3" fill="#FFFFFF" stroke="none"/>'
            '<circle cx="185" cy="140" r="2.5" fill="#FFE253" stroke="none"/></g>'
            '<g id="hands-layer" fill="#FFFCFA" stroke="#111111" stroke-width="2.6">'
            '<circle cx="115" cy="147" r="4.3"/><circle cx="196" cy="151" r="4.3"/></g>'
            '<path d="M214 102 Q217 112 224 115 Q216 118 213 126 Q210 118 202 115 Q210 112 214 102Z" fill="#FFE253" stroke="#111111" stroke-width="2.2" stroke-linejoin="round"/>'),
        'space': ('星际漫游', (151, 100),
            '<defs><clipPath id="space-collar-clip"><path d="M64 166 H218 L214 179 H68Z"/></clipPath></defs>'
            '<g id="helmet-collar" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path d="M64 166 H218 L214 179 H68Z" fill="#8D57EA" stroke="none"/>'
            '<g clip-path="url(#space-collar-clip)"><path d="M65 172.5 H217" fill="none" stroke="#FF88B5" stroke-width="4"/></g>'
            '<path d="M64 166 H218 L214 179 H68Z" fill="none"/></g>'
            '<g id="antenna" stroke="#111111" stroke-width="2.2" stroke-linecap="round">'
            '<path d="M193 59 L207 42" fill="none"/>'
            '<circle cx="209" cy="39" r="5" fill="#FC594C"/></g>'
            '<g id="stars" fill="#FFE253" stroke="#111111" stroke-width="2.2" stroke-linejoin="round">'
            '<path d="M44 86 Q47 96 53 99 Q46 102 43 111 Q40 102 33 99 Q40 96 44 86Z"/>'
            '<path d="M241 126 Q244 134 250 137 Q243 140 240 148 Q237 140 231 137 Q238 134 241 126Z"/></g>'),
    }
    result = {}
    for pose, (name, (px, py), props) in specs.items():
        eye = tree.find('.//s:g[@id="eye-layer"]', ns)
        pupil = eye.find('.//s:circle', ns)
        pupil.set('id', pose+'-pupil')
        pupil.set('cx', str(32+(px-140)/8.9))
        pupil.set('cy', str(29.5856+(py-104)/8.9))
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>青柠绿小 see · {name}</title>'
            '<desc>青柠绿身体沿用相同路径、高度和基线，配饰参考 See Crew 相机与宇航员，采用蓝紫粉黄撞色；条纹裁在配饰外轮廓内。</desc>'
            f'{defs}{rear[pose]}<g id="body-layer"><path d="{body}" fill="#A5D500"/></g>'
            f'{ET.tostring(eye, encoding="unicode")}{props}</svg>'
        )
        folder = root/'v5-2/review'
        (folder/f'character-svg/avatar-a5d500-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-a5d500-{pose}-source.json').write_text(json.dumps({
            'id': f'avatar-a5d500-{pose}-review', 'name': name, 'status': 'pending-user-review',
            'approved': False, 'colour': '#A5D500', 'bodyPath': body,
            'bodyHeight': 112.5, 'baseline': 176, 'bodyTransform': 'none',
            'reference': str(source.relative_to(root)),
            'actionReference': 'User-provided See Crew V3 B19 camera' if pose=='camera' else 'User-provided See Crew V3 B20 astronaut',
            'accessoryColours': ['#8D57EA', '#FF88B5', '#A7CBF6', '#FFE253', '#FC594C'],
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
