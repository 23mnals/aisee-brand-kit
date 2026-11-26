"""One new pose, sharing the approved lime character's exact body."""
import json
import hashlib
import xml.etree.ElementTree as ET


def build_lime_star(root):
    ns={'s':'http://www.w3.org/2000/svg'}
    ET.register_namespace('',ns['s'])
    source=root/'v5-2/review/character-svg/avatar-c9fe12-wave-review.svg'
    tree=ET.parse(source)
    eye=tree.find('.//s:g[@id="eye-layer"]',ns)
    pupil=eye.find('.//s:circle[@id="wave-pupil"]',ns)
    pupil.set('id','star-pupil');pupil.set('cx',str(368+(151-140)/8.9));pupil.set('cy',str(29.5856+(108-104)/8.9))
    body=tree.find('.//s:g[@id="body-layer"]/s:path',ns).get('d')
    defs=ET.tostring(tree.find('.//s:defs',ns),encoding='unicode')
    svg=(
        '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
        '<title>柠檬绿小 see · 抱颗星星 · 审阅稿</title>'
        '<desc>与已认可招手款保持相同身体路径、#C9FE12、身高和基线。抱着黄色五角星，视线看向星星，细线手臂和圆球手。待审阅新动作。</desc>'
        f'{defs}<g id="body-layer"><path d="{body}" fill="#C9FE12"/></g>'
        f'{ET.tostring(eye,encoding="unicode")}'
        '<g id="arm-layer" fill="none" stroke="#111111" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M137 143 Q148 153 162 145 M197 139 Q212 145 199 152"/></g>'
        '<g id="prop-layer"><path id="star" d="M180 119 Q182 115 184 120 L191 133 L207 135 Q212 136 208 140 L197 151 L199 167 Q199 172 194 169 L181 162 L167 169 Q162 172 163 166 L166 151 L154 141 Q150 137 155 135 L171 133Z" fill="#FFE253" stroke="#111111" stroke-width="2.8" stroke-linejoin="round"/>'
        '<path d="M180 125 L184 134" fill="none" stroke="#FFF7C4" stroke-width="2.2" stroke-linecap="round"/></g>'
        '<g id="hands-layer" fill="#FFFCFA" stroke="#111111" stroke-width="2.6">'
        '<circle cx="162" cy="145" r="4.3"/><circle cx="199" cy="152" r="4.2"/></g></svg>'
    )
    approval_file=root/'v5-2/review/avatar-c9fe12-star-approval.json'
    approval=json.loads(approval_file.read_text()) if approval_file.exists() else None
    if approval:
        assert approval['svgSha256']==hashlib.sha256(svg.encode()).hexdigest(), 'Approved star must not change silently'
    folder=root/'v5-2/review';out=folder/'character-svg/avatar-c9fe12-star-review.svg';out.write_text(svg)
    (folder/'avatar-c9fe12-star-source.json').write_text(json.dumps({
        'id':'avatar-c9fe12-star-review','name':'抱颗星星','status':'approved' if approval else 'pending-user-review','approved':bool(approval),'approval':approval,
        'colour':'#C9FE12','bodyPath':body,'bodyHeight':112.5,'baseline':176,'bodyTransform':'none',
        'reference':str(source.relative_to(root)),'bodyIdenticalToApprovedWave':True,
        'changes':['抱着黄色五角星','视线看向星星','细线手臂与圆球手'],'gazeMustMatchAvatar':False,
        'svgSha256':hashlib.sha256(svg.encode()).hexdigest(),'method':'Exact shared body; vector eye; individually fitted arms and star prop',
    },ensure_ascii=False,indent=2))
    return svg
