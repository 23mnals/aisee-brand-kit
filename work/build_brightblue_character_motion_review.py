"""Draw the six bright-blue characters and build their offline motion preview."""
from pathlib import Path
from xml.etree import ElementTree as ET

from build_crew_banner_motion_v6 import NS, by_id, namespace_ids
from build_lime_character_motion_review import render_card, render_review_page
from build_paleblue_character_motion_review import prepare
from build_sproutgreen_character_motion_review import review_primitives
from character_brush_v52 import brush_character
from freshgreen_daily_four_v52 import arm, hand
from handbook_v52_crew_banner import approved_crew_scene


BLUE = '#4353FF'
INK = 'stroke="#111111" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"'


def artwork_group(name, contents, attributes=INK):
    return f'<g data-part="{name}" {attributes}>{contents}</g>'


def grip(side, x, y):
    return artwork_group(f'{side}-hand', hand(f'{side}-hand', x, y), '')


def spark(name, path, colour='#111111'):
    return artwork_group(name, f'<path d="{path}"/>',
                         f'opacity="0" fill="none" stroke="{colour}" stroke-width="1.55" stroke-linecap="round"')


def magnet():
    metal = (
        '<path d="M187 130 V115 C187 99 200 90 214 90 C229 90 241 101 241 116 V130 H227 V116 '
        'C227 108 222 104 214 104 C207 104 201 109 201 116 V130Z" fill="#FC594C"/>'
        '<path d="M187 126 H201 V136 H187Z M227 126 H241 V136 H227Z" fill="#EFF2F6"/>'
        '<path d="M194 109 Q198 97 210 97" fill="none" stroke="#FFD7D7" stroke-width="2.4"/>'
    )
    paperclip = ('<path d="M3 -5 V4 C3 9 -4 9 -4 4 V-5 C-4 -12 6 -12 6 -5 V4" '
                 'fill="none" stroke-width="1.8"/>')
    clips = (
        artwork_group(f'clip-{index}', f'<g transform="translate({x} {y}) rotate({angle})">{paperclip}</g>',
                      f'stroke="{colour}" stroke-linecap="round"')
        for index, (x, y, angle, colour) in enumerate(((210, 176, -21, '#596397'),
                                                     (230, 184, 17, '#8C60B6'),
                                                     (251, 174, 36, '#5965BD')))
    )
    return (arm('far-arm', 'M84 137 C76 147 71 147 66 143')
            + arm('near-arm', 'M194 137 C206 139 217 127 206 118')
            + artwork_group('magnet', f'<g transform="translate(13 0)">{metal}</g>') + ''.join(clips)
            + grip('far', 66, 143) + grip('near', 206, 118)
            + spark('magnet-snap', 'M-4 0 L-8 3 M-2 3 L-3 8 M3 3 L6 7', '#8D57EA'))


def tape():
    housing = (
        '<path d="M77 146 Q77 133 91 131 H97 Q109 133 110 145 V157 Q110 164 103 165 H90 '
        'Q77 163 77 152Z" fill="#FFDD06"/>'
        '<path d="M79 154 Q83 164 93 165 H104 Q112 163 112 155 V151 H106 V155 Q105 158 101 158 H88Z" fill="#8D57EA"/>'
        '<path d="M107 148 V155" fill="none" stroke-width="2"/>'
        '<path d="M84 140 Q87 135 93 136" fill="none" stroke="#FFFADD" stroke-width="2"/>'
    )
    brake = '<rect x="95" y="134" width="9" height="6" rx="2" fill="#90F4F8" stroke-width="1.65"/>'
    ticks = ''.join(f'<path d="M{x} 149 v{4 if i % 2 == 0 else 2.6}"/>'
                    for i, x in enumerate(range(108, 237, 6)))
    strip = (
        '<defs><clipPath id="tape-window"><rect data-part="tape-window" x="107" y="147" width="54" height="10"/></clipPath></defs>'
        '<g clip-path="url(#tape-window)">'
        '<rect x="107" y="148" width="132" height="8" fill="#FFFADD" stroke="#111111" stroke-width="1.7"/>'
        f'<g stroke="#8C6A45" stroke-width=".9">{ticks}</g></g>'
    )
    hook = '<path d="M159 147 H162 V156 L159 158 H157 V155 H159Z" fill="#A7CBF6" stroke-width="1.5"/>'
    return (arm('far-arm', 'M82 139 C79 146 85 151 94 147')
            + arm('near-arm', 'M197 139 C192 154 179 159 161 152')
            + artwork_group('tape-reel', housing + artwork_group('tape-brake', brake, ''), INK)
            + artwork_group('tape-strip', strip, '')
            + artwork_group('tape-hook', hook)
            + grip('far', 94, 147) + grip('near', 161, 152)
            + spark('tape-snap', 'M0-5 l3-5 M4-2 l6-1 M1 3 l5 4', '#8D57EA'))


