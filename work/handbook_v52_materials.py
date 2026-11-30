"""Share brand character files, sticker derivatives and supplied mockups across the handbook."""
import html
import re

from handbook_v52_stickers import LOGO_ID, PROPS, SHEET_IDS, STICKER_SEQUENCE, build_stickers


BADGE_MOCKUPS = {
    'event-badge-front-back-mockup': (
        '胸牌正反面', 'stationery', '黑绿挂绳与透明卡套的正反面效果。背面二维码为样机示意。'),
    'event-badge-desktop-mockup': (
        '胸牌桌面近景', 'stationery', '展示柠檬绿胸牌、金属扣和黑绿织带。'),
    'event-badge-holder-lanyard-mockup': (
        '胸牌卡套与挂绳', 'stationery', '展示不同配色的胸牌、透明卡套及挂绳织纹。'),
    'event-badge-worn-layouts-mockup': (
        '胸牌佩戴与横竖版', 'stationery', '展示佩戴位置、横竖版及正反面布局。'),
}

PACKAGING_MOCKUPS = {
    'merch-packaging-seen-drawer': (
        'SEEN 抽屉礼盒', 'merch', '以放大的 SEEN 字样跨越盒套与内盒，展示 T 恤、马克杯和帆布袋的组合包装。'),
    'merch-packaging-see-foldout': (
        '小 see 折页包装', 'merch', '展开柠檬绿色折页，小 see 和波浪线串联 T 恤盒、马克杯盒及帆布袋腰封。'),
    'merch-packaging-eye-window': (
        '单眼开窗包装', 'merch', '用单眼形开窗和斜切盒面露出产品，搭配黄色或柠檬绿拉片。'),
    'merch-packaging-striped-drawer': (
        '黑白条纹抽屉礼盒', 'merch', '黑白竖纹覆盖盒套，拉开后露出柠檬绿内盒和 SEEN 单眼图形。'),
    'merch-packaging-see-seen-window': (
        'see / seen 开窗包装', 'merch', '眼形开窗露出产品，杯身印 see，帆布袋扣带印 seen。'),
    'merch-packaging-seen-flip-top': (
        'SEEN 翻盖礼盒', 'merch', '浅色盒套搭配柠檬绿内盒，马克杯盒内盖、T 恤与帆布袋展示 SEEN 字样。'),
}

MOCKUPS = {
    **PACKAGING_MOCKUPS,
    'tshirt-box-mockup': ('T 恤开窗包装盒', 'merch', 'T 恤正面印花与开窗包装的组合效果。'),
    'mug-box-mockup': ('马克杯与开窗礼盒', 'merch', '马克杯杯身印花与开窗礼盒的组合效果。'),
    'tote-band-mockup': ('帆布袋与包装腰封', 'merch', '帆布提袋印花及纸质包装腰封的组合效果。'),
    'sticker-notebook-bottle-mockup': ('贴纸应用 / 笔记本与水杯', 'stickers', '展示贴纸用于笔记本和随行水杯时的尺寸与位置。'),
    'sticker-laptop-mockup': ('贴纸应用 / 笔记本电脑', 'stickers', '展示贴纸在笔记本电脑掌托处的搭配。'),
    **BADGE_MOCKUPS,
    'event-roll-up': ('展会展架 / 效果图', 'stationery', '展示易拉宝装配后的外观。生产尺寸以供应商结构图为准。'),
}

STICKER_FILES = [*STICKER_SEQUENCE, *SHEET_IDS]
STICKER_MOCKUPS = [key for key, row in MOCKUPS.items() if row[1] == 'stickers']
BUSINESS_CARD_DESIGNS = {
    'business-card-front-bleed': ('business-card-front', '名片正面', '深色底上的 aisee 标志与网址。'),
    'business-card-back-bleed': ('business-card-back', '名片背面', '浅色纸纹上的联系人资料与小 see 图形。'),
}
OLD_MERCH = {
    'tote-print', 'tshirt-back-print', 'tshirt-chest-print', 'mug-wrap', 'merch-flat-overview',
    'packaging-label', 'notebook-cover-a5',
}


