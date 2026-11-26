"""Six poses each for the hot-pink, true-red and mist-grey avatar families."""
import hashlib
import json
import xml.etree.ElementTree as ET

from freshgreen_daily_four_v52 import arm, hand

FAMILIES = {
    'hotpink': ('ff88b5', '亮粉', 'default-image_9', 416, ['序号29.png', 'circle/序号25.png']),
    'truered': ('e93a2c', '正红', 'default-image_22', 1040, ['序号30.png', 'circle/序号27.png']),
    'mistgrey': ('eff2f6', '浅雾灰', 'default-image_4', 176, ['序号24.png', 'circle/序号45.png']),
}
INK = 'stroke="#111111" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"'


def inked(name, shapes):
    return f'<g id="{name}" {INK}>{shapes}</g>'


def pink_poses():
    answers = (
        arm('left-arm', 'M82 139 C87 151 94 154 103 151')
        + arm('right-arm', 'M197 139 C191 151 183 155 174 153')
        + inked('question-and-answer',
            '<path d="M105 126 H128 Q133 126 133 131 V152 Q133 157 128 157 H118 L110 163 V157 H105 Q100 157 100 152 V131 Q100 126 105 126Z" fill="#FFDD06"/>'
            '<path d="M111 136 Q111 131 116 131 Q122 131 122 135 Q122 138 118 139 Q116 140 116 143" fill="none" stroke-width="2.2"/>'
            '<circle cx="116" cy="149" r="1.5" fill="#111111" stroke="none"/>'
            '<path d="M144 130 H173 Q178 130 178 136 V159 Q178 164 173 164 H163 V170 L154 164 H144 Q139 164 139 159 V136 Q139 130 144 130Z" fill="#90F4F8"/>'
            '<path d="M147 139 H171 M147 146 H166 M147 153 H158" fill="none" stroke="#4353FF" stroke-width="2"/>')
        + hand('left-hand', 103, 151) + hand('right-hand', 174, 153)
    )
    fan_far = arm('far-arm', 'M90 139 C81 146 72 143 69 137')
    fan = (
        arm('near-arm', 'M159 139 C173 150 196 148 210 136')
        + '<g transform="translate(9 0)">'
        + inked('folding-fan',
            '<path d="M201 136 L177 106 Q189 91 207 88 Q225 86 239 97Z" fill="#FFFADD"/>'
            '<path d="M201 136 L188 97 Q205 85 221 89Z" fill="#8D57EA"/>'
            '<path d="M201 136 L221 89 Q231 91 239 97Z" fill="#90F4F8"/>'
            '<path d="M201 136 L177 106 Q189 91 207 88 Q225 86 239 97Z" fill="none"/>'
            '<path d="M201 138 L197 148" stroke="#4353FF" stroke-width="5"/>')
        + '<path d="M245 98 Q251 99 255 103 M244 106 Q251 107 253 110" fill="none" stroke="#4353FF" stroke-width="1.9" stroke-linecap="round"/></g>'
        + hand('far-hand', 69, 137) + hand('near-hand', 210, 136)
    )
    mentions = (
        arm('left-arm', 'M82 139 C77 150 70 151 66 146')
        + arm('right-arm', 'M197 139 C203 148 212 146 217 138')
        + inked('mention-card',
            '<path d="M208 108 H240 Q245 108 245 113 V132 Q245 137 240 137 H223 L215 145 V137 H208 Q203 137 203 132 V113 Q203 108 208 108Z" fill="#FFFADD"/>'
            '<path d="M230 130 C222 134 215 129 215 122 C215 114 223 112 229 116 C235 120 231 128 227 126 Q225 125 227 119 C222 116 219 122 222 125 Q225 127 227 123" fill="none" stroke="#4353FF" stroke-width="1.9"/>'
            '<circle cx="244" cy="108" r="5.3" fill="#FC594C" stroke-width="1.8"/>')
        + hand('left-hand', 66, 146) + hand('right-hand', 217, 138)
        + '<path d="M251 98 L254 93 M255 104 L261 103" fill="none" stroke="#111111" stroke-width="1.9" stroke-linecap="round"/>'
    )
    bow = (
        arm('left-arm', 'M82 139 C90 151 106 150 116 139')
        + arm('right-arm', 'M197 139 C189 151 173 150 164 139')
        + inked('bow',
            '<path d="M139 141 L135 168 L128 162 L121 164 L130 143Z M141 141 L147 166 L153 161 L160 163 L151 143Z" fill="#FC594C"/>'
            '<path d="M139 138 C128 124 115 119 113 133 Q110 146 122 148 Q130 148 139 141Z" fill="#FFDD06"/>'
            '<path d="M141 138 C153 124 166 119 168 133 Q171 146 159 148 Q150 148 141 141Z" fill="#FFDD06"/>'
            '<path d="M119 133 Q127 134 133 139 M161 133 Q153 134 147 139" fill="none" stroke-width="1.6"/>'
            '<rect x="135.5" y="132" width="10" height="13" rx="4" fill="#FC594C"/>')
        + hand('left-hand', 116, 139) + hand('right-hand', 164, 139)
    )
    balloon_far = arm('far-arm', 'M190 139 C197 147 205 150 211 144')
    balloons = (
        arm('near-arm', 'M119 139 C111 147 94 142 87 134')
        + inked('balloons',
            '<path d="M61 85 C58 105 77 111 87 134 M83 85 C76 106 91 111 87 134" fill="none" stroke-width="1.65"/>'
            '<path d="M59 83 L55 88 L63 89 L62 84Z M83 81 L81 87 L89 86 L86 81Z" fill="#FFFADD" stroke-width="1.8"/>'
            '<ellipse cx="58" cy="70" rx="13" ry="16" transform="rotate(-14 58 70)" fill="#4353FF"/>'
            '<ellipse cx="84" cy="65" rx="13" ry="17" transform="rotate(12 84 65)" fill="#90F4F8"/>'
            '<path d="M52 62 Q55 59 58 59 M81 57 Q84 54 87 55" fill="none" stroke="#FFFCFA" stroke-width="2.1"/>')
        + hand('near-hand', 87, 134) + hand('far-hand', 211, 144)
    )
    dance_far = arm('far-arm', 'M96 139 C85 136 78 128 74 123')
    dance = (
        arm('near-arm', 'M150 139 C164 151 188 145 200 133')
        + '<path d="M198 141 L213 108" fill="none" stroke="#111111" stroke-width="4.6" stroke-linecap="round"/>'
        '<path d="M198 141 L213 108" fill="none" stroke="#FFDD06" stroke-width="2.1" stroke-linecap="round"/>'
        '<path d="M213 108 C220 103 216 88 226 84 C249 74 257 105 240 110 C226 114 230 132 248 135" fill="none" stroke="#4353FF" stroke-width="4" stroke-linecap="round"/>'
        + hand('far-hand', 74, 123) + hand('near-hand', 200, 133)
        + '<path d="M70 112 L67 107 M77 110 L77 104" fill="none" stroke="#111111" stroke-width="1.9" stroke-linecap="round"/>'
    )
    return [
        ('answers', '整理问答', 'front', (146, 110), '', answers, '左手拿问题气泡，右手扶住回答卡片。'),
        ('fan', '摇摇扇子', 'right', (172, 108), fan_far, fan, '远手在身后露出，近手握住扇骨下端。'),
        ('mentions', '追踪品牌提及', 'front', (153, 105), '', mentions, '右手接住带提醒点的提及气泡，左手自然张开。'),
        ('bow', '系个蝴蝶结', 'front', (140, 110), '', bow, '两手分别拉住两边蝴蝶结，丝带尾在结后。'),
        ('balloons', '抓住气球', 'left', (105, 104), balloon_far, balloons, '近手扣住两根气球绳的汇合处。'),
        ('dance', '跳支舞', 'profile', (180, 103), dance_far, dance, '近手握彩带棒，彩带从棒尖向外展开。'),
    ]