def top():
    profile = 'M198 150 Q217 141 238 150 C236 162 225 170 218 176 C210 169 199 162 198 150Z'
    bars = ''.join(f'<path d="M{x} 147 Q{x + 5} 163 {x - 4} 174" stroke="{colour}" stroke-width="4.6"/>'
                   for x, colour in ((170, '#8D57EA'), (185, '#FFB9B9'), (200, '#8D57EA'), (215, '#FFB9B9'),
                                     (230, '#8D57EA'), (245, '#FFB9B9'), (260, '#8D57EA')))
    prop = (
        f'<defs><clipPath id="top-profile"><path d="{profile}"/></clipPath></defs>'
        f'<path d="{profile}" fill="#FC594C" stroke="none"/>'
        f'<g clip-path="url(#top-profile)"><g data-part="top-bands" fill="none">{bars}</g></g>'
        f'<path d="{profile}" fill="none"/>'
        '<ellipse cx="218" cy="150" rx="20" ry="7" fill="#90F4F8"/>'
        '<ellipse cx="218" cy="150" rx="7" ry="2.8" fill="#A7CBF6" stroke="#247B98" stroke-width="1.1"/>'
        '<path d="M215.5 150 V135 Q215.5 132 218 132 Q220.5 132 220.5 135 V150Z" fill="#FFDD06" stroke-width="1.8"/>'
    )
    return (arm('far-arm', 'M83 139 C77 146 70 142 66 135')
            + arm('near-arm', 'M191 133 C201 144 213 144 218 136')
            + '<ellipse data-part="top-shadow" cx="218" cy="189" rx="16" ry="3.15" fill="#B5BCE1" opacity="0"/>'
            + artwork_group('top-toy', prop) + grip('far', 66, 135) + grip('near', 218, 136)
            + spark('top-swish', 'M-10 1 Q-1 -3 8 0 M-5 5 Q2 3 15 4', '#8D57EA'))


def chick():
    foot1 = artwork_group('rear-foot', '<path d="M207 158 V169 Q203 171 204 174 H213" fill="none" stroke="#D16730" stroke-width="3.2"/>', '')
    foot2 = artwork_group('front-foot', '<path d="M218 159 V169 Q214 173 215 175 H225" fill="none" stroke="#EB8537" stroke-width="3.2"/>', '')
    key = artwork_group('wind-key',
        '<path d="M196 150 H182" fill="none" stroke-width="2.4"/>'
        '<path d="M183 150 Q177 143 174 146 Q171 151 179 152 Q173 153 175 157 Q180 160 183 150Z" fill="#8D57EA" stroke-width="1.6"/>', '')
    toy = (foot1 + key
           + '<path d="M194 150 Q184 147 188 138 Q194 140 201 146 Q200 147 204 143Z" fill="#FFDD06"/>'
           + '<path d="M197 146 Q195 137 201 133 Q202 122 214 123 Q226 122 229 136 '
             'Q231 142 225 146 Q232 155 225 162 Q218 169 202 164 Q190 161 197 146Z" fill="#FFDD06"/>'
           + '<path d="M226 133 L239 137 L227 141Z" fill="#FC594C" stroke-width="1.8"/>'
           + '<path d="M201 150 Q209 143 219 151 Q216 158 205 158Z" fill="#F6B76C" stroke-width="1.7"/>'
           + '<circle cx="219" cy="134" r="2.1" fill="#111111" stroke="none"/>'
           + '<path d="M206 131 Q210 128 213 128" stroke="#FFFADD" fill="none" stroke-width="1.65"/>'
           + foot2)
    return (arm('far-arm', 'M114 139 C129 150 159 152 178 150')
            + arm('near-arm', 'M196 145 C197 162 204 174 216 165')
            + '<ellipse data-part="chick-shadow" cx="217" cy="188" rx="17" ry="3.2" fill="#AAB3DF" opacity="0"/>'
            + artwork_group('chick-toy', toy) + grip('far', 178, 150) + grip('near', 216, 165)
            + spark('key-tick', 'M-1-4 L-1-8 M3-3 l4-3 M4 1 l5 0', '#8D57EA'))


