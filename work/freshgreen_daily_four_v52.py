"""Four readable everyday gestures, using the unchanged fresh-green identity."""
import copy
import hashlib
import json
import math
import xml.etree.ElementTree as ET


INK = '#111111'
GREEN = '#43C65D'


def arm(id_, d):
    return f'<path id="{id_}" d="{d}" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'


def hand(id_, x, y):
    return f'<circle id="{id_}" cx="{x}" cy="{y}" r="4.3" fill="#FFFCFA" stroke="{INK}" stroke-width="2.6"/>'


def build_freshgreen_daily_four(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    reference = root/'v5-2/review/character-svg/avatar-43c65d-announce-review.svg'
    original = ET.parse(reference)
    body = original.find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    definitions = ET.tostring(original.find('s:defs', ns), encoding='unicode')
    eye_template = original.find('.//s:g[@id="eye-layer"]', ns)
    # Put the ball hand on the near LEFT edge of the tool, with the forearm
    # arriving from that side rather than running behind the lower handle.
    theta = math.radians(22)
    chef_grip = (232-4*math.cos(theta), 116-4*math.sin(theta))

    chef = (
        '<g id="chef-hat-layer" stroke="#111111" stroke-width="2.5" stroke-linejoin="round">'
        '<path d="M113 61 L111 50 C96 42 100 27 116 29 C119 13 138 17 143 28 C157 16 176 26 170 43 C185 50 175 65 167 61 L166 70 H114Z" fill="#FFFCFA"/>'
        '<rect x="111" y="60" width="59" height="14" rx="3" fill="#FF88B5"/>'
        '<path d="M124 66 H130 M141 66 H147 M158 66 H160" stroke="#FFE253" stroke-width="3" stroke-linecap="round"/></g>'
        '<g id="neckerchief-layer" stroke="#111111" stroke-width="2.2" stroke-linejoin="round">'
        '<path d="M121 129 L140 137 L157 129 L147 147 L138 139 L132 148Z" fill="#FC594C"/>'
        '<circle cx="140" cy="138" r="4" fill="#8D57EA"/></g>'
        + arm('spatula-arm', f'M197 135 C209 149 217 130 {chef_grip[0]:.5f} {chef_grip[1]:.5f}')
        + '<g id="spatula-grip-layer" transform="rotate(22 232 116)">'
        '<g id="spatula-layer" stroke="#111111" stroke-width="2.4">'
        '<rect x="228" y="94" width="8" height="40" rx="4" fill="#8D57EA"/>'
        '<rect x="220" y="65" width="24" height="34" rx="5" fill="#FFE253"/>'
        '<path d="M226 73 V90 M232 73 V90 M238 73 V90" stroke-width="2" stroke-linecap="round"/></g>'
        + hand('spatula-hand', 228, 116) + '</g>'
        '<path id="chef-flourish" d="M69 87 L67 79 M77 82 L80 75" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"/>'
    )

    flower = (
        '<g id="flower-layer" stroke="#111111" stroke-width="2.5" stroke-linejoin="round">'
        '<path id="flower-stem" d="M221 163 C222 143 223 119 219 99" fill="none" stroke-width="3" stroke-linecap="round"/>'
        '<path d="M222 128 Q227 113 241 114 Q240 128 222 128Z" fill="#A5D500"/>'
        '<path d="M222 130 Q207 130 205 117 Q219 115 222 130Z" fill="#A7CBF6"/>'
        '<path d="M222 128 L235 118 M222 130 L210 121" fill="none" stroke-width="1.3" stroke-linecap="round"/>'
        '<g id="flower-petals" fill="#FF88B5">'
        '<circle cx="219" cy="74" r="11"/><circle cx="234" cy="85" r="11"/>'
        '<circle cx="229" cy="103" r="11"/><circle cx="209" cy="103" r="11"/>'
        '<circle cx="204" cy="85" r="11"/></g>'
        '<circle id="flower-centre" cx="219" cy="89" r="10" fill="#FFE253"/>'
        '</g>'
        + arm('flower-arm', 'M198 139 C202 147 213 150 221 146')
        + hand('flower-hand', 221, 146)
        + '<g id="flower-sparkles" stroke="#111111" stroke-width="2" stroke-linejoin="round">'
        '<path d="M72 99 Q74 106 80 108 Q74 110 72 117 Q70 110 64 108 Q70 106 72 99Z" fill="#8D57EA"/>'
        '<path d="M253 68 L257 62 M258 78 L265 77" fill="none" stroke-linecap="round"/></g>'
    )

    canopy_shape = 'M98 66 C115 35 163 17 209 17 C240 17 264 39 274 66 Q250 55 231 66 Q197 54 160 66 Q130 55 98 66Z'
    umbrella_back = (
        '<g id="umbrella-shaft-layer" stroke="#111111" stroke-width="2.6" stroke-linecap="round">'
        '<path d="M209 9 V148" fill="none"/>'
        '<rect id="umbrella-short-grip" x="204.5" y="125" width="9" height="25" rx="4.5" fill="#8D57EA"/>'
        '</g>'
    )
    umbrella_canopy = (
        '<g id="umbrella-canopy-layer" transform="translate(0 -8)" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
        f'<defs><clipPath id="daily-canopy-clip"><path d="{canopy_shape}"/></clipPath></defs>'
        f'<path d="{canopy_shape}" fill="#FF88B5" stroke="none"/>'
        '<g clip-path="url(#daily-canopy-clip)" stroke="none">'
        '<path d="M209 17 Q163 37 160 66 L160 69 H95 V12 H209Z" fill="#8D57EA"/>'
        '<path d="M209 17 Q232 38 231 66 L231 69 H277 V12 H209Z" fill="#FFE253"/></g>'
        '<path d="M209 17 Q163 37 160 66 M209 17 Q232 38 231 66" fill="none" stroke-width="1.8"/>'
        f'<path d="{canopy_shape}" fill="none"/>'
        '<path d="M209 12 V17" fill="none" stroke-linecap="round"/></g>'
    )
    umbrella = (
        arm('umbrella-arm', 'M198 139 C202 145 209 144 209 137')
        + hand('umbrella-hand', 209, 137)
        + '<g id="raindrops-layer" fill="none" stroke="#A7CBF6" stroke-width="3" stroke-linecap="round">'
        '<path d="M76 86 L72 94 M62 116 L58 124 M71 149 L67 157 M251 110 L247 118"/></g>'
    )

    sleep = (
        '<g id="nightcap-layer" stroke="#111111" stroke-width="2.5" stroke-linejoin="round">'
        '<path id="nightcap-soft-crown" d="M110 72 C121 42 143 31 165 40 C181 48 183 78 189 96 C181 86 177 78 173 72 C156 65 134 67 110 72Z" fill="#8D57EA"/>'
        '<path d="M111 71 Q141 60 171 71 L173 80 Q141 69 109 80Z" fill="#FF88B5"/>'
        '<circle id="nightcap-pompom" cx="191" cy="96" r="6.5" fill="#FFE253"/></g>'
        + arm('pillow-left-arm', 'M82 137 C83 151 100 159 107 153')
        + arm('pillow-right-arm', 'M196 138 C204 151 188 159 179 153')
        + '<g id="pillow-layer" stroke="#111111" stroke-width="2.4" stroke-linejoin="round">'
        '<defs><clipPath id="daily-pillow-clip"><path d="M105 139 Q143 144 181 139 Q175 157 181 177 Q143 172 105 177 Q111 158 105 139Z"/></clipPath></defs>'
        '<path d="M105 139 Q143 144 181 139 Q175 157 181 177 Q143 172 105 177 Q111 158 105 139Z" fill="#A7CBF6"/>'
        '<g clip-path="url(#daily-pillow-clip)" fill="#8D57EA" stroke="none">'
        '<path d="M146 149 L148 154 L154 154 L150 158 L151 164 L146 161 L141 164 L142 158 L138 154 L144 154Z"/>'
        '<circle cx="123" cy="157" r="1.5"/><circle cx="165" cy="156" r="1.5"/></g></g>'
        + '<g id="pillow-hands-layer">' + hand('pillow-left-hand', 107, 153) + hand('pillow-right-hand', 179, 153) + '</g>'
        '<g id="sleep-symbols-layer" stroke="#111111" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none">'
        '<path d="M61 107 H71 L62 117 H73 M77 89 H84 L78 96 H85"/></g>'
    )

    specs = {
        'chef': {'name': '小小主厨', 'pupil': (153, 101), 'front': chef, 'back': '',
                 'grips': [list(chef_grip)], 'reference': 'See Crew V3 A22 chef; new spatula and neckerchief',
                 'contact': 'Tool rotated 22 degrees around [232,116], near hand on LEFT handle edge at local [228,116]. Forearm first droops down from body then lifts to grip; it approaches from below-left without crossing handle tail. Handle remains behind hand.'},
        'flower': {'name': '送你一朵花', 'pupil': (153, 101), 'front': flower, 'back': '',
                   'grips': [[221, 146]], 'reference': 'See Crew single-handed prop gesture; new flower variation',
                   'contact': 'Hand wraps stem at [221,146], arm remains below foliage; leaves moved to y114..130 with a clear gap above forearm and ball hand. Stem behind near hand.'},
        'umbrella': {'name': '撑把小伞', 'pupil': (150, 99), 'front': umbrella_canopy + umbrella, 'back': umbrella_back,
                     'grips': [[209, 137]], 'reference': 'See Crew single-handed holding gesture; new umbrella variation',
                     'contact': 'The canopy retains an air gap above the head. Peak, shaft and grip share the vertical axis x=209. The hand in front covers the grip at [209,137].'},
        'sleep': {'name': '抱枕打盹', 'pupil': (143, 109), 'front': sleep, 'back': '',
                  'grips': [[107, 153], [179, 153]], 'reference': 'See Crew V3 A17 sleep; new nightcap and pillow variation',
                  'contact': 'Hands rest on two pillow edges, arms behind pillow. Soft continuous nightcap crown slopes down to pompom [191,96], replacing rigid angular tail. Original eye uses a sleepy upper lid.'},
    }
    result = {}
    for pose, spec in specs.items():
        eye = copy.deepcopy(eye_template)
        pupil = eye.find('.//s:circle', ns)
        px, py = spec['pupil']
        pupil.set('id', pose+'-pupil')
        pupil.set('cx', str(800+(px-140)/8.9))
        pupil.set('cy', str(29.5856+(py-104)/8.9))
        eye_svg = ET.tostring(eye, encoding='unicode')
        if pose == 'sleep':
            eye_svg += (
                '<g id="sleepy-eyelid-layer">'
                '<path d="M105 85 H175 V103 Q140 116 105 103Z" fill="#43C65D"/>'
                '<path d="M108 103 Q140 116 172 103" fill="none" stroke="#111111" stroke-width="2.4" stroke-linecap="round"/></g>'
            )
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>鲜绿小 see · {spec["name"]}</title>'
            '<desc>已有鲜绿头像派生，保持统一身体路径、颜色、身高与基线；动作和撞色配饰独立设计，保留眼睛、手臂、球手与道具路径分组。</desc>'
            f'{definitions}{spec["back"]}<g id="body-layer"><path d="{body}" fill="#43C65D"/></g>'
            f'{eye_svg}{spec["front"]}</svg>'
        )
        folder = root/'v5-2/review'
        approval_file = folder/f'avatar-43c65d-{pose}-approval.json'
        approval = json.loads(approval_file.read_text()) if approval_file.exists() else None
        if approval:
            assert approval.get('confirmed') and approval['svgSha256'] == hashlib.sha256(svg.encode()).hexdigest(), f'Approved {pose} SVG must not change'
        (folder/f'character-svg/avatar-43c65d-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-43c65d-{pose}-source.json').write_text(json.dumps({
            'id': f'avatar-43c65d-{pose}-review', 'name': spec['name'],
            'status': 'approved' if approval else 'pending-user-review', 'approved': bool(approval), 'approval': approval, 'colour': GREEN,
            'bodyPath': body, 'bodyHeight': 112.5, 'baseline': 176, 'bodyTransform': 'none',
            'bodyReference': str(reference.relative_to(root)),
            'eyeSource': 'Official default-image_17, reused from fresh-green announce SVG',
            'avatarSources': ['序号37.png', 'circle/序号32.png'],
            'actionReference': spec['reference'], 'gripAnchors': spec['grips'],
            'contact': spec['contact'],
            'accessoryColours': ['#8D57EA', '#FF88B5', '#FFE253', '#A7CBF6', '#FC594C'],
            'fixedOnly': ['colour', 'bodyHeight', 'bodyShape'],
            'animationPreparation': 'Separate paths and semantic groups, grip anchors recorded; no animation or rig implemented',
            'svgSha256': hashlib.sha256(svg.encode()).hexdigest(),
        }, ensure_ascii=False, indent=2))
        result[pose] = svg
    return result
