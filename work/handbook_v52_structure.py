"""Brand-handbook reading structure approved on 2026-11-25 (structure preview V1, items 1-4).

The handbook is for external marketing first and internal reading second, so it now:
  - shows a "品牌一瞥" interlude of real applications after Chapter 03,
  - leads Chapter 09 with characters in use and folds the full 78-figure library,
  - folds Chapter 12's print and production parameters for designers and suppliers.
The chapter intro moving under each headline is handled in handbook_v52.css.
"""

GLIMPSE_TITLE = '先看看 aisee 落地的样子。'
GLIMPSE_NOTE = '以下均为已上线或已打样的应用，规则从下一章开始。'
GLIMPSE_MORE = '看全部应用 · 第 11 章'
LIBRARY_TITLE = '浏览全部人物'
LIBRARY_NOTE = '全部颜色家族与现行形象，可按颜色筛选'
PRODUCTION_LEAD = '交给设计师或供应商制作时再展开。原件 ZIP 内已附印刷模板，对外阅读可以跳过。'
PRODUCTION_TITLE = '印刷与制作参数'
PRODUCTION_NOTE = '数字版、印刷版与各类物料的尺寸和输出要求'

# Opens a folded section when a link or the address bar points inside it.
FOLD_SCRIPT = '''(() => {
  const reveal = () => {
    const id = decodeURIComponent(location.hash.slice(1));
    const target = id ? document.getElementById(id) : null;
    const fold = target?.closest('details.brand-fold');
    if (fold && !fold.open) { fold.open = true; requestAnimationFrame(() => target.scrollIntoView()); }
  };
  addEventListener('hashchange', reveal);
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    const target = link && document.getElementById(decodeURIComponent(link.hash.slice(1)));
    const fold = target?.closest('details.brand-fold');
    if (fold) fold.open = true;
  }, true);
  reveal();
})();'''


def fold(title, note, body):
    return (f'<details class="brand-fold"><summary><span>{title}<small>{note}</small></span></summary>'
            f'<div class="brand-fold-body">{body}</div></details>')


def brand_glimpse(tiles):
    figures = ''.join(f'<figure>{image}<figcaption>{label}</figcaption></figure>' for label, image in tiles)
    return ('<section class="brand-glimpse" aria-labelledby="brand-glimpse-heading">'
            '<span class="brand-glimpse-label">品牌一瞥</span>'
            f'<h2 id="brand-glimpse-heading">{GLIMPSE_TITLE}</h2><p>{GLIMPSE_NOTE}</p>'
            f'<div class="brand-glimpse-grid">{figures}</div>'
            f'<a class="brand-glimpse-more" href="#chapter-11">{GLIMPSE_MORE}<span aria-hidden="true">→</span></a>'
            '</section>')


def chapter_bounds(page, number):
    start = page.index(f'<section class="chapter" id="chapter-{number:02d}"')
    end = page.index('</section>', start) + len('</section>')
    return start, end


def apply_brand_structure(page, glimpse, crew_usage):
    # 1. "品牌一瞥" between Chapter 03 and Chapter 04.
    _, end = chapter_bounds(page, 3)
    page = page[:end] + glimpse + page[end:]

    # 2. Chapter 09: characters in use right after the overview, the library folded.
    start, end = chapter_bounds(page, 9)
    crew = page[start:end]
    assert crew.count(crew_usage) == 1
    crew = crew.replace(crew_usage, '', 1)
    library_start = crew.index('<div class="subsection" id="avatar-character-families">')
    library_end = crew.index('<div id="character-standards"', library_start)
    library = crew[library_start:library_end]
    crew = crew[:library_start] + crew_usage + fold(LIBRARY_TITLE, LIBRARY_NOTE, library) + crew[library_end:]
    page = page[:start] + crew + page[end:]

    # 3. Chapter 12: production parameters folded behind one line for external readers.
    start, end = chapter_bounds(page, 12)
    chapter = page[start:end]
    body_start = chapter.index('<div class="template-policies">')
    body_end = chapter.rindex('</div></section>')
    body = chapter[body_start:body_end]
    chapter = (chapter[:body_start] + f'<p class="brand-fold-lead">{PRODUCTION_LEAD}</p>'
               + fold(PRODUCTION_TITLE, PRODUCTION_NOTE, body) + chapter[body_end:])
    page = page[:start] + chapter + page[end:]
    return page.replace('</body>', f'<script id="brand-fold-script">{FOLD_SCRIPT}</script></body>', 1)