def red_poses():
    racket_far = arm('far-arm', 'M91 139 C80 145 74 137 69 130')
    racket = (
        arm('near-arm', 'M155 139 C168 150 191 147 201 136')
        + inked('racket',
            '<path d="M193 148 L218 109" fill="none" stroke-width="6"/>'
            '<path d="M193 148 L207 127" fill="none" stroke="#8D57EA" stroke-width="3.3"/>'
            '<ellipse cx="222" cy="99" rx="14" ry="19" transform="rotate(30 222 99)" fill="#FFFADD" stroke="#111111" stroke-width="2.7"/>'
            '<path d="M210 97 L226 107 M215 89 L231 99 M220 85 L234 94 M212 103 L224 86 M217 109 L230 89" fill="none" stroke="#A7CBF6" stroke-width="1.35"/>'
            '<circle cx="253" cy="83" r="6.2" fill="#C9FE12" stroke-width="1.85"/>'
            '<path d="M251 79 Q250 82 252 85" fill="none" stroke="#FFFCFA" stroke-width="1.35"/>')
        + hand('far-hand', 69, 130) + hand('near-hand', 201, 136)
        + '<path d="M245 73 L240 69 M251 71 L249 65" fill="none" stroke="#111111" stroke-width="1.75" stroke-linecap="round"/>'
    )
    compare = (
        arm('left-arm', 'M82 139 C87 150 96 155 104 151')
        + arm('right-arm', 'M197 139 C191 151 182 155 174 151')
        + inked('visibility-comparison',
            '<rect x="103" y="125" width="72" height="45" rx="5" fill="#FFFADD"/>'
            '<path d="M104 134 H174" fill="none" stroke-width="1.75"/>'
            '<path d="M109 130 H111 M116 130 H118" fill="none" stroke="#8D57EA" stroke-width="1.8"/>'
            '<path d="M117 144 H164 M117 156 H164" fill="none" stroke="#D8DEE8" stroke-width="5.6"/>'
            '<path d="M117 144 H155" fill="none" stroke="#4353FF" stroke-width="5.6"/>'
            '<path d="M117 156 H140" fill="none" stroke="#FF88B5" stroke-width="5.6"/>')
        + hand('left-hand', 104, 151) + hand('right-hand', 174, 151)
    )
    sources = (
        arm('left-arm', 'M82 139 C86 150 96 156 107 151')
        + arm('right-arm', 'M197 139 C196 150 188 155 182 150')
        + inked('source-pages',
            '<path d="M113 129 L149 125 L154 164 L118 168Z" fill="#A7CBF6"/>'
            '<path d="M108 134 H145 L150 140 V169 H108Z" fill="#FFFADD"/>'
            '<path d="M145 135 V141 H149" fill="none" stroke-width="1.3"/>'
            '<path d="M116 145 H137 M116 152 H139 M116 159 H131" fill="none" stroke="#8D57EA" stroke-width="1.7"/>')
        + inked('source-lens',
            '<path d="M170 139 L188 154" fill="none" stroke-width="6.8"/>'
            '<path d="M170 139 L188 154" fill="none" stroke="#FFDD06" stroke-width="3.4"/>'
            '<circle cx="161" cy="130" r="13" fill="#90F4F8"/>'
            '<path d="M152 129 Q153 123 158 122" fill="none" stroke="#FFFCFA" stroke-width="1.8"/>')
        + hand('left-hand', 107, 151) + hand('right-hand', 182, 150)
    )
    cart_far = arm('far-arm', 'M192 139 C198 142 203 135 205 126')
    cart = (
        arm('near-arm', 'M159 139 C172 151 196 152 212 139')
        + inked('cart',
            '<path d="M201 122 L208 123 L223 163 H260" fill="none" stroke-width="3.4"/>'
            '<path d="M227 139 L228 118 L251 116 L254 143Z" fill="#FFDD06"/>'
            '<path d="M237 118 V135" fill="none" stroke="#FC594C" stroke-width="3.2"/>'
            '<path d="M213 136 H266 L260 157 Q259 160 255 160 H223Z" fill="#90F4F8"/>'
            '<path d="M228 142 V154 M239 142 V154 M250 142 V154" fill="none" stroke="#4353FF" stroke-width="1.55"/>'
            '<circle cx="228" cy="168" r="6" fill="#8D57EA"/><circle cx="255" cy="168" r="6" fill="#8D57EA"/>'
            '<path d="M228 168 H228.2 M255 168 H255.2" stroke="#FFFCFA" stroke-width="2.7"/>')
        + hand('far-hand', 205, 126) + hand('near-hand', 212, 139)
    )
    towel_far = arm('far-arm', 'M96 139 C87 146 77 145 74 137')
    towel = (
        arm('near-arm', 'M156 139 C171 148 195 139 204 121')
        + inked('towel',
            '<path d="M178 82 Q190 80 201 89 L204 120 Q195 127 182 121 L177 107 Q182 101 178 82Z" fill="#90F4F8"/>'
            '<path d="M182 89 Q193 89 199 94 M183 115 Q192 120 201 116" fill="none" stroke="#4353FF" stroke-width="1.9"/>'
            '<path d="M187 92 Q189 102 187 107" fill="none" stroke="#FFFCFA" stroke-width="2"/>')
        + hand('far-hand', 74, 137) + hand('near-hand', 204, 121)
        + '<path d="M207 88 L213 82 M210 96 L218 94" fill="none" stroke="#111111" stroke-width="1.85" stroke-linecap="round"/>'
    )
    conduct = (
        arm('left-arm', 'M82 139 C73 145 61 138 61 126')
        + arm('right-arm', 'M197 139 C204 145 218 134 218 122')
        + inked('baton',
            '<path d="M216 132 L233 91 L222 135Z" fill="#FFFADD" stroke-width="1.8"/>'
            '<path d="M216 133 L219 125" stroke="#8D57EA" stroke-width="4"/>')
        + hand('left-hand', 61, 126) + hand('right-hand', 218, 122)
        + inked('music',
            '<path d="M243 77 V64 L254 60 V73" fill="none" stroke-width="2.2"/>'
            '<ellipse cx="240" cy="78" rx="4.4" ry="2.6" transform="rotate(-24 240 78)" fill="#8D57EA" stroke-width="1.6"/>'
            '<ellipse cx="251" cy="74" rx="4.4" ry="2.6" transform="rotate(-24 251 74)" fill="#8D57EA" stroke-width="1.6"/>'
            '<path d="M53 116 L49 112 M60 114 V109" fill="none" stroke-width="1.75"/>')
    )
    return [
        ('racket', '打一拍', 'right', (173, 103), racket_far, racket, '近手握拍柄，远手张开带动转身。'),
        ('compare', '比较可见度', 'front', (146, 110), '', compare, '两手搭住比较面板，长短条对比两组可见度。'),
        ('sources', '查找来源', 'front', (149, 107), '', sources, '左手拿来源文档，右手握镜柄，镜片叠在文档前。'),
        ('cart', '推推小车', 'right', (171, 104), cart_far, cart, '远手在车把上端，近手握下方，两手沿同一个车把分开。'),
        ('towel', '擦擦汗', 'profile', (164, 104), towel_far, towel, '近臂由下方弯向毛巾右下角，手包住巾角外缘，毛巾贴着额侧。'),
        ('conduct', '指挥一下', 'front', (152, 104), '', conduct, '右手握指挥棒下端，左手抬起带节奏。'),
    ]


