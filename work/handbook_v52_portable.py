"""Keep the handbook offline and put original artwork in its companion ZIP."""
import base64
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import gzip
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image


WORK = Path(__file__).parent
PACK_NAME = 'aisee-brand-originals.zip'
SHARE_NAME = 'aisee-v5.2-share.zip'
ORIGINALS_LABEL = '下载全部原件（ZIP）'
ORIGINALS_HELP = '下载全部原件（ZIP）。如果只需要其中一个文件，下载后在这里选择该 ZIP，就能单独取出。'
ORIGINALS_SHARE_NOTE = '分享时，请将本手册 HTML 与原件 ZIP 放在同一个文件夹。'
ORIGINALS_COPY = ORIGINALS_LABEL + ORIGINALS_HELP + ORIGINALS_SHARE_NOTE + '下载素材原件 选择与这份手册配套的原图 ZIP'
# 2026-11-25 user relaxed 15 MB to 18 MB: base64 email encoding (~1.37x) stays under 25 MB attachments.
MAX_HTML_BYTES = 18_000_000
PNG_URL = re.compile(r'data:image/png;base64,[A-Za-z0-9+/=]+')
SVG_URL = re.compile(r'data:image/svg\+xml;base64,[A-Za-z0-9+/=]+')
FONT_URL = re.compile(rb'data:font/[a-z\d-]+;base64,[A-Za-z0-9+/=]{10000,}')
BRAND_NAME = re.compile(r'(?<![A-Za-z0-9_./-])(?:AIsee|Aisee|AISEE)(?![A-Za-z0-9_/-])')
BUSINESS_CARD_PRINT_TEMPLATES = {'business-card-front-bleed', 'business-card-back-bleed'}


def brand_name(text):
    return BRAND_NAME.sub('aisee', text)


def make_url(mime, raw):
    return f'data:{mime};base64,' + base64.b64encode(raw).decode()


def source_bytes(url):
    return base64.b64decode(url.split(',', 1)[1])


def write_originals(path, originals):
    offsets = {}
    checksum = sha256()
    with ZipFile(path, 'w') as archive:
        for filename, raw in sorted(originals.items()):
            # Write stored entries so a browser can read one file from the
            # user's ZIP without decompressing the whole package into memory.
            archive.writestr(filename, raw)
            entry = archive.getinfo(filename)
            offset = entry.header_offset + len(entry.FileHeader())
            offsets[filename] = [offset, len(raw)]
            checksum.update(filename.encode())
            checksum.update(raw)
        signature = 'aisee-v52-' + checksum.hexdigest()
        archive.comment = signature.encode()
    return {'bytes': path.stat().st_size, 'signature': signature, 'entries': offsets}