FLAKES = ((121, 123, 1.65), (133, 102, 1.5), (150, 106, 1.45),
          (159, 122, 1.8), (128, 137, 1.5), (149, 138, 1.65),
          (142, 115, 1.35), (155, 130, 1.25), (118, 132, 1.2),
          (139, 129, 1.35), (146, 147, 1.25), (155, 144, 1.55),
          (129, 146, 1.2), (124, 149, 1.38), (138, 151, 1.22))


def globe():
    flakes = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in FLAKES)
    glass = (
        '<defs><clipPath id="snow-glass"><circle cx="140" cy="125" r="27.5"/></clipPath></defs>'
        '<circle cx="140" cy="125" r="29" fill="#A7CBF6"/>'
        '<g clip-path="url(#snow-glass)">'
        '<path d="M110 144 Q124 136 140 145 Q159 150 171 140 V157 H110Z" fill="#FFFADD" stroke="none"/>'
        '<path d="M136 138 V145" stroke="#7853AB" stroke-width="3.6"/>'
        '<path d="M135 111 L144 123 H140 L148 137 Q136 140 124 137 L131 123 H127Z" fill="#A5D500" stroke-width="1.7"/>'
        f'<g data-part="snow-flakes" fill="#FFFCFA" stroke="#93A8DD" stroke-width=".28">{flakes}</g></g>'
        '<path d="M117 118 Q120 106 128 103" fill="none" stroke="#FFFCFA" stroke-width="2.6"/>'
        '<path d="M113 151 Q140 156 167 151 L172 166 Q173 171 166 173 Q140 177 114 173 '
        'Q107 171 108 166Z" fill="#8D57EA"/>'
        '<path d="M121 166 Q140 169 158 166" fill="none" stroke="#FFB9B9" stroke-width="2.15"/>'
    )
    return (arm('far-arm', 'M82 139 C83 165 95 187 113 187')
            + arm('near-arm', 'M198 139 C196 165 185 187 167 187')
            + artwork_group('snow-globe', f'<g transform="translate(0 27)">{glass}</g>')
            + grip('far', 113, 187) + grip('near', 167, 187)
            + spark('globe-motion', 'M-9 4 q3-6 7-7 M4 1 q4-7 9-7', '#8D57EA'))


def keyboard():
    cap = '<rect x="{x}" y="{y}" width="{w}" height="6.5" rx="1.7" fill="{colour}" stroke-width="1.25"/>'
    regular = ''.join(cap.format(x=x, y=y, w=w, colour='#FFFADD')
                      for x, y, w in ((105, 146, 11), (120, 146, 11), (135, 146, 11), (150, 146, 11),
                                      (102, 156, 13), (119, 156, 13), (136, 156, 34), (174, 156, 11)))
    board = ('<path d="M96 142 H183 L195 162 V169 Q193 173 187 174 H93 Q86 173 86 168 V162Z" fill="#FC594C"/>'
             '<path d="M96 142 H183 L195 162 Q196 166 191 166 H90 Q85 166 86 162Z" fill="#FF88B5"/>'
             '<path d="M94 172 Q140 174 184 172" fill="none" stroke="#BA3C66" stroke-width="1.4"/>'
             + regular
             + artwork_group('keycap', cap.format(x=167, y=146, w=11, colour='#FFDD06')
                            + '<path d="M171 149 h3" fill="none" stroke-width="1.05"/>', ''))
    return (arm('far-arm', 'M83 140 C85 152 95 154 108 149')
            + arm('near-arm', 'M192 137 C187 145 180 140 174 132')
            + artwork_group('keyboard', board) + grip('far', 108, 149) + grip('near', 174, 132)
            + spark('key-pop', 'M-6-3 l-5-4 M0-6 l0-6 M7-3 l5-5', '#8D57EA'))