def grey_poses():
    luggage_far = arm('far-arm', 'M95 139 C83 147 77 144 73 138')
    luggage = (
        inked('cap',
            '<path d="M100 84 C103 61 118 46 144 45 C164 45 180 57 187 75 Q200 76 205 84 Q194 89 176 87 Q139 79 100 84Z" fill="#4353FF"/>'
            '<path d="M176 87 Q180 78 187 75 Q200 76 205 84 Q194 89 176 87Z" fill="#FF88B5"/>'
            '<path d="M143 46 Q128 56 126 81 M159 50 Q172 57 178 68" fill="none" stroke="#A7CBF6" stroke-width="1.8"/>')
        + arm('near-arm', 'M159 139 C175 149 194 141 204 133')
        + inked('suitcase',
            '<path d="M195 143 V137 Q195 133 199 133 H209 Q213 133 213 137 V143" fill="none" stroke-width="3.2"/>'
            '<rect x="184" y="141" width="43" height="32" rx="6" fill="#F6B76C"/>'
            '<path d="M193 143 V170 M217 143 V170" fill="none" stroke="#8D57EA" stroke-width="3.3"/>'
            '<path d="M202 156 L207 151 L212 156 L207 162Z" fill="#FFFADD" stroke-width="1.65"/>')
        + hand('far-hand', 73, 138) + hand('near-hand', 204, 133)
    )
    timer = (
        arm('left-arm', 'M82 139 C86 153 100 165 120 162')
        + arm('right-arm', 'M197 139 C194 153 180 165 160 162')
        + inked('hourglass',
            '<path d="M125 126 H155 Q155 137 145 142 Q140 145 146 149 Q155 154 156 163 H124 Q125 154 134 149 Q140 145 135 142 Q125 137 125 126Z" fill="#DDF7F8"/>'
            '<path d="M128 132 H152 Q148 140 140 143 Q134 141 128 132Z M129 160 Q141 153 151 160Z" fill="#F6B76C" stroke="none"/>'
            '<path d="M140 145 V151" stroke="#F6B76C" stroke-width="1.6" fill="none"/>'
            '<rect x="119" y="120" width="42" height="7" rx="2.5" fill="#8D57EA"/>'
            '<rect x="119" y="159" width="42" height="7" rx="2.5" fill="#8D57EA"/>')
        + hand('left-hand', 120, 162) + hand('right-hand', 160, 162)
    )
    trend = (
        arm('left-arm', 'M82 139 C86 152 97 155 106 153')
        + arm('right-arm', 'M197 139 C193 151 183 155 174 153')
        + inked('trend-monitor',
            '<rect x="105" y="125" width="70" height="43" rx="5" fill="#A7CBF6"/>'
            '<path d="M105 135 H175" fill="none" stroke-width="1.7"/>'
            '<path d="M113 130 H115 M120 130 H122" fill="none" stroke="#111111" stroke-width="1.55"/>'
            '<path d="M116 141 V160 H163" fill="none" stroke="#FFFADD" stroke-width="1.8"/>'
            '<path d="M119 156 L130 150 L141 153 L153 144 L165 141" fill="none" stroke="#4353FF" stroke-width="2.5"/>'
            '<circle cx="165" cy="141" r="2.4" fill="#FFDD06" stroke-width="1.35"/>')
        + hand('left-hand', 106, 153) + hand('right-hand', 174, 153)
    )
    moon = (
        arm('left-arm', 'M82 139 C86 151 99 157 120 150')
        + arm('right-arm', 'M197 139 C193 153 178 157 160 150')
        + inked('crescent',
            '<path d="M133 122 C127 139 140 153 164 146 C159 164 140 169 127 160 C113 151 115 130 133 122Z" fill="#FFDD06"/>'
            '<path d="M122 143 Q122 150 128 154" fill="none" stroke="#FFFADD" stroke-width="2.1"/>'
            '<path d="M170 117 Q172 124 179 126 Q172 128 170 135 Q168 128 161 126 Q168 124 170 117Z" fill="#8D57EA" stroke-width="1.8"/>')
        + hand('left-hand', 120, 150) + hand('right-hand', 160, 150)
    )
    broom_far = arm('far-arm', 'M191 139 C200 149 207 151 210 146')
    broom = (
        arm('near-arm', 'M119 139 C112 147 99 146 91 138')
        + inked('broom',
            '<path d="M90 138 L100 122 Q102 119 105 121 Q107 123 105 126 L82 160 L77 157Z" fill="#8D57EA"/>'
            '<path d="M79 151 Q71 158 56 160 Q53 170 66 177 Q75 165 86 159Z" fill="#FFDD06"/>'
            '<path d="M75 157 L81 162" stroke="#FC594C" stroke-width="3"/>'
            '<path d="M68 163 L61 168 M73 164 L66 173" stroke="#F6B76C" stroke-width="1.8"/>')
        + hand('near-hand', 91, 138) + hand('far-hand', 210, 146)
        + '<path d="M40 174 L48 172 M48 182 L56 181" fill="none" stroke="#4353FF" stroke-width="1.75" stroke-linecap="round"/>'
    )
    citations = (
        arm('left-arm', 'M82 139 C86 152 97 157 108 153')
        + arm('right-arm', 'M197 139 C193 150 183 150 175 143')
        + inked('citation-sheet',
            '<path d="M109 125 H151 L162 136 V170 H109Z" fill="#FFFADD"/>'
            '<path d="M151 125 V136 H162" fill="none" stroke-width="1.6"/>'
            '<path d="M122 136 Q117 139 119 144 M130 136 Q125 139 127 144" fill="none" stroke="#8D57EA" stroke-width="2.8"/>'
            '<path d="M118 152 H147 M118 159 H137" fill="none" stroke="#4353FF" stroke-width="1.8"/>')
        + inked('citation-check',
            '<circle cx="169" cy="139" r="11" fill="#D3F6A8" stroke-width="2.1"/>'
            '<path d="M163 139 L167 143 L175 135" fill="none" stroke="#426746" stroke-width="2.15"/>')
        + hand('left-hand', 108, 153) + hand('right-hand', 175, 143)
    )
    return [
        ('luggage', '拎好行李', 'right', (165, 107), luggage_far, luggage, '帽沿包住额头，近手在提把顶端，箱子自然下垂。'),
        ('timer', '看看沙漏', 'front', (144, 108), '', timer, '两手从左右托住沙漏下端。'),
        ('trend', '监测变化', 'front', (140, 108), '', trend, '两手握住趋势面板两侧，折线末点示意新的观测值。'),
        ('moon', '捧个月亮', 'front', (143, 109), '', moon, '两手分别扶住月牙的左外缘和右尖端。'),
        ('broom', '扫一扫', 'left', (108, 108), broom_far, broom, '近手握住斜向扫柄，远手露出作平衡。'),
        ('citations', '核对引用', 'front', (149, 108), '', citations, '左手稳住引文，右手从侧缘贴上勾选标记。'),
    ]