def register_materials(root, characters, files, meta, data):
    for asset_id, _, _ in BUSINESS_CARD_DESIGNS.values():
        png = (root/f'v5-2/assets/stationery/{asset_id}.png').read_bytes()
        files[asset_id] = {'png': data(png, 'image/png')}
    for asset_id, (label, category, description) in MOCKUPS.items():
        path = root/f'v5-2/assets/merch-mockups/{asset_id}.png'
        png = path.read_bytes()
        assert png[:8] == b'\x89PNG\r\n\x1a\n', path
        width, height = (int.from_bytes(png[start:start+4], 'big') for start in (16, 20))
        files[asset_id] = {'png': data(png, 'image/png')}
        meta[asset_id] = {'label': label, 'category': category, 'width': width, 'height': height,
                          'description': description}
    for asset_id, row in build_stickers(root, characters, files, data).items():
        meta[asset_id] = {'category': 'stickers', **row}


def materials_gallery(page, characters, meta, files):
    start = page.index('<section class="chapter" id="chapter-14">')
    end = page.index('</section>', start)
    section = page[start:end]
    legacy = re.compile(r'<article class="asset\b[^>]*>.*?</article>', re.S)

    def retain(match):
        card = match[0]
        category = re.search(r'data-category="([^"]+)"', card)[1]
        asset_id = re.search(r'data-id="([^"]+)"', card)[1]
        if asset_id in BUSINESS_CARD_DESIGNS:
            design_id, label, description = BUSINESS_CARD_DESIGNS[asset_id]
            return gallery_card(design_id, label, category, description, search='名片 原设计', original_design=True)
        if asset_id == 'event-badge':
            return ''.join(
                gallery_card(key, label, group, description, search='胸牌 挂绳 badge lanyard', mockup=True)
                for key, (label, group, description) in BADGE_MOCKUPS.items()
            )
        if category in ('mascot', 'proof', 'stickers') or asset_id in OLD_MERCH or asset_id == 'lanyard-repeat':
            return ''
        return card

    def gallery_card(asset_id, label, category, description, search='', character=None, colour=None,
                     mockup=False, original_design=False):
        escape = html.escape
        formats = ' '.join(sorted(files[asset_id]))
        source = (f'<a href="#character-{character}" data-current-character>查看品牌人物</a>'
                  if character else '')
        flags = (' data-application-mockup' if mockup else '') + (
            ' data-character-hover' if category == 'mascot' or character else '')
        if original_design:
            flags += ' data-original-design'
        if colour:
            flags += f' data-character-colour="{escape(colour)}"'
        loading = ' data-character-image="loading"' if category == 'mascot' else ''
        return (f'<article class="asset" data-id="{asset_id}" data-category="{category}"'
                f' data-asset-formats="{formats}" data-search="{escape(f"{asset_id} {label} {search}")}"{flags}>'
                f'<div class="thumb"{loading}><img data-asset-preview="{asset_id}" alt="{escape(label)}" '
                f'loading="lazy" decoding="async"></div><h3>{escape(label)}</h3>'
                f'<p>{escape(description)}</p><div class="actions">{source}</div></article>')

    cards = []
    gallery_ids = [
        LOGO_ID, *(key for key in STICKER_SEQUENCE if key != LOGO_ID),
        *STICKER_MOCKUPS, *SHEET_IDS,
        *(key for key in MOCKUPS if key not in STICKER_MOCKUPS and key not in BADGE_MOCKUPS),
    ]
    for asset_id in gallery_ids:
        row = meta[asset_id]
        character = row.get('character')
        mockup = asset_id in MOCKUPS
        if mockup:
            description = row['description'] + ' 提供 PNG 效果图。'
        elif character:
            name = row['label'].partition(' / ')[0]
            description = f'「{name}」人物贴纸，沿轮廓留白边。'
        elif asset_id in PROPS:
            description = row['use'] + '。可单独搭配人物或用于版面点缀。'
        elif asset_id == 'sticker-sheet-a5':
            description = '148 × 210 mm 组合预览，含人物、业务配饰和正式 Logo。'
        elif asset_id == 'sticker-sheet-cut-guide':
            description = '粉色线标示参考裁切范围。正式刀模按供应商工艺制作。'
        else:
            description = '使用正式 Logo 图形，可搭配人物或配饰贴纸。'
        cards.append(gallery_card(asset_id, row['label'], row['category'], description,
                          search=row.get('use', ''), character=character, mockup=mockup))
    for character in characters:
        asset_id, name, family, colour = (character[k] for k in ('id','name','family','colour'))
        cards.append(gallery_card(asset_id, f'{family} / {name}', 'mascot', f'{family}的「{name}」人物矢量图。',
                          search=f'{family}{name} {colour}', character=asset_id, colour=colour))
    section = legacy.sub(retain, section)
    target = section.index('</div><p id="empty"')
    section = section[:target] + ''.join(cards) + section[target:]
    return page[:start] + section + page[end:]