CHARACTERS = (
    ('magnet', '吸住回形针', '磁铁凑近，三枚回形针依次弹上来', (154, 104), magnet),
    ('tape', '拉把卷尺', '拉开看一眼，回卷快到底时伸手刹住', (147, 108), tape),
    ('top', '放个陀螺', '陀螺转着跑，挡一下，再捏住轴提起', (155, 107), top),
    ('chick', '拧拧发条', '拧两下，小鸡一溜跑出去，再接回来', (149, 106), chick),
    ('globe', '摇摇雪花球', '轻晃两下，凑近看雪慢慢落下', (141, 109), globe),
    ('keyboard', '敲敲键盘', '卡键按两次，松手时键帽突然弹起', (147, 108), keyboard),
)


def source_cards(root):
    body_source = ET.parse(root / 'v5-2/assets/character-vectors/A01-hello.svg')
    body = by_id(body_source.getroot(), 'body-layer')[0].get('d')
    avatar_path = root.parent / 'aisee design systerm/assets/avatar/social-avatar-set.svg'
    avatar = by_id(ET.parse(avatar_path).getroot(), 'default-image_14')
    if avatar[0].get('fill') != BLUE:
        raise ValueError('Bright-blue avatar colour has changed')
    eye = avatar.find(f'.//{{{NS}}}mask//{{{NS}}}path').get('d')
    eye_shape = f'<path d="{eye}" transform="translate(140 104) scale(8.9) translate(-656 -29.5856)"/>'
    for pose, title, description, (cx, cy), props in CHARACTERS:
        source = (
            f'<svg xmlns="{NS}" width="280" height="211" viewBox="0 0 280 211"><title>{title}</title>'
            f'<defs><clipPath id="eye-opening">{eye_shape}</clipPath></defs>'
            f'<g id="body-layer"><path d="{body}" fill="{BLUE}"/></g>'
            f'<g id="eye-layer"><g fill="#FFFCFA">{eye_shape}</g>'
            f'<circle id="pupil" cx="{cx}" cy="{cy}" r="9.1" fill="#111111" clip-path="url(#eye-opening)"/></g>'
            f'{props()}</svg>'
        )
        yield pose, title, description, source


def review_artwork(outlined, pose):
    art = prepare(outlined)
    namespace_ids(art, f'brightblue-{pose}')
    return ET.tostring(art, encoding='unicode')


def build(root):
    _, choreography = approved_crew_scene(root)
    cards = []
    for pose, title, description, source in source_cards(root):
        outlined, _ = brush_character(source)
        cards.append(render_card(pose, title, description, review_artwork(outlined, pose)))
    code = (root / 'work/brightblue_character_motion_v52.js').read_text()
    review = render_review_page(root, '亮蓝', BLUE, 'V1', cards, code, review_primitives(choreography))
    # Leave the ground at the bottom right clear for the loose and running props.
    review = review.replace('</style>', '  .stage-play { inset-block:8px auto; }\n'
                            '    @media (max-width:730px) { .stage-play { inset-block:5px auto; } }\n'
                            '  </style>', 1)
    output = root / 'v5-2/review/预览/AISEE-brightblue-character-motion-review-v1.html'
    output.write_text(review, encoding='utf-8')
    print(output)


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[1])
