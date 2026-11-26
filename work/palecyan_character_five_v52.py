"""Five pale-cyan poses, based on the first official social avatar."""
import copy
import hashlib
import json
import xml.etree.ElementTree as ET

from freshgreen_daily_four_v52 import arm, hand


def build_palecyan_five(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    body_source = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    body = ET.parse(body_source).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    avatar_source = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    avatars = ET.parse(avatar_source)
    avatar = avatars.find('.//s:g[@id="default-image"]', ns)
    assert avatar[0].get('fill') == '#90F4F8'
    clip = avatars.find('.//s:clipPath[@id="clip0_42_10093"]', ns)
    outline = 'stroke="#111111" stroke-width="2.5" stroke-linejoin="round"'
    shoulder = 139

    def pair(left, right):
        return arm('left-arm', f'M82 {shoulder} {left}') + arm('right-arm', f'M197 {shoulder} {right}')

    def hands(left, right):
        return hand('left-hand', *left) + hand('right-hand', *right)

    helmet = 'M91 90 C96 63 114 47 137 46 C158 45 177 56 184 80 Q182 85 178 89 C150 83 120 84 91 90Z'
    skate = (
        f'<g id="skate-helmet" {outline}>'
        f'<path d="{helmet}" fill="#FF88B5"/>'
        '<path d="M121 58 C114 63 109 70 106 79 M152 54 C161 59 167 67 170 77" stroke="#FC594C" stroke-width="2.1" stroke-linecap="round" fill="none"/>'
        '<path d="M127 66 Q136 62 147 63" stroke="#FFFADD" stroke-width="2" stroke-linecap="round" fill="none"/></g>'
        + pair('C74 144 64 142 63 132', 'C207 144 214 141 217 131')
        + hands((63,132),(217,131))
        + f'<g id="skateboard" {outline}>'
        '<path d="M88 181 V185 M190 181 V185" fill="none" stroke-width="3"/>'
        '<circle cx="88" cy="189" r="6" fill="#FFDD06"/><circle cx="190" cy="189" r="6" fill="#FFDD06"/>'
        '<circle cx="88" cy="189" r="1.6" fill="#111111" stroke="none"/><circle cx="190" cy="189" r="1.6" fill="#111111" stroke="none"/>'
        '<path d="M58 171 Q68 177 84 177 H195 Q207 176 219 170 Q215 181 197 182 H83 Q64 182 58 171Z" fill="#4353FF"/></g>'
        '<path d="M47 160 H59 M51 153 H66" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"/>'
    )

    report = (
        pair('C82 148 86 152 94 149','C207 146 218 138 220 130')
        + f'<g id="reporter-notepad" {outline}>'
        '<rect x="94" y="130" width="35" height="42" rx="4" fill="#FFFADD"/>'
        '<rect x="102" y="126" width="19" height="7" rx="2" fill="#FF88B5"/>'
        '<path d="M102 143 H121 M102 151 H119 M102 159 H114" fill="none" stroke="#4353FF" stroke-width="1.65" stroke-linecap="round"/></g>'
        + f'<g id="reporter-microphone" transform="rotate(20 223 130)" {outline}>'
        '<path d="M217 109 H229 L227 147 Q223 151 219 147Z" fill="#4353FF"/>'
        '<rect x="211" y="87" width="24" height="29" rx="11" fill="#FC594C"/>'
        '<path d="M215 105 H231 M217 99 H229" fill="none" stroke="#FFFADD" stroke-width="1.8" stroke-linecap="round"/></g>'
        + hands((94,149),(220,130))
        + '<path d="M247 86 L251 79 M251 93 L258 91" fill="none" stroke="#111111" stroke-width="2.1" stroke-linecap="round"/>'
    )

    soup = (
        pair('C86 152 95 157 104 152','C193 152 185 157 176 152')
        + f'<g id="soup-bowl" {outline}>'
        '<path d="M104 142 H176 C174 161 161 172 140 173 C119 172 106 161 104 142Z" fill="#8D57EA"/>'
        '<ellipse cx="140" cy="142" rx="36" ry="9" fill="#FFFADD"/>'
        '<ellipse cx="140" cy="142" rx="29" ry="5.4" fill="#F6B76C" stroke="none"/>'
        '<path d="M127 143 Q132 139 136 142 M146 141 Q151 139 155 142" fill="none" stroke="#43C65D" stroke-width="1.9" stroke-linecap="round"/>'
        '<path d="M122 161 Q141 169 158 161" fill="none" stroke="#FFB9B9" stroke-width="2.1" stroke-linecap="round"/></g>'
        + hands((106,152),(174,152))
        + '<g id="steam" fill="none" stroke="#111111" stroke-width="1.8" stroke-linecap="round">'
        '<path d="M131 132 Q127 130 131 127 Q134 124 132 122 M147 132 Q143 129 147 126 Q151 124 149 121"/></g>'
    )

    magic = (
        pair('C85 150 91 154 102 148','C207 145 213 138 217 130')
        + f'<g id="magic-card" transform="rotate(-12 102 148)" {outline}>'
        '<rect x="102" y="129" width="30" height="40" rx="4" fill="#FFFADD"/>'
        '<path d="M117 139 L119.5 146 L126 147 L121 151 L122 158 L117 154 L111 157 L113 151 L108 147 L115 146Z" fill="#FF88B5" stroke-width="1.55"/></g>'
        + f'<g id="magic-wand" transform="rotate(18 217 130)" {outline}>'
        '<rect x="213.5" y="103" width="7" height="42" rx="3" fill="#8D57EA"/>'
        '<path d="M217 80 L220 88 L228 89 L222 95 L224 103 L217 99 L210 103 L212 95 L206 89 L214 88Z" fill="#FFDD06"/></g>'
        + hands((102,148),(217,130))
        + f'<g id="magic-sparks" {outline}>'
        '<path d="M242 62 Q244 70 251 72 Q244 74 242 81 Q240 74 233 72 Q240 69 242 62Z" fill="#FF88B5" stroke-width="1.8"/>'
        '<path d="M204 67 L199 63 M251 92 H258" fill="none" stroke-width="2" stroke-linecap="round"/></g>'
    )

    jigsaw = (
        pair('C89 151 99 153 107 147','C191 151 182 153 172 147')
        + f'<g id="puzzle-pieces" {outline}>'
        '<path d="M107 131 H133 V140 C143 136 143 152 133 149 V163 H107Z" fill="#FF88B5"/>'
        '<path d="M146 128 H173 V160 H146 V149 C156 152 156 136 146 140Z" fill="#4353FF"/>'
        '<path d="M113 138 H122 M161 135 H167" fill="none" stroke="#FFFADD" stroke-width="1.6" stroke-linecap="round"/></g>'
        + hands((107,147),(172,147))
    )

    poses = [
        ('skate', '滑板出发', (148,102), skate, '双手在左右肩点外侧张开。帽壳沿头部包到额头，滑板贴底。'),
        ('report', '街头采访', (153,104), report, '画面左手扣住记事本左边，右手从麦克风柄左侧握住。'),
        ('soup', '捧碗热汤', (141,110), soup, '两臂从身体两侧伸向碗，手包在碗的两侧边缘。'),
        ('magic', '星光魔法', (151,102), magic, '左手压住卡牌边，右手握星星棒的杆。'),
        ('puzzle', '拼一拼', (142,110), jigsaw, '左右手分别扣住各自那片拼图的外侧。'),
    ]
    result = {}
    review = root/'v5-2/review'
    for key, name, (px, py), artwork, contact in poses:
        eye = copy.deepcopy(avatar[1])
        for parent in eye.iter():
            for child in list(parent):
                if child.tag == '{'+ns['s']+'}rect' and child.get('fill') == '#111111':
                    parent.remove(child)
                    ET.SubElement(parent, '{'+ns['s']+'}circle', {
                        'id':key+'-pupil', 'cx':str(80+(px-140)/8.9),
                        'cy':str(29.5856+(py-104)/8.9), 'r':str(9.2/8.9), 'fill':'#111111',
                    })
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>浅青小 see · {name}</title><defs>{ET.tostring(clip, encoding="unicode")}</defs>'
            f'<g id="body-layer"><path d="{body}" fill="#90F4F8"/></g>'
            f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-80 -29.5856)">{ET.tostring(eye, encoding="unicode")}</g>'
            f'{artwork}</svg>'
        )
        stem = f'avatar-90f4f8-{key}'
        (review/f'character-svg/{stem}-review.svg').write_text(svg)
        (review/f'{stem}-source.json').write_text(json.dumps({
            'id':stem+'-review', 'name':name, 'colour':'#90F4F8', 'bodyHeight':112.5, 'baseline':176,
            'bodyReference':str(body_source.relative_to(root)), 'eyeSource':str(avatar_source),
            'eyeNode':'default-image', 'avatarSources':['序号25.png','circle/序号48.png'],
            'contact':contact, 'shoulderY':shoulder, 'svgSha256':hashlib.sha256(svg.encode()).hexdigest(),
            'status':'pending-user-review', 'approved':False,
        }, ensure_ascii=False, indent=2))
        result[key] = svg
    return result
