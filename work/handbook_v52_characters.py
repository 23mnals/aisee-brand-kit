"""Display characters without prescribing product roles or use scenarios."""
import html
import json
import re


def open_character_gallery(page, root, crew_banner):
    catalog = {c['id']: c for c in json.loads((root/'产出/历史版本/V5/characters-catalog.json').read_text())}
    start = page.index('<section class="chapter" id="chapter-09">')
    end = page.index('<section class="chapter" id="chapter-10">', start)
    crew = page[start:end]
    crew = crew.replace('THE SEE CREW 用姿态、道具和视线表达 AIsee 的工作场景。',
                        'THE SEE CREW 用不同的姿态、道具和视线，表达丰富的情绪与想法。')
    overview_start = crew.index('<div id="character-setting"')
    overview_end = crew.index('<div class="subsection" id="character-download">', overview_start)
    crew = crew[:overview_start] + (
        '<div id="character-setting" class="crew-overview"><div class="crew-overview-heading">'
        '<h3>现行人物系统</h3><p>按颜色组织小 see 家族。用表情、动作和配饰适配不同场景。</p>'
        '</div>' + crew_banner + '</div>') + crew[overview_end:]
    crew = crew.replace('按场景选角色。标有「矢量审阅 SVG」的卡片使用矢量预览。',
                        '浏览全部角色，按名称、动作、道具或编号查找。')
    crew = re.sub(r'<div class="segmented" role="group" aria-label="按业务场景筛选">.*?</div>', '', crew, flags=re.S)
    crew = crew.replace('搜索名称、场景或编号', '搜索名称、动作或编号')
    crew = crew.replace('没有找到角色。试试「诊断」「发布」或 B23。', '没有找到角色。试试「阅读」「铅笔」或 B23。')
    crew = crew.replace('优先选择能表达当前任务的角色。', '根据画面内容与情绪自由选择角色，不限定对应功能或使用场景。')

    def update_card(match):
        card = match[0]
        card = re.sub(r' data-group="[^"]*"', '', card)
        card = re.sub(r'<p class="crew-scene">.*?</p>', '', card, flags=re.S)
        cid = re.search(r'data-download="([AB]\d{2}-[\w-]+)-v51"', card)
        if cid:
            c = catalog[cid[1]]
            query = ' '.join((c['id'], c['title'], c['appearance'], c['expression_action']))
            card = re.sub(r' data-query="[^"]*"', lambda _: ' data-query="'+html.escape(query)+'"', card, count=1)
            card = re.sub(r'<p class="character-setting">.*?</p>', lambda _: '<p class="character-setting">'+html.escape(c['expression_action'])+'</p>', card, count=1, flags=re.S)
            card = re.sub(r'<div class="character-downloads">.*?</div>', '', card, count=1, flags=re.S)
        return card

    crew = re.sub(r'<article class="character"[^>]*>.*?</article>', update_card, crew, flags=re.S)
    page = page[:start]+crew+page[end:]
    page = page.replace("const characterCards=$$('.character'),pageSize=6;let characterGroup='全部角色',characterPage=0,matched=[];",
                        "const characterCards=$$('.character'),pageSize=12;let characterPage=0,matched=[];")
    page = re.sub(r"matched=characterCards\.filter\(card=>.*?card\.dataset\.query\.toLowerCase\(\)\.includes\(query\)\);",
                  'matched=characterCards.filter(card=>card.dataset.query.toLowerCase().includes(query));', page, count=1)
    page = re.sub(r"\$\$\('\[data-character-group\]'\)\.forEach\(button=>.*?filterCharacters\(\);\}\)\);", '', page, count=1)
    page = re.sub(r"document\.querySelectorAll\('\[data-crew-role\]'\)\.forEach\(button => \{.*?\n\}\);", '', page, count=1, flags=re.S)
    page = page.replace("document.querySelector('[data-character-group=\"头图人物\"]').click();", 'filterCharacters();')
    assert 'data-character-group=' not in page
    assert 'data-crew-role=' not in page
    return page
