"""Embed the two language views in the same offline handbook."""
from pathlib import Path


WORK = Path(__file__).resolve().parent
LANGUAGE_CONTROL = '''<div class="book-language" role="group" aria-label="手册语言">
  <a class="book-language-current" lang="zh-CN" hreflang="zh-CN" data-book-language="zh-CN" aria-current="true" href="?lang=zh-CN">中文</a>
  <a lang="en" hreflang="en" data-book-language="en" href="?lang=en">English</a>
</div>'''


def apply_handbook_languages(page):
    if LANGUAGE_CONTROL not in page:
        raise ValueError('Expected the V5.2 cover language control')
    css = (WORK / 'handbook_v52_language.css').read_text()
    head = f'<style id="handbook-language-style">{css}</style>'
    head += '''<script>
if ((history.state?.bookLanguage ?? new URLSearchParams(location.search).get('lang')) === 'en') {
  document.documentElement.lang = 'en';
  document.documentElement.dataset.bookLocalizing = '';
}
</script>'''
    dictionary = (WORK / 'handbook_v52_english.json').read_text().strip()
    script = (WORK / 'handbook_v52_language.js').read_text().replace(
        '/* ENGLISH_COPY */ {}', dictionary.replace('</script', '<\\/script'), 1)
    page = page.replace('</head>', head + '</head>', 1)
    return page.replace('</body>', f'<script id="handbook-language-script">{script}</script></body>', 1)
