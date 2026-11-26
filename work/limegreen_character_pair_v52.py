"""Two avatar-based lime-green characters, drawn from the supplied See Crew poses."""
import copy
import hashlib
import json
import xml.etree.ElementTree as ET


def build_limegreen_pair(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    body_file = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    body = ET.parse(body_file).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    source_file = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    source = ET.parse(source_file)
    avatar = source.find('.//s:g[@id="default-image_2"]', ns)
    assert avatar[0].get('fill') == '#A5D500'
    clip = source.find('.//s:clipPath[@id="clip1_42_10093"]', ns)
    specs = {
        'magnifier': ('拿放大镜', (153, 102),
            '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
            '<path d="M195 139 C213 146 195 159 181 141"/></g>'
            '<g id="magnifier-layer" stroke="#111111" stroke-linecap="round">'
            '<path d="M184 124 L174 150" fill="none" stroke-width="5.5"/>'
            '<circle cx="193" cy="103" r="23" fill="#FFFFFF" fill-opacity="0.5" stroke-width="3.2"/>'
            '<path d="M204 91 Q212 102 204 111" fill="none" stroke="#A5D9D4" stroke-width="2.5"/>'
            '<circle cx="180" cy="139" r="4.4" fill="#FFFCFA" stroke-width="2.6"/></g>'
            '<g fill="none" stroke="#111111" stroke-width="2.2" stroke-linecap="round">'
            '<path d="M205 69 L208 61 M218 77 L225 72"/></g>'),
        'reading': ('认真读书', (148, 108),
            '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
            '<path d="M83 142 Q77 157 101 158 M196 141 Q217 147 202 158"/></g>'
            '<g id="book-layer" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path d="M102 134 Q129 128 154 142 Q179 130 208 131 L202 175 Q179 170 151 180 Q127 171 103 175Z" fill="#FFFADD"/>'
            '<path d="M107 130 Q132 129 154 141 Q176 128 205 127 L201 169 Q176 168 152 178 Q130 168 106 170Z" fill="#FFFCFA"/>'
            '<path d="M154 141 L152 178" fill="none"/>'
            '<path d="M116 142 Q130 142 141 148 M116 150 Q130 150 141 156 M167 144 Q179 139 194 139 M166 152 Q180 147 193 147" fill="none" stroke="#B8BCAD" stroke-width="1.4"/></g>'
            '<g id="hands-layer" fill="#FFFCFA" stroke="#111111" stroke-width="2.6">'
            '<circle cx="103" cy="156" r="4.3"/><circle cx="202" cy="154" r="4.3"/></g>'),
    }
    result = {}
    for pose, (name, (px, py), props) in specs.items():
        eye = copy.deepcopy(avatar[1])
        for parent in eye.iter():
            for child in list(parent):
                if child.tag.endswith('rect') and child.get('fill') == '#111111':
                    parent.remove(child)
                    ET.SubElement(parent, '{'+ns['s']+'}circle', {
                        'id': pose+'-pupil', 'cx': str(32+(px-140)/8.9),
                        'cy': str(29.5856+(py-104)/8.9), 'r': str(9.2/8.9), 'fill': '#111111',
                    })
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>青柠绿小 see · {name}</title>'
            '<desc>身体采用统一圆拱路径，青柠绿取自已有头像；单只杏仁形眼睛、圆形眼珠与细线手臂，道具参考 See Crew 原有动作。</desc>'
            f'<defs>{ET.tostring(clip, encoding="unicode")}</defs>'
            f'<g id="body-layer"><path d="{body}" fill="#A5D500"/></g>'
            f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-32 -29.5856)">{ET.tostring(eye, encoding="unicode")}</g>'
            f'{props}</svg>'
        )
        folder = root/'v5-2/review'
        approval_file = folder/f'avatar-a5d500-{pose}-approval.json'
        approval = json.loads(approval_file.read_text()) if approval_file.exists() else None
        if approval:
            assert approval['svgSha256'] == hashlib.sha256(svg.encode()).hexdigest(), 'Approved lime-green pose must not change silently'
        (folder/f'character-svg/avatar-a5d500-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-a5d500-{pose}-source.json').write_text(json.dumps({
            'id': f'avatar-a5d500-{pose}-review', 'name': name,
            'status': 'approved' if approval else 'pending-user-review', 'approved': bool(approval), 'approval': approval,
            'colour': '#A5D500', 'bodyPath': body, 'bodyHeight': 112.5,
            'baseline': 176, 'bodyTransform': 'none',
            'bodyReference': str(body_file.relative_to(root)),
            'eyeSource': str(source_file), 'eyeNode': 'default-image_2',
            'avatarSources': ['序号28.png', 'circle/序号43.png', 'circle/序号47.png'],
            'actionReference': 'User-provided See Crew V3 '+('A02 / B04 magnifier' if pose=='magnifier' else 'A10 / B11 reading'),
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
