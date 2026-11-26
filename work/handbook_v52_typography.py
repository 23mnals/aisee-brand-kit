"""Apply the live handbook's type roles to inherited content and gallery copy."""
from pathlib import Path
import json


TYPE_GUIDANCE = '官网标题用 Gotu，官网正文及产品界面用 Karla，中文用 Noto Sans SC。'


TYPE_ROLES = (
    ('<div><dt>拉丁字母</dt><dd>Karla，沿用现有设计系统。</dd></div>',
     '<div><dt>官网标题</dt><dd>Gotu，用于官网的标题和展示文字。</dd></div>'
     '<div><dt>产品界面与正文</dt><dd>Karla，用于产品界面的标题、正文与控件，以及官网正文。</dd></div>'),
    ('Noto Sans SC，沿用本项目已确认配套。', 'Noto Sans SC，承接标题和正文中的中文字形。'),
    ('拉丁字母沿用 Karla，中文采用 Noto Sans SC，避免在每张物料里更换字性。', TYPE_GUIDANCE),
    ('手册排版使用 Karla 与 Noto Sans SC。', TYPE_GUIDANCE),
    ('Karla 用于拉丁文字与数字；Gotu 以柔和的曲线呈现展示文字。中文使用 Noto Sans SC，保留一致的字重层级。',
     TYPE_GUIDANCE),
    ('<p><strong>Karla</strong>：拉丁文字、数字与界面正文。<br><strong>Noto Sans SC</strong>：中文正文与标题；保留中英文一致的字重层级。</p>'
     '<p class="foundation-note">当前手册沿用已确认的这组字体。Gotu 保留为历史资源，未作为现行规范使用。</p>',
     f'<p>{TYPE_GUIDANCE}</p>'
     '<p class="foundation-note">字体文件与 OFL 授权说明均来自项目现有资源，请按各字体许可证使用。</p>'),
)
COPY_STACKS = (
    'h1, h2, h3, h4, h5, h6 { font-family: Gotu, "Noto Sans SC", sans-serif; }\n'
    'body { font-family: Karla, "Noto Sans SC", sans-serif; }'
)


def apply_handbook_typography(page):
    for previous, updated in TYPE_ROLES:
        if previous not in page:
            raise ValueError(f'Expected handbook typography source: {previous[:60]}')
        page = page.replace(previous, updated, 1)
    page = page.replace(
        '''"font-family: Karla, 'Gallery Gotu', 'Noto Sans SC', sans-serif;"''',
        json.dumps(COPY_STACKS), 1,
    )
    # Reuse the gallery's existing embedded font binary under its actual name.
    page = page.replace("'Gallery Gotu'", "Gotu")
    css = Path(__file__).with_suffix('.css').read_text()
    return page.replace('</head>', f'<style id="handbook-typography-style">{css}</style></head>', 1)
