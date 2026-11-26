"""Deep-leaf-green variants from the four specific See Crew references."""
import copy
import hashlib
import json
import math
import xml.etree.ElementTree as ET


def puff(cx, cy, radius, lobes=9):
    a0 = -math.pi/2
    inner = radius*.80
    p = [f'M{cx+inner*math.cos(a0):.3f} {cy+inner*math.sin(a0):.3f}']
    for i in range(lobes):
        mid = a0+(i+.5)*math.tau/lobes
        end = a0+(i+1)*math.tau/lobes
        p.append(f'Q{cx+radius*1.22*math.cos(mid):.3f} {cy+radius*1.22*math.sin(mid):.3f} {cx+inner*math.cos(end):.3f} {cy+inner*math.sin(end):.3f}')
    return ' '.join(p)+'Z'


def build_deepleaf_four(root):
    ns = {'s': 'http://www.w3.org/2000/svg'}
    ET.register_namespace('', ns['s'])
    base = root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    body = ET.parse(base).find('.//s:g[@id="body-layer"]/s:path', ns).get('d')
    source_path = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    source = ET.parse(source_path)
    avatar = source.find('.//s:g[@id="default-image_21"]', ns)
    assert avatar[0].get('fill') == '#426746'
    clip = source.find('.//s:clipPath[@id="clip20_42_10093"]', ns)
    stroke = 'stroke="#111111" stroke-width="2.5" stroke-linejoin="round"'

    graduate = (
        f'<g id="mortarboard-layer" {stroke}>'
        '<path id="cap-headband" d="M114 56 Q139 49 164 56 L169 76 Q140 87 110 76Z" fill="#505050"/>'
        '<path id="cap-board-edge" d="M87 49 L140 70 L190 47 L190 51 L140 74 L87 53Z" fill="#3F3F3F"/>'
        '<path id="cap-top" d="M87 49 L136 28 L190 47 L140 70Z" fill="#535352"/>'
        '<path d="M138 49 Q113 56 97 53 L97 90" fill="none" stroke-width="3.8" stroke-linecap="round"/>'
        '<path id="tassel-cord" d="M138 49 Q113 56 97 53 L97 90" fill="none" stroke="#FFE253" stroke-width="1.7" stroke-linecap="round"/>'
        '<circle cx="138" cy="49" r="3" fill="#FFE253"/>'
        '<path id="tassel" d="M97 94 C93 99 91 103 91 112 Q97 116 103 112 C103 103 101 99 97 94Z" fill="#FFE253"/>'
        '<path d="M97 105 V113" fill="none" stroke-width="1.5"/>'
        '<circle cx="97" cy="92" r="3.3" fill="#FF88B5"/></g>'
        '<g id="graduate-arm-layer" stroke="#111111" stroke-width="2.8" stroke-linecap="round" fill="none">'
        '<path d="M198 139 C209 143 221 132 216 119"/></g>'
        '<circle id="graduate-hand" cx="216" cy="114.5" r="4.5" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'
        '<path id="graduate-gesture" d="M212 97 L211 90 M222 101 L228 97" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"/>'
    )

    angle = math.radians(-18)
    def scope_point(x, y):
        return (222+(x-222)*math.cos(angle)-(y-94)*math.sin(angle),
                94+(x-222)*math.sin(angle)+(y-94)*math.cos(angle))
    mount = scope_point(222, 112)
    grip = scope_point(206, 108)
    telescope = (
        '<g id="tripod-layer" stroke="#111111" stroke-width="2.8" stroke-linecap="round" fill="none">'
        f'<path d="M{mount[0]:.5f} {mount[1]:.5f} L207 179 M{mount[0]:.5f} {mount[1]:.5f} L251 179 M{mount[0]:.5f} {mount[1]:.5f} V181"/></g>'
        '<path id="telescope-arm" '
        f'd="M197 137 C206 143 212 129 {grip[0]:.5f} {grip[1]:.5f}" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'
        f'<g id="telescope-and-hand-layer" transform="rotate(-18 222 94)" {stroke}>'
        '<circle id="scope-mount" cx="222" cy="112" r="5" fill="#FF88B5"/>'
        '<g id="telescope-layer">'
        '<rect id="eyepiece" x="181" y="88" width="17" height="12" rx="3" fill="#FF88B5"/>'
        '<rect x="196" y="82" width="45" height="24" rx="4" fill="#FFFADD"/>'
        '<rect x="235" y="78" width="15" height="32" rx="3" fill="#8D57EA"/>'
        '<ellipse cx="250" cy="94" rx="10" ry="17" fill="#FFE253"/>'
        '<ellipse cx="252" cy="94" rx="6" ry="12" fill="#A7CBF6" stroke-width="1.7"/>'
        '<path d="M251 86 Q257 90 256 97" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>'
        '<circle id="focus-knob" cx="206" cy="108" r="4" fill="#FFE253"/></g>'
        '<circle id="scope-hand" cx="206" cy="108" r="4.3" fill="#FFFCFA" stroke-width="2.6"/></g>'
        '<path id="telescope-gesture" d="M180 68 L182 61 M189 73 L195 68" fill="none" stroke="#111111" stroke-width="2" stroke-linecap="round"/>'
    )

    pom_left = puff(90, 143, 27)
    pom_right = puff(191, 141, 27)
    cheer = (
        '<g id="cheer-arms-layer" stroke="#111111" stroke-width="2.8" stroke-linecap="round" fill="none">'
        '<path d="M82 136 Q75 146 90 143 M197 136 Q206 145 191 141"/></g>'
        '<g id="hidden-pom-grips" fill="#FFFCFA" stroke="#111111" stroke-width="2.6">'
        '<circle cx="90" cy="143" r="4.3"/><circle cx="191" cy="141" r="4.3"/></g>'
        '<defs>'
        f'<clipPath id="left-pom-clip"><path d="{pom_left}"/></clipPath>'
        f'<clipPath id="right-pom-clip"><path d="{pom_right}"/></clipPath></defs>'
        f'<g id="pompoms-layer" {stroke}>'
        f'<path id="left-pom" d="{pom_left}" fill="#FF88B5"/>'
        f'<path id="right-pom" d="{pom_right}" fill="#FFE253"/>'
        '<g stroke-width="1.8" stroke-linecap="round" fill="none">'
        '<path clip-path="url(#left-pom-clip)" d="M90 143 L80 131 M90 143 L96 128 M90 143 L105 143 M90 143 L96 158 M90 143 L77 152" stroke="#8D57EA"/>'
        '<path clip-path="url(#right-pom-clip)" d="M191 141 L179 130 M191 141 L198 127 M191 141 L206 142 M191 141 L196 157 M191 141 L177 151" stroke="#FC594C"/></g></g>'
        '<g id="cheer-gesture" stroke="#111111" stroke-width="2.2" stroke-linecap="round" fill="none">'
        '<path d="M75 93 L72 86 M83 88 V80 M204 90 L209 84 M212 98 L220 96"/></g>'
    )

    cloud = puff(224, 61, 31, 8)
    idea = (
        f'<g id="thought-layer" {stroke} fill="#FFFADD">'
        '<circle id="thought-dot-small" cx="202" cy="113" r="3.2"/>'
        '<circle id="thought-dot-large" cx="212" cy="99" r="4.8"/>'
        f'<path id="thought-cloud" d="{cloud}"/></g>'
        f'<g id="lightbulb-layer" {stroke}>'
        '<path id="bulb-glass" d="M218 65 C216 60 211 58 211 51 C211 36 237 36 237 51 C237 58 232 60 230 65Z" fill="#FFE253"/>'
        '<path d="M221 65 V58 L226 54 M227 65 V58 L222 54" fill="none" stroke-width="1.8" stroke-linecap="round"/>'
        '<path d="M218 65 H230 V71 Q224 77 218 71Z" fill="#8D57EA"/>'
        '<path d="M220 69 H228" fill="none" stroke="#FFFFFF" stroke-width="1.3"/>'
        '<path d="M217 48 Q218 43 223 43" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/></g>'
    )

    refs = {
        'graduate': ('毕业啦', (151, 102), graduate, [[216, 114.5]], 'MWDCPAN2F9XO5.info/AISEE See Crew V3 · B22-graduate · 20261112-173357 · 4cd3fd.png', 'Mortarboard band underneath exterior top board, overlaps head; tassel attached to top button. Single raised hand.'),
        'telescope': ('看得更远', (159, 103), telescope, [list(grip)], 'MWDCPAMNMJFSI.info/AISEE See Crew V3 · B21-telescope · 20261112-173357 · 8bb8fb.png', 'Ball hand on focus knob, instrument and hand share rotation. Tripod feet connect to transformed mount under barrel; forearm arrives from below-left.'),
        'cheer': ('一起加油', (146, 100), cheer, [[90, 143], [191, 141]], 'MWDCPALDUH3FV.info/AISEE See Crew V3 · B18-cheer · 20261112-173357 · d7aa33.png', 'Hands grip the backs of two pompoms; pompoms occlude hands and forearms, as in reference. No free-floating visible hand.'),
        'idea': ('灵感亮了', (151, 99), idea, [], 'MWDCPAK8R5QTJ.info/AISEE See Crew V3 · B16-idea · 20261112-173357 · 70ea7f.png', 'Literal lightbulb inside an isolated thought cloud; two dots lead from head, no physical arm-to-bubble connection.'),
    }
    result = {}
    for pose, (name, (px, py), props, grips, reference, contact) in refs.items():
        eye = copy.deepcopy(avatar[1])
        for parent in eye.iter():
            for child in list(parent):
                if child.tag.endswith('rect') and child.get('fill') == '#111111':
                    parent.remove(child)
                    ET.SubElement(parent, '{'+ns['s']+'}circle', {'id': pose+'-pupil', 'cx':str(992+(px-140)/8.9), 'cy':str(29.5856+(py-104)/8.9), 'r':str(9.2/8.9), 'fill':'#111111'})
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
            f'<title>深叶绿小 see · {name}</title>'
            '<desc>来自深叶绿官方头像，身体路径、身高和基线保持统一。动作分别参考用户提供的学士帽、望远镜、加油花球、灯泡气泡；保留分层路径用于后续动画。</desc>'
            f'<defs>{ET.tostring(clip,encoding="unicode")}</defs><g id="body-layer"><path d="{body}" fill="#426746"/></g>'
            f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-992 -29.5856)">{ET.tostring(eye,encoding="unicode")}</g>{props}</svg>'
        )
        folder = root/'v5-2/review'
        approval_path = folder/f'avatar-426746-{pose}-approval.json'
        approval = json.loads(approval_path.read_text()) if approval_path.exists() else None
        digest = hashlib.sha256(svg.encode()).hexdigest()
        if approval: assert approval.get('confirmed') and approval['svgSha256']==digest
        (folder/f'character-svg/avatar-426746-{pose}-review.svg').write_text(svg)
        (folder/f'avatar-426746-{pose}-source.json').write_text(json.dumps({
            'id':f'avatar-426746-{pose}-review','name':name,'colour':'#426746',
            'status':'approved' if approval else 'pending-user-review','approved':bool(approval),'approval':approval,
            'bodyPath':body,'bodyHeight':112.5,'baseline':176,'bodyTransform':'none','bodyReference':str(base.relative_to(root)),
            'eyeSource':str(source_path),'eyeNode':'default-image_21','avatarSources':['序号33.png','circle/序号28.png'],
            'actionReference':reference,'gripAnchors':grips,'contact':contact,'handsOccludedByProps':pose=='cheer',
            'accessoryColours':['#4353FF','#FF88B5','#FFE253','#8D57EA','#A7CBF6','#FC594C'],
            'fixedOnly':['colour','bodyHeight','bodyShape'],'svgSha256':digest,
        },ensure_ascii=False,indent=2))
        result[pose] = svg
    return result
