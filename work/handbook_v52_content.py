"""The V5.2 brand story, visual guidelines and application templates."""

import re

from handbook_v52_materials import BADGE_MOCKUPS, STICKER_FILES, STICKER_MOCKUPS
from handbook_v52_name_placards import (
    NAME_PLACARD_DEFINITIONS, NAME_PLACARD_MEANINGS, NAME_PLACARD_PLAY, render_placard,
)

# User supplied chapter headlines, 2026-11-17. Chapter labels stay unchanged.
chapter_headlines = {
    1: '把 AI 和「看见」，写进名字里。',
    2: '好品牌值得被看见，更值得知道下一步。',
    3: '为每一个不想在 AI 时代隐身的品牌而来。',
    4: '认真讲专业的事，轻松说人话。',
    5: '给小眼睛留空间，按底色选标志。',
    6: '柠檬绿打头，黄色接力。',
    7: '官网标题用 Gotu，产品界面用 Karla。',
    8: '给复杂的想法，画一个简单的形状。',
    9: '给小 see 一点生命力，再加一点古灵精怪。',
    10: '图标讲功能，插画讲情绪。',
    11: '从 X 头图到实物，看 aisee 怎么落地。',
    12: '内容可以千变万化，风格始终是 aisee。',
    13: '守住标志与配色，按场景调整版面。',
    14: '所有好设计，都从正确的素材开始。',
}

audience_content = '''
<div class="audience-content">
  <div class="audience-intro">
    <p>在 AI 重新塑造信息发现方式的时代，每个认真打造品牌的人，都希望自己的产品与理念得到理解，并在合适的场景获得推荐。</p>
    <p>aisee 希望连接那些相信品牌价值，并积极探索新传播机会的人。</p>
  </div>
  <dl class="audience-grid">
    <div class="audience-card"><dt>品牌主理人与创始团队</dt><dd>他们倾注热情与心血打造品牌，希望自己的产品、理念与独特价值，在 AI 时代不被忽略，也不被误解。</dd></div>
    <div class="audience-card"><dt>品牌与营销团队</dt><dd>他们持续塑造品牌形象、建立市场认知，希望品牌在新的信息发现渠道中被准确理解，触达更多潜在受众。</dd></div>
    <div class="audience-card"><dt>营销机构与传播伙伴</dt><dd>他们帮助品牌讲述故事、传递价值、建立影响力，寻找更有方向的内容与传播方式，让好的品牌被更多人发现。</dd></div>
  </dl>
  <p class="audience-line handbook-callout"><strong>让认真做的品牌，被认真地推荐。</strong></p>
</div>
'''

def name_chapter(logo_url, root):
    definitions = ''.join(
        f'<div class="name-definition"><dt><span class="name-term"><b lang="en">{term}</b>'
        f'<small>{NAME_PLACARD_MEANINGS[term]}</small></span>{render_placard(root, term, f"book-drag-{term}")}</dt>'
        f'<dd>{description}</dd></div>'
        for term, description in NAME_PLACARD_DEFINITIONS
    )
    return f'''
<section class="chapter" id="chapter-01" aria-labelledby="name-heading">
  <div class="chapter-marker"><span aria-hidden="true">01</span>品牌名称</div>
  <div class="chapter-heading"><h2 id="name-heading">{chapter_headlines[1]}</h2><p>aisee 帮品牌看清自己在 AI 里的样子，也让品牌被 AI 看见。</p></div>
  <div class="chapter-body name-content">
    <div class="name-lockup">
      <div class="name-display">
        <h3 lang="en">aisee <span class="name-operator">=</span> <span class="name-formula-abbreviation">AI</span> <span class="name-operator">+</span> <span class="name-see">see</span></h3>
      </div>
      <figure class="name-logo"><img src="{logo_url}" width="142" height="64" alt="aisee"></figure>
    </div>
    <div class="name-origin" data-name-placards data-motion="drag">
      <div class="name-origin-heading"><h3>名字里有两层意思</h3>{NAME_PLACARD_PLAY}</div>
      <dl>{definitions}</dl>
    </div>
    <div class="name-usage handbook-callout">
      <h3>品牌名称使用规范</h3>
      <p>品牌视觉统一使用官方 <strong>aisee</strong> Logo，保留原始单眼图形、字标及组合比例。</p>
      <p>标题、正文和物料里的品牌名称一律写作 <strong>aisee</strong>，包括句首和无衬线排版。网站地址为 <a href="https://aisee.live/">aisee.live</a>。</p>
    </div>
  </div>
</section>
'''

