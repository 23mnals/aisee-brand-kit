"""Render the handbook's approved brand color groups and copy controls."""

# Names and values are from the reviewed design-system palette.
PRIMARY = (
    ('柠檬绿', 'Lime Bright', '#CFFF29', '用于品牌主视觉、社媒图与演示封面。'),
    ('黄色', 'Yellow', '#FFE253', '用于品牌主视觉、海报与宣传物料。'),
)
CORE = (
    ('黑色', 'Black', '#111111', ''),
    ('白色', 'White', '#FFFFFF', ''),
)
EXTENDED = (
    ('浅黄', 'Yellow Light', '#FFF2B3', ''),
    ('淡黄', 'Yellow Pale', '#FFFADD', ''),
    ('奶油白', 'Cream', '#F7F6E9', ''),
    ('绿色', 'Green', '#A5D500', ''),
    ('深绿', 'Green Dark', '#92BC01', ''),
    ('橙红', 'Orange Red', '#EC5212', ''),
)
COPY_ICON = (
    '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true">'
    '<rect x="5.5" y="5.5" width="8" height="8" rx="1.4"/>'
    '<path d="M10.5 5.5V4a1.5 1.5 0 0 0-1.5-1.5H4A1.5 1.5 0 0 0 2.5 4v5A1.5 1.5 0 0 0 4 10.5h1.5"/></svg>'
)


def copy_button(name, value, icon=''):
    return (f'<button type="button" class="swatch-copy" data-copy="{value}" aria-label="复制{name}色值 {value}">'
            f'<code>{value}</code>{icon}</button>')


def swatch_group(kind, title, colors, note=''):
    cards = []
    for name, source_name, value, description in colors:
        # Chinese uses the color's name, with the design-system name below it.
        # In English the design-system name is the single visible label.
        description = f'<p>{description}</p>' if description else ''
        cards.append(
            f'<li class="brand-swatch"><div class="brand-swatch-paint" style="--paint:{value}" aria-hidden="true"></div>'
            f'<div class="brand-swatch-body"><strong class="brand-swatch-local-name">{name}</strong>'
            f'<span lang="en" class="brand-swatch-source-name">{source_name}</span>'
            f'{copy_button(name, value, COPY_ICON)}{description}</div></li>'
        )
    note = f'<p>{note}</p>' if note else ''
    return (f'<div class="brand-colour-group"><h4>{title}</h4>{note}'
            f'<ul class="brand-swatch-list {kind}">{"".join(cards)}</ul></div>')


def contrast(first, second):
    def luminance(hex_colour):
        srgb = [int(hex_colour[i:i+2], 16) / 255 for i in (1, 3, 5)]
        channels = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb]
        return sum(channel * weight for channel, weight in zip(channels, (.2126, .7152, .0722)))

    a, b = sorted((luminance(first), luminance(second)))
    return (b + .05) / (a + .05)


def colour_usage():
    ink, white = CORE[0][2], CORE[1][2]
    lime, yellow = (colour[2] for colour in PRIMARY)
    pairs = (
        ('黑字／白底', ink, white), ('黑字／柠檬绿底', ink, lime), ('黑字／黄底', ink, yellow),
        ('白字／黑底', white, ink), ('白字／柠檬绿底', white, lime),
        ('白字／黄底', white, yellow), ('黄字／柠檬绿底', yellow, lime),
    )
    examples = ''.join(
        f'<li data-contrast="{contrast(fg, bg):.5f}">'
        f'<span class="colour-sample" style="--example-bg:{bg};--example-fg:{fg}" aria-hidden="true">Aa</span>'
        f'<span>{label}</span><code>{contrast(fg, bg):.2f}:1</code>'
        f'<strong>{"可用" if contrast(fg, bg) >= 4.5 else "禁用"}</strong></li>'
        for label, fg, bg in pairs
    )
    return (
        '<div class="brand-colour-group colour-usage"><h4>用色比例</h4>'
        '<p>品牌主视觉以面积估算，建议从 60／30／10 起步。正文与长篇物料可扩大白色留白。</p>'
        '<div class="colour-proportion" aria-hidden="true"><i></i><i></i><i></i></div>'
        '<dl><div><dt>60% 基础色</dt><dd>以白色承托内容，墨黑用于文字和结构。</dd></div>'
        '<div><dt>30% 主色</dt><dd>柠檬绿或黄色择一主导。双色同用时，以约 2:1 的面积拉开主次。</dd></div>'
        '<div><dt>10% 点缀色</dt><dd>用于高亮、网点、线条或插画细节。按画面需要取用另一主色或一款扩展色。</dd></div></dl>'
        '<h4>文字搭配与对比度</h4><p>普通文字至少 4.5:1，大字至少 3:1。柠檬绿或黄色底面统一用墨黑字。双色可用于相邻色块，文字另加深色承托。</p>'
        '<ul class="colour-pair-list">' + examples + '</ul>'
        '<p><a href="https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html">WCAG 2.2 文字对比度</a></p></div>'
    )


def brand_colours():
    return (
        '<div id="brand-colors" class="brand-colours" tabindex="-1"><h3>品牌色值</h3>' +
        swatch_group('primary', '品牌主色', PRIMARY, '主绿与主黄各使用一个固定色值。') +
        swatch_group('core', '基础色', CORE, '用于文字、底色与留白。') +
        swatch_group('extended', '设计系统扩展色', EXTENDED, '用于辅助或点缀。橙红 #EC5212 也可用于对应的人物家族。') +
        colour_usage() +
        '<a class="colour-chapter-link" href="#avatar-palette">'
        '<span><strong>前往第 09 章查看人物配色</strong><small>21 组头像来源色 · 13 组已有人物</small></span>'
        '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2.5 8h10m-4-4 4 4-4 4"/></svg></a></div>'
    )


GALLERY_COLOURS = PRIMARY + CORE[:1] + EXTENDED[1:2] + CORE[1:]
