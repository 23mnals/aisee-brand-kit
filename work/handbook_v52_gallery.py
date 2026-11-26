"""Attach the approved V8 gallery to the current handbook's asset library."""
import base64
import json
import re
import struct


# These cards are composed for their tiles, independent of the original file dimensions.
FOUNDATION_RATIOS = {
    'brand-standard-logo': 1.72,
    'brand-standard-mark': .94,
    'brand-see-family': 1.24,
    'brand-colour-guide': 1.25,
    'brand-type-guide': 1.45,
    'brand-graphic-guide': 1.8,
}


CHARACTER_GALLERY_CSS = """
#chapter-14 .library-tools:not([data-character-tools]) .asset-colour-filter,
#chapter-14 .library-tools[data-character-tools] .asset-format-filter {
  display: none;
}
#chapter-14 .asset-filter-controls {
  min-width: 0;
}
#chapter-14 #asset-colour,
#chapter-14 #asset-colour-menu .aisee-dropdown__trigger {
  width: 100%;
  height: var(--asset-field-height);
  border-color: var(--portal-line);
  border-radius: 11px;
  padding-inline: 13px;
  background: var(--portal-surface);
  color: var(--portal-ink);
}
#chapter-14 #asset-colour-menu .aisee-dropdown__trigger:is(:hover, :focus-visible, [aria-expanded="true"]) {
  border-color: var(--portal-ink);
}
#chapter-14 #asset-colour-menu .aisee-dropdown__placeholder { color: var(--portal-ink); }
#chapter-14 .asset-colour-swatch {
  display: block;
  width: 12px;
  height: 12px;
  border: 1px solid #11111126;
  border-radius: 50%;
}
#chapter-14 .asset-result-tools {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}
#chapter-14 .asset-result-tools #count { margin: 0; }
#chapter-14 #asset-motion-toggle .aisee-toggle {
  position: relative;
  min-height: 36px;
  font-size: 13px;
  white-space: nowrap;
}
#chapter-14 .asset > .thumb { border-color: var(--line); }
#chapter-14 #asset-results[data-active-category="mascots"] .asset-list[data-masonry] {
  display: grid;
  grid-template-columns: repeat(var(--gallery-columns), minmax(0, 1fr));
}
@media (min-width: 1100px) {
  #chapter-14 #asset-results[data-active-category="mascots"] .asset-list[data-masonry] {
    --gallery-columns: 4;
  }
}
#chapter-14 #asset-results[data-active-category="mascots"] .asset-list[data-masonry] > .asset {
  position: relative;
  width: auto;
}
#chapter-14 #asset-results[data-active-category="mascots"] .asset-list[data-masonry] .thumb {
  aspect-ratio: 4 / 3;
}
#chapter-14:has(#asset-motion-toggle:not([hidden])) .asset > .asset-motion-play:not([hidden]),
#gallery-viewer .gallery-art > .asset-motion-play {
  position: absolute;
  inset: 8px 8px auto auto;
  z-index: 1;
  display: grid !important;
  place-items: center;
  width: 36px;
  height: 36px;
  padding: 0;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--white);
  color: var(--ink);
  -webkit-tap-highlight-color: transparent;
}
:is(#chapter-14, #gallery-viewer) .asset-motion-play:hover { border-color: var(--ink); }
:is(#chapter-14, #gallery-viewer) .asset-motion-play:active { background: var(--gallery-lime); }
:is(#chapter-14, #gallery-viewer) .asset-motion-play svg { width: 16px; height: 16px; }
:is(#chapter-14, #gallery-viewer) .asset-motion-art { display: block; width: 100%; height: 100%; pointer-events: none; }
:is(#chapter-14 [data-id="avatar-lime-headphones-review"], #gallery-viewer [data-gallery-id="avatar-lime-headphones-review"])
  .asset-motion-art [data-part="eye-closed"],
:is(#chapter-14 [data-id="avatar-lime-cape-review"], #gallery-viewer [data-gallery-id="avatar-lime-cape-review"])
  .asset-motion-art [data-actor="avatar-lime-cape-review"] [data-eye-closed] {
  stroke: none;
}
#chapter-14:has(#asset-motion-toggle:not([hidden]) input:checked) .asset[data-asset-motion] > .thumb > img {
  rotate: none;
  scale: none;
  transform: none !important;
}
#chapter-14 .thumb[data-motion-playing] > img,
#gallery-viewer .gallery-art[data-motion-playing] > img { display: none; }
#gallery-viewer .gallery-art[data-category="stickers"] {
  background: #E4E4E4;
}
"""


def image_ratio(source):
    if source.startswith('data:image/'):
        header = base64.b64decode(source.split(',', 1)[1][:2732])
        if header.startswith(b'\x89PNG\r\n\x1a\n') and len(header) >= 24:
            width, height = struct.unpack_from('>II', header, 16)
            if width and height:
                return width / height
        if source.startswith('data:image/svg+xml;'):
            svg = re.search(rb'<svg\b[^>]*>', header)
            box = re.search(rb"""viewBox=["']([^"']+)""", svg[0]) if svg else None
            if box:
                _, _, width, height = map(float, box[1].replace(b',', b' ').split())
                if width > 0 and height > 0:
                    return width / height
    return 4 / 3


