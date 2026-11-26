"""Embed the approved character composition and timing in chapter 09."""
from base64 import b64encode
from gzip import compress
from hashlib import sha256
import json
import re

from handbook_v52_lime_motion import approved_lime_clips
from handbook_v52_limegreen_motion import approved_limegreen_clips
from handbook_v52_sproutgreen_motion import approved_sproutgreen_clips
from handbook_v52_freshgreen_motion import approved_freshgreen_clips
from handbook_v52_deepleaf_motion import approved_deepleaf_clips
from handbook_v52_paleyellow_motion import approved_paleyellow_clips
from handbook_v52_brightyellow_motion import approved_brightyellow_clips
from handbook_v52_palecyan_motion import approved_palecyan_clips
from handbook_v52_paleblue_motion import approved_paleblue_clips
from handbook_v52_mistgrey_motion import approved_mistgrey_clips
from handbook_v52_brightblue_motion import approved_brightblue_clips
from handbook_v52_hotpink_motion import approved_hotpink_clips
from handbook_v52_hotpink_fan_dance_motion import approved_hotpink_fan_dance_clips
from handbook_v52_truered_motion import approved_truered_clips


APPROVED_V6_SHA = '40e1d3adb8cd16e420ac72ad82b04d03d196f7de7035112954e813027c1c57cb'


def approved_crew_scene(root):
    preview = root / 'v5-2/review/预览/AISEE-five-character-motion-v6.html'
    raw = preview.read_bytes()
    if sha256(raw).hexdigest() != APPROVED_V6_SHA:
        raise ValueError('The approved V6 preview has changed')
    page = raw.decode('utf-8')
    artwork = re.search(r'<figure>(<svg\b.*?</svg>)</figure>', page, re.S)[1]
    script = re.search(r'<script>\s*(.*?)</script>', page, re.S)[1]
    motion_start = script.index('const select = name =>')
    motion_end = script.index('\nlet time = 0;', motion_start)
    choreography = script[motion_start:motion_end].replace(
        "const reduction = matchMedia('(prefers-reduced-motion: reduce)');\n", '', 1)
    return artwork, choreography


def approved_crew_banner(root):
    artwork, choreography = approved_crew_scene(root)

    targets = ''.join(
        f'<button type="button" aria-label="重播{name}动作"></button>'
        for name in ('拿放大镜', '小小超人', '放风筝', '盖个章', '系个蝴蝶结')
    )
    figure = (
        '<figure class="chapter-poster" data-crew-motion>'
        f'<div class="crew-banner-art cover-art">{artwork}'
        f'<div class="crew-replay-targets" hidden>{targets}</div></div>'
        '</figure>'
    )
    controller = (root / 'work/handbook_v52_crew_banner.js').read_text()
    if controller.count('/* APPROVED_V6_MOTION */') != 1:
        raise ValueError('Expected one V6 motion insertion point')
    bundled = controller.replace('/* APPROVED_V6_MOTION */', choreography)
    gallery_motion = (root / 'work/handbook_v52_asset_motion.js').read_text()
    lime_motion, lime_clips = approved_lime_clips(root)
    limegreen_motion, limegreen_clips = approved_limegreen_clips(root)
    sproutgreen_motion, sproutgreen_clips = approved_sproutgreen_clips(root)
    freshgreen_motion, freshgreen_clips = approved_freshgreen_clips(root)
    deepleaf_motion, deepleaf_clips = approved_deepleaf_clips(root)
    paleyellow_motion, paleyellow_clips = approved_paleyellow_clips(root)
    brightyellow_motion, brightyellow_clips = approved_brightyellow_clips(root)
    palecyan_motion, palecyan_clips = approved_palecyan_clips(root)
    paleblue_motion, paleblue_clips = approved_paleblue_clips(root)
    mistgrey_motion, mistgrey_clips = approved_mistgrey_clips(root)
    brightblue_motion, brightblue_clips = approved_brightblue_clips(root)
    hotpink_motion, hotpink_clips = approved_hotpink_clips(root)
    fan_dance_motion, fan_dance_clips = approved_hotpink_fan_dance_clips(root)
    truered_motion, truered_clips = approved_truered_clips(root)
    character_motion = '\n'.join((lime_motion, limegreen_motion, sproutgreen_motion, freshgreen_motion,
                                   deepleaf_motion, paleyellow_motion, brightyellow_motion,
                                   palecyan_motion, paleblue_motion, mistgrey_motion, brightblue_motion,
                                   hotpink_motion, fan_dance_motion, truered_motion))
    character_clips = (lime_clips | limegreen_clips | sproutgreen_clips | freshgreen_clips
                       | deepleaf_clips | paleyellow_clips | brightyellow_clips | palecyan_clips
                       | paleblue_clips | mistgrey_clips | brightblue_clips | hotpink_clips | fan_dance_clips | truered_clips)
    bundled = bundled.replace('/* APPROVED_CHARACTER_MOTION */', packed_character_motion(character_motion, lime_motion), 1)
    clip_json = json.dumps(character_clips, ensure_ascii=False, separators=(',', ':')).encode()
    clip_bundle = b64encode(compress(clip_json, mtime=0)).decode('ascii')
    gallery_motion = gallery_motion.replace("/* APPROVED_CHARACTER_CLIPS */ ''", json.dumps(clip_bundle), 1)
    bundled = bundled.replace('/* GALLERY_MOTION */', gallery_motion, 1)
    return figure, bundled


def packed_character_motion(code, lime_code):
    """Ship the reviewed character actions gzip-compressed; a direct eval keeps them in scope."""
    # The lime actions are declared at the top of the bundle; every other family is a factory.
    lime = {a or b for a, b in re.findall(r'^  (?:function (\w+)|const (\w+))', lime_code, re.M)}
    names = sorted(lime | set(re.findall(r'^function (create\w+Actions)\(', code, re.M)))
    source = f'(() => {{\n{code}\nreturn {{ {", ".join(names)} }};\n}})()'
    packed = b64encode(compress(source.encode(), mtime=0)).decode('ascii')
    return (f'const {{ {", ".join(names)} }} = eval(new TextDecoder(\'utf-8\').decode('
            f'pako.inflate(Uint8Array.from(atob({json.dumps(packed)}), c => c.charCodeAt(0)))));')
