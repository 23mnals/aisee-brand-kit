"""Two pale-sprout-green characters based on the existing avatar and See Crew poses."""
import copy
import hashlib
import json
import math
import xml.etree.ElementTree as ET


def build_sproutgreen_pair(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    body_file = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    body = ET.parse(body_file).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    source_file = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    source = ET.parse(source_file)
    avatar = source.find('.//s:g[@id="default-image_12"]', ns)
    assert avatar[0].get('fill') == '#D3F6A8'
    clip = source.find('.//s:clipPath[@id="clip11_42_10093"]', ns)
    ring = 'M57 163 C57 149 95 140 141 140 C187 140 225 149 225 163 C225 177 187 187 141 187 C95 187 57 177 57 163Z M71 158 C71 165 103 170 141 170 C179 170 211 165 211 158 C211 151 179 146 141 146 C103 146 71 151 71 158Z'
    ring_defs = f'<defs><clipPath id="swim-ring-clip"><path d="{ring}" clip-rule="evenodd"/></clipPath><clipPath id="swim-front-clip"><rect x="0" y="158" width="280" height="53"/></clipPath></defs>'
    ring_art = (
        f'<path d="{ring}" fill="#FC594C" fill-rule="evenodd"/>'
        '<g clip-path="url(#swim-ring-clip)" fill="#A7CBF6">'
        '<path d="M76 137 L99 141 L89 190 L64 183Z M131 135 H151 L155 191 H128Z M182 137 L205 145 L220 181 L196 188Z"/></g>'
        f'<path d="{ring}" fill="none" stroke="#111111" stroke-width="2.6" stroke-linejoin="round"/>'
    )
    # The arm is behind the pencil. The hand overlaps the near edge in front.
    pencil_transform = 'translate(12 0) rotate(30 213 132)'
    grip = (209.6, 137)
    grip_x = 225 + (grip[0]-213)*math.cos(math.pi/6) - (grip[1]-132)*math.sin(math.pi/6)
    grip_y = 132 + (grip[0]-213)*math.sin(math.pi/6) + (grip[1]-132)*math.cos(math.pi/6)
    specs = {
        'painter': ('涂涂画画', (153, 105),
            '<g id="beret-layer" transform="translate(-2 5) rotate(-12 138 67)" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path d="M100 65 C87 54 124 42 153 43 C178 44 184 61 174 65 Q136 79 100 65Z" fill="#8D57EA"/>'
            '<path d="M101 64 Q138 76 174 64 L174 70 Q133 82 100 70Z" fill="#FF88B5"/>'
            '<path d="M145 43 Q148 35 155 38" fill="none" stroke-linecap="round"/></g>'
            '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round">'
            f'<path id="pencil-arm" d="M196 141 C203 148 209 144 {grip_x:.6f} {grip_y:.6f}"/></g>'
            f'<g id="pencil-layer" transform="{pencil_transform}" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
            '<path d="M207 151 L213.5 164 L220 151Z" fill="#FFFADD"/>'
            '<rect x="207" y="105" width="13" height="46" fill="#FFE253"/>'
            '<path d="M213.5 116 V147" fill="none" stroke="#FC594C" stroke-width="2.8"/>'
            '<path d="M207 105 V101 Q213.5 95 220 101 V105Z" fill="#FF88B5"/>'
            '<rect x="207" y="105" width="13" height="9" fill="#FFFCFA"/>'
            '<path d="M211 159 L213.5 164 L216 159Z" fill="#111111" stroke-width="1"/></g>'
            f'<g id="grip-layer" transform="{pencil_transform}"><circle id="hand" cx="{grip[0]}" cy="{grip[1]}" r="4.6" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/></g>'),
        'summer': ('夏日漂浮', (151, 101),
            '<g id="sunhat-layer" stroke="#111111" stroke-width="2.6" stroke-linejoin="round">'
            '<path id="sunhat-crown" d="M108 72 L116 42 Q138 35 159 42 L169 72Z" fill="#FFE253"/>'
            '<path id="sunhat-band" d="M111 55 Q139 50 165 55 L169 70 Q139 75 108 70Z" fill="#8D57EA"/>'
            '<path id="sunhat-front-brim" d="M93 68 Q138 74 184 68 L180 75 Q139 84 97 75Z" fill="#FFE253"/></g>'
            f'<g id="swim-ring-front" clip-path="url(#swim-front-clip)">{ring_art}</g>'
            '<path d="M198 132 Q214 137 211 151" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'
            '<circle cx="211" cy="152" r="4.4" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'
            '<g id="water-lines" fill="none" stroke="#4353FF" stroke-width="2.2" stroke-linecap="round">'
            '<path d="M29 170 Q34 166 39 170 T49 170 M231 176 Q236 172 241 176 T251 176"/></g>'),
    }
    result = {}
    for pose, (name, (px, py), props) in specs.items():
        eye = copy.deepcopy(avatar[1])
        for parent in eye.iter():
            for child in list(parent):
                if child.tag.endswith('rect') and child.get('fill') == '#111111':
                    parent.remove(child)
                    ET.SubElement(parent, '{'+ns['s']+'}circle', {
                        'id': pose+'-pupil', 'cx': str(560+(px-140)/8.9),
                        'cy': str(29.5856+(py-104)/8.9), 'r': str(9.2/8.9), 'fill': '#111111',
                    })
        rear = ring_defs + f'<g id="swim-ring-back">{ring_art}</g>' if pose == 'summer' else ''
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>浅芽绿小 see · {name}</title>'
            '<desc>身体颜色来自已有浅芽绿头像，身体路径、高度与基线沿用统一标准；配饰分别参考 See Crew 铅笔与游泳圈动作，使用鲜明撞色并按道具轮廓裁切装饰。</desc>'
            f'<defs>{ET.tostring(clip, encoding="unicode")}</defs>{rear}'
            f'<g id="body-layer"><path d="{body}" fill="#D3F6A8"/></g>'
            f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-560 -29.5856)">{ET.tostring(eye, encoding="unicode")}</g>'
            f'{props}</svg>'
        )
        folder = root/'v5-2/review'
        (folder/f'character-svg/avatar-d3f6a8-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-d3f6a8-{pose}-source.json').write_text(json.dumps({
            'id': f'avatar-d3f6a8-{pose}-review', 'name': name,
            'status': 'pending-user-review', 'approved': False, 'colour': '#D3F6A8',
            'bodyPath': body, 'bodyHeight': 112.5, 'baseline': 176, 'bodyTransform': 'none',
            'bodyReference': str(body_file.relative_to(root)),
            'eyeSource': str(source_file), 'eyeNode': 'default-image_12',
            'avatarSources': ['序号42.png', 'circle/序号37.png'],
            'actionReference': 'User-provided See Crew V3 B08 pencil' if pose=='painter' else 'User-provided See Crew V3 B24 swimming',
            'accessoryColours': ['#8D57EA', '#FF88B5', '#FFE253', '#FC594C', '#A7CBF6'],
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'revision': 'Summer hat front brim slopes down over forehead; no upward-facing oval opening or interior. Ring back behind body and front in foreground.' if pose=='summer' else 'Beret seated against the crown. Forearm passes behind the pencil; white hand overlaps its near edge and shares its transform.',
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
