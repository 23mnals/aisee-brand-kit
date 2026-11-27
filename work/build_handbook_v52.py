"""Update the current Chinese handbook while retaining the previous review file."""
import base64
import html
import json
import re
import subprocess
from pathlib import Path

from handbook_v52_content import audience_content, chapter_headlines, core_content, graphic_language, invariants, name_chapter, publication_copy, template_rules
from handbook_v52_name_placards import placard_bundle
from handbook_v52_characters import open_character_gallery
from handbook_v52_crew_banner import approved_crew_banner
from handbook_v52_foundations import apply_foundations, COPY_SCRIPT
from handbook_v52_avatar_families import apply_avatar_families
from handbook_v52_colours import brand_colours
from handbook_v52_gallery import apply_gallery, gallery_components
from handbook_v52_materials import PACKAGING_MOCKUPS, materials_gallery, register_materials
from handbook_v52_chapter_nav import apply_chapter_nav
from handbook_v52_language import LANGUAGE_CONTROL, apply_handbook_languages
from handbook_v52_typography import TYPE_ROLES, apply_handbook_typography
from handbook_v52_nav_sound import apply_navigation_sound, design_token_declarations, navigation_sound_components
from handbook_v52_logo_rules import logo_standards
from handbook_v52_publication import brand_voice, graphic_specimens, messaging_hierarchy
from handbook_v52_portable import ORIGINALS_COPY, brand_name, portable_handbook
from handbook_v52_structure import apply_brand_structure, brand_glimpse
from build_see_variants_review import see_variants_components
from fontTools import subset

root = Path(__file__).resolve().parents[1]
out = root / 'v5-2'
design_system = root.parent / 'aisee design systerm'
page = (root / '产出/历史版本/V5.1' / 'AISEE-brand-handbook.html').read_text()
registry_start = page.index('const files=') + len('const files=')
files, registry_length = json.JSONDecoder().raw_decode(page[registry_start:])
registry_end = registry_start + registry_length
page = page[:registry_start] + '{}' + page[registry_end:]
old_items = {a['id']: a for a in json.loads((root/'产出/历史版本/V4.1/assets-manifest.json').read_text())}

def data(content, mime='image/svg+xml'):
    if isinstance(content, str):
        content = content.encode()
    return f'data:{mime};base64,' + base64.b64encode(content).decode()

def section(number, name, introduction, body):
    return (f'<section class="chapter" id="chapter-{number:02}"><div class="chapter-marker"><span>{number:02}</span>{name}</div>'
            f'<div class="chapter-heading"><h2>{name}</h2><p>{introduction}</p></div><div class="chapter-body">{body}</div></section>')

def replace_section(number, name, intro, body):
    global page
    pattern = fr'<section class="chapter" id="chapter-{number:02}">.*?</section>'
    page, count = re.subn(pattern, lambda _: section(number,name,intro,body), page, count=1, flags=re.S)
    assert count == 1, number

original_overrides = {}


def chapter_poster(asset_id, manifest, label, alt, *, edition=None):
    meta = json.loads(manifest.read_text())
    original = data((manifest.parent/meta['file']).read_bytes(), 'image/png')
    files[asset_id] = {'png': original}
    if edition:
        original_overrides[asset_id] = original
        files[asset_id]['png'] = data(edition.read_bytes(), 'image/png')
    return (
        '<figure class="chapter-poster"><button type="button" class="asset-preview-button" data-preview '
        f'aria-haspopup="dialog" aria-label="预览{label}">'
        f'<img data-asset-preview="{asset_id}" width="{meta["width"]}" height="{meta["height"]}" '
        f'alt="{html.escape(alt)}" loading="lazy" decoding="async"></button></figure>'
    )

page, name_count = re.subn(
    r'<section class="chapter" id="chapter-01">.*?</section>',
    lambda _: name_chapter(files['aisee-logo']['svg'], root),
    page,
    count=1,
    flags=re.S,
)
assert name_count == 1

# Chapter 05 presents the brand mark; the asset library holds the downloads.
logo_download = (
    '<button class="text-button" data-download="aisee-logo" data-format="svg">'
    '下载正式 Logo SVG</button>'
)
assert page.count(logo_download) == 1
page = page.replace(logo_download, '', 1)

feature_icons = design_system / 'assets/feature-overview'
step_icons = {
    'Analysis': feature_icons/'analysis.svg',
    'Growth': feature_icons/'growth.svg',
    'Act': feature_icons/'publish.svg',
    'Verify': Path.home()/'stemui/packages/icons/svg/draw_arrow_verify.svg',
}
step_arrow = data((design_system/'assets/button/go-execute.svg').read_bytes())
poster_sources = root/'sources/design-references'
core_poster = chapter_poster(
    'brand-core-poster', poster_sources/'core/manifest.json', '品牌核心海报',
    '品牌核心 Banner：Good brands deserve to be seen. Brand Belief。戴条纹帽的柠檬绿小 see 推着黄色 seen. 标语牌。',
)
replace_section(2, '品牌核心', '从看清 AI 如何呈现品牌，到采取行动并验证变化。',
                core_poster+core_content({name: data(icon.read_bytes()) for name, icon in step_icons.items()})+messaging_hierarchy())
brands_matter_poster = chapter_poster(
    'brand-audience-brands-matter', poster_sources/'audience/brands-matter.json', 'BRANDS MATTER 受众海报',
    '品牌受众 Banner：For the ones who make brands matter. 黄色、珊瑚色和浅蓝色小 see 围绕绿色大眼睛与 BRANDS MATTER 标题。',
    edition=out/'assets/share/brands-matter-aisee.png',
)
replace_section(3, '品牌受众', '为那些创造品牌、讲述品牌、帮助品牌被发现的人。',
                brands_matter_poster+audience_content)
replace_section(4, '品牌语气', '用清楚、直接、有依据的语言沟通。', brand_voice())

type_poster = chapter_poster(
    'brand-type-poster', poster_sources/'typography/manifest.json', '品牌字体海报',
    'Clarity starts with type. Karla 字样与三位单眼人物展示品牌字体。',
    edition=out/'assets/share/karla-poster-aisee.png',
)
page, type_count = re.subn(r'<div class="type-spec">.*?</div>', lambda _: type_poster, page, count=1, flags=re.S)
assert type_count == 1
# Reserve the original illustration in the companion originals ZIP.
crew_original = poster_sources / 'crew'
crew_meta = json.loads((crew_original / 'manifest.json').read_text())
files['brand-crew-poster'] = {'png': data((crew_original / crew_meta['file']).read_bytes(), 'image/png')}
crew_banner, crew_banner_script = approved_crew_banner(root)
logo_poster = chapter_poster(
    'brand-logo-poster', poster_sources/'logo/manifest.json', '品牌标志 Post',
    'AIsee 品牌标志 Banner：白色背景中央是绿色单眼标志与 aisee 字标，两侧为摄影与头巾人物，黄绿色装饰贯穿画面。',
)
page, logo_poster_count = re.subn(
    r'<div class="logo-stage">.*?</svg></div>', lambda _: logo_poster,
    page, count=1, flags=re.S,
)
assert logo_poster_count == 1
colour_poster = chapter_poster(
    'brand-colour-poster', poster_sources/'colour/manifest.json', '品牌色彩 Post',
    '品牌色彩 Banner：白色背景，黄色与柠檬绿流线，四位小 see 搭配油漆桶、滚筒、滴管和色卡。',
)

