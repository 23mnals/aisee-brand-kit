from pathlib import Path
import re
WORK = Path(__file__).resolve().parent
LEGACY_NAV_PATTERN = (r"const chapters=\$\$\('\.chapter'\),navLinks=\$\$\('\.nav-group a'\);"
                      r".*?window\.addEventListener\('resize',updateCurrent\);updateCurrent\(\);")
def apply_chapter_nav(page):
    script = (WORK / 'handbook_v52_chapter_nav.js').read_text()
    result, count = re.subn(LEGACY_NAV_PATTERN, lambda _: script, page, count=1, flags=re.S)
    if count != 1:
        raise ValueError('Expected the original chapter scroll observer')
    return result