def graphic_language(logo_url):
    return f'''
<div class="pattern-examples">
  <figure class="pattern-example">
    <div class="pattern-sample pattern-sample-single">
      <img src="{logo_url}" width="142" height="64" alt="浅色底上的完整 aisee 标志">
    </div>
    <figcaption><h3>单独使用标志</h3><p>封面和标题区用一个完整标志，浅色底上留出呼吸空间。</p></figcaption>
  </figure>
  <figure class="pattern-example">
    <div class="pattern-sample pattern-sample-repeat">
      <img data-asset-preview="pattern-tile" data-vector-preview alt="柠檬绿和黄色交替的重复单元" width="360" height="180" loading="lazy">
    </div>
    <figcaption><h3>双色重复单元</h3><p>用于需要连续延伸的装饰区域。两种品牌主色交替，标志保持白底和原比例。</p></figcaption>
  </figure>
  <figure class="pattern-example">
    <div class="pattern-sample pattern-sample-lanyard">
      <img data-asset-preview="lanyard-repeat" data-vector-preview alt="展会挂绳上的横向重复图案" width="1200" height="200" loading="lazy">
    </div>
    <figcaption><h3>挂绳应用</h3><p>在窄幅物料上横向重复。确定成品后检查接缝和裁切位置。</p></figcaption>
  </figure>
</div>
'''

def core_content(step_icons=None, *, include_belief=False):
    def step(title, description, class_name='', final=False):
        attrs = f' class="{class_name}"' if class_name else ''
        icon = ''
        connector = ''
        if step_icons:
            icon = (f'<span class="core-step-icon" aria-hidden="true">'
                    f'<img src="{step_icons[title]}" alt="" width="24" height="24"></span>')
            if not final:
                connector = '<span class="core-connector" aria-hidden="true"></span>'
        return (f'<li{attrs}>{icon}<strong lang="en">{title}</strong>'
                f'{description}{connector}</li>')

    analysis = step('Analysis', '<span>了解品牌如何被 AI 提及和描述，建立可见度基线。</span>')
    growth = step('Growth', '<span>识别优先优化机会，制定可执行的增长计划。</span>')
    act = step('Act', '<span>用 <b lang="en">Post</b> 生成、排期并发布社媒帖文，'
               '用 <b lang="en">Engage</b> 发现相关讨论、回复并跟踪互动。</span>',
               'loop-execution')
    verify = step('Verify', '<span>重新扫描并对比结果，了解品牌可见度的变化。</span>', final=True)
    belief = '''
  <div class="core-belief">
    <h3 lang="en">Good brands deserve to be seen.</h3>
    <p>好品牌值得被看见。</p>
    <span>品牌信念 <small lang="en">· Belief</small></span>
  </div>
''' if include_belief else ''
    return f'''
<div class="core-positioning">{belief}
  <div class="core-brief">
    <div class="core-mission"><h3>品牌使命 <small lang="en">· Mission</small></h3><p>帮助品牌了解自己如何出现在 AI 的回答中，发现可见度提升的机会，并将洞察转化为可执行、可验证的行动。</p></div>
    <div class="core-promise"><h3>产品主张 <small lang="en">· Promise</small></h3><p lang="en">See how AI sees your brand. Know what to do next.</p><span>看清 AI 如何呈现你的品牌，知道下一步该怎么做。</span></div>
  </div>
</div>
<div class="core-product">
  <h3>产品闭环 <small lang="en">· Product Loop</small></h3>
    <ol class="core-loop">
      {analysis}
      {growth}
      {act}
      {verify}
    </ol>
    <p class="core-loop-note handbook-callout">Post 与 Engage 可以单独或配合使用。Verify 的结果用于指导下一轮优化。</p>
</div>
<div class="core-values">
  <h3>价值原则 <small lang="en">· Values</small></h3>
  <ul>
    <li><strong>清晰 <small lang="en">· Clarity</small></strong><span>让复杂的 AI 可见度信息变得容易理解。</span></li>
    <li><strong>可行动 <small lang="en">· Actionable</small></strong><span>不止发现问题，更帮助用户明确下一步。</span></li>
    <li><strong>有依据 <small lang="en">· Evidence-based</small></strong><span>以可验证的数据和结果支持判断，而非空泛承诺。</span></li>
  </ul>
</div>
'''