# The new character palette uses the local avatar exports. The existing
# illustration colour labels document their original artwork only.
avatar_assets = out / 'assets/avatar-palette'
avatar_palette = json.loads((avatar_assets/'palette.json').read_text())['bodyColours']

def blend(colour, under, amount):
    return '#' + ''.join(f'{round(amount*int(colour[k:k+2],16)+(1-amount)*int(under[k:k+2],16)):02X}' for k in (0,2,4))

old_builder = (root/'work/build_handbook_v5.py').read_text()
source_colours = {key:json.loads(re.search(fr'colours{key}=(\[.*?\])',old_builder)[1].replace("'",'"')) for key in ('A','B')}
names = {
    '#C9FE12':'柠檬绿', '#FFE253':'黄色', '#97D6F3':'浅蓝', '#CDA1EF':'浅紫',
    '#FF8D79':'珊瑚色', '#F5A1CE':'粉色', '#FFF0D7':'奶油色', '#8BE2D1':'薄荷绿',
}

def main_foreground(code):
    channels = [int(code[k:k+2], 16)/255 for k in (1,3,5)]
    linear = [channel/12.92 if channel <= .04045 else ((channel+.055)/1.055)**2.4
              for channel in channels]
    luminance = sum(channel*weight for channel,weight in zip(linear,(.2126,.7152,.0722)))
    if (luminance+.05)/.05561 >= 4.5:
        return '#111111'
    return '#FFFFFF' if 1.05/(luminance+.05) >= 4.5 else '#000000'

def colour_rows():
    rows = []
    last_family = None
    for entry in avatar_palette:
        family, name, main = (entry[key] for key in ('family','name','hex'))
        if family != last_family:
            rows.append(f'<h4 class="colour-family-title">{family}</h4>')
            last_family = family
        tint = blend(main[1:], 'FFFFFF', .22)
        deep = blend(main[1:], '111111', .28)
        cols = [
            ('人物主色', main, main_foreground(main)),
            ('浅色底', tint, '#111111'),
            ('深色字', deep, '#FFFFFF'),
        ]
        cells = ''.join(f'<div class="colour-cell" style="--paint:{paint};--foreground:{foreground}"><span>{label}</span><button class="colour-copy" type="button" data-copy="{paint}" aria-label="复制{name}{label}色值 {paint}"><code>{paint}</code></button></div>' for label,paint,foreground in cols)
        image = data((avatar_assets/entry['preview']).read_bytes(),'image/png')
        if main == '#111111':
            # The one ink source is square. Green is 255 for both its lime
            # background and its white eye, and 17 for both ink regions.
            # Reuse that channel for a white-ground preview of the actual art.
            image = data(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 800">'
                '<defs><filter id="neutral" color-interpolation-filters="sRGB">'
                '<feColorMatrix values="0 1 0 0 0  0 1 0 0 0  0 1 0 0 0  0 0 0 1 0"/>'
                '</filter></defs><circle cx="400" cy="400" r="384" fill="white" stroke="#F1F1F1" stroke-width="30"/>'
                f'<image href="{image}" x="154" y="133" width="492" height="492" filter="url(#neutral)"/></svg>'
            )
        source = html.escape(entry['representative']['file'])
        rows.append(f'<div class="colour-library-row" data-body-colour="{main}">'
            f'<div class="colour-role" title="原头像：{source}"><img src="{image}" width="44" height="44" alt="" loading="lazy"><strong>{name}</strong></div>'
            f'{cells}<div class="colour-cell colour-example" style="--paint:{tint};--foreground:{deep}"><span>人物标签</span></div></div>')
    return ''.join(rows)
replace_section(6, '品牌色彩', '从两种主色出发，为 AIsee 主视觉建立一致的色彩识别。', colour_poster + brand_colours())
character_palette = (
    '<details class="subsection" id="avatar-palette"><summary>人物色板 · 21 组</summary>'
    '<p>21 组为头像来源色，其中 13 组已有现行人物。身体色用于角色与贴纸，保留各自既有色值。</p>'
    '<p>#C9FE12 为既有人物柠檬绿。浅黄 #FCEB63 和亮黄 #FFDD06 用于各自人物，品牌主黄为 #FFE253。橙红 #EC5212 也可作扩展点缀。</p>'
    '<div class="colour-library">' + colour_rows() + '</div>'
    '<p><a href="#brand-colors">返回第 06 章品牌色彩</a></p></details>'
)
replace_section(8, '图形语言', '由标志与品牌色组合，适配不同版面和物料。', graphic_specimens(root, data) + graphic_language(files['aisee-logo']['svg']))

crew_review_assets = {}

def character_versions(match):
    card = match[0].replace('<div class="character-figure">',
                            '<div class="character-figure" data-character-image="loading">', 1)
    cid = re.search(r'data-download="([AB]\d{2}-[\w-]+)-v51"',card)[1]
    colour = source_colours[cid[0]][int(cid[1:3])-1]
    label = names[colour]
    colour_label = f'<span class="crew-art-colour"><i style="--paint:{colour}" aria-hidden="true"></i>原稿配色 · {label} {colour}</span>'
    card = card.replace('<details class="crew-detail"><summary>造型与动作</summary>',
                        colour_label+'<div class="crew-detail"><button type="button" data-character-detail aria-haspopup="dialog">造型与动作</button><template>')
    card = card.replace('</details>', '</template></div>')
    downloads = f'<button data-download="{cid}" data-format="png">原稿 PNG</button>'
    vector_file = out / 'assets' / 'character-vectors' / f'{cid}.svg'
    if vector_file.is_file():
        aligned_png = re.search(r'<img src="(data:image/png;base64,[^"]+)"', card)[1]
        review_id = f'{cid}-vector-review'
        crew_review_assets[aligned_png] = review_id
        files[f'{cid}-v51'] = {'png': aligned_png}
        files[review_id] = {'svg': data(vector_file.read_bytes())}
        downloads += f'<button data-download="{review_id}" data-format="svg">矢量审阅 SVG</button>'
    card = card.replace('<div class="character-downloads">', f'<div class="character-downloads">{downloads}')
    card = re.sub(r'>下载 PNG</button>', '>对齐审阅 PNG</button>', card)
    return card
