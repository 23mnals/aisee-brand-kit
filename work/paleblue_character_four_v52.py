"""Pale-blue See Crew poses, with front and turned views."""
import hashlib
import json
import xml.etree.ElementTree as ET

from freshgreen_daily_four_v52 import arm, hand


PALEBLUE_NAMES = {
    'stamp': '盖个章',
    'paint': '画一笔',
    'bird': '喂小鸟',
    'ski': '滑雪出发',
}


def build_paleblue_four(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    body_file = root/'v5-2/assets/character-vectors/A01-hello.svg'
    front_body = ET.parse(body_file).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    avatar_file = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    avatar = ET.parse(avatar_file).find('.//s:g[@id="default-image_5"]', ns)
    colour = avatar[0].get('fill')
    assert colour == '#A7CBF6'
    front_eye = avatar.find('.//s:mask//s:path', ns).get('d')
    # Turned silhouettes retain the same crown height and ground line.
    turn_body = 'M81 165 C82 136 89 105 101 85 C111 70 126 63.5 145 63.5 C164 63.5 181 73 190 93 C199 113 200 142 202 165 Q203 176 193 176 H92 Q80 176 81 165Z'
    profile_body = 'M83 164 C84 131 91 101 104 82 C114 69 130 63.5 148 63.5 C167 63.5 181 73 188 91 C196 112 197 142 197 164 Q198 176 187 176 H95 Q82 176 83 164Z'
    turn_eye = 'M128 104 C148 88 170 88 185 103 C173 118 152 120 128 104Z'
    profile_eye = 'M143 105 C158 92 178 89 189 101 C184 114 165 120 143 105Z'
    outline = 'stroke="#111111" stroke-width="2.55" stroke-linejoin="round"'
    shoulder_y = 139
    stamp_arms = (
        arm('left-arm', 'M82 139 C89 151 101 164 118 162')
        + arm('right-arm', 'M197 139 C187 145 173 145 161 140')
    )
    stamp_props = (
        f'<g id="postcard" transform="translate(7 8) rotate(0 135 150)" {outline}>'
        '<rect x="110" y="137" width="55" height="32" rx="3" fill="#FFFADD"/>'
        '<path d="M120 148 H135 M120 155 H131" fill="none" stroke="#4353FF" stroke-width="1.65" stroke-linecap="round"/>'
        '<path d="M147 150 C143 145 139 151 147 156 C156 150 151 146 147 150Z" fill="#FC594C" stroke="none"/></g>'
        '<g id="rubber-stamp" transform="translate(161 140) rotate(0) scale(.76) translate(-213 -129)" '
        'stroke="#111111" stroke-width="3.25" stroke-linejoin="round">'
        '<path d="M208 140 L210 127 Q209 123 205 121 Q201 117 205 113 Q212 107 221 111 Q227 114 223 120 Q220 123 219 127 L220 140Z" fill="#FF88B5"/>'
        '<rect x="199" y="137" width="28" height="9" rx="2" fill="#8D57EA"/>'
        '<path d="M208 116 Q213 112 217 114" fill="none" stroke="#FFFADD" stroke-width="1.65" stroke-linecap="round"/></g>'
        '<path d="M174 122 L177 119 M176 127 L180 126" fill="none" stroke="#111111" stroke-width="1.8" stroke-linecap="round"/>'
        + hand('left-hand', 118, 162) + hand('right-hand', 161, 140)
    )

    paint_far = arm('far-arm', 'M90 139 C84 146 79 144 76 137')
    paint_near = arm('near-arm', 'M156 139 C163 148 183 144 191 134')
    paint_props = (
        f'<g id="easel" {outline}>'
        '<path d="M231 83 L223 176 M235 122 L249 176 M231 154 L237 174" fill="none" stroke-width="3.1" stroke-linecap="round"/>'
        '<path d="M223 92 L252 98 L249 151 L218 146Z" fill="#FFFADD"/>'
        '<path d="M228 128 C230 114 242 111 243 120 C245 127 234 137 229 133" fill="none" stroke="#FC594C" stroke-width="2.4" stroke-linecap="round"/>'
        '<path d="M215 148 L251 154" fill="none" stroke-width="3" stroke-linecap="round"/></g>'
        f'<g id="palette" {outline}>'
        '<path d="M49 127 C56 122 69 122 76 130 C82 140 75 153 62 154 C50 154 43 147 45 140 C46 137 52 138 53 135 Q55 131 49 132Z" fill="#F6B76C"/>'
        '<circle cx="58" cy="145" r="3" fill="#4353FF" stroke="none"/>'
        '<circle cx="68" cy="145" r="3" fill="#FC594C" stroke="none"/>'
        '<circle cx="67" cy="131" r="2.8" fill="#8D57EA" stroke="none"/></g>'
        f'<g id="brush" {outline}>'
        '<path d="M179 134 L220 129 L220 134 L180 139 Q176 139 179 134Z" fill="#8D57EA" stroke-width="1.9"/>'
        '<path d="M217 128 L223 128 L224 134 L217 135Z" fill="#FFDD06" stroke-width="1.6"/>'
        '<path d="M223 128 Q228 127 230 126 Q232 131 224 134Z" fill="#FC594C" stroke-width="1.5"/></g>'
        + hand('far-hand', 76, 137) + hand('near-hand', 191, 134)
    )

    bird_far = arm('far-arm', 'M190 139 C198 146 208 145 211 141')
    bird_near = arm('near-arm', 'M117 139 C111 151 96 150 91 148')
    bird_props = (
        f'<g id="seed-pouch" {outline}>'
        '<path d="M213 130 L211 122 Q221 118 229 122 L228 130 Q236 140 234 153 Q233 159 220 159 Q207 159 206 152 Q205 141 213 130Z" fill="#FFDD06"/>'
        '<path d="M212 130 Q220 132 229 130" fill="none" stroke="#8D57EA" stroke-width="2.8" stroke-linecap="round"/>'
        '<path d="M217 148 Q218 140 225 141 Q226 147 217 148Z" fill="#FFFADD" stroke-width="1.4"/></g>'
        + hand('far-hand', 211, 141) + hand('near-hand', 91, 148)
        + f'<g id="bird" {outline}>'
        '<path d="M77 137 L81 144 M82 137 L89 145" fill="none" stroke-width="1.8" stroke-linecap="round"/>'
        '<path d="M56 120 L44 113 L46 125 L59 130Z" fill="#8D57EA"/>'
        '<path d="M83 115 L97 119 L86 124Z" fill="#FFDD06" stroke-width="1.7"/>'
        '<path d="M56 121 C61 120 66 118 69 111 C72 104 84 105 87 114 C92 127 82 140 73 140 C62 141 54 134 52 126 Q51 121 56 121Z" fill="#FF88B5"/>'
        '<path d="M58 125 Q65 121 75 126 Q69 135 60 132Z" fill="#FC594C" stroke-width="1.5"/>'
        '<circle cx="80" cy="115" r="2.2" fill="#111111" stroke="none"/></g>'
        '<path d="M54 102 L49 98 M62 99 L60 93" fill="none" stroke="#111111" stroke-width="1.9" stroke-linecap="round"/>'
    )

    ski_far = arm('far-arm', 'M97 139 C88 133 87 129 82 125')
    ski_near = arm('near-arm', 'M153 139 C164 151 190 148 202 136')
    skis = (
        f'<g id="skis" {outline}>'
        '<path d="M78 174 L217 174 Q227 174 233 167 Q231 177 218 179 H78 Q74 177 78 174Z" fill="#8D57EA"/>'
        '<path d="M62 176 H199 Q212 176 217 168 Q217 180 201 183 H63 Q59 180 62 176Z" fill="#FC594C"/></g>'
    )
    ski_hat = (
        f'<g id="knit-hat" {outline}>'
        '<circle cx="129" cy="44" r="7" fill="#FF88B5"/>'
        '<path d="M103 84 C103 63 111 52 127 48 C152 42 173 54 183 75 L184 83 Q145 71 103 89Z" fill="#8D57EA"/>'
        '<path d="M130 52 Q121 62 120 76 M150 53 Q161 60 165 72" fill="none" stroke="#FFB9B9" stroke-width="1.8" stroke-linecap="round"/>'
        '<path d="M102 82 C126 71 159 67 180 75 Q185 76 187 80 L188 85 Q148 75 104 92Z" fill="#FF88B5"/>'
        '<path d="M117 80 L118 85 M132 76 L133 81 M148 74 L149 79 M163 74 L164 79" fill="none" stroke="#FC594C" stroke-width="1.7" stroke-linecap="round"/></g>'
    )
    ski_poles = (
        '<g id="ski-poles" fill="none" stroke="#111111" stroke-width="2.2" stroke-linecap="round">'
        '<path d="M82 125 L53 173 M202 136 L173 184 M47 171 L57 174 M168 181 L178 185"/>'
        '<path d="M77 133 L85 121 M197 144 L205 132" stroke="#4353FF" stroke-width="5"/></g>'
        + hand('far-hand', 82, 125) + hand('near-hand', 202, 136)
        + '<path d="M43 153 H57 M37 161 H51" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"/>'
    )

    poses = [
        ('stamp', 'front', front_body, '', stamp_arms + stamp_props,
         'B 版，左手稳住横向卡片，右臂平缓内收到握柄，朝下的章面压住卡片右上方。'),
        ('paint', 'right-three-quarter', turn_body, paint_far,
         paint_near + paint_props,
         '向右转，远侧手托调色板，近侧手握笔杆，笔尖搭住画布。'),
        ('bird', 'left-three-quarter', turn_body, bird_far,
         bird_near + bird_props,
         '向左转，近侧手伸出来让小鸟停在手边，远侧手握住种子袋。'),
        ('ski', 'right-profile', profile_body, ski_far,
         ski_hat + ski_near + ski_poles,
         '右侧面，远近两手分别握雪杖，帽沿压在转向后的头部，滑雪板交错。'),
    ]
    review = root/'v5-2/review'
    result = {}
    for key, view, body, behind, front, contact in poses:
        name = PALEBLUE_NAMES[key]
        title = f'{name} B · 平缓内收' if key == 'stamp' else name
        if view == 'front':
            eye_outline = f'<path d="{front_eye}" transform="translate(140 104) scale(8.9) translate(-224 -29.5856)"/>'
            pupil = (147, 107, 9.1)
        elif view == 'left-three-quarter':
            body = f'<path d="{body}" transform="translate(280 0) scale(-1 1)" fill="{colour}"/>'
            eye_outline = f'<path d="{turn_eye}" transform="translate(280 0) scale(-1 1)"/>'
            pupil = (109, 105, 8.8)
        elif view == 'right-three-quarter':
            eye_outline = f'<path d="{turn_eye}"/>'
            pupil = (171, 106, 8.8)
        else:
            eye_outline = f'<path d="{profile_eye}"/>'
            pupil = (179, 102, 8)
        if view != 'left-three-quarter':
            body = f'<path d="{body}" fill="{colour}"/>'
        cx, cy, radius = pupil
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>浅蓝小 see · {title}</title><defs><clipPath id="eye-opening">{eye_outline}</clipPath></defs>'
            f'{behind}<g id="body-layer">{body}</g>'
            f'<g id="eye-layer"><g fill="#FFFCFA">{eye_outline}</g>'
            f'<circle id="pupil" cx="{cx}" cy="{cy}" r="{radius}" clip-path="url(#eye-opening)" fill="#111111"/></g>'
            f'{front}{skis if key == "ski" else ""}</svg>'
        )
        stem = f'avatar-a7cbf6-{key}'
        (review/f'character-svg/{stem}-review.svg').write_text(svg)
        (review/f'{stem}-source.json').write_text(json.dumps({
            'id':stem+'-review', 'name':name, 'colour':colour, 'view':view, 'bodyHeight':112.5, 'baseline':176,
            'bodyReference':str(body_file.relative_to(root)), 'eyeSource':str(avatar_file),
            'eyeNode':'default-image_5', 'avatarSources':['序号26.png','序号35.png','circle/序号30.png','circle/序号44.png'],
            'contact':contact, 'shoulderY':shoulder_y, 'svgSha256':hashlib.sha256(svg.encode()).hexdigest(),
            'status':'pending-user-review', 'approved':False,
        }, ensure_ascii=False, indent=2)+'\n')
        result[key] = svg
    return result
