"""Four bright-yellow characters derived from the existing avatar."""
import copy
import hashlib
import json
import xml.etree.ElementTree as ET

from freshgreen_daily_four_v52 import arm, hand


def build_brightyellow_four(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    body_file = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    body = ET.parse(body_file).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    source = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    avatars = ET.parse(source)
    avatar = avatars.find('.//s:g[@id="default-image_10"]', ns)
    assert avatar[0].get('fill') == '#FFDD06'
    clip = avatars.find('.//s:clipPath[@id="clip9_42_10093"]', ns)
    outline = 'stroke="#111111" stroke-width="2.5" stroke-linejoin="round"'
    shoulder_y = 139

    helmet = 'M91 88 C95 64 110 49 132 46 C155 43 174 55 183 74 Q198 76 201 83 Q190 88 166 86 Q126 82 91 88Z'
    repair = (
        f'<g id="fitted-hard-hat" {outline}>'
        f'<path id="helmet-shell" d="{helmet}" fill="#90F4F8" stroke="none"/>'
        '<path id="helmet-front-brim" d="M166 86 Q173 78 183 74 Q198 76 201 83 Q190 88 166 86Z" fill="#4353FF" stroke="none"/>'
        '<path d="M166 86 Q173 78 183 74" fill="none" stroke-width="1.8"/>'
        '<path d="M133 47 C122 54 117 66 118 83" fill="none" stroke="#4353FF" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M139 50 C151 55 156 62 159 71" fill="none" stroke="#FFFCFA" stroke-width="2" stroke-linecap="round"/>'
        f'<path d="{helmet}" fill="none"/></g>'
        + arm('wrench-arm', f'M197 {shoulder_y} C205 145 212 137 219.1 126')
        + f'<g id="wrench" transform="rotate(14 223 127)" {outline}>'
        '<path d="M214 92 Q207 104 218 111 L218 145 Q223 152 228 145 V111 Q239 104 232 92 L227 99 H219Z" fill="#A7CBF6"/>'
        '<path d="M220 120 V140" stroke="#FFFCFA" stroke-width="1.8" stroke-linecap="round"/></g>'
        + hand('wrench-hand',219.1,126)
        + '<path d="M253 92 L258 86 M258 99 L265 98" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"/>'
    )

    watering_handle = 'M227 126 C216 121 209 127 211 136 C212 142 217 145 223 146'
    watering = (
        arm('watering-arm','M197 139 C203 144 208 144 211.5 137')
        + f'<g id="watering-can" {outline}>'
        f'<path id="watering-handle" d="{watering_handle}" fill="none" stroke-width="7" stroke-linecap="round"/>'
        f'<path d="{watering_handle}" fill="none" stroke="#8D57EA" stroke-width="4" stroke-linecap="round"/>'
        '<path d="M241 142 L264 133 L268 143 L240 155Z" fill="#A7CBF6"/>'
        '<path d="M263 132 Q266 129 269 133 L273 140 Q274 143 269 146Z" fill="#FF88B5"/>'
        '<path d="M226 123 Q239 126 252 134 L245 157 Q231 163 218 153Z" fill="#90F4F8"/>'
        '<path d="M226 129 Q237 135 249 137" fill="none" stroke="#4353FF" stroke-width="1.7"/>'
        '<path d="M229 150 Q234 142 241 145 Q239 152 229 150Z" fill="#43C65D" stroke-width="1.5"/></g>'
        + hand('watering-hand',211.5,137)
        + '<g id="water-spray" fill="none" stroke="#4353FF" stroke-width="2.3" stroke-linecap="round">'
        '<path d="M269 151 L269 155 M265 152 L263 158 M262 152 L258 156"/></g>'
        f'<g id="potted-flower" transform="translate(6 0)" {outline}>'
        '<path d="M237 181 H259 L256 195 H240Z" fill="#FC594C" stroke-width="1.8"/>'
        '<path d="M248 181 V169 M248 179 Q241 178 241 173 Q247 173 248 179" fill="none" stroke="#43C65D" stroke-width="2" stroke-linecap="round"/>'
        '<path d="M248 164 Q252 161 254 164 Q256 167 252 169 Q253 173 249 174 Q246 174 245 171 Q241 172 241 168 Q242 165 245 166 Q245 162 248 164Z" fill="#FF88B5" stroke-width="1.45"/>'
        '<circle cx="248" cy="169" r="1.7" fill="#FFFADD" stroke="none"/></g>'
    )

    drum = (
        f'<g id="snare-drum" {outline}>'
        '<path d="M103 149 H178 V172 Q141 185 103 172Z" fill="#FC594C"/>'
        '<path d="M103 169 Q142 181 178 169 V174 Q141 188 103 174Z" fill="#8D57EA"/>'
        '<ellipse cx="140.5" cy="149" rx="37.5" ry="9.3" fill="#FFFADD"/>'
        '<path d="M116 159 L116 170 M131 162 L131 173 M151 162 L151 173 M166 159 L166 170" fill="none" stroke-width="1.55"/></g>'
        + f'<g id="drumsticks" {outline} stroke-linecap="round">'
        '<path d="M91 127 Q91 125 93 126 L129 144 L127 148 L90 130 Q89 128 91 127Z" fill="#F6B76C" stroke-width="1.65"/>'
        '<path d="M188 126 Q191 125 192 128 L155 148 L153 144Z" fill="#F6B76C" stroke-width="1.65"/>'
        '<ellipse cx="129" cy="146" rx="3.8" ry="2.7" transform="rotate(25 129 146)" fill="#A7CBF6" stroke-width="1.8"/>'
        '<ellipse cx="154" cy="146" rx="3.8" ry="2.7" transform="rotate(-28 154 146)" fill="#FF88B5" stroke-width="1.8"/></g>'
        + arm('drum-left-arm', f'M82 {shoulder_y} C89 145 95 140 100 132')
        + arm('drum-right-arm', f'M196 {shoulder_y} C191 145 185 140 180 132')
        + hand('drum-left-hand',100,132)
        + hand('drum-right-hand',180,132)
        + '<path d="M84 100 L79 94 M92 97 L91 90 M192 96 L196 89 M200 101 L207 97" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"/>'
    )

    bubbles = (
        arm('bubble-left-arm',f'M82 {shoulder_y} C83 149 89 156 99 151')
        + arm('bubble-right-arm',f'M197 {shoulder_y} C207 145 216 139 216 129')
        + f'<g id="bubble-solution" transform="translate(60 -4)" {outline}>'
        '<path d="M44 142 V137 H57 V142 Q63 143 63 150 V166 Q63 172 57 172 H44 Q38 172 38 166 V150 Q38 144 44 142Z" fill="#A7CBF6"/>'
        '<ellipse cx="50.5" cy="137" rx="6.5" ry="2.8" fill="#2E5AA8" stroke-width="1.7"/>'
        '<path d="M42 153 Q50 150 59 153 V161 Q50 158 42 161Z" fill="#FFFADD" stroke-width="1.7"/></g>'
        + f'<g id="bubble-wand" {outline}>'
        '<path d="M218 139 L212 112" stroke="#8D57EA" stroke-width="4.6" stroke-linecap="round"/>'
        '<circle cx="210" cy="104" r="9" fill="#FFFCFA"/>'
        '<circle cx="210" cy="104" r="5.5" fill="#90F4F8" stroke-width="1.25"/></g>'
        + hand('bubble-bottle-hand',99,151)
        + hand('bubble-wand-hand',216,129)
        + f'<g id="floating-bubbles" {outline}>'
        '<circle cx="232" cy="83" r="8" fill="#90F4F8" stroke-width="1.8"/>'
        '<circle cx="250" cy="66" r="12" fill="#A7CBF6" stroke-width="2"/>'
        '<circle cx="229" cy="57" r="5" fill="#FFB9B9" stroke-width="1.5"/>'
        '<path d="M244 64 Q245 59 250 59 M228 82 Q229 79 232 79" fill="none" stroke="#FFFCFA" stroke-width="2" stroke-linecap="round"/></g>'
    )

    poses = [
        ('repair', '小小维修员', (152,102), repair, [[219.1,126]], 'The helmet wraps the forehead. The arm approaches the outside edge of the wrench handle and the hand covers the grip.'),
        ('watering', '浇浇花', (154,106), watering, [[211.5,137]], 'The arm approaches the side handle from behind the can. The hand closes over the outside of the handle.'),
        ('drum', '敲个鼓', (142,110), drum, [[100,132],[180,132]], 'Short arms start at y139. Each hand covers a separate wooden stick that points at the drumhead.'),
        ('bubbles', '吹泡泡', (154,102), bubbles, [[99,151],[216,129]], 'Both arms start at y139. From the viewer’s left edge, the bottle arm bends inward and its hand overlaps the left edge of the open bottle. The other hand holds the diagonal wand stem.'),
    ]
    result = {}
    review = root/'v5-2/review'
    for key, name, (px, py), artwork, grips, contact in poses:
        eye = copy.deepcopy(avatar[1])
        for parent in eye.iter():
            for child in list(parent):
                if child.tag == '{'+ns['s']+'}rect' and child.get('fill') == '#111111':
                    parent.remove(child)
                    ET.SubElement(parent, '{'+ns['s']+'}circle', {
                        'id': key+'-pupil', 'cx':str(464+(px-140)/8.9),
                        'cy':str(29.5856+(py-104)/8.9), 'r':str(9.2/8.9), 'fill':'#111111',
                    })
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>亮黄小 see · {name}</title><defs>{ET.tostring(clip, encoding="unicode")}</defs>'
            f'<g id="body-layer"><path d="{body}" fill="#FFDD06"/></g>'
            f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-464 -29.5856)">{ET.tostring(eye, encoding="unicode")}</g>'
            f'{artwork}</svg>'
        )
        digest = hashlib.sha256(svg.encode()).hexdigest()
        base_name = f'avatar-ffdd06-{key}'
        (review/f'character-svg/{base_name}-review.svg').write_text(svg)
        (review/f'{base_name}-source.json').write_text(json.dumps({
            'id':base_name+'-review', 'name':name, 'colour':'#FFDD06', 'bodyHeight':112.5,
            'baseline':176, 'bodyReference':str(body_file.relative_to(root)),
            'eyeSource':str(source), 'eyeNode':'default-image_10',
            'avatarSources':['序号44.png','circle/序号39.png'], 'gripAnchors':grips,
            'contact':contact, 'svgSha256':digest, 'status':'pending-user-review', 'approved':False,
        }, ensure_ascii=False, indent=2))
        result[key] = svg
    return result
