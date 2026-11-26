"""Avatar-authoritative family layout; refine one character at a time."""
import hashlib
import base64
import html
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET
from lime_character_wave_v52 import build_lime_wave
from lime_character_star_v52 import build_lime_star
from lime_character_headphones_v52 import build_lime_headphones
from lime_character_cape_v52 import build_lime_cape
from lime_character_box_v52 import build_lime_box
from limegreen_character_pair_v52 import build_limegreen_pair
from limegreen_colourful_pair_v52 import build_limegreen_colourful_pair
from limegreen_camera_space_pair_v52 import build_limegreen_camera_space_pair
from sproutgreen_character_pair_v52 import build_sproutgreen_pair
from sproutgreen_growth_trophy_pair_v52 import build_sproutgreen_growth_trophy_pair
from sproutgreen_graduate_coffee_pair_v52 import build_sproutgreen_graduate_coffee_pair
from freshgreen_character_pair_v52 import build_freshgreen_pair
from freshgreen_explorer_plane_pair_v52 import build_freshgreen_explorer_plane_pair
from freshgreen_daily_four_v52 import build_freshgreen_daily_four
from deepleaf_character_four_v52 import build_deepleaf_four
from paleyellow_character_four_v52 import build_paleyellow_four
from brightyellow_character_four_v52 import build_brightyellow_four
from palecyan_character_five_v52 import build_palecyan_five
from paleblue_character_four_v52 import PALEBLUE_NAMES, build_paleblue_four
from build_brightblue_character_motion_review import review_artwork as brightblue_review_artwork, source_cards as brightblue_source_cards
from handbook_v52_brightblue_motion import APPROVAL_QUOTE as BRIGHTBLUE_APPROVAL, REVIEW_SHA as BRIGHTBLUE_REVIEW_SHA, approved_brightblue_clips
from character_family_additions_v52 import FAMILIES as ADDED_POSES, build_character_family_additions
from character_final_families_v52 import FAMILIES as FINAL_FAMILIES, POSES as FINAL_POSES, build_final_families
from character_brush_v52 import brush_character


def move_to_deepleaf(root, pose, svg):
    """Recolour both the body and any body-coloured expression layers."""
    review = root/'v5-2/review'
    recoloured = svg.replace('#43C65D', '#426746').replace('鲜绿', '深叶绿')
    original = json.loads((review/f'avatar-43c65d-{pose}-source.json').read_text())
    original.update({
        'id': f'avatar-426746-{pose}-review', 'colour': '#426746', 'approved': False,
        'approval': None, 'status': 'pending-user-review',
        'recolouredFrom': f'v5-2/review/character-svg/avatar-43c65d-{pose}-review.svg',
        'familyAvatarSources': ['序号33.png', 'circle/序号28.png'],
        'svgSha256': hashlib.sha256(recoloured.encode()).hexdigest(),
    })
    (review/f'character-svg/avatar-426746-{pose}-review.svg').write_text(recoloured)
    (review/f'avatar-426746-{pose}-source.json').write_text(json.dumps(original, ensure_ascii=False, indent=2))
    return recoloured


