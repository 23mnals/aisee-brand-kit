"""Fresh-green announcer and gift-holder, preserving the common body and avatar eye."""
import copy
import hashlib
import json
import xml.etree.ElementTree as ET


def build_freshgreen_pair(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    body_file = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    body = ET.parse(body_file).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    source_file = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    source = ET.parse(source_file)
    avatar = source.find('.//s:g[@id="default-image_17"]', ns)
    assert avatar[0].get('fill') == '#43C65D'
    clip = source.find('.//s:clipPath[@id="clip16_42_10093"]', ns)
    specs = {
        'announce': ('播报一下', (153, 104),
            '<path id="megaphone-arm" d="M197 143 C203 152 212 149 216 138" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'
            '<g id="megaphone-layer" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
            '<path d="M211 127 L216 144 L225 140 L219 126Z" fill="#A7CBF6"/>'
            '<path d="M202 118 L239 107 V139 L202 128Z" fill="#8D57EA"/>'
            '<ellipse cx="239" cy="123" rx="7" ry="16" fill="#FFE253"/>'
            '<ellipse cx="239" cy="123" rx="3" ry="10" fill="#FF88B5" stroke-width="1.8"/></g>'
            '<circle id="hand" cx="216" cy="138" r="4.3" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'
            '<g id="sound-lines" fill="none" stroke="#111111" stroke-width="2.2" stroke-linecap="round">'
            '<path d="M254 107 L260 101 M258 122 H268 M254 137 L261 142"/></g>'),
        'gift': ('抱个礼物', (149, 107),
            '<g id="arms-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
            '<path d="M82 139 C79 152 99 157 110 149 M196 139 C206 151 186 158 178 149"/></g>'
            '<defs><clipPath id="gift-ribbon-clip"><rect x="110" y="136" width="68" height="40"/></clipPath></defs>'
            '<g id="gift-layer" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
            '<path d="M146 128 C128 131 123 117 130 115 C138 114 143 123 146 128Z" fill="#FFE253"/>'
            '<path d="M146 128 C164 131 169 117 162 115 C154 114 149 123 146 128Z" fill="#FFE253"/>'
            '<rect x="110" y="136" width="68" height="40" fill="#FF88B5" stroke="none"/>'
            '<g clip-path="url(#gift-ribbon-clip)" fill="#FFE253" stroke="none">'
            '<rect x="142" y="136" width="8" height="40"/><rect x="110" y="151" width="68" height="7"/></g>'
            '<rect x="110" y="136" width="68" height="40" fill="none"/>'
            '<rect x="107" y="128" width="74" height="10" rx="1.5" fill="#8D57EA"/>'
            '<rect x="142" y="128" width="8" height="10" fill="#FFE253" stroke="none"/>'
            '<rect x="107" y="128" width="74" height="10" rx="1.5" fill="none"/>'
            '<circle cx="146" cy="127" r="4" fill="#FFE253"/></g>'
            '<g id="hands-layer" fill="#FFFCFA" stroke="#111111" stroke-width="2.6">'
            '<circle cx="110" cy="149" r="4.3"/><circle cx="178" cy="149" r="4.3"/></g>'),
    }
    result = {}
    for pose, (name, (px, py), props) in specs.items():
        if pose == 'gift':
            props = f'<g id="gift-pose" transform="translate(0 7)">{props}</g>'
        eye = copy.deepcopy(avatar[1])
        for parent in eye.iter():
            for child in list(parent):
                if child.tag.endswith('rect') and child.get('fill') == '#111111':
                    parent.remove(child)
                    ET.SubElement(parent, '{'+ns['s']+'}circle', {
                        'id': pose+'-pupil', 'cx': str(800+(px-140)/8.9),
                        'cy': str(29.5856+(py-104)/8.9), 'r': str(9.2/8.9), 'fill': '#111111',
                    })
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>鲜绿小 see · {name}</title>'
            '<desc>颜色来自已有鲜绿头像，保留统一身体路径、身高和基线；手臂直接接到配饰握持点，手在道具近侧，礼盒色带按轮廓裁切。</desc>'
            f'<defs>{ET.tostring(clip, encoding="unicode")}</defs>'
            f'<g id="body-layer"><path d="{body}" fill="#43C65D"/></g>'
            f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-800 -29.5856)">{ET.tostring(eye, encoding="unicode")}</g>'
            f'{props}</svg>'
        )
        folder = root/'v5-2/review'
        (folder/f'character-svg/avatar-43c65d-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-43c65d-{pose}-source.json').write_text(json.dumps({
            'id': f'avatar-43c65d-{pose}-review', 'name': name,
            'status': 'pending-user-review', 'approved': False, 'colour': '#43C65D',
            'bodyPath': body, 'bodyHeight': 112.5, 'baseline': 176, 'bodyTransform': 'none',
            'bodyReference': str(body_file.relative_to(root)),
            'eyeSource': str(source_file), 'eyeNode': 'default-image_17',
            'avatarSources': ['序号37.png', 'circle/序号32.png'],
            'actionReference': 'User-provided See Crew V3 A11 megaphone' if pose=='announce' else 'See Crew two-handed holding gesture, gift-box variation',
            'gripAnchors': [[216, 138]] if pose=='announce' else [[110, 156], [178, 156]],
            'propTransform': 'translate(0 7)' if pose=='gift' else None,
            'accessoryColours': ['#8D57EA', '#FF88B5', '#FFE253', '#A7CBF6'],
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