def portable_handbook(page, files, output, original_overrides):
    @lru_cache(maxsize=None)
    def webp(url, max_side=1000, quality=81):
        with Image.open(BytesIO(source_bytes(url))) as source:
            mode = 'RGBA' if 'A' in source.getbands() or 'transparency' in source.info else 'RGB'
            image = source.convert(mode)
            if max_side is not None:
                image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            buffer = BytesIO()
            image.save(buffer, 'WEBP', quality=quality, method=4,
                       icc_profile=source.info.get('icc_profile'))
        return make_url('image/webp', buffer.getvalue())

    # The cover fills the largest surface on a high-density display.
    cover_sources = {files[asset_id]['png'] for asset_id in (
        'brand-guidelines-cover', 'brand-guidelines-cover-en',
    )}
    cover_previews = {source: webp(source, max_side=None, quality=98) for source in cover_sources}

    svg_originals = {}

    def compact_svg(url):
        raw = source_bytes(url)
        if b'data:image/png' not in raw and not re.search(rb'(?:AIsee|Aisee|AISEE)', raw):
            return url
        text = brand_name(raw.decode())
        text = PNG_URL.sub(lambda match: webp(match[0]), text)
        return make_url('image/svg+xml', text.encode())

    shared_fonts = {}

    def share_font(match):
        url = match[0]
        index = shared_fonts.setdefault(url, len(shared_fonts))
        return f'{{aisee-font-{index}}}'.encode()

    originals = {}
    for asset_id, formats in files.items():
        for file_format, source in formats.items():
            filename = f'{asset_id}.{file_format}'
            if file_format == 'png':
                originals[filename] = source_bytes(original_overrides.get(asset_id, source))
                if asset_id in ('business-card-front', 'business-card-back'):
                    size, quality = 1600, 86
                elif asset_id == 'event-roll-up':
                    # Fit the tall preview within the offline handbook's 15 MB budget.
                    size, quality = 740, 75
                elif asset_id.startswith('deck-'):
                    size, quality = 1600, 86
                elif asset_id in (
                    'merch-packaging-striped-drawer', 'merch-packaging-see-seen-window',
                    'merch-packaging-seen-flip-top',
                ):
                    # Fit the additional previews within the offline HTML budget.
                    size, quality = 1150, 82
                elif asset_id.startswith('merch-packaging-'):
                    size, quality = 1250, 85
                elif asset_id.startswith('x-header-'):
                    size, quality = 2100, 84
                elif asset_id.startswith(('brand-', 'blog-', 'x-post-', 'event-badge-')):
                    size, quality = 1800, 82
                else:
                    size, quality = 900, 80
                formats[file_format] = cover_previews.get(source) or webp(source, size, quality)
            elif file_format == 'svg':
                preview = compact_svg(source)
                if preview != source or asset_id in BUSINESS_CARD_PRINT_TEMPLATES:
                    svg_originals[filename] = source_bytes(source)
                if len(preview) > 5_000:
                    compressed = gzip.compress(FONT_URL.sub(share_font, source_bytes(preview)), mtime=0)
                    preview = 'gzip:' + base64.b64encode(compressed).decode()
                formats[file_format] = preview

    page = PNG_URL.sub(lambda match: cover_previews.get(match[0]) or webp(match[0]), page)
    page = SVG_URL.sub(lambda match: compact_svg(match[0]), page)

    originals.update(svg_originals)
    pack = write_originals(output / PACK_NAME, originals)
    script = (WORK/'handbook_v52_originals.js').read_text()
    script = script.replace('/* ORIGINALS_INDEX */ {}', json.dumps(pack, separators=(',', ':')))
    dialog = f'''<dialog id="originals-dialog" class="aisee-dialog aisee-dialog--standard" aria-labelledby="originals-title">
    <div class="aisee-dialog__main">
      <form class="aisee-dialog__header" method="dialog">
        <h2 id="originals-title" class="aisee-dialog__title">下载素材原件</h2>
        <button class="aisee-dialog__close" aria-label="关闭" autofocus type="submit">×</button>
      </form>
      <div class="aisee-dialog__content">
        <p>{ORIGINALS_HELP}</p>
        <p><a class="text-button" href="{PACK_NAME}" download>{ORIGINALS_LABEL}</a></p>
        <label>选择原图 ZIP <input type="file" accept=".zip,application/zip"></label>
        <p role="status" id="originals-status"></p>
      </div>
    </div></dialog>'''
    trigger = '<p id="download-status" role="status"></p>'
    assert page.count(trigger) == 1
    page = page.replace(trigger, f'<div class="originals-download"><a class="text-button" href="{PACK_NAME}" download>'
                        f'{ORIGINALS_LABEL}</a><p>{ORIGINALS_SHARE_NOTE}</p></div>' + trigger)
    script_start = "document.addEventListener('click',async event=>{const button=event.target.closest('[data-download]')"
    assert page.count(script_start) == 1
    page = page.replace(script_start, script + '\n' + script_start, 1)
    original_blob = 'const blob=await(await fetch(source)).blob();'
    assert page.count(original_blob) == 1
    page = page.replace(original_blob, 'const name=button.dataset.download+"."+button.dataset.format;'
                        'const blob=await artworkBlob(name,source);if(!blob)return;', 1)
    page = page.replace('</body>', dialog + '</body>', 1)
    vendor = WORK/'vendor'
    inflate = (vendor/'pako-inflate.js').read_text()
    license = (vendor/'pako-LICENSE.txt').read_text()
    fonts = json.dumps([url.decode() for url in shared_fonts], separators=(',', ':'))
    registry = 'const files=' + json.dumps(files, ensure_ascii=False, separators=(',', ':')) + ';'
    hydrate = r'''
{
  const decoder = new TextDecoder('utf-8', {ignoreBOM: true});
  for (const asset of Object.values(files)) {
    if (!asset.svg?.startsWith('gzip:')) continue;
    const bytes = Uint8Array.from(atob(asset.svg.slice(5)), char => char.charCodeAt(0));
    const xml = decoder.decode(pako.inflate(bytes));
    const svg = xml.replace(/\{aisee-font-(\d+)\}/g, (_, index) => sharedSvgFonts[index]);
    asset.svg = URL.createObjectURL(new Blob([svg], {type: 'image/svg+xml'}));
  }
}
'''
    page = page.replace('const files={};', f'/* pako 1.0.11\n{license}*/\n{inflate}\nconst sharedSvgFonts={fonts};\n{registry}{hydrate}', 1)
    encoded = page.encode()
    if len(encoded) >= MAX_HTML_BYTES:
        raise ValueError(f'Handbook is {len(encoded):,} bytes and exceeds the {MAX_HTML_BYTES / 1e6:g} MB limit')
    handbook = output / 'AISEE-brand-handbook.html'
    handbook.write_bytes(encoded)
    with ZipFile(output / SHARE_NAME, 'w') as share:
        share.write(handbook, arcname=handbook.name, compress_type=ZIP_DEFLATED)
        share.write(output / PACK_NAME, arcname=PACK_NAME)
    print(f'HTML {len(encoded):,} bytes. ZIP {pack["bytes"]:,} bytes, {len(originals)} originals.')
    return page