page, count = re.subn(r'<article class="character"[^>]*>.*?</article>',character_versions,page,flags=re.S)
assert count == 56
crew_start = page.index('<section class="chapter" id="chapter-09">')
crew_end = page.index('<section class="chapter" id="chapter-10">', crew_start)
crew = page[crew_start:crew_end]
for png_url, review_id in crew_review_assets.items():
    crew = crew.replace(f'src="{png_url}"', f'data-asset-preview="{review_id}"')
crew = crew.replace('选择场景，查找适合这一页的角色。',
                    '按场景选角色。标有「矢量审阅 SVG」的卡片使用矢量预览。')
crew = crew.replace('当前透明 PNG 适合网页等小尺寸场景。',
                    '对外使用已批准的角色原稿。保持单眼、身体轮廓、配色、动作和道具。原稿 PNG 适合小尺寸使用。')
page = page[:crew_start] + crew + page[crew_end:]
page = page.replace('files[id] = {png:card.querySelector(\'img\').src};',
                    'files[id] ??= {png:card.querySelector(\'img\').src};')
page = page.replace('发布和互动是两种可以搭配使用的内容场景。</p></div>',
                    '发布和互动是两种可以搭配使用的内容场景。</p>'
                    '<a class="crew-workbench-link" href="review/character-workbench.html" target="_blank" rel="noopener">自由搭配人物</a></div>', 1)

# Show the same SVGs that AIsee uses for product navigation and controls.
icon_groups = [
    ('analysis', [('nav-analysis', '分析'), ('nav-growth', '增长'), ('nav-improve-score', '优化任务'),
                  ('nav-brand-influence', '品牌影响力'), ('nav-keywords', '关键词'), ('nav-verify', '复查')]),
    ('publishing', [('nav-post', '发布'), ('nav-calendar', '日历'), ('nav-channels', '渠道'),
                    ('nav-media', '媒体'), ('nav-engage', '互动'), ('nav-replies', '回复')]),
    ('controls', [('nav-overview', '概览'), ('nav-connection', '连接'), ('nav-signal-feed', '动态'),
                  ('action-plus', '添加'), ('action-check', '确认'), ('action-close', '关闭')]),
]
icon_tiles = []
for tone, icons in icon_groups:
    for asset_id, label in icons:
        svg_path = design_system / 'assets/stemui' / f'{asset_id}.svg'
        files[asset_id] = {'svg': data(svg_path.read_bytes())}
        icon_tiles.append(
            f'<button type="button" class="icon-sample" data-tone="{tone}" data-download="{asset_id}" '
            f'data-format="svg" aria-label="下载{label}图标 SVG"><span class="icon-sample-tile">'
            f'<img data-asset-preview="{asset_id}" alt="" width="24" height="24" loading="lazy"></span>'
            f'<span>{label}</span></button>'
        )
icon_section = (
    '<div class="icon-library"><h3>功能图标</h3>'
    '<p>选自 AIsee 设计系统的 StemUI 图标库。点击图标可下载对应 SVG。</p>'
    '<div class="icon-sample-grid">' + ''.join(icon_tiles) + '</div>'
    '<div class="icon-usage">'
    '<div><h4>线条</h4><p>同组界面优先使用线性图标，保留原有轮廓和线粗。填充图标用于对应的状态示意。</p></div>'
    '<div><h4>颜色</h4><p>功能图标使用墨色。浅色底可用于分组展示，实际控件沿用设计系统的交互状态。</p></div>'
    '<div><h4>尺寸</h4><p>按钮和导航里的小图标以 16 px 为基准。样本墙按 24 px 展示，保留原 SVG 的画布比例。</p></div>'
    '</div></div>'
    '<div class="subsection"><h3>图像与插画</h3><dl>'
    '<div><dt>品牌人物</dt><dd>使用<a href="#chapter-09">品牌人物</a>里的已批准原稿，等比例缩放。大幅展示使用已确认的精修文件。</dd></div>'
    '<div><dt>产品截图</dt><dd>展示真实的产品界面，在目标尺寸下检查文字和关键数据是否清晰。</dd></div>'
    '<div><dt>印刷插图</dt><dd>Logo 和功能图标使用矢量源稿，位图按成品尺寸检查有效分辨率。</dd></div></dl></div>'
)
replace_section(10, '图标与图像', '功能图标、品牌插画和产品截图的用法。', icon_section)

# Remove the three aggregate artwork cards that were marked up in review.
hidden = ('character-family','character-palette','character-details',
          'slide-01-cover','slide-02-section','slide-03-content')
for asset_id in hidden:
    page, count = re.subn(fr'<article class="asset" data-id="{asset_id}"[^>]*>.*?</article>','',page,count=1,flags=re.S)
    assert count == 1
    del files[asset_id]

# Adapt the supplementary flat templates that already exist in the workspace.
supplements = {
    'presentation-folder': ('presentation-folder','文件夹封面 / 平面稿','stationery',(225,310)),
}
def editable_template(raw, asset_id, name, category, size):
    (out/f'assets/svg/{asset_id}.svg').write_text(brand_name(raw))
    files[asset_id] = {'svg':data(raw)}
    dimensions = re.search(r'\bwidth="(\d+)".*?height="(\d+)"',raw)
    old_items[asset_id] = {'label':name,'category':category,'width':int(dimensions[1]),'height':int(dimensions[2]),'print_mm':size}

for asset_id,(old_id,name,category,size) in supplements.items():
    raw = (root/f'产出/历史版本/V6/assets/templates/{old_id}.svg').read_text()
    # Keep original official logo paths. Remove relative font files from source
    # and point template text at the font already used in this handbook.
    raw = re.sub(r'<style>.*?</style>','',raw).replace('Gotu,sans-serif','Karla,sans-serif')
    raw = raw.replace('#F7F6E9','#FFFADD').replace('#CFFF29','#C9FE12')
    editable_template(raw,asset_id,name,category,size)

