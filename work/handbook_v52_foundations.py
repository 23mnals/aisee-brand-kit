"""Put usable brand essentials ahead of historical application specimens."""
import html
import hashlib
import json
import re
import subprocess

from handbook_v52_colours import GALLERY_COLOURS


def apply_foundations(page, root, files, data):
    ds = root.parent / 'aisee design systerm'
    logo = (ds/'assets/aisee-logo-wordmark.svg').read_text()
    # Crop the official composition's viewport; keep every original path intact.
    mark = re.sub(r'<svg\b[^>]*>', '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="320" viewBox="0 16 30 32" fill="none">', logo, count=1)
    logo_png = subprocess.check_output(['node',str(root/'work/render_brand_logo_png.cjs')],input=logo.encode())
    files['brand-standard-logo'] = {'svg': data(logo), 'png': data(logo_png,'image/png')}
    files['brand-standard-mark'] = {'svg': data(mark), 'png': data((ds/'assets/aisee-logo-mark.png').read_bytes(),'image/png')}
    asset_root=root/'v5-2/assets/brand-foundations'
    asset_root.mkdir(exist_ok=True)
    exports={
        'standard-logo.svg':(logo.encode(),ds/'assets/aisee-logo-wordmark.svg','original'),
        'standard-logo.png':(logo_png,ds/'assets/aisee-logo-wordmark.svg','rendered directly from official SVG at 12x, 1704 x 768'),
        'standalone-mark.svg':(mark.encode(),ds/'assets/aisee-logo-wordmark.svg','official paths retained; viewport crop only'),
        'standalone-mark.png':((ds/'assets/aisee-logo-mark.png').read_bytes(),ds/'assets/aisee-logo-mark.png','original'),
    }
    manifest=[]
    for name,(content,source,method) in exports.items():
        (asset_root/name).write_bytes(content)
        manifest.append({'file':name,'source':str(source),'method':method,'sha256':hashlib.sha256(content).hexdigest()})
    (asset_root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    palette = json.loads((root/'v5-2/assets/avatar-palette/palette.json').read_text())['bodyColours']
    avatars = ''.join(f'<img src="{data((root/"v5-2/assets/avatar-palette"/e["preview"]).read_bytes(),"image/png")}" width="48" height="48" alt="{e["name"]}头像" loading="lazy">' for e in [palette[i] for i in [0,5,8,11,13,14]])

    def image(asset, alt):
        vector = ' data-vector-preview' if asset in ('brand-standard-logo','brand-standard-mark','pattern-tile') else ''
        return f'<img data-asset-preview="{asset}"{vector} alt="{alt}" loading="lazy">'

    def card(cid, name, search, art, copy, actions, formats='', extra=''):
        return (f'<article class="asset foundation-asset" data-id="{cid}" data-category="brand" '
                f'data-asset-formats="{formats}" data-search="{html.escape(search)}" {extra}>'
                f'<div class="thumb foundation-preview">{art}</div><h3>{name}</h3>{copy}'
                f'<div class="foundation-actions">{actions}</div></article>')

    standard = card('brand-standard-logo','标准 Logo','标准 Logo aisee 主标识 官方 母版',
        image('brand-standard-logo','AIsee 官方标准组合 Logo'),
        '<p>用于完整品牌署名。保持绿色图形、字标、比例与留白；字标使用原始路径，不重新打字拼接。</p>',
        '<button data-download="brand-standard-logo" data-format="svg">SVG</button><button data-download="brand-standard-logo" data-format="png">PNG</button><a href="#chapter-05">标志使用规范</a>', 'svg png')
    icon = card('brand-standard-mark','独立图标','独立图标 Logo icon 单眼 绿色',
        image('brand-standard-mark','AIsee 独立图标'),
        '<p>用于头像、站点图标与空间受限的品牌识别。保留单眼图形、原有配色与比例。</p>',
        '<button data-download="brand-standard-mark" data-format="svg">SVG</button><button data-download="brand-standard-mark" data-format="png">PNG</button>', 'svg png', 'data-mark-asset')
    family = card('brand-see-family','小 see 标准形象与家族','小 see 标准形象 角色 家族 头像 13 家族 21 头像色 吉祥物',
        '<div class="foundation-family-preview">'+image('avatar-lime-standard-review','柠檬绿小 see 基础形象审阅稿')+'<div class="foundation-avatar-grid">'+avatars+'</div></div>',
        '<p>13 个颜色家族，78 个现行形象。人体比例统一，可按需要搭配表情、动作与道具。</p>',
        '<a href="#avatar-character-families">查看同色人物与头像</a>'
        '<a href="#avatar-palette">查看第 09 章人物配色</a><a href="#character-standards">角色使用规范</a>')
    swatches = ''.join(
        f'<span style="--paint:{value}" aria-label="{name} {value}"></span>'
        for name, _, value, _ in GALLERY_COLOURS
    )
    copy_buttons = ''.join(
        f'<button type="button" data-copy="{value}" aria-label="复制{name}色值 {value}">{value}</button>'
        for name, _, value, _ in GALLERY_COLOURS
    )
    colour = card('brand-colour-guide','品牌色彩','品牌色彩 色值 HEX RGB 柠檬绿 黄色 配色 Brand Colors Character Palette',
        '<div class="foundation-colours">'+swatches+'</div>',
        '<p>品牌主绿 #CFFF29，主黄 #FFE253。品牌搭配见第 06 章，人物色板见第 09 章。</p>',
        copy_buttons+'<a href="#brand-colors">查看第 06 章品牌色</a><a href="#avatar-palette">查看第 09 章人物配色</a>')
    typography = card('brand-type-guide','双字体规范','字体 Karla Noto Sans SC 中文 英文 字重 排版 typography',
        '<div class="foundation-type"><strong>Karla</strong><span>清楚表达，轻松阅读。</span></div>',
        '<p><strong>Karla</strong>：拉丁文字、数字与界面正文。<br><strong>Noto Sans SC</strong>：中文正文与标题；保留中英文一致的字重层级。</p>'
        '<p class="foundation-note">当前手册沿用已确认的这组字体。Gotu 保留为历史资源，未作为现行规范使用。</p>',
        '<button type="button" data-copy="font-family: Karla, &apos;Noto Sans SC&apos;, sans-serif;">复制字体 CSS</button><a href="#chapter-07">字体与排版用法</a>')
    graphics = card('brand-graphic-guide','图形语言','图形语言 标志 重复图案 循环单元 留白',
        image('pattern-tile','官方 Logo 与品牌双色组成的图形单元'),
        '<p>以完整 Logo、品牌双色和留白构成单元。重复图案作为应用扩展，标准 Logo 与角色身份优先展示。</p>',
        '<a href="#chapter-08">查看图形语言规范</a><details><summary>取用现有图案</summary>'
        '<button data-download="pattern-logo" data-format="svg">重复图案 SVG</button>'
        '<button data-download="pattern-tile" data-format="svg">循环单元 SVG</button></details>', 'svg')
    variants = ''.join(
        card(asset, name, name+' aisee Logo SVG',
             f'<div class="logo-rule-art {tone}">'+image(asset, name)+'</div>',
             f'<p>{use}</p>', f'<button data-download="{asset}" data-format="svg">SVG</button>', 'svg')
        for asset, name, tone, use in (
            ('brand-logo-mono', '黑色单色标志', 'light', '黑白印刷或单色工艺使用墨黑版。'),
            ('brand-logo-reverse', '白色反白标志', 'dark', '深色背景或暗色照片上使用反白版。'),
        )
    )
    cards = ''.join([standard, variants, icon, family, colour, typography, graphics])
    old = re.compile(r'<article class="asset"[^>]*data-category="brand"[^>]*>.*?</article>', re.S)
    replaced = False
    def replace(match):
        nonlocal replaced
        if replaced:
            return ''
        replaced = True
        return cards
    page, count = old.subn(replace,page)
    assert count == 5, count
    return page


COPY_SCRIPT = r'''
const copyNotice=document.querySelector('#copy-status');
let copyNoticeTimeout;
document.addEventListener('click',async event=>{
  const button=event.target.closest('[data-copy]');
  if(!button)return;
  const value=button.dataset.copy;
  try {
    if(navigator.clipboard?.writeText) await navigator.clipboard.writeText(value);
    else {
      const field=document.createElement('textarea');field.value=value;
      field.style.cssText='position:fixed;opacity:0;pointer-events:none';document.body.append(field);field.select();
      const copied=document.execCommand('copy');field.remove();button.focus();if(!copied)throw new Error('copy');
    }
    copyNotice.textContent='已复制 '+value;
    clearTimeout(copyNoticeTimeout);copyNoticeTimeout=setTimeout(()=>{copyNotice.textContent='';},4000);
  }catch(error){copyNotice.textContent='复制未完成，请选取色值或字体名称手动复制。';}
});
'''
