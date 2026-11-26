"""A single headphone pose; unchanged approved lime body geometry."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_lime_headphones(root):
    ns={'s':'http://www.w3.org/2000/svg'}
    ET.register_namespace('',ns['s'])
    source=root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    tree=ET.parse(source)
    eye=tree.find('.//s:g[@id="eye-layer"]',ns)
    pupil=eye.find('.//s:circle[@id="wave-pupil"]',ns)
    pupil.set('id','headphones-pupil')
    pupil.set('cx',str(368+(134-140)/8.9))
    pupil.set('cy',str(29.5856+(101-104)/8.9))
    body=tree.find('.//s:g[@id="body-layer"]/s:path',ns).get('d')
    defs=ET.tostring(tree.find('.//s:defs',ns),encoding='unicode')
    svg=(
        '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
        '<title>柠檬绿小 see · 戴上耳机 · 审阅稿</title>'
        '<desc>身体路径、#C9FE12、身高与基线保持不变。黄色耳机，单手轻扶耳罩，视线轻轻向上。待用户审阅。</desc>'
        f'{defs}'
        '<path id="headband" d="M78 111 C67 34 207 29 204 111" fill="none" stroke="#111111" stroke-width="3.2" stroke-linecap="round"/>'
        f'<g id="body-layer"><path d="{body}" fill="#C9FE12"/></g>'
        f'{ET.tostring(eye,encoding="unicode")}'
        '<g id="earcups" fill="#FFE253" stroke="#111111" stroke-width="2.8">'
        '<rect x="69" y="100" width="21" height="36" rx="10" transform="rotate(8 79.5 118)"/>'
        '<rect x="193" y="100" width="21" height="36" rx="10" transform="rotate(-8 203.5 118)"/></g>'
        '<path d="M198 149 C219 155 224 139 211 125" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round"/>'
        '<circle id="hand" cx="210" cy="124" r="4.4" fill="#FFFCFA" stroke="#111111" stroke-width="2.6"/>'
        '<g id="music-note" fill="#111111" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M225 73 L228 58 L238 61" fill="none" stroke-width="2.5"/>'
        '<ellipse cx="221.7" cy="74" rx="4.2" ry="3" transform="rotate(-20 221.7 74)" stroke="none"/></g></svg>'
    )
    approval_file=root/'v5-2/review/avatar-c9fe12-headphones-approval.json'
    approval=json.loads(approval_file.read_text()) if approval_file.exists() else None
    if approval:
        assert approval['svgSha256']==hashlib.sha256(svg.encode()).hexdigest(), 'Approved headphones must not change silently'
    folder=root/'v5-2/review'
    (folder/'character-svg/avatar-c9fe12-headphones-review.svg').write_text(svg)
    (folder/'avatar-c9fe12-headphones-source.json').write_text(json.dumps({
        'id':'avatar-c9fe12-headphones-review','name':'戴上耳机','status':'approved' if approval else 'pending-user-review','approved':bool(approval),'approval':approval,
        'colour':'#C9FE12','bodyPath':body,'bodyHeight':112.5,'baseline':176,'bodyTransform':'none',
        'reference':str(source.relative_to(root)),'bodyIdenticalToApprovedWave':True,
        'changes':['黄色头戴耳机','单手轻扶耳罩','向上倾听的视线','小音符点缀'],
        'fixedOnly':['colour','bodyHeight','bodyShape'],'visibleArms':1,'gazeMustMatchAvatar':False,
        'svgSha256':hashlib.sha256(svg.encode()).hexdigest(),'method':'Exact shared body; original almond eye; hand-drawn vector headphone and arm',
    },ensure_ascii=False,indent=2))
    return svg