POSES = {
    'hotpink': pink_poses(),
    'truered': red_poses(),
    'mistgrey': grey_poses(),
}


def build_final_families(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    avatar_file = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    avatar_svg = ET.parse(avatar_file)
    body_file = root/'v5-2/assets/character-vectors/A01-hello.svg'
    front = ET.parse(body_file).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    review = root/'v5-2/review'
    svgs = review/'character-svg'
    views = {}
    for view, pose in [('right', 'paint'), ('left', 'bird'), ('profile', 'ski')]:
        file = svgs/f'avatar-a7cbf6-{pose}-review.svg'
        source = ET.parse(file)
        body = source.find('.//s:g[@id="body-layer"]/s:path', ns)
        eye = source.find('.//s:clipPath[@id="eye-opening"]/s:path', ns)
        views[view] = (body, eye, str(file.relative_to(root)))
    result = {}
    for family, (hex_key, label, avatar_id, center, avatar_sources) in FAMILIES.items():
        colour = '#'+hex_key.upper()
        avatar = avatar_svg.find(f'.//s:g[@id="{avatar_id}"]', ns)
        assert avatar[0].get('fill') == colour
        front_eye = avatar.find('.//s:mask//s:path', ns).get('d')
        edge = ' stroke="#D8DEE8" stroke-width="1"' if family == 'mistgrey' else ''
        for key, name, view, (cx, cy), behind, props, contact in POSES[family]:
            if view == 'front':
                body = f'<path d="{front}" fill="{colour}"{edge}/>'
                eye = f'<path d="{front_eye}" transform="translate(140 104) scale(8.9) translate(-{center} -29.5856)"/>'
                body_ref = str(body_file.relative_to(root))
                radius = 9.1
            else:
                body_path, eye_path, body_ref = views[view]
                body_transform = body_path.get('transform')
                eye_transform = eye_path.get('transform')
                body_matrix = f' transform="{body_transform}"' if body_transform else ''
                eye_matrix = f' transform="{eye_transform}"' if eye_transform else ''
                body = f'<path d="{body_path.get("d")}"{body_matrix} fill="{colour}"{edge}/>'
                eye = f'<path d="{eye_path.get("d")}"{eye_matrix}/>'
                radius = 8 if view == 'profile' else 8.8
            svg = (
                '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
                f'<title>{label}小 see · {name}</title><defs><clipPath id="eye-opening">{eye}</clipPath></defs>'
                f'{behind}<g id="body-layer">{body}</g>'
                f'<g id="eye-layer"><g fill="#FFFCFA">{eye}</g>'
                f'<circle id="pupil" cx="{cx}" cy="{cy}" r="{radius}" clip-path="url(#eye-opening)" fill="#111111"/></g>'
                f'{props}</svg>'
            )
            stem = f'avatar-{hex_key}-{key}'
            (svgs/f'{stem}-review.svg').write_text(svg)
            (review/f'{stem}-source.json').write_text(json.dumps({
                'id':stem+'-review', 'family':label, 'name':name, 'colour':colour, 'view':view,
                'bodyHeight':112.5, 'baseline':176, 'shoulderY':139, 'bodyReference':body_ref,
                'eyeSource':str(avatar_file), 'eyeNode':avatar_id, 'avatarSources':avatar_sources,
                'contact':contact, 'svgSha256':hashlib.sha256(svg.encode()).hexdigest(),
                'status':'pending-user-review', 'approved':False,
            }, ensure_ascii=False, indent=2)+'\n')
            result[f'avatar-{family}-{key}'] = svg
    return result