# Group title, representative art, existing editable source IDs.
application_groups = [
    ('名片', 'business-card-front-bleed', ['business-card-front-bleed','business-card-back-bleed']),
    ('贴纸', 'sticker-notebook-bottle-mockup', [*STICKER_MOCKUPS, *STICKER_FILES]),
    ('文具', 'letterhead-a4', ['letterhead-a4','presentation-folder','email-signature']),
    ('包装', 'tshirt-box-mockup', ['tshirt-box-mockup', 'mug-box-mockup']),
    ('海报', 'blog-checklist', ['blog-checklist','blog-seo-vs-geo','blog-seovsgeo','blog-geo','blog-ai-see-launch','blog-master-ai-search']),
    ('展会', 'event-badge-front-back-mockup', [*BADGE_MOCKUPS, 'event-roll-up']),
    ('社媒', 'x-header-overview', ['x-header-analysis','x-header-growth','x-header-post','x-header-engage','x-header-rewrite','x-header-automate','x-header-overview']),
    ('演示文稿', 'slide-01-cover', ['slide-01-cover','slide-02-section','slide-03-content','slide-04-close']),
    ('周边', 'tote-band-mockup', ['tote-band-mockup']),
]

# Operator-facing rules; individual canvas dimensions come from the source manifests.
template_rules = {
    '名片': ('联系人姓名、职务、邮箱和网址。','成品 90 × 54 mm。原件 ZIP 内的印刷模板为 96 × 60 mm，含每边 3 mm 出血。对齐正反方向，正文放在裁切线内。'),
    '贴纸': ('用第 09 章人物贴纸搭配搜索、引用、趋势和讨论信号等配饰。','单张提供 SVG 与透明 PNG。A5 组版 148 × 210 mm，裁切示意供打样沟通。'),
    '文具': ('日期、收件人、正文、部门和签名。','信纸按 A4，文件夹和邮件签名按各自尺寸。印刷前核对纸张、折线和裁切范围。'),
    '包装': ('查看 T 恤与马克杯的开窗包装效果。','开窗位置、盒体尺寸和材料以实物打样为准。'),
    '海报': ('官网 Blog 目前使用的 6 张文章封面，按官网实际展示内容收录。','按文件的原始像素尺寸取用 PNG。'),
    '展会': ('活动名、姓名、团队、日期与会场。','胸牌 54 × 86 mm，挂绳宽 20 mm，展架可视版面 800 × 2000 mm。挂孔、缝位和展架底部卷入区以供应商结构图为准。'),
    '社媒': ('团队已确认并使用的 7 张 X 头图，沿用现有内容与设计。','原图 PNG，3000 × 1000 px。作为现有成稿取用；修改文字或重新排版需取得对应可编辑设计源文件。'),
    '演示文稿': ('主题、团队、章节名、图表与下一步。','16:9，3840 × 2160 px。提供封面、章节、内容和收尾的 PNG 版式图稿。'),
    '周边': ('查看帆布袋印花与包装腰封效果。','按布料和腰封的实际规格打样。'),
}

invariants = [
    ('正式 Logo', '使用第 05 章提供的组合标志、单色版或反白版 SVG。保留字标、图形和相对比例，遵循安全空间与最小尺寸。'),
    ('单眼人物', '保留角色原有的单眼结构、拱顶平底轮廓、配色、动作和道具。群组按身体高度等比对齐。闭眼与墨镜沿用已批准版本。'),
    ('人物版本', '对外只使用资产库中已批准的具体版本。新人物、瞳孔调整、矢量精修等先登记来源与版本，审阅通过后再进入可用库。'),
    ('数字与印刷', '保留可编辑 RGB 源稿，数字使用 sRGB。印刷从源稿按供应商 ICC 另导 CMYK 文件，单独核对纸材、出血、安全区和实物色样。'),
    ('品牌颜色和文字', '主绿为 #CFFF29，主黄为 #FFE253。用色比例、搭配和对比度见第 06 章。手册排版使用 Karla 与 Noto Sans SC。'),
    ('内容依据', '核对产品描述和测量依据。分别报告可见度、引用和提及，标明数据的采样范围。'),
]


