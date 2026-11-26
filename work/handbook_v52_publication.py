"""Editorial examples, voice glossary and graphic-language specimens."""
from io import BytesIO

from PIL import Image


VOICE_TERMS = (
    ('GEO', 'Generative Engine Optimization', '生成式引擎优化。用于解释如何改善品牌在生成式搜索答案中的可发现性和呈现。'),
    ('AEO', 'Answer Engine Optimization', '答案引擎优化。用于描述把内容组织成清晰、直接、可验证的答案。'),
    ('可见度', 'Visibility', '在指定平台、查询和时间范围内，品牌在回答中出现的情况。报告时标明测量范围。'),
    ('引用', 'Citation', 'AI 回答明确列出或链接某项来源。用于说明来源被采用，记录实际出处。'),
    ('提及', 'Mention', 'AI 回答直接出现品牌、产品或名称。一次提及可能同时附有来源引用。'),
)


def brand_voice():
    terms = ''.join(f'<div><dt>{name} <span lang="en">· {en}</span></dt><dd>{usage}</dd></div>'
                    for name, en, usage in VOICE_TERMS)
    examples = (
        ('说明可见度', '让品牌立刻霸屏 AI。', '查看品牌在本轮 AI 搜索样本中的出现情况。',
         'Own every AI answer instantly.', 'See where your brand appeared in this scan.'),
        ('区分引用与提及', '品牌被引用 8 次。',
         '这组回答提及品牌 8 次，其中 2 次附有官网链接。',
         'AI cited your brand eight times.', 'Eight answers mentioned the brand. Two linked to its website.'),
        ('给出下一步', '全方位赋能 GEO 增长。', '为常见问题补上简短答案，并链接原始资料。',
         'Supercharge your GEO growth.', 'Add a short answer to each common question and link to its source.'),
    )
    rows = ''.join(
        f'<article class="voice-example"><h4>{title}</h4><div><p><strong>避免</strong> {avoid}<br><span lang="en">{avoid_en}</span></p>'
        f'<p><strong>推荐</strong> {use}<br><span lang="en">{use_en}</span></p></div></article>'
        for title, avoid, use, avoid_en, use_en in examples
    )
    return (
        '<p>用明确的动作说明诊断、执行与复查，让读者知道下一步能做什么。</p>'
        '<dl><div><dt>说清任务</dt><dd>用具体对象和动作组织标题，避免只堆抽象形容词。</dd></div>'
        '<div><dt>分清依据</dt><dd>产品事实给出来源；提案、占位信息和示例数据明确标注。</dd></div>'
        '<div><dt>不过度承诺</dt><dd>不把诊断分数说成排名，不承诺固定时间获得引用。</dd></div></dl>'
        '<div class="subsection"><h3>正反例句</h3><div class="voice-examples">' + rows + '</div></div>'
        '<div class="subsection"><h3>术语表</h3><dl>' + terms + '</dl></div>'
        '<div class="subsection"><h3>中英文语气</h3><dl>'
        '<div><dt>中文</dt><dd>先说明结论或动作。用短句拆开条件、范围和下一步，首次使用 GEO 或 AEO 时给出中文释义。</dd></div>'
        '<div><dt>英文</dt><dd>用自然动词开头，使用主动语态和简短句子。首次提及术语时写全称，再用缩写。品牌名始终写作 aisee。</dd></div>'
        '<div><dt>中英共同规则</dt><dd>统一平台、样本、时间和数据口径。围绕当地读者重写句子，保留事实及行动建议。</dd></div>'
        '</dl></div>'
    )


def graphic_specimens(root, data):
    references = root/'sources/design-references/graphic-elements-20261125'
    specimens = (
        ('手绘涂鸦线', '沿角色动作或视线加一笔弧线、下划线或短线。线条保留轻微粗细变化，避开细字与标志安全区。',
         'scribble-lines.webp'),
        ('半调网点', '从画面边缘淡入，或落在色带转折处。保留留白，文字后方使用干净底面。',
         'halftone-dots.webp'),
        ('星芒', '用于强调一个发现、动作或重点。与角色视线一起引导焦点，密集装饰留给单独的主视觉。',
         'sparkles.webp'),
        ('倾斜大标题', '封面、海报或活动主视觉可以让单个展示标题顺着构图倾斜。正文、说明和数据保持水平。',
         'tilted-headline.png'),
        ('黄绿波浪色带', '用柠檬绿或黄色作为主色带，另一色引导方向或衔接画面。重叠区域保留清晰轮廓，文字放在纯色区。',
         'wave-bands.png'),
    )
    cards = []
    for title, copy, filename in specimens:
        path = references / filename
        with Image.open(path) as original:
            width, height = original.size
            if original.format == 'WEBP':
                artwork = path.read_bytes()
            else:
                # Keep the approved pixels and canvas, within the offline HTML limit.
                mode = 'RGBA' if 'A' in original.getbands() or 'transparency' in original.info else 'RGB'
                buffer = BytesIO()
                original.convert(mode).save(buffer, 'WEBP', lossless=True, exact=True, method=6,
                                            icc_profile=original.info.get('icc_profile'))
                artwork = buffer.getvalue()
        src = data(artwork, 'image/webp')
        variant = ' graphic-element-art-wide' if width > height else ''
        alt = 'BRAND GUIDELINES 第二行倾斜的大标题示例' if width > height else f'{title}的三种用法'
        cards.append(f'<figure><img class="graphic-element-art{variant}" src="{src}" '
                     f'width="{width}" height="{height}" loading="lazy" decoding="async" alt="{alt}">'
                     f'<figcaption><strong>{title}</strong><p>{copy}</p></figcaption></figure>')
    return '<div class="subsection"><h3>海报与 Banner 的图形元素</h3><div class="graphic-specimens">' + ''.join(cards) + '</div></div>'


def messaging_hierarchy():
    return (
        '<div class="subsection"><h3>标语与使用场景</h3><dl>'
        '<div><dt>主标语</dt><dd><strong lang="en">Good brands deserve to be seen.</strong><br>'
        '好品牌值得被看见。用于品牌封面、品牌介绍和长期对外传播。</dd></div>'
        '<div><dt>产品价值主张</dt><dd><strong lang="en">See how AI sees your brand. Know what to do next.</strong><br>'
        '看清 AI 如何呈现你的品牌，知道下一步该怎么做。用于产品首页、演示与功能介绍。</dd></div>'
        '<div><dt>受众传播语</dt><dd><strong lang="en">For the ones who make brands matter.</strong><br>'
        '面向用心创造、传播品牌的人。用于受众海报、社区活动和专题传播。</dd></div>'
        '</dl></div>'
    )