def gallery_ratios(page, assets):
    start = page.index('<section class="chapter" id="chapter-14">')
    section = page[start:page.index('</section>', start)]
    ratios = {}
    for card in re.findall(r'<article class="asset\b[^>]*>.*?</article>', section, re.S):
        asset_id = re.search(r'data-id="([^"]+)"', card)[1]
        if asset_id in FOUNDATION_RATIOS:
            ratios[asset_id] = FOUNDATION_RATIOS[asset_id]
            continue
        image = re.search(r'<img\b[^>]*>', card)
        direct_src = re.search(r'\bsrc="([^"]+)"', image[0]) if image else None
        preview_id = re.search(r'data-asset-preview="([^"]+)"', image[0]) if image else None
        formats = assets.get(preview_id[1] if preview_id else asset_id, {})
        source = direct_src[1] if direct_src else formats.get('png') or formats.get('svg', '')
        # Keep extreme aspect ratios readable within the masonry grid.
        ratios[asset_id] = round(max(.8, min(2.8, image_ratio(source))), 4)
    return ratios


def gallery_components(root, page, assets):
    work = root / 'work'
    fonts = {}
    for name in ('Karla', 'Gotu'):
        for extension, filename, mime in (
            ('.woff2', f'{name}.woff2', 'font/woff2'),
            ('.txt', f'OFL-{name}.txt', 'text/plain'),
        ):
            content = (root / '产出/历史版本/V6/assets/fonts' / filename).read_bytes()
            fonts[name + extension] = f'data:{mime};base64,' + base64.b64encode(content).decode()

    css_layers = [(work / f'brand_gallery_preview_v{version}.css').read_text()
                  for version in (2, 3, 4, 5, 7, 8)]
    # V6 used the book's own surface. The cover TOC rule is owned by the handbook.
    css_layers[0] = css_layers[0].replace('--gallery-paper:#fff; ', '').replace(
        'background:var(--gallery-paper); ', '')
    css_layers[-1] = css_layers[-1].split('#top .contents h2 + a', 1)[0]
    css = f"""@font-face{{
      font-family:'Gallery Gotu';src:url({fonts['Gotu.woff2']}) format('woff2');font-display:swap;
    }}\n""" + '\n'.join([*css_layers, CHARACTER_GALLERY_CSS])

    viewer = (work / 'brand_gallery_preview_v2.js').read_text()
    description_start = viewer.index("    const oldDescription=")
    description_end = viewer.index("    const title=", description_start)
    viewer = (viewer[:description_start] +
              "    descriptions.set(card, paragraphs.join(' '));\n" +
              viewer[description_end:])
    viewer = viewer.replace("'../v6/assets/fonts/'+name+'.woff2'", "fontDownloads[name+'.woff2']")
    viewer = viewer.replace('  const chapter=', '  const fontDownloads=' + json.dumps(fonts) + ';\n  const chapter=', 1)
    viewer = viewer.replace(
        "reset.textContent='清除搜索与格式筛选'",
        "reset.textContent='清除搜索与筛选'",
        1,
    ).replace(
        "const format=chapter.querySelector('#category')",
        "const format=chapter.querySelector('.library-tools[data-character-tools]')"
        "?chapter.querySelector('#asset-colour'):chapter.querySelector('#category')",
        1,
    )
    viewer = viewer.replace("event.target.classList.contains('gallery-stage')",
                            "event.target.matches('.gallery-stage, .gallery-info')", 1)
    viewer = viewer.replace(
        "    if(card.dataset.id.startsWith('blog-'))return '已发布';",
        "    if(card.dataset.id.startsWith('blog-'))return '已发布';\n"
        "    if(card.dataset.id.startsWith('x-post-'))return '历史样稿';",
        1,
    ).replace(
        "    if(['stationery','presentation','merch','proof'].includes(card.dataset.category))",
        "    if(card.hasAttribute('data-original-design'))return '原设计';\n"
        "    if(card.hasAttribute('data-application-mockup'))return '效果图';\n"
        "    if(['stationery','presentation','merch','proof'].includes(card.dataset.category))",
        1,
    )
    guide_start = viewer.index("    viewer.querySelector('.gallery-use').textContent")
    guide_end = viewer.index("    const index=sequence.indexOf(card)", guide_start)
    viewer = (viewer[:guide_start] + viewer[guide_end:]).replace('<p class="gallery-use"></p>', '')
    # Only the isolated review starts at Chapter 14.
    viewer = viewer[:viewer.index('  // Open on the review surface;')] + '})();\n'

    shared_motion = (work / 'brand_gallery_preview_v7_motion.js').read_text()
    opening = (work / 'brand_gallery_preview_v8_motion.js').read_text().rstrip()
    motion = (shared_motion[:shared_motion.index('  function open(card, button) {')] +
              opening + '\n\n' + shared_motion[shared_motion.index('  async function close() {'):])
    start = viewer.index('  function open(card,button){')
    end = viewer.index('  for(const card of cards){const button=', start)
    viewer = viewer[:start] + motion.rstrip() + '\n' + viewer[end:]

    ratios = json.dumps(gallery_ratios(page, assets), ensure_ascii=False)
    masonry = (work / 'brand_gallery_preview_v3.js').read_text().replace(
        '/* CARD_ASPECT_RATIOS */ {}', ratios)
    masonry = masonry.replace(
        "  grid.dataset.masonry = '';",
        "  const results = grid.closest('#asset-results');\n  grid.dataset.masonry = '';",
        1,
    ).replace(
        '    const style = getComputedStyle(grid);',
        '    if (results.dataset.activeCategory === "mascots") {\n'
        '      grid.style.removeProperty("height");\n'
        '      return;\n'
        '    }\n'
        '    const style = getComputedStyle(grid);',
        1,
    )
    return css, viewer + '\n' + masonry


def apply_gallery(page, css, script):
    page = page.replace('</head>', f'<style id="handbook-gallery-style">{css}</style></head>', 1)
    return page.replace('</body>', f'<script id="handbook-gallery-script">{script}</script></body>', 1)
