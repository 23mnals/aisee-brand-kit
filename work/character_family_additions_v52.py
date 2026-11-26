"""Seven poses that bring the four started avatar families to six each."""
import copy
import hashlib
import json
import xml.etree.ElementTree as ET

from freshgreen_daily_four_v52 import arm, hand

FAMILIES = {
    'paleyellow': ('fceb63', '浅黄', 'letter', [('tray', '端点心'), ('pinwheel', '转风车')]),
    'brightyellow': ('ffdd06', '亮黄', 'bubbles', [('bell', '摇摇铃'), ('blocks', '搭积木')]),
    'palecyan': ('90f4f8', '浅青', 'soup', [('shell', '听听海')]),
    'paleblue': ('a7cbf6', '浅蓝', 'paint', [('row', '划小船'), ('lantern', '提盏灯')]),
}


def build_character_family_additions(root):
    ink = 'stroke="#111111" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"'

    tray = (
        arm('left-arm', 'M82 139 C84 151 95 160 106 155')
        + arm('right-arm', 'M197 139 C192 151 183 160 173 155')
        + f'<g id="dessert-tray" transform="translate(0 4)" {ink}>'
        '<path d="M102 147 H177 Q174 157 162 158 H116 Q105 157 102 147Z" fill="#8D57EA"/>'
        '<path d="M114 133 H137 L134 147 H118Z" fill="#FC594C"/>'
        '<path d="M112 134 Q112 129 117 128 Q117 122 123 122 Q129 117 133 124 Q139 124 139 134Z" fill="#FF88B5"/>'
        '<path d="M144 134 H166 V140 Q166 147 159 147 H151 Q144 147 144 140Z" fill="#90F4F8"/>'
        '<path d="M167 135 Q176 134 172 141 Q170 144 165 143" fill="none" stroke-width="2"/>'
        '<circle cx="126" cy="120" r="3.2" fill="#FC594C" stroke-width="1.5"/></g>'
        + hand('left-hand', 106, 155) + hand('right-hand', 173, 155)
    )
    pinwheel = (
        arm('left-arm', 'M82 139 C73 145 66 143 64 136')
        + arm('right-arm', 'M197 139 C205 145 213 138 215 129')
        + f'<g id="pinwheel" {ink}>'
        '<path d="M215 144 L217 84" fill="none" stroke="#8D57EA" stroke-width="5"/>'
        '<path d="M217 84 Q202 82 194 64 Q209 66 217 84Z" fill="#FF88B5"/>'
        '<path d="M217 84 Q218 68 237 61 Q236 77 217 84Z" fill="#4353FF"/>'
        '<path d="M217 84 Q234 85 242 101 Q228 101 217 84Z" fill="#FC594C"/>'
        '<path d="M217 84 Q216 101 199 109 Q199 94 217 84Z" fill="#90F4F8"/>'
        '<circle cx="217" cy="84" r="4" fill="#FFFADD"/></g>'
        + hand('left-hand', 64, 136) + hand('right-hand', 215, 129)
        + '<path d="M248 78 Q252 85 249 91 M192 99 Q187 92 189 87" fill="none" stroke="#111111" stroke-width="1.8" stroke-linecap="round"/>'
    )
    bell = (
        arm('left-arm', 'M82 139 C77 146 69 144 67 137')
        + arm('right-arm', 'M197 139 C202 137 204 128 209 124 Q213 120 218 121')
        + f'<g id="handbell" transform="translate(5 0) rotate(-14 213 121)" {ink}>'
        '<rect x="209" y="106" width="8" height="22" rx="3" fill="#4353FF"/>'
        '<path d="M193 151 Q200 145 200 137 Q200 127 213 126 Q226 127 226 137 Q226 145 233 151Z" fill="#FF88B5"/>'
        '<ellipse cx="213" cy="151" rx="20" ry="4.7" fill="#8D57EA"/>'
        '<circle cx="213" cy="155" r="3.6" fill="#FFFADD" stroke-width="1.8"/>'
        '<path d="M205 141 Q205 135 209 133" stroke="#FFFADD" stroke-width="2" fill="none"/></g>'
        + hand('left-hand', 67, 137) + hand('right-hand', 218, 121)
        + '<path d="M247 140 Q251 146 248 152 M255 140 Q259 148 255 155" fill="none" stroke="#111111" stroke-width="1.8" stroke-linecap="round"/>'
    )
    blocks = (
        arm('left-arm', 'M82 139 C87 151 94 154 102 151')
        + arm('right-arm', 'M197 139 C192 146 184 141 178 131')
        + f'<g id="building-blocks" {ink}>'
        '<path d="M101 145 H126 V171 H101Z" fill="#90F4F8"/>'
        '<path d="M128 145 H155 V171 H128Z" fill="#FF88B5"/>'
        '<path d="M111 126 H145 V144 H111Z" fill="#4353FF"/>'
        '<path d="M113 158 H118 M138 157 L146 163" stroke="#FFFCFA" stroke-width="1.65"/>'
        '<path d="M155 137 L169 115 L184 137Z" fill="#8D57EA"/>'
        '<path d="M163 132 L169 123" stroke="#FFFCFA" stroke-width="1.7"/></g>'
        + hand('left-hand', 102, 151) + hand('right-hand', 178, 131)
    )
    shell = (
        arm('left-arm', 'M82 139 C75 145 68 143 65 137')
        + arm('right-arm', 'M197 139 C205 137 207 125 209 116')
        + f'<g id="seashell" transform="rotate(16 211 111)" {ink}>'
        '<path d="M207 117 Q194 113 192 101 Q190 96 195 93 Q198 90 201 93 Q203 87 208 89 Q213 84 218 89 Q224 86 227 92 Q233 91 234 97 Q233 110 219 118 L219 123 H207Z" fill="#FF88B5"/>'
        '<path d="M208 114 L199 96 M212 113 L209 94 M216 113 L218 93 M219 114 L226 97" fill="none" stroke="#FC594C" stroke-width="1.7"/></g>'
        + hand('left-hand', 65, 137) + hand('right-hand', 209, 116)
        + '<path d="M240 82 Q245 85 246 91 M246 76 Q253 81 254 89" fill="none" stroke="#111111" stroke-width="1.8" stroke-linecap="round"/>'
    )
    row_far = arm('far-arm', 'M194 139 C201 147 216 154 216 141')
    row = (
        f'<g id="rowboat" {ink}>'
        '<path d="M73 157 Q122 167 182 163 Q215 161 237 153 Q224 180 208 185 Q144 195 95 184 Q82 178 73 157Z" fill="#FC594C"/>'
        '<path d="M76 162 Q145 177 232 160" fill="none" stroke="#FFFADD" stroke-width="2.3"/>'
        '<path d="M56 188 Q62 184 68 188 T80 188 M219 192 Q225 188 231 192 T243 192" fill="none" stroke="#4353FF" stroke-width="1.7"/></g>'
        + arm('near-arm', 'M136 139 C135 153 123 159 113 165')
        + f'<g id="paddle" {ink}>'
        '<path d="M62 175 L221 137 Q225 136 226 139 Q225 141 222 142 L64 180Z" fill="#FFFADD"/>'
        '<path d="M66 173 Q52 169 40 176 Q32 181 36 186 Q46 192 62 181 L68 178Z" fill="#8D57EA"/></g>'
        + hand('near-hand', 113, 165) + hand('far-hand', 216, 141)
    )
    lamp_far = arm('far-arm', 'M90 139 C82 145 75 143 72 136')
    lamp = (
        arm('near-arm', 'M165 139 C177 143 188 135 195 119')
        + f'<g id="lantern" {ink}>'
        '<path d="M183 138 V128 Q183 119 193 119 Q204 119 204 129 V138" fill="none" stroke-width="2.7"/>'
        '<path d="M183 138 H204 L209 159 Q209 165 203 165 H184 Q178 165 178 159Z" fill="#FFDD06"/>'
        '<path d="M188 139 L185 159 M199 139 L202 159" fill="none" stroke="#FC594C" stroke-width="1.8"/>'
        '<path d="M179 158 H208 L210 164 Q210 167 206 167 H183 Q178 167 178 164Z" fill="#8D57EA"/>'
        '<path d="M183 138 H204" fill="none" stroke-width="2.8"/></g>'
        + hand('near-hand', 195, 119) + hand('far-hand', 72, 136)
        + '<path d="M216 130 L221 126 M221 138 H227 M220 148 L225 150" fill="none" stroke="#111111" stroke-width="1.8" stroke-linecap="round"/>'
    )

    poses = {
        'tray': ('', tray, (142, 110), '两手从托盘两边托住盘沿。'),
        'pinwheel': ('', pinwheel, (153, 102), '手握风车杆，叶片在上方旋转。'),
        'bell': ('', bell, (154, 106), '抬起手从侧面握住铃柄。'),
        'blocks': ('', blocks, (149, 110), '一手稳住底座，另一手正要放下三角积木。'),
        'shell': ('', shell, (153, 103), '手握贝壳底部，把壳举到头侧。'),
        'row': (row_far, row, (171, 104), '转向划船，双手分开握桨，桨斜跨船缘。'),
        'lantern': (lamp_far, lamp, (167, 107), '侧身提灯，手压住提环，灯垂在握点下方。'),
    }
    ns = '{http://www.w3.org/2000/svg}'
    ET.register_namespace('', ns[1:-1])
    review = root/'v5-2/review'
    svgs = review/'character-svg'
    result = {}
    for family, (hex_key, group, template, names) in FAMILIES.items():
        reference = f'avatar-{hex_key}-{template}'
        base = ET.parse(svgs/f'{reference}-review.svg').getroot()
        origin = json.loads((review/f'{reference}-source.json').read_text())
        for pose, name in names:
            behind, artwork, (x, y), contact = poses[pose]
            eye = copy.deepcopy(base.find(f'{ns}g[@id="eye-layer"]'))
            pupil = eye.find(f'{ns}circle[@id="pupil"]')
            if pupil is None:
                pupil = next(circle for circle in eye.iter(f'{ns}circle') if circle.get('id', '').endswith('-pupil'))
                cx, cy = float(pupil.get('cx')), float(pupil.get('cy'))
                if family == 'brightyellow':
                    cx, cy = 464, 29.5856
                elif family == 'palecyan':
                    cx, cy = 80, 29.5856
                else:
                    transform = eye.get('transform')
                    cx = float(transform.split('translate(-')[-1].split()[0])
                    cy = 29.5856
                pupil.attrib.update(cx=str(cx+(x-140)/8.9), cy=str(cy+(y-104)/8.9))
            else:
                pupil.attrib.update(cx=str(x), cy=str(y))
            body = base.find(f'{ns}g[@id="body-layer"]')
            definitions = base.find(f'{ns}defs')
            svg = (
                '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
                f'<title>{group}小 see · {name}</title>{ET.tostring(definitions, encoding="unicode")}'
                f'{behind}{ET.tostring(body, encoding="unicode")}{ET.tostring(eye, encoding="unicode")}'
                f'{artwork}</svg>'
            )
            stem = f'avatar-{hex_key}-{pose}'
            (svgs/f'{stem}-review.svg').write_text(svg)
            (review/f'{stem}-source.json').write_text(json.dumps({
                'id':stem+'-review', 'family':group, 'name':name, 'colour':'#'+hex_key.upper(),
                'bodyHeight':112.5, 'baseline':176, 'shoulderY':139,
                'view': 'right-three-quarter' if family == 'paleblue' else 'front',
                'avatarSources':origin.get('avatarSources', origin.get('familyAvatarSources', [])),
                'template':f'v5-2/review/character-svg/{reference}-review.svg',
                'contact':contact, 'svgSha256':hashlib.sha256(svg.encode()).hexdigest(),
                'status':'pending-user-review', 'approved':False,
            }, ensure_ascii=False, indent=2)+'\n')
            result[f'avatar-{family}-{pose}'] = svg
    return result
