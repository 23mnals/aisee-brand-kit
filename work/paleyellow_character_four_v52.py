"""Four pale-yellow characters with an avatar-derived eye and shared body."""
import copy
import hashlib
import json
import math
import xml.etree.ElementTree as ET


def build_paleyellow_four(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    base = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    body = ET.parse(base).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    source_path = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    source = ET.parse(source_path)
    avatar = source.find('.//s:g[@id="default-image_20"]', ns)
    colour = '#FCEB63'
    assert avatar[0].get('fill') == colour
    clip = source.find('.//s:clipPath[@id="clip19_42_10093"]', ns)
    eye_template = avatar[1]

    def arm(d):
        return f'<path d="{d}" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'

    def hand(x, y):
        return f'<circle cx="{x}" cy="{y}" r="4.3" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'

    line = 'stroke="#111111" stroke-width="2.5" stroke-linejoin="round"'
    cap_profile = 'M88 92 C94 64 112 46 138 45 C158 44 175 53 180 69 C194 67 205 72 213 78 C201 85 178 90 160 85 C137 82 111 86 88 92Z'
    icecream = (
        f'<g id="sun-cap" {line}>'
        f'<path id="cap-crown" d="{cap_profile}" fill="#A7CBF6" stroke="none"/>'
        '<path id="cap-visor-top" d="M160 85 C164 77 171 72 180 69 C194 67 205 72 213 78 C201 85 178 90 160 85Z" fill="#4353FF" stroke="none"/>'
        '<path d="M148 50 C159 56 165 64 166 75" fill="none" stroke="#668DE3" stroke-width="1.7" stroke-linecap="round"/>'
        '<path id="cap-visor-seam" d="M160 85 C164 77 171 72 180 69" fill="none" stroke-width="2.1" stroke-linecap="round"/>'
        f'<path id="cap-outer-edge" d="{cap_profile}" fill="none"/></g>'
        + arm('M197 139 C205 150 215 145 220 134')
        + f'<g id="icecream-cone" transform="rotate(12 223 134)" {line}>'
        '<path d="M209 115 L239 115 L226 151 Q224 156 221 151Z" fill="#F6B76C"/>'
        '<path d="M214 122 L228 140 M221 120 L231 132 M232 121 L219 137" fill="none" stroke="#9D5F35" stroke-width="1.4" stroke-linecap="round"/>'
        '<path d="M209 116 C202 116 201 108 206 104 C204 92 215 83 224 84 C236 84 243 94 241 103 C248 107 245 116 239 116 Q234 119 230 115 Q222 120 216 115 Q213 118 209 116Z" fill="#FF88B5"/>'
        '<path d="M212 101 Q214 93 221 92" fill="none" stroke="#FFFCFA" stroke-width="2" stroke-linecap="round"/></g>'
        + hand(220,134)
        + '<g id="icecream-spark" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"><path d="M244 75 L248 69 M249 83 L255 81"/></g>'
    )

    kite = (
        '<path id="kite-thread" d="M213 136 C233 120 211 97 228 79 C235 72 239 65 233 57" fill="none" stroke="#111111" stroke-width="1.6" stroke-linecap="round"/>'
        f'<g id="kite-frame" {line}><path d="M230 23 L256 47 L233 57 L212 48Z" fill="#FC594C"/>'
        '<path d="M230 23 L233 57 L212 48Z" fill="#FF88B5"/>'
        '<path d="M212 48 Q233 39 256 47" fill="none" stroke-width="1.5"/></g>'
        '<path d="M228 79 L223 71 L230 73 L228 79 L237 77 L235 84Z" fill="#8D57EA" stroke="#111111" stroke-width="1.7" stroke-linejoin="round"/>'
        + arm('M198 143 C204 148 213 145 213 136')
        + hand(213,136)
        + '<g fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"><path d="M192 58 L186 54 M197 52 L195 47"/></g>'
    )

    tilt = -24
    angle = math.radians(tilt)
    shoulder_y = 139
    def guitar_point(x, y):
        return (153+(x-153)*math.cos(angle)-(y-149)*math.sin(angle),
                149+(x-153)*math.sin(angle)+(y-149)*math.cos(angle))
    strum, fret = guitar_point(141, 149), guitar_point(207, 154)
    guitar = (
        '<g id="fretting-arm-behind-neck">'
        + arm(f'M197 {shoulder_y} C206 144 212 138 {fret[0]:.5f} {fret[1]:.5f}') + '</g>'
        + f'<g id="ukulele" transform="rotate({tilt} 153 149)" {line}>'
        '<path d="M156 143 H218 V155 H156Z" fill="#8D57EA"/>'
        '<path d="M210 141 Q214 136 220 138 L228 142 V157 L217 159 Q212 157 210 155Z" fill="#A7CBF6"/>'
        '<path d="M154 136 C167 133 171 145 168 152 C166 163 157 166 148 161 C140 157 139 169 124 168 C107 167 103 156 105 147 C107 134 118 129 128 132 C138 135 141 142 154 136Z" fill="#FC594C"/>'
        '<circle cx="150" cy="149" r="6.4" fill="#FFFADD"/>'
        '<rect x="117" y="144" width="5" height="11" rx="1" fill="#A7CBF6"/>'
        '<path d="M122 147 H221 M122 151 H221" fill="none" stroke="#111111" stroke-width="1"/>'
        '<path d="M178 144 V154 M188 144 V154 M207 144 V154" fill="none" stroke-width="1.35"/>'
        '<circle cx="221" cy="145" r="1.1" fill="#111111" stroke="none"/><circle cx="221" cy="153" r="1.1" fill="#111111" stroke="none"/></g>'
        '<g id="strumming-arm-in-front-of-body">'
        + arm(f'M81 {shoulder_y} C94 153 116 159 {strum[0]:.5f} {strum[1]:.5f}') + '</g>'
        + f'<g id="ukulele-grips" transform="rotate({tilt} 153 149)">'
        + hand(141,149) + hand(207,154) + '</g>'
        '<path d="M210 77 V64 L219 61 V74 M210 77 C210 81 204 83 203 80 C202 77 207 74 210 77 M219 74 C219 78 213 80 212 77 C211 74 216 71 219 74" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    letter = (
        arm('M82 137 C87 152 96 156 107 150')
        + arm('M196 137 C194 149 185 155 175 150')
        + f'<g id="letter-and-grips" {line}>'
        '<rect x="107" y="130" width="68" height="42" rx="4" fill="#A7CBF6"/>'
        '<path d="M111 169 L137 150 M171 169 L145 150" fill="none" stroke-width="1.75"/>'
        '<path d="M107 134 Q107 130 111 130 H171 Q175 130 175 134 L144 156 Q141 158 137 156Z" fill="#FFFADD"/>'
        '<path d="M141 159 C138 157 131 153 134 149 C136 146 139 147 141 150 C143 147 146 146 148 149 C151 153 144 157 141 159Z" fill="#FF88B5" stroke-width="1.8"/>'
        + hand(107,150) + hand(175,150) + '</g>'
        '<path d="M202 91 Q205 99 213 101 Q205 104 202 112 Q199 104 191 101 Q199 99 202 91Z" fill="#FF88B5" stroke="#111111" stroke-width="2" stroke-linejoin="round"/>'
    )

    poses = [
        ('icecream', '冰淇淋时间', (153, 104), icecream, [[220,134]], 'The widened crown wraps down to the left head contour, with a continuous edge across the forehead. The forward visor shows its top surface.'),
        ('kite', '放风筝', (153, 99), kite, [[213,136]], 'The visible thread ends at the raised hand, in front of the forearm.'),
        ('ukulele', '弹一小曲', (143, 109), guitar, [list(strum),list(fret)], 'Both arms start at the same shoulder height. The strumming arm crosses the soundboard and the fretting arm rises to the lower edge of the neck.'),
        ('letter', '寄封信', (142, 109), letter, [[107,150],[175,150]], 'Both arms lead to the hands resting on the near edges of the envelope.'),
    ]
    result = {}
    review = root/'v5-2/review'
    for key, name, (x,y), artwork, grips, contact in poses:
        eye = copy.deepcopy(eye_template)
        for parent in eye.iter():
            for child in list(parent):
                if child.tag == '{'+ns['s']+'}rect' and child.get('fill') == '#111111':
                    parent.remove(child)
                    ET.SubElement(parent, '{'+ns['s']+'}circle', {
                        'id': key+'-pupil', 'cx': str(944+(x-140)/8.9),
                        'cy': str(29.5856+(y-104)/8.9), 'r': str(9.2/8.9), 'fill': '#111111',
                    })
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>浅黄小 see · {name}</title><defs>{ET.tostring(clip, encoding="unicode")}</defs>'
            f'<g id="body-layer"><path d="{body}" fill="{colour}"/></g>'
            f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-944 -29.5856)">{ET.tostring(eye, encoding="unicode")}</g>'
            f'{artwork}</svg>'
        )
        digest = hashlib.sha256(svg.encode()).hexdigest()
        approval_file = review/f'avatar-fceb63-{key}-approval.json'
        approval = json.loads(approval_file.read_text()) if approval_file.exists() else None
        if approval:
            assert approval.get('confirmed') and approval['svgSha256'] == digest
        (review/f'character-svg/avatar-fceb63-{key}-review.svg').write_text(svg)
        (review/f'avatar-fceb63-{key}-source.json').write_text(json.dumps({
            'name': name, 'colour': colour, 'bodyReference': str(base.relative_to(root)),
            'eyeSource': str(source_path), 'eyeNode': 'default-image_20',
            'avatarSources': ['序号34.png', 'circle/序号29.png'], 'gripAnchors': grips,
            'contact': contact, 'svgSha256': digest, 'approved': bool(approval), 'approval': approval,
        }, ensure_ascii=False, indent=2))
        result[key] = svg
    return result