def use_brush_previews(root, files, data):
    prefixes = {
        'lime': 'c9fe12', 'limegreen': 'a5d500', 'sproutgreen': 'd3f6a8',
        'freshgreen': '43c65d', 'deepleaf': '426746', 'paleyellow': 'fceb63',
        'brightyellow': 'ffdd06', 'palecyan': '90f4f8', 'paleblue': 'a7cbf6', 'brightblue': '4353ff',
        **{family: details[0] for family, details in FINAL_FAMILIES.items()},
    }
    review = root/'v5-2/review'
    _, brightblue_clips = approved_brightblue_clips(root)
    manifest = []
    for asset_id, asset in files.items():
        parts = asset_id.split('-', 2)
        if parts[0] != 'avatar' or len(parts) != 3 or parts[1] not in prefixes:
            continue
        _, family, pose = parts
        base_name = f'avatar-{prefixes[family]}-{pose.removesuffix("-review")}'
        source = base64.b64decode(asset['svg'].split(',', 1)[1])
        brush, count = brush_character(source)
        assert count > 0, asset_id
        digest = hashlib.sha256(brush.encode()).hexdigest()
        approval_path = review/f'{base_name}-brush-approval.json'
        approval = json.loads(approval_path.read_text()) if approval_path.exists() else None
        if family == 'brightblue':
            if brightblue_review_artwork(brush, pose) != brightblue_clips[asset_id]['svg']:
                raise ValueError(f'Bright-blue production art differs from the approved review: {asset_id}')
            approval = {
                'confirmed': True, 'quote': BRIGHTBLUE_APPROVAL,
                'svgSha256': digest, 'reviewSha256': BRIGHTBLUE_REVIEW_SHA,
            }
        if approval:
            assert approval.get('confirmed') and approval['svgSha256'] == digest, base_name
        output = review/f'character-svg/{base_name}-brush-review.svg'
        output.write_text(brush)
        asset['svg'] = data(brush)
        manifest.append({
            'characterKey': base_name, 'assetId': asset_id,
            'svg': str(output.relative_to(root)), 'outlinedShapes': count,
            'sourceSha256': hashlib.sha256(source).hexdigest(),
            'svgSha256': digest,
            'status': 'approved' if approval else 'pending-user-review',
            **({'approval': approval} if approval else {}),
        })
    (review/'character-brush-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2))


def apply_avatar_families(page, root, files, data):
    palette = json.loads((root/'v5-2/assets/avatar-palette/palette.json').read_text())['bodyColours']
    # Resolve from the recorded source inventory rather than a guessed home.
    avatar_root = Path(json.loads((root/'work/avatar-character-inventory-20261118.json').read_text())['source'])
    ns = {'s':'http://www.w3.org/2000/svg'}
    ET.register_namespace('',ns['s'])
    source_path = root.parent/'aisee design systerm/assets/avatar/social-avatar-set.svg'
    source = ET.parse(source_path)
    original = source.find('.//s:g[@id="default-image_15"]',ns)
    assert original is not None and original[0].get('fill') == '#C9FE12'
    eye = ET.tostring(original[1],encoding='unicode')
    clip = source.find('.//s:clipPath[@id="clip14_42_10093"]',ns)
    assert clip is not None
    body = ET.parse(root/'v5-2/assets/character-vectors/A01-hello.svg').find('.//s:g[@id="body-layer"]/s:path',ns).get('d')
    draft = (f'<svg xmlns="http://www.w3.org/2000/svg" width="280" height="211" viewBox="0 0 280 211">'
        '<title>柠檬绿小 see · 头像派生基础审阅稿</title><desc>身体沿用获批 A01 的路径；配色与眼形引用现有柠檬绿头像 SVG。新增静止手臂为待审阅路径。</desc>'
        f'<defs>{ET.tostring(clip,encoding="unicode")}</defs>'
        f'<g id="body-layer"><path d="{body}" fill="#C9FE12"/></g>'
        f'<g id="eye-layer" transform="translate(140 104) scale(8.9) translate(-704 -29.5856)">{eye}</g>'
        '<g id="arm-layer" stroke="#111111" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M82 137 Q68 140 71 152 M197 137 Q211 140 208 152" fill="none"/>'
        '<circle cx="71" cy="152" r="4.2" fill="#FFFCFA"/><circle cx="208" cy="152" r="4.2" fill="#FFFCFA"/></g></svg>')
    draft_file=root/'v5-2/review/character-svg/avatar-c9fe12-standard-review.svg'
    draft_file.write_text(draft)
    files['avatar-lime-standard-review']={'svg':data(draft)}
    files['avatar-lime-wave-review']={'svg':data(build_lime_wave(root))}
    files['avatar-lime-star-review']={'svg':data(build_lime_star(root))}
    files['avatar-lime-headphones-review']={'svg':data(build_lime_headphones(root))}
    files['avatar-lime-cape-review']={'svg':data(build_lime_cape(root))}
    files['avatar-lime-box-review']={'svg':data(build_lime_box(root))}
    (root/'v5-2/review/avatar-c9fe12-source.json').write_text(json.dumps({
        'status':'pending-user-review','bodyReference':'A01-hello','bodyPath':body,
        'colour':'#C9FE12','eyeSource':str(source_path),'eyeNode':'default-image_15',
        'avatarReference':'circle/序号34.png','method':'Reuse actual vector eye and clip paths; approved common body; new neutral arms',
        'svgSha256':hashlib.sha256(draft.encode()).hexdigest(),'approved':False,
    },ensure_ascii=False,indent=2))
    for pose, svg in build_limegreen_pair(root).items():
        files['avatar-limegreen-'+pose]={'svg':data(svg)}
    for pose, svg in build_limegreen_colourful_pair(root).items():
        files['avatar-limegreen-'+pose]={'svg':data(svg)}
    for pose, svg in build_limegreen_camera_space_pair(root).items():
        files['avatar-limegreen-'+pose]={'svg':data(svg)}
    for pose, svg in build_sproutgreen_pair(root).items():
        files['avatar-sproutgreen-'+pose]={'svg':data(svg)}
    for pose, svg in build_sproutgreen_growth_trophy_pair(root).items():
        files['avatar-sproutgreen-'+pose]={'svg':data(svg)}
    for pose, svg in build_sproutgreen_graduate_coffee_pair(root).items():
        files['avatar-sproutgreen-'+pose]={'svg':data(svg)}
    for pose, svg in build_freshgreen_pair(root).items():
        files['avatar-freshgreen-'+pose]={'svg':data(svg)}
    for pose, svg in build_freshgreen_explorer_plane_pair(root).items():
        files['avatar-freshgreen-'+pose]={'svg':data(svg)}
    daily = build_freshgreen_daily_four(root)
    for pose in ('chef', 'flower'):
        files['avatar-freshgreen-'+pose]={'svg':data(daily[pose])}
    for pose, svg in build_deepleaf_four(root).items():
        files['avatar-deepleaf-'+pose]={'svg':data(svg)}
    for pose in ('umbrella', 'sleep'):
        files['avatar-deepleaf-'+pose]={'svg':data(move_to_deepleaf(root, pose, daily[pose]))}
    for pose, svg in build_paleyellow_four(root).items():
        files['avatar-paleyellow-'+pose]={'svg':data(svg)}
    for pose, svg in build_brightyellow_four(root).items():
        files['avatar-brightyellow-'+pose]={'svg':data(svg)}
    for pose, svg in build_palecyan_five(root).items():
        files['avatar-palecyan-'+pose]={'svg':data(svg)}
    for pose, svg in build_paleblue_four(root).items():
        files['avatar-paleblue-'+pose]={'svg':data(svg)}
    brightblue = {}
    for pose, name, _, svg in brightblue_source_cards(root):
        brightblue[pose] = name
        files['avatar-brightblue-'+pose] = {'svg': data(svg)}
    for asset_id, svg in build_character_family_additions(root).items():
        files[asset_id]={'svg':data(svg)}
    for asset_id, svg in build_final_families(root).items():
        files[asset_id]={'svg':data(svg)}
    use_brush_previews(root, files, data)
    additions_by_colour = {item[0]: (family, item[3]) for family, item in ADDED_POSES.items()}
    final_by_colour = {item[0]: family for family, item in FINAL_FAMILIES.items()}
    rows=[]
    overview = []
    characters = []
    for entry in palette:
        colour=entry['hex'];name=entry['name'];key=colour[1:].lower()
        if colour=='#C9FE12':
            variants=('<figure class="family-character"><div><img data-asset-preview="avatar-lime-standard-review" alt="柠檬绿标准形象基础审阅稿" width="280" height="211" loading="lazy"></div><figcaption>标准形象</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-lime-wave-review" alt="柠檬绿招手人物" width="280" height="211" loading="lazy"></div><figcaption>招招手</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-lime-star-review" alt="柠檬绿抱星星人物审阅稿" width="280" height="211" loading="lazy"></div><figcaption>抱颗星星</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-lime-headphones-review" alt="柠檬绿戴耳机人物审阅稿" width="280" height="211" loading="lazy"></div><figcaption>戴上耳机</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-lime-cape-review" alt="柠檬绿披风人物审阅稿" width="280" height="211" loading="lazy"></div><figcaption>小小超人</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-lime-box-review" alt="柠檬绿惊喜开箱人物审阅稿" width="280" height="211" loading="lazy"></div><figcaption>惊喜开箱</figcaption></figure>'
)
        elif colour=='#A5D500':
            variants=('<figure class="family-character"><div><img data-asset-preview="avatar-limegreen-magnifier" alt="青柠绿拿放大镜人物" width="280" height="211" loading="lazy"></div><figcaption>拿放大镜</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-limegreen-reading" alt="青柠绿认真读书人物" width="280" height="211" loading="lazy"></div><figcaption>认真读书</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-limegreen-flag" alt="青柠绿彩旗出发人物" width="280" height="211" loading="lazy"></div><figcaption>彩旗出发</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-limegreen-party" alt="青柠绿派对时刻人物" width="280" height="211" loading="lazy"></div><figcaption>派对时刻</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-limegreen-camera" alt="青柠绿咔嚓一下人物" width="280" height="211" loading="lazy"></div><figcaption>咔嚓一下</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-limegreen-space" alt="青柠绿星际漫游人物" width="280" height="211" loading="lazy"></div><figcaption>星际漫游</figcaption></figure>')
        elif colour=='#D3F6A8':
            variants=('<figure class="family-character"><div><img data-asset-preview="avatar-sproutgreen-painter" alt="浅芽绿涂涂画画人物" width="280" height="211" loading="lazy"></div><figcaption>涂涂画画</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-sproutgreen-summer" alt="浅芽绿夏日漂浮人物" width="280" height="211" loading="lazy"></div><figcaption>夏日漂浮</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-sproutgreen-growth" alt="浅芽绿小芽冒头人物" width="280" height="211" loading="lazy"></div><figcaption>小芽冒头</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-sproutgreen-trophy" alt="浅芽绿捧起奖杯人物" width="280" height="211" loading="lazy"></div><figcaption>捧起奖杯</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-sproutgreen-graduate" alt="浅芽绿小小毕业生人物" width="280" height="211" loading="lazy"></div><figcaption>小小毕业生</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-sproutgreen-coffee" alt="浅芽绿暖暖一杯人物" width="280" height="211" loading="lazy"></div><figcaption>暖暖一杯</figcaption></figure>')
        elif colour=='#43C65D':
            variants=('<figure class="family-character"><div><img data-asset-preview="avatar-freshgreen-announce" alt="鲜绿播报一下人物" width="280" height="211" loading="lazy"></div><figcaption>播报一下</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-freshgreen-gift" alt="鲜绿抱个礼物人物" width="280" height="211" loading="lazy"></div><figcaption>抱个礼物</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-freshgreen-explorer" alt="鲜绿小小探险家人物" width="280" height="211" loading="lazy"></div><figcaption>小小探险家</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-freshgreen-plane" alt="鲜绿放飞纸飞机人物" width="280" height="211" loading="lazy"></div><figcaption>放飞纸飞机</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-freshgreen-chef" alt="鲜绿小小主厨人物" width="280" height="211" loading="lazy"></div><figcaption>小小主厨</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-freshgreen-flower" alt="鲜绿送你一朵花人物" width="280" height="211" loading="lazy"></div><figcaption>送你一朵花</figcaption></figure>')
        elif colour=='#426746':
            variants=('<figure class="family-character"><div><img data-asset-preview="avatar-deepleaf-graduate" alt="深叶绿毕业啦人物" width="280" height="211" loading="lazy"></div><figcaption>毕业啦</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-deepleaf-telescope" alt="深叶绿看得更远人物" width="280" height="211" loading="lazy"></div><figcaption>看得更远</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-deepleaf-cheer" alt="深叶绿一起加油人物" width="280" height="211" loading="lazy"></div><figcaption>一起加油</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-deepleaf-idea" alt="深叶绿灵感亮了人物" width="280" height="211" loading="lazy"></div><figcaption>灵感亮了</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-deepleaf-umbrella" alt="深叶绿撑把小伞人物" width="280" height="211" loading="lazy"></div><figcaption>撑把小伞</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-deepleaf-sleep" alt="深叶绿抱枕打盹人物" width="280" height="211" loading="lazy"></div><figcaption>抱枕打盹</figcaption></figure>')
        elif colour=='#FCEB63':
            variants=('<figure class="family-character"><div><img data-asset-preview="avatar-paleyellow-icecream" alt="浅黄冰淇淋时间人物" width="280" height="211" loading="lazy"></div><figcaption>冰淇淋时间</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-paleyellow-kite" alt="浅黄放风筝人物" width="280" height="211" loading="lazy"></div><figcaption>放风筝</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-paleyellow-ukulele" alt="浅黄弹一小曲人物" width="280" height="211" loading="lazy"></div><figcaption>弹一小曲</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-paleyellow-letter" alt="浅黄寄封信人物" width="280" height="211" loading="lazy"></div><figcaption>寄封信</figcaption></figure>')
        elif colour=='#FFDD06':
            variants=('<figure class="family-character"><div><img data-asset-preview="avatar-brightyellow-repair" alt="亮黄小小维修员人物" width="280" height="211" loading="lazy"></div><figcaption>小小维修员</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-brightyellow-watering" alt="亮黄浇浇花人物" width="280" height="211" loading="lazy"></div><figcaption>浇浇花</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-brightyellow-drum" alt="亮黄敲个鼓人物" width="280" height="211" loading="lazy"></div><figcaption>敲个鼓</figcaption></figure>'
                      '<figure class="family-character"><div><img data-asset-preview="avatar-brightyellow-bubbles" alt="亮黄吹泡泡人物" width="280" height="211" loading="lazy"></div><figcaption>吹泡泡</figcaption></figure>')
        elif colour=='#90F4F8':
            variants=''.join(
                f'<figure class="family-character"><div><img data-asset-preview="avatar-palecyan-{pose}" alt="浅青{caption}人物" width="280" height="211" loading="lazy"></div><figcaption>{caption}</figcaption></figure>'
                for pose, caption in (('skate', '滑板出发'), ('report', '街头采访'), ('soup', '捧碗热汤'), ('magic', '星光魔法'), ('puzzle', '拼一拼'))
            )
        elif colour=='#A7CBF6':
            variants=''.join(
                f'<figure class="family-character"><div><img data-asset-preview="avatar-paleblue-{pose}" alt="浅蓝{caption}人物" width="280" height="211" loading="lazy"></div><figcaption>{caption}</figcaption></figure>'
                for pose, caption in PALEBLUE_NAMES.items()
            )
        elif colour=='#4353FF':
            variants=''.join(
                f'<figure class="family-character"><div><img data-asset-preview="avatar-brightblue-{pose}" alt="亮蓝{caption}人物" width="280" height="211" loading="lazy"></div><figcaption>{caption}</figcaption></figure>'
                for pose, caption in brightblue.items()
            )
        elif key in final_by_colour:
            family = final_by_colour[key]
            variants = ''.join(
                f'<figure class="family-character"><div><img data-asset-preview="avatar-{family}-{pose}" alt="{name}{caption}人物" width="280" height="211" loading="lazy"></div><figcaption>{caption}</figcaption></figure>'
                for pose, caption, *_ in FINAL_POSES[family]
            )
        else:
            variants=''
        if key in additions_by_colour:
            family, extra_poses = additions_by_colour[key]
            variants += ''.join(
                f'<figure class="family-character"><div><img data-asset-preview="avatar-{family}-{pose}" alt="{name}{caption}人物" width="280" height="211" loading="lazy"></div><figcaption>{caption}</figcaption></figure>'
                for pose, caption in extra_poses
            )
        if not variants:
            continue
        def register_character(match):
            asset_id, caption = match.groups()
            characters.append({'id': asset_id, 'name': html.unescape(caption),
                               'family': name, 'colour': colour})
            figure = f'<figure class="family-character" id="character-{asset_id}">'
            return match[0].replace('<figure class="family-character">', figure, 1).replace(
                '<div><img', '<div data-character-image="loading"><img', 1
            )

        variants = re.sub(r'<figure class="family-character">.*?data-asset-preview="([^"]+)".*?<figcaption>([^<]+)</figcaption></figure>',
                          register_character, variants)
        avatars=[]
        square_sources=[item for item in entry['sources'] if not item['file'].startswith('circle/')]
        for item in square_sources[:1]:
            path=avatar_root/item['file']
            avatars.append(f'<figure title="{html.escape(item["file"])}"><img src="{data(path.read_bytes(),"image/png")}" width="52" height="52" alt="{name}方形头像 {html.escape(item["file"])}" loading="lazy"><figcaption>方形头像</figcaption></figure>')
        if not avatars:
            avatars.append('<p class="family-avatar-missing">方形头像待补</p>')
        overview.append(
            f'<a href="#family-{key}" title="{html.escape(name)} {colour}">'
            f'<i style="--paint:{colour}" aria-hidden="true"></i><span>{html.escape(name)}</span></a>')
        rows.append(f'<div class="avatar-family" id="family-{key}" data-family-search="{name} {colour}">'
            f'<div class="family-heading"><h4><i style="--paint:{colour}" aria-hidden="true"></i>{name}</h4><button type="button" data-copy="{colour}" aria-label="复制{name}色值 {colour}">{colour}</button></div>'
            f'<div class="family-line"><div class="family-variants">{variants}</div><aside class="family-avatars" aria-label="{name}对应头像"><div>{"".join(avatars)}</div></aside></div></div>')
    families=('<div class="subsection" id="avatar-character-families"><h3>同一种颜色，一个小 see 家族</h3>'
        f'<p>{len(rows)} 个颜色家族，{len(characters)} 个现行形象。每组附对应头像。</p>'
        '<nav class="family-overview" aria-label="按颜色跳转到人物家族">' + ''.join(overview) + '</nav>'
        '<label class="family-search-label">查找人物颜色<input id="family-search" type="search" placeholder="输入颜色名称或色值" autocomplete="off"></label>'
        f'<p id="family-count" aria-live="polite">{len(rows)} 组颜色 · 每组一个方形头像</p><div class="avatar-families">'+''.join(rows)+'</div>'
        '<p id="family-empty" hidden>没有匹配的颜色。</p>'
        '<div class="family-pagination" aria-label="人物家族分页"><button type="button" data-family-previous>上一页</button><span aria-live="polite"></span>'
        '<button type="button" data-family-next>下一页</button></div></div>'
        '<div id="character-standards" class="subsection handbook-callout"><h3>小 see 的共同基准</h3><p>圆拱身体、单只杏仁形眼睛、圆形眼珠；露出的手臂使用细线与小圆球手。统一同色、身高、体型和底部基线，帽子与道具不计入身体高度。表情、视线、动作与配饰自由变化，手臂可按动作只露一只或隐藏。</p></div>')
    start=page.index('<section class="chapter" id="chapter-09">')
    end=page.index('<section class="chapter" id="chapter-10">',start)
    crew=page[start:end]
    marker='<div class="subsection" id="character-download">'
    a=crew.index(marker);b=crew.rfind('</div></section>')
    assert b>a
    application_start = crew.index('<div class="subsection crew-applications">', a)
    guides_start = crew.index('<div class="crew-guides">', a, application_start)
    last_rule = crew.index('id="character-rules"', guides_start, application_start)
    rule_end = crew.index('</details>', last_rule) + len('</details>')
    guides_end = crew.index('</div>', rule_end) + len('</div>')
    guides = crew[guides_start:guides_end].replace('<details class="crew-guide"', '<details open class="crew-guide"')
    gaze_directions = (
        ('avatar-lime-wave-review', '向左'),
        ('avatar-paleyellow-kite', '向上'),
        ('avatar-limegreen-reading', '向下'),
        ('avatar-freshgreen-plane', '向右上'),
    )
    current_by_id = {character['id']: character for character in characters}
    gaze_samples = []
    for asset_id, direction in gaze_directions:
        character = current_by_id[asset_id]
        name = html.escape(character['name'])
        gaze_samples.append(
            f'<figure><a href="#character-{asset_id}" data-current-character aria-label="查看人物：{name}">'
            f'<img data-asset-preview="{asset_id}" data-vector-preview width="280" height="211" '
            f'alt="" loading="lazy"><figcaption>{direction}</figcaption></a></figure>'
        )
    guides, gaze_count = re.subn(
        r'(<div class="crew-gaze-samples">).*?(</div>)',
        lambda match: match[1] + ''.join(gaze_samples) + match[2], guides, count=1, flags=re.S,
    )
    assert gaze_count == 1
    guides = guides.replace(
        '左看、右看、向上和向下分别服务于不同场景。以清单、纸飞机等道具为视线参考。闭眼与墨镜造型沿用原图。',
        '视线跟随手势和道具。招手时看向挥动的手，读书时向下看，放风筝和纸飞机时沿道具的方向看。',
        1,
    )
    legacy = ('<details id="legacy-character-drawings" class="legacy-character-drawings">'
              '<summary>附录 · 早期人物</summary><p>A01–A32、B01–B24 已停用，仅供查阅历代设计，新物料请用现行人物。</p>'
              + crew[a:guides_start] + crew[guides_end:application_start] + '</details>')
    crew = crew[:a] + families + guides + crew[application_start:b] + legacy + crew[b:]
    page=page[:start]+crew+page[end:]
    script=r'''
const familySearch = document.querySelector('#family-search');
const familyRows = [...document.querySelectorAll('.avatar-family')];
const familyNav = document.querySelector('.family-pagination');
const familyPrevious = familyNav.querySelector('[data-family-previous]');
const familyNext = familyNav.querySelector('[data-family-next]');
const familiesPerPage = 2;
let familyPage = 0;

function showFamilies(target) {
  const query = familySearch.value.trim().toLowerCase();
  const rows = familyRows.filter(row => row.dataset.familySearch.toLowerCase().includes(query));
  const targetIndex = target ? rows.indexOf(target.closest('.avatar-family')) : -1;
  if (targetIndex >= 0) familyPage = Math.floor(targetIndex / familiesPerPage);
  const pageCount = Math.max(1, Math.ceil(rows.length / familiesPerPage));
  familyPage = Math.min(familyPage, pageCount - 1);
  const shown = rows.slice(familyPage * familiesPerPage, (familyPage + 1) * familiesPerPage);
  for (const row of familyRows) row.hidden = !shown.includes(row);
  document.querySelector('#family-count').textContent = rows.length + ' / ' + familyRows.length + ' 个现行家族';
  document.querySelector('#family-empty').hidden = rows.length > 0;
  familyNav.hidden = pageCount === 1;
  familyPrevious.disabled = familyPage === 0;
  familyNext.disabled = familyPage + 1 === pageCount;
  familyNav.querySelector('span').textContent = '第 ' + (familyPage + 1) + ' / ' + pageCount + ' 页';
}

function showLinkedCharacter() {
  const target = document.getElementById(location.hash.slice(1));
  if (!target?.closest('.avatar-family')) return;
  familySearch.value = '';
  showFamilies(target);
  target.scrollIntoView();
}
document.addEventListener('click', event => {
  if (event.target.closest('[data-find-character]')) document.querySelector('#legacy-character-drawings').open = true;
  const link = event.target.closest('[data-current-character], .family-overview a');
  if (link) {
    familySearch.value = '';
    showFamilies(document.getElementById(link.hash.slice(1)));
  }
}, true);
familySearch.addEventListener('input', () => {
  familyPage = 0;
  showFamilies();
});
familyPrevious.addEventListener('click', () => { familyPage--; showFamilies(); });
familyNext.addEventListener('click', () => { familyPage++; showFamilies(); });
window.addEventListener('hashchange', showLinkedCharacter);
showFamilies();
showLinkedCharacter();
'''
    return page.replace('</script></body>',script+'</script></body>',1), characters
