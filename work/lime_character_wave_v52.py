"""One lime character: the existing avatar's upward-left gaze, waving."""
import hashlib
import json
import xml.etree.ElementTree as ET


def build_lime_wave(root):
    ns={'s':'http://www.w3.org/2000/svg'}
    ET.register_namespace('',ns['s'])
    reference=root/'v5-2/assets/character-vectors/A01-hello.svg'
    body=ET.parse(reference).find('.//s:g[@id="body-layer"]/s:path',ns).get('d')
    source_path=root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    source=ET.parse(source_path)
    avatar=source.find('.//s:g[@id="default-image_8"]',ns)
    assert avatar is not None and avatar[0].get('fill')=='#C9FE12'
    clip=source.find('.//s:clipPath[@id="clip7_42_10093"]',ns)
    assert clip is not None
    # Keep the single almond eye; choose the pupil freely for this gesture.
    for parent in avatar[1].iter():
        for child in list(parent):
            if child.tag.endswith('rect') and child.get('fill')=='#111111':
                parent.remove(child)
                ET.SubElement(parent,'{'+ns['s']+'}circle',{
                    'id':'wave-pupil','cx':str(368+(129-140)/8.9),'cy':str(29.5856),
                    'r':str(9.2/8.9),'fill':'#111111',
                })
    svg=(
        '<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
        '<title>柠檬绿小 see · 招招手 · 审阅稿</title>'
        '<desc>保持 #C9FE12 与统一身体路径。单手抬起招呼，另一只手不露出；圆形眼珠朝招手方向看。新动作待审阅。</desc>'
        f'<defs>{ET.tostring(clip,encoding="unicode")}</defs>'
        f'<g id="body-layer"><path d="{body}" fill="#C9FE12"/></g>'
        f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-368 -29.5856)">{ET.tostring(avatar[1],encoding="unicode")}</g>'
        '<g id="arm-layer" stroke="#111111" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path id="waving-arm" d="M82 139 C70 134 63 124 63 112" fill="none"/>'
        '<circle id="waving-hand" cx="63" cy="107.3" r="4.7" fill="#FFFCFA"/>'
        '</g>'
        '<g id="gesture-layer" fill="none" stroke="#111111" stroke-width="2.2" stroke-linecap="round">'
        '<path d="M49 96 L43 92 M57 89 L55 82"/></g></svg>'
    )
    folder=root/'v5-2/review'
    target=folder/'character-svg/avatar-c9fe12-wave-review.svg'
    if target.exists() and target.read_text()!=svg:
        old=target.read_bytes();previous=folder/'character-svg/previous';previous.mkdir(exist_ok=True)
        (previous/('lime-wave-'+hashlib.sha256(old).hexdigest()[:12]+'.svg')).write_bytes(old)
    target.write_text(svg)
    approval_file=folder/'avatar-c9fe12-wave-approval.json'
    approval=json.loads(approval_file.read_text()) if approval_file.exists() else None
    if approval:
        assert approval['svgSha256']==hashlib.sha256(svg.encode()).hexdigest(), 'Approved wave must not change silently'
    (folder/'avatar-c9fe12-wave-source.json').write_text(json.dumps({
        'id':'avatar-c9fe12-wave-review','name':'招招手','status':'approved' if approval else 'pending-user-review',
        'approved':bool(approval),'approval':approval,'colour':'#C9FE12','bodyReference':str(reference.relative_to(root)),
        'bodyPath':body,'bodyHeight':112.5,'bodyBaseline':176,'bodyTransform':'none',
        'eyeSource':str(source_path),'eyeNode':'default-image_8','avatarReference':'circle/序号41.png',
        'changes':['抬起左手招呼','只显示一只手臂','圆形眼珠自由安排，看向招手方向'],
        'fixedOnly':['colour','bodyHeight','bodyShape'],'visibleArms':1,'gazeMustMatchAvatar':False,
        'svgSha256':hashlib.sha256(svg.encode()).hexdigest(),
        'method':'Original almond eye path with freely positioned circular pupil; identical common body; hand-fitted single arm',
    },ensure_ascii=False,indent=2))
    return svg