logo = (root/'产出/历史版本/V4.1/logo/aisee-logo-wordmark.svg').read_text()
logo = logo.replace('width="142" height="64"','x="62" y="47" width="203" height="91.4929577465"',1)
packaging = f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="560" viewBox="0 0 860 560">
<title>AIsee 包装标签模板</title><desc>80 x 50 mm trim; 3 mm bleed; editable text; artwork only</desc>
<rect width="860" height="560" fill="#FFFADD"/><rect x="0" y="0" width="860" height="175" fill="#FFE253"/>
{logo}
<g fill="#111111" font-family="Karla, Noto Sans SC, sans-serif"><text x="62" y="280" font-size="42">[品名]</text>
<text x="64" y="333" font-size="24">[活动名称]</text><path d="M62 411H798" stroke="#111111" stroke-width="2"/>
<text x="62" y="476" font-size="23">[批次或链接信息]</text><text x="798" y="476" text-anchor="end" font-size="23">aisee.live</text></g></svg>'''
editable_template(packaging,'packaging-label','包装标签 / 编辑模板','merch',(80,50))

def asset_preview(asset_id, alt=''):
    return f'<img data-asset-preview="{asset_id}" alt="{html.escape(alt)}" loading="lazy" decoding="async">'

def preview_button(title, image):
    return (f'<button type="button" class="asset-preview-button" data-preview '
            f'aria-haspopup="dialog" aria-label="预览{html.escape(title)}">{image}</button>')

headers = json.loads((out/'assets/x-headers/manifest.json').read_text())
header_by_key = {row['key']: row for row in headers}
for row in headers:
    asset_id = 'x-header-'+row['key']
    files[asset_id] = {'png':data((out/'assets/x-headers'/row['file']).read_bytes(), 'image/png')}
    old_items[asset_id] = {'label':row['title']+' / X 头图', 'category':'campaign', 'width':row['width'], 'height':row['height']}
blog_folder = root/'sources/published/blog'
blog_posters = json.loads((blog_folder/'manifest.json').read_text())
for row in blog_posters:
    asset_id = 'blog-'+row['key']
    files[asset_id] = {'png':data((blog_folder/row['file']).read_bytes(), 'image/png')}
    old_items[asset_id] = {'label':row['title'], 'category':'campaign', 'width':row['width'], 'height':row['height'], 'article':row['article']}
x_posts_folder = out/'assets/x-posts'
x_posts = json.loads((x_posts_folder/'manifest.json').read_text())
for row in x_posts:
    asset_id = 'x-post-'+row['key']
    files[asset_id] = {'png':data((x_posts_folder/row['file']).read_bytes(), 'image/png')}
# Replace exploratory layouts with the existing approved/published artwork.
for asset_id in ('social-square','social-portrait','social-story','social-cover','poster-a3','key-visual','campaign-dark'):
    page, removed = re.subn(fr'<article class="asset" data-id="{asset_id}"[^>]*>.*?</article>', '', page, count=1, flags=re.S)
    assert removed == 1
    files.pop(asset_id, None)

def header_image(row, image_id=''):
    asset_id = 'x-header-' + row['key']
    title = html.escape(row['title'])
    identifier = f' id="{image_id}"' if image_id else ''
    return (f'<img{identifier} data-asset-preview="{asset_id}" width="{row["width"]}" height="{row["height"]}" '
            f'alt="{title} X 头图" loading="lazy" decoding="async">')

banner_characters = {
    'analysis': ('放大镜人物', 'Analysis', '可见性诊断', '黄色单眼人物手持放大镜，出现在扫描仪屏幕内。', (2044, 477, 330, 247)),
    'engage': ('望远镜人物', 'Engage', '内容互动', '柠檬绿单眼人物站在书上，用望远镜寻找相关讨论。', (2225, 345, 704, 530)),
}

def banner_character_card(key, data):
    title, group, scene, description, (x, y, width, height) = data
    row = header_by_key[key]
    crop = (f'--art-ratio:{width}/{height};--art-width:{100 * row["width"] / width:.5f}%;'
            f'--art-left:{-100 * x / width:.5f}%;--art-top:{-100 * y / height:.5f}%')
    return (
        f'<article class="character" data-banner-character data-group="{group}" '
        f'data-query="{title} {scene} {group} {row["title"]} 头图人物">'
        f'<div class="character-figure" data-character-image="loading"><div class="banner-character-art" style="{crop}">'
        + header_image(row) + '</div></div>'
        f'<div class="crew-card-copy"><p class="crew-scene">{scene}</p><h4>{title}</h4>'
        f'<p class="character-setting">{description}</p></div>'
        f'<span class="crew-art-colour">头图原图局部 · {row["title"]}</span>'
        f'<div class="character-downloads"><a class="text-button" href="#x-header-{key}">查看来源头图</a></div>'
        '</article>'
    )

roster_end = page.index('</div><p id="character-empty"')
page = page[:roster_end] + ''.join(banner_character_card(key, data) for key, data in banner_characters.items()) + page[roster_end:]
page = page.replace('>结果复查</button></div><input id="character-search"',
                    '>结果复查</button><button type="button" data-character-group="头图人物" aria-pressed="false">头图人物</button></div><input id="character-search"', 1)
page = page.replace("characterGroup==='全部角色'||card.dataset.group===characterGroup",
                    "characterGroup==='全部角色'||card.dataset.group===characterGroup||(characterGroup==='头图人物'&&card.hasAttribute('data-banner-character'))")
page = page.replace('${matched.length} / 56 款角色', '${matched.length} / ${characterCards.length} 款角色')

def header_gallery():
    cards = []
    for row in headers:
        title = html.escape(row['title'])
        key = row['key']
        image_id = f'x-header-{key}-image'
        character_link = ''
        if key in banner_characters:
            name = banner_characters[key][0]
            character_link = ''  # 2026-11-25: per-card character links removed so all X header cards match
        cards.append(
            f'<article class="header-example" id="x-header-{key}">'
            + preview_button(title+' X 头图', header_image(row, image_id))
            + f'<div class="header-caption"><h4>{title}</h4><div class="header-actions">{character_link}'
            '</div></div></article>'
        )
    return (
        '<div class="published-examples"><h3>已上线的 X 头图</h3>'
        '<p class="note handbook-callout">团队已确认的 X 头图，原图 3000 × 1000 px。点击可放大预览。</p>'
        '<div class="header-gallery">' + ''.join(cards) + '</div></div>'
    )

crew_in_use = [
    ('analysis', '看清可见度', '放大镜角色出现在扫描画面里，引导用户关注品牌诊断。'),
    ('engage', '找准相关讨论', '角色用望远镜寻找信号，对应 Signal Feed 的发现环节。'),
    ('rewrite', '从素材起笔', '角色和铅笔一起出现，表现把来源内容转为新草稿。'),
]
crew_cases = ''.join(
    f'<article class="crew-application"><div class="crew-application-art" data-scene="{key}">'
    + header_image(header_by_key[key]) + '</div>'
    f'<h4>{title}</h4><p>{description}</p><a href="#x-header-{key}">查看完整头图</a></article>'
    for key, title, description in crew_in_use
)
crew_cases = (
    '<div class="subsection crew-applications"><h3>人物在运营头图中的用法</h3>'
    '<p class="note handbook-callout">以下为已使用的场景插画，现有文件为头图合成稿。</p>'
    '<div class="crew-application-grid">' + crew_cases + '</div></div>'
)
crew_end = page.rindex('</div></section>', 0, page.index('<section class="chapter" id="chapter-10">'))
page = page[:crew_end]+crew_cases+page[crew_end:]

def featured_applications():
    def application_group(title, asset_ids, gallery_class):
        cards = []
        for asset_id in asset_ids:
            label = old_items[asset_id]['label']
            cards.append('<figure class="featured-application">' + preview_button(label, asset_preview(asset_id, label)) +
                         f'<figcaption>{html.escape(label)}</figcaption></figure>')
        return (f'<div class="subsection"><h3>{title}</h3><div class="{gallery_class}">' +
                ''.join(cards) + '</div></div>')

    featured = ('blog-ai-see-launch', 'sticker-notebook-bottle-mockup', 'tshirt-box-mockup', 'tote-band-mockup')
    return (application_group('精选应用', featured, 'featured-applications') +
            application_group('包装样板', PACKAGING_MOCKUPS, 'featured-applications packaging-applications'))


replace_section(11, '应用示例', '查看已上线的 X 头图与精选应用效果。', header_gallery() +
                '<!-- featured-applications -->')


def dimensions(asset):
    if asset['id'] in ('business-card-front-bleed','business-card-back-bleed'):
        return '90 × 54 mm 成品 · 每边 3 mm 出血'
    if asset['id'] == 'packaging-label':
        return '80 × 50 mm 成品 · 每边 3 mm 出血'
    if asset.get('print_mm'):
        return ' × '.join(str(n) for n in asset['print_mm']) + ' mm · 印刷审阅'
    return f'{asset["width"]} × {asset["height"]} px'


def production_specs():
    rows = ''.join(f'<div><dt>{label}</dt><dd>{specification}</dd></div>'
                   for label, (_, specification) in template_rules.items())
    return (
        '<div class="template-policies"><div><h3>数字版</h3><p>按平台尺寸导出 sRGB，检查裁切与叠层遮挡。编辑文件中的示例文字后再发布。</p></div>'
        '<div><h3>印刷版</h3><p>源稿保留 RGB。按供应商 ICC 另导 CMYK，核对材料、出血、安全边距、图像分辨率和打样。</p></div></div>'
        '<div class="subsection"><h3>物料规格</h3><dl>' + rows + '</dl>'
        '<p><a href="#chapter-14">前往第 14 章下载素材</a></p></div>'
    )


new_12 = section(12,'模板与演示文稿','按成品尺寸、可编辑内容和输出要求复用源稿。',production_specs())
# Chapter 13 style B (approved 2026-11-25): each rule leads with a small visual from real assets
# and ends with a link to the chapter that details it. Copy is unchanged.
rule_visuals = [
    ('is-logo', asset_preview('brand-standard-logo'), ('chapter-05', '标志规范 · 第 05 章')),
    ('is-character', asset_preview('avatar-lime-wave-review'), ('chapter-09', '人物规范 · 第 09 章')),
    ('is-character', asset_preview('avatar-lime-standard-review') + '<span class="tick">已批准</span>',
     ('chapter-09', '浏览人物库 · 第 09 章')),
    ('is-modes', '<div class="modes"><span class="rgb">sRGB</span><em aria-hidden="true">→</em><span class="cmyk">CMYK</span></div>',
     ('chapter-12', '制作规格 · 第 12 章')),
    ('is-colour', '<div class="chips"><span class="chip" style="background:#CFFF29"></span><span class="chip" style="background:#FFE253"></span>'
     '<span class="chip" style="background:#111"></span></div><div class="type"><b>Aa</b><i>Aa</i><em></em></div>',
     ('chapter-06', '色彩与字体 · 第 06 章')),
    ('is-metrics', '<div class="metrics"><span>可见度</span><span>引用</span><span>提及</span></div>',
     ('chapter-04', '品牌语气 · 第 04 章')),
]
assert len(rule_visuals) == len(invariants)
new_13 = section(13,'一致性规范','每次使用都遵守这些品牌规则。','<div class="fixed-grid">'+''.join(
    f'<article class="fixed-rule"><div class="rule-visual {cls}" aria-hidden="true">{visual}</div><h3>{name}</h3><p>{spec}</p>'
    f'<a class="rule-link" href="#{target}">{label}</a></article>'
    for (name,spec),(cls,visual,(target,label)) in zip(invariants, rule_visuals))+'</div>')
chapter_start = page.index('<section class="chapter" id="chapter-12">')
chapter_end = page.index('<section class="chapter" id="chapter-13">',chapter_start)
page = page[:chapter_start]+new_12+new_13+page[chapter_end:].replace('id="chapter-13"','id="chapter-14"',1).replace('<span>13</span>素材文件','<span>14</span>素材文件',1)
page = re.sub(r'<a href="#chapter-12">(.*?)</a>',lambda m: '<a href="#chapter-12"><span>12</span>'+ ('<div>模板与演示文稿</div>' if '<div>' in m[1] else '模板与演示文稿') + '</a><a href="#chapter-13"><span>13</span>'+m[1].split('</span>',1)[1]+'</a>',page,flags=re.S)
page = re.sub(r'<a href="#chapter-13">\s*<span>13</span>(<div>)?素材文件',lambda m:'<a href="#chapter-14"><span>14</span>'+(m[1] or '')+'素材文件',page)

# Clarify why the material and character tabs offer different file versions.
file_start = page.index('<section class="chapter" id="chapter-14">')
body_start = page.index('<div class="chapter-body">',file_start)+len('<div class="chapter-body">')
controls = page.index('<div class="library-tools">',body_start)
intro = ('<p class="note handbook-callout">素材库收录第 09 章的全部人物图稿。'
    '<a href="#chapter-09">查看第 09 章</a></p>')
asset_tabs = (
    ('brand', '品牌基础'), ('mascots', '吉祥物与贴纸'), ('campaign', '社媒宣传'),
    ('stationery', '商务与展会'), ('presentation', '演示与展示'), ('merch', '包装与周边'),
)
tab_buttons = ''.join(
    f'<button type="button" role="tab" id="asset-tab-{key}" aria-controls="asset-results" '
    f'aria-selected="{str(index == 0).lower()}" tabindex="{0 if index == 0 else -1}" '
    f'data-category="{key}">{label}</button>'
    for index, (key, label) in enumerate(asset_tabs)
)
page = (page[:body_start]+intro+'<div id="asset-tabs" role="tablist" aria-label="素材类别">'
        +tab_buttons+'</div><div id="asset-subtypes" role="group" aria-label="吉祥物与贴纸类型" hidden>'
        +''.join(f'<button type="button" data-asset-subtype="{key}" aria-pressed="{str(key=="all").lower()}">{label}</button>'
                 for key,label in [('all','全部'),('stickers','贴纸'),('mascot','人物原稿')])
        +'</div>'+page[controls:])

# Apply the portal search and the Empty State example's actual Dropdown.
portal = (design_system/'aisee-design-system-preview.html').read_text()
search_css = portal[portal.index('      .search {'):portal.index('      .icon-button, .action-button {')]
search_css = search_css.replace('.search', '.asset-search')
search_css = re.sub(r'var\(--([\w-]+)\)', r'var(--portal-\1)', search_css)
portal_tokens = dict(re.findall(r'^\s*--([\w-]+): ([^;]+);', portal[:portal.index('      * {')], re.M))
search_vars = sorted(set(re.findall(r'var\(--portal-([\w-]+)\)', search_css)))
search_tokens = ''.join(f'--portal-{name}:{portal_tokens[name]};' for name in search_vars)
search_icon = re.search(r'<label class="search">.*?(<svg .*?</svg>)', portal, re.S)[1]
page, count = re.subn(
    r'(<div class="library-tools">)(<input id="search"[^>]+>)(<select id="category".*?</select>)',
    lambda m: m[1]+f'<label class="asset-search">{search_icon}{m[2]}</label>'
    '<div class="asset-filter-controls"><div class="asset-format-filter">'
    '<select id="category" aria-label="筛选文件格式"><option value="all">全部格式</option>'
    '<option value="svg">SVG</option><option value="png">PNG</option></select>'
    '<div id="asset-category" hidden></div></div><div class="asset-colour-filter">'
    '<select id="asset-colour" aria-label="颜色筛选"><option value="all">全部颜色</option>'
    '<!-- character-colour-options --></select><div id="asset-colour-menu" hidden></div></div></div>',
    page, count=1, flags=re.S,
)
assert count == 1

components = (design_system/'src/styles/components.css').read_text()
dropdown_css = components[components.index('.aisee-dropdown {'):components.index('.aisee-toggle {')]
dialog_css = components[components.index('.aisee-dialog {'):components.index('.aisee-dialog__notice-slot { margin-top:')]
dialog_css += '@media (prefers-reduced-motion:reduce){.aisee-dialog[open],.aisee-dialog[open]::backdrop,.aisee-dialog[open] .aisee-dialog__header,.aisee-dialog[open] .aisee-dialog__content{animation:none}}'
dropdown_css = dropdown_css.replace("../../assets/dropdown/search.svg",
    data((design_system/'assets/dropdown/search.svg').read_bytes()))
dropdown_css += (
    '@media (prefers-reduced-motion:reduce){'
    '.aisee-dropdown__menu{animation:none}.aisee-dropdown__fluid-highlight{transition:none}}'
)
token_text = (design_system/'src/tokens/tokens.css').read_text().split('[data-aisee-color-mode="dark"]')[0]
token_values = dict(re.findall(r'^\s*(--[\w-]+):\s*([^;]+);', token_text, re.M))
ds_vars = set(re.findall(r'var\((--[\w-]+)\)', dropdown_css + dialog_css))
ds_vars.update(('--aisee-color-analysis-pale', '--aisee-color-post-agent-pale',
                '--aisee-color-semantic-bg-overlay-subtle'))
system_css = (
    '.library-tools,.icon-sample-grid,#asset-preview-dialog,#asset-preview-dialog::backdrop{' +
    design_token_declarations(token_values, ds_vars) +
    '}.library-tools{' + search_tokens + '}' + dropdown_css + search_css + dialog_css
)

library_end = page.index('</div><p id="empty"',file_start)
new_assets = []
for asset_id in (*supplements,'packaging-label'):
    a = old_items[asset_id]
    name = a['label']
    new_assets.append(f'<article class="asset" data-id="{asset_id}" data-category="{a["category"]}" data-search="{asset_id} {name}"><div class="thumb">{asset_preview(asset_id,name)}</div><h3>{name}</h3><p>可编辑源稿 · {dimensions({"id":asset_id,**a})}</p><div class="actions"><button data-download="{asset_id}" data-format="svg">SVG</button></div></article>')
presentations_folder = out/'assets/presentation-templates'
for row in json.loads((presentations_folder/'manifest.json').read_text()):
    asset_id, name = row['id'], row['label']
    files[asset_id] = {'png': data((presentations_folder/row['file']).read_bytes(), 'image/png')}
    new_assets.append(
        f'<article class="asset" data-id="{asset_id}" data-category="presentation" data-original-design '
        f'data-search="{html.escape(f"{asset_id} {name} 演示文稿 presentation")}">'
        f'<div class="thumb">{asset_preview(asset_id, name)}</div>'
        f'<h3>{html.escape(name)}</h3><p>PNG · {row["width"]} × {row["height"]} px</p>'
        f'<div class="actions"><button data-download="{asset_id}" data-format="png">PNG</button></div></article>'
    )
for row in headers:
    asset_id = 'x-header-'+row['key']
    name = old_items[asset_id]['label']
    new_assets.append(f'<article class="asset" data-id="{asset_id}" data-category="campaign" data-search="{asset_id} {name} 社媒 头图"><div class="thumb">{asset_preview(asset_id,name)}</div><h3>{name}</h3><p>已确认头图 · 原图 3000 × 1000 px</p><div class="actions"><button data-download="{asset_id}" data-format="png">PNG</button></div></article>')
for row in blog_posters:
    asset_id = 'blog-'+row['key']
    name = html.escape(row['title'])
    new_assets.append(f'<article class="asset" data-id="{asset_id}" data-category="campaign" data-search="{asset_id} {name} 海报 Blog"><div class="thumb">{asset_preview(asset_id,row["title"])}</div><h3>{name}</h3><p>官网 Blog 封面 · {row["width"]} × {row["height"]} px</p><div class="actions"><button data-download="{asset_id}" data-format="png">PNG</button></div></article>')
for row in x_posts:
    asset_id = 'x-post-'+row['key']
    title = html.escape(row['title'])
    keywords = html.escape(f'{asset_id} {row["key"].replace("-", " ")} {row["title"]} Twitter X Post 社媒 海报')
    new_assets.append(
        f'<article class="asset" data-id="{asset_id}" data-category="campaign" data-search="{keywords}">'
        f'<div class="thumb">{asset_preview(asset_id, row["title"])}</div>'
        f'<h3>{title}</h3><p>X 帖子样稿 · 原图 {row["width"]} × {row["height"]} px</p>'
        f'<div class="actions"><button data-download="{asset_id}" data-format="png">PNG</button></div></article>'
    )
page = page[:library_end]+''.join(new_assets)+page[library_end:]
def library_asset_metadata(match):
    card = match[0]
    formats = sorted(set(re.findall(r'data-format="([^"]+)"',card)))
    card = card.replace('<article class="asset"',
                        '<article class="asset" data-asset-formats="'+ ' '.join(formats)+'"',1)
    if 'data-category="mascot"' in card:
        card = card.replace('<article class="asset"','<article class="asset" data-character-hover',1)
        card = re.sub(r'<div class="actions">.*?</div>', '', card, count=1, flags=re.S)
    return card
page = re.sub(r'<article class="asset"[^>]*>.*?</article>',library_asset_metadata,page,flags=re.S)
page = apply_foundations(page, root, files, data)
page = re.sub(
    r'<div class="process"><h3>Logo 的核对与修正</h3>.*?</ol><p>.*?</p></div>',
    lambda _: logo_standards(root, files, data),
    page, count=1, flags=re.S,
)
page = page.replace('<p id="count" aria-live="polite"></p><div class="asset-list">',
    '<div id="asset-results" role="tabpanel" aria-labelledby="asset-tab-brand">'
    '<p id="count" aria-live="polite"></p><div class="asset-list">', 1)
page = page.replace('<p id="empty" hidden>没有匹配的素材，请更换关键词或类别。</p>',
    '<p id="empty" hidden>当前类别没有符合条件的素材。可更换关键词或文件格式。</p>'
    '<div id="asset-pagination" hidden><button type="button" data-previous>上一页</button>'
    '<span aria-live="polite"></span><button type="button" data-next>下一页</button></div></div>', 1)
page = page.replace('<p id="count" aria-live="polite"></p>',
    '<p id="copy-status" role="status" aria-live="polite"></p>'
    '<div class="asset-result-tools"><p id="count" aria-live="polite"></p>'
    '<div id="asset-motion-toggle" hidden>动作预览</div></div>', 1)
library_script = (root/'work/handbook_v52_asset_library.js').read_text()
page, count = re.subn(r"const search=\$\('#search'\).*?filterAssets\(\);",
    lambda _: library_script, page, count=1, flags=re.S)
assert count == 1
page = page.replace('V5.1','V5.2').replace('2026 年 11 月 13 日','2026 年 11 月 16 日')
page = page.replace('品牌手册 V5</span>','品牌手册 V5.2</span>')
page = re.sub(r'<p class="sidebar-edition">[^<]+<br>[^<]+</p>', '', page, count=1)
# Cover shows the date the handbook sources were last edited (user, 2026-11-25), so it moves only when content changes.
from datetime import date as _date
_sources = [root/'work/build_handbook_v52.py', root/'work/build_see_variants_review.py',
            *(root/'work').glob('handbook_v52*.*'), *(root/'work').glob('see_variants_v52.*'),
            root/'work/name_placard_motions.json']
_edited = _date.fromtimestamp(max(path.stat().st_mtime for path in _sources))
page = re.sub(r'<p class="edition">.*?</p>', f'<p class="edition">V5.2 · {_edited.year} 年 {_edited.month} 月 {_edited.day} 日</p>', page, count=1)
page = page.replace('<h1>', '<h1 class="book-title-accessible">', 1)
page = re.sub(r'(<p class="cover-description">.*?</p>)(<figure class="brand-preview">.*?</figure>)', r'\2\1', page, count=1, flags=re.S)
page, cover_count = re.subn(
    r'(<section class="cover" id="top">)(<p class="edition">[^<]+</p>)',
    lambda match: f'{match[1]}<div class="book-toolbar">{match[2]}<div class="book-language-wrap">{LANGUAGE_CONTROL}</div></div>',
    page,
    count=1,
)
assert cover_count == 1

script = (root/'work/handbook_v52_character_loading.js').read_text() + '''
for (const image of document.querySelectorAll('[data-asset-preview]')) {
  const id = image.dataset.assetPreview;
  if (!image.hasAttribute('alt')) image.alt = '';
  const asset = files[id];
  const vectorLogo = ['aisee-logo','brand-standard-logo','brand-standard-mark','pattern-logo','pattern-tile','lanyard-repeat'].includes(id);
  const preferVector = asset.svg && (image.hasAttribute('data-vector-preview') || vectorLogo || id.startsWith('sticker-') || !asset.png);
  image.src = preferVector ? asset.svg : asset.png;
}
function openAnchoredDetails() {
  const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  const details = target?.closest('#avatar-palette, #legacy-character-drawings');
  if (details && !details.open) {
    details.open = true;
    target.scrollIntoView();
  }
}
window.addEventListener('hashchange', openAnchoredDetails);
openAnchoredDetails();
const coverSelector = [
  '.brand-cover > img', '.chapter-poster img', '.header-example img',
  'img[data-asset-preview^="blog-"]', 'img[data-asset-preview^="x-header-"]',
  'img[data-asset-preview*="cover"]', '.asset[data-id*="cover"] .thumb img',
].join(',');
for (const image of document.querySelectorAll(coverSelector)) image.classList.add('cover-art');
const assetDialog = document.querySelector('#asset-preview-dialog');
const dialogTitle = assetDialog.querySelector('h2');
const dialogImage = assetDialog.querySelector('.asset-dialog-image');
const dialogDetails = assetDialog.querySelector('.crew-dialog-details');
for (const button of document.querySelectorAll('[data-preview]')) {
  button.addEventListener('click', () => {
    const image = button.dataset.preview
      ? document.getElementById(button.dataset.preview)
      : button.querySelector('img');
    dialogTitle.textContent = image.alt;
    dialogDetails.hidden = true;
    dialogImage.hidden = false;
    dialogImage.classList.toggle('cover-art', image.classList.contains('cover-art'));
    dialogImage.alt = image.alt;
    dialogImage.src = image.currentSrc || image.src;
    assetDialog.showModal();
  });
}
for (const link of document.querySelectorAll('[data-find-character]')) {
  link.addEventListener('click', () => {
    document.querySelector('#character-search').value = link.dataset.findCharacter;
    document.querySelector('[data-character-group="头图人物"]').click();
  });
}
document.querySelector('.character-grid').addEventListener('click', event => {
  const button = event.target.closest('[data-character-detail]');
  if (!button) return;
  const card = button.closest('.character');
  dialogTitle.textContent = card.querySelector('h4').textContent + ' · 造型与动作';
  dialogImage.hidden = true;
  dialogDetails.hidden = false;
  dialogDetails.replaceChildren(card.querySelector('template').content.cloneNode(true));
  assetDialog.showModal();
});
assetDialog.addEventListener('click', event => {
  if (event.target === assetDialog) {
    const bounds = assetDialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) assetDialog.close();
  }
});
'''
close_icon = data((design_system/'assets/dialog-close.svg').read_bytes())
dialog = ('<dialog id="asset-preview-dialog" class="aisee-dialog aisee-dialog--standard aisee-dialog--lg" aria-labelledby="asset-preview-title">'
          '<div class="aisee-dialog__main"><form class="aisee-dialog__header" method="dialog">'
          '<h2 id="asset-preview-title" class="aisee-dialog__title"></h2>'
          f'<button class="aisee-dialog__close" type="submit" autofocus aria-label="关闭"><img src="{close_icon}" alt="" width="16" height="16"></button>'
          '</form><div class="aisee-dialog__content"><img class="asset-dialog-image" alt="" hidden>'
          '<div class="crew-dialog-details" hidden></div></div></div></dialog>')
page = page.replace('<script>',dialog+'<script>',1)
page = page.replace('</script></body>',script+'</script></body>')
dropdown_bundle = subprocess.check_output(
    ['node', str(root/'work/build_handbook_v52_asset_filter.mjs')], text=True,
)
page = page.replace('</script></body>',
    '</script><script>' + dropdown_bundle.replace('</script', '<\\/script') + '</script></body>', 1)

page = open_character_gallery(page, root, crew_banner)
page, current_characters = apply_avatar_families(page, root, files, data)
character_colours = {character['colour']: character['family'] for character in current_characters}
page = page.replace('<!-- character-colour-options -->', ''.join(
    f'<option value="{colour}">{html.escape(family)}</option>'
    for colour, family in character_colours.items()), 1)
register_materials(root, current_characters, files, old_items, data)
page = page.replace('<!-- featured-applications -->', featured_applications(), 1)
page = materials_gallery(page, current_characters, old_items, files)
files.pop('event-badge', None)
for number in range(1, 12):
    files.pop(f'sticker-{number:02}', None)
legacy_start = page.index('<details id="legacy-character-drawings"')
legacy_end = page.rindex('</details></div></section>', legacy_start, page.index('<section class="chapter" id="chapter-10">')) + len('</details>')
legacy = page[legacy_start:legacy_end]
legacy = legacy.replace('</summary>', '</summary><div class="crew-content">', 1)
legacy = legacy[:-len('</details>')] + '</div></details>'
page = page[:legacy_start] + character_palette + page[legacy_end:]
page = page.replace('<footer>', legacy + '<footer>', 1)
page = page.replace('</body>', f'<script id="handbook-crew-motion-script">{crew_banner_script}</script></body>', 1)
page = page.replace('</script></body>',COPY_SCRIPT+'</script></body>',1)

# Replace display headings only; chapter markers and both navigation menus
# retain their original labels. Do this after the final chapter renumbering.
def chapter_headline_markup(number):
    title = chapter_headlines[number]
    if number == 3:
        focus = '不想在 AI 时代隐身的品牌'
        front, focus, rest = title.partition(focus)
        assert focus, title
        return (f'<span class="headline-secondary">{html.escape(front)}</span>{html.escape(focus)}'
                f'<span class="headline-secondary">{html.escape(rest)}</span>')
    lead, comma, rest = title.partition('，')
    assert comma, title
    return f'{html.escape(lead+comma)}<span class="headline-secondary">{html.escape(rest)}</span>'

def replace_chapter_headline(match):
    chapter = match[0]
    number = int(re.search(r'id="chapter-(\d+)"', chapter)[1])
    headline = html.escape(chapter_headlines[number])
    chapter, count = re.subn(r'(<div class="chapter-heading">\s*<h2[^>]*)>.*?</h2>',
        lambda m: f'{m[1]} aria-label="{headline}">{chapter_headline_markup(number)}</h2>',
        chapter, count=1, flags=re.S)
    assert count == 1, number
    return chapter
page = re.sub(r'<section class="chapter" id="chapter-\d+"[^>]*>.*?</section>', replace_chapter_headline, page, flags=re.S)
# 2026-11-25 approved reading structure: brand glimpse, Chapter 09 shows before it lists, Chapter 12 folds.
glimpse_tiles = [('X 头图', header_image(header_by_key['analysis']))] + [
    (label, asset_preview(asset_id, old_items[asset_id]['label']))
    for asset_id, label in (('sticker-notebook-bottle-mockup', '贴纸'), ('tshirt-box-mockup', 'T 恤包装'),
                            ('tote-band-mockup', '帆布袋'))]
page = apply_brand_structure(page, brand_glimpse(glimpse_tiles), crew_cases)

# Expand the CJK subset so additions remain completely offline.
gallery_css, gallery_script = gallery_components(root, page, files)
variants_css, variants_script = see_variants_components(root/'work', files,
                                                       (item['id'] for item in current_characters))
nav_sound_css, nav_sound_script = navigation_sound_components(design_system, components, token_values)
options = subset.Options()
options.flavor = 'woff2'
font = subset.load_font(str(root/'work/NotoSansSC-VF.ttf'), options)
subsetter = subset.Subsetter(options=options)
placard_css, placard_script = placard_bundle(('drag',))
type_copy = ''.join(updated for _, updated in TYPE_ROLES)
offline_copy = (publication_copy(page) + packaging + gallery_script + type_copy +
                nav_sound_script + placard_script + variants_script + ORIGINALS_COPY)
subsetter.populate(text=''.join(sorted({c for c in offline_copy if ord(c)>127})))
subsetter.subset(font)
font_path = out/'NotoSansSC-subset.woff2'
subset.save_font(font,str(font_path),options)
font_data = base64.b64encode(font_path.read_bytes()).decode()
page, count = re.subn(r"(font-family:'Noto Sans SC';src:url\(data:font/woff2;base64,)[^)]*",lambda m:m[1]+font_data,page,count=1)
assert count == 1
css = (root/'work/handbook_v52.css').read_text()
guidance_source = (design_system/'components/Dialog/Dialog.demo.css').read_text()
guidance_style = re.search(r'\.dialog-demo-guidance\{([^}]+)\}', guidance_source)[1]
guidance_style = guidance_style.replace('rgba(17,17,17,.05)', 'var(--line)')
css += '\n.handbook-callout{' + guidance_style + '}'
css += '\n' + (root/'work/handbook_v52_publication.css').read_text() + '\n' + placard_css
cover_image = data((out/'assets/cover/brand-guidelines-cover-no-date.png').read_bytes(), 'image/png')
files['brand-guidelines-cover'] = {'png':cover_image}
files['brand-guidelines-cover-en'] = {'png':data((out/'assets/cover/brand-guidelines-cover-en.png').read_bytes(), 'image/png')}
page, cover_count = re.subn(
    r'<figure class="brand-preview">.*?</figure>',
    lambda _: '<figure class="brand-cover"><img src="'+cover_image+'" '
    'width="1672" height="941" alt="AIsee 品牌手册封面：手绘 See、倾斜大标题与黄绿色带">'
    '</figure>',
    page, count=1, flags=re.S,
)
assert cover_count == 1
core_icons_css = f'.core-product{{--core-flow-arrow:url("{step_arrow}");}}'
page = page.replace('</style></head>', system_css+core_icons_css+css+'</style></head>', 1)
page = apply_gallery(page, gallery_css + '\n' + variants_css, gallery_script)
page = apply_navigation_sound(page, nav_sound_css, nav_sound_script)
page = apply_chapter_nav(page)
page = apply_handbook_typography(page)
page = brand_name(publication_copy(page))
page = apply_handbook_languages(page)
page = page.replace('</body>', f'<script>{placard_script}</script></body>', 1)
see_cursor_script = (root/'work/handbook_v52_see_cursor.js').read_text()
see_cursor_mark = files['brand-standard-mark']['svg']
see_cursor = (f'<span id="book-see-cursor" aria-hidden="true"><img src="{see_cursor_mark}" '
              'alt="" width="18" height="19" draggable="false"></span>'
              f'<script id="book-see-cursor-script">{see_cursor_script}</script>')
variants = f'<script id="see-variants-script">{variants_script}</script>'
page = page.replace('</body>', see_cursor + variants + '</body>', 1)
page = portable_handbook(page, files, out, original_overrides)
asset_count = page.count('<article class="asset')
character_count = page.count('<article class="character"')
print(f'14 章，{character_count} 款角色，{asset_count} 项素材')