def publication_copy(page):
    """Update the inherited handbook copy without editing the V5.1 snapshot."""
    page = page.replace(
        '从品牌理念到视觉与应用。名称、标志、色彩、字体、角色和制作记录，放在一起，方便理解，也方便使用。',
        '从品牌理念到视觉应用，涵盖名称、标志、色彩、字体、角色与品牌素材。')
    page = page.replace('<span>aisee · 品牌手册 V5.2</span>', '<span>aisee · 品牌手册</span>')
    page = page.replace('品牌手册 · V5.2 审阅版', '品牌手册 · V5.2')
    page = page.replace('<span>品牌手册 · V5.2</span>', '<span>品牌手册</span>')
    page = page.replace('模板与演示文稿', '制作规格').replace('素材文件', '素材下载')
    page = page.replace(
        '<p>现有官网主要使用直接的任务动词，说明诊断、执行与复查。以下作为本次物料的编辑建议，尚非独立发布的官方语气规范。</p>',
        '<p>用明确的动作说明诊断、执行与复查，让读者知道下一步能做什么。</p>')
    page = re.sub(r'<p class="source">内容依据：<a href="https://aisee\.live/">aisee 官网首页</a>.*?</p>', '', page, count=1)
    page = page.replace(
        '<div><dt>正式来源</dt><dd>aisee design systerm / assets / aisee-logo-wordmark.svg</dd></div>'
        '<div><dt>本次修正</dt><dd>移除此前擅自加入的独立黑色眼形、圆形眼形徽章与取景框组合。</dd></div>',
        '<div><dt>正式来源</dt><dd><a href="#chapter-14">设计系统的官方组合标志</a></dd></div>')
    page = page.replace('字体如何进入物料', '物料排版规则')
    page = page.replace(
        '<p>在本机制作中文字体子集，嵌入离线手册和 PDF；检查标题、数字、中文及联系人占位。</p>',
        '<p>发布前核对标题、数字与中文的显示，并替换联系人占位信息。</p>')
    page = page.replace(
        '<p>排版取舍：标题负责识别主题，正文解释依据，辅助文字说明来源或制作状态。三个层级各自承担任务。</p>', '')
    page = page.replace('当前文件供版式审阅。', '')
    asset_descriptions = {
        'business-card-back-bleed': '名片背面用于品牌识别，印刷前核对正反方向和四边出血。',
        'business-card-front-bleed': '印刷前替换姓名、职务和联系方式，并检查文字离裁切线的距离。',
        'letterhead-a4': '替换日期、收件人和签名，打印时保持 A4 页面设置。',
        'email-signature': '替换签名中的联系信息，发送前检查链接及邮件客户端里的显示。',
        'presentation-folder': '用于文件夹正面，打样时按供应商刀模检查折线和封面位置。',
        'x-header-analysis': 'Analysis 已上线 X 头图，用于呈现品牌可见度诊断。',
        'x-header-growth': 'Growth 已上线 X 头图，用于增长优化场景。',
        'x-header-post': 'Post 已上线 X 头图，用于社媒内容制作与发布场景。',
        'x-header-engage': 'Engage 已上线 X 头图，用于发现讨论和参与互动场景。',
        'x-header-rewrite': 'Rewrite 已上线 X 头图，用于从参考素材起草新内容的场景。',
        'x-header-automate': 'Automate 已上线 X 头图，用于介绍自动化工作流。',
        'x-header-overview': '已上线的 X 总览头图，用于整体品牌介绍。',
        'blog-checklist': '官网 AEO 检查清单文章的封面。',
        'blog-seo-vs-geo': '官网关于用户寻找答案的文章封面。',
        'blog-seovsgeo': '官网关于 AI 搜索取代蓝色链接的文章封面。',
        'blog-geo': '官网 GEO 入门文章的封面。',
        'blog-ai-see-launch': '官网 aisee 上线文章的封面。',
        'blog-master-ai-search': '官网四步 AI 搜索优化路线图的文章封面。',
    }

    def describe_asset(match):
        card = match[0]
        asset_id = re.search(r'data-id="([^"]+)"', card)[1]
        description = asset_descriptions.get(asset_id)
        if description:
            card = re.sub(r'<p>.*?</p>', lambda _: f'<p>{description}</p>', card, count=1, flags=re.S)
        return card

    return re.sub(r'<article class="asset"[^>]*>.*?</article>', describe_asset, page, flags=re.S)
