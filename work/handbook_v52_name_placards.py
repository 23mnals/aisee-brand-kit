"""Render the approved see / seen artwork and motion for the handbook and review."""
from functools import lru_cache
import json
from pathlib import Path
import xml.etree.ElementTree as ET


WORK = Path(__file__).resolve().parent
NAME_PLACARD_DEFINITIONS = (
    ('see', '看见 AI 眼中的品牌。AI 怎么提到你、怎么描述你。'),
    ('seen', '让品牌被看见。在 AI 给出的答案里出现，并被准确推荐。'),
)
# 2026-11-25 user approved layout C: each card leads with the term and its meaning.
NAME_PLACARD_MEANINGS = {'see': '看见', 'seen': '被看见'}
# 2026-11-25 user approved split motion preview V1: see looks around, seen lifts the tag
# and faces the viewer; different motions in one row play as a relay.
NAME_PLACARD_SCENE_MOTIONS = {'see': 'look', 'seen': 'spotlight'}
NAME_PLACARD_PLAY = '''<button type="button" class="name-placard-replay" data-placard-replay aria-label="播放小 see 吊牌动效">
  <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.5 12.5 8 5 12.5Z" fill="currentColor"/></svg>
  <span>播放</span>
</button>'''


@lru_cache(maxsize=1)
def placard_drawing(root):
    art = ET.parse(root / 'v5-2/assets/character-vectors/A01-hello.svg')
    body = art.find('.//s:g[@id="body-layer"]/s:path', {'s': 'http://www.w3.org/2000/svg'})
    return (WORK / 'name_placard_art.svg.in').read_text().replace('@BODY@', body.attrib['d'])


def render_placard(root, term, scene_id, motion=None):
    motion = motion or NAME_PLACARD_SCENE_MOTIONS[term]
    return (placard_drawing(root).replace('<svg ', f'<svg data-motion="{motion}" ', 1)
            .replace('@ID@', scene_id).replace('@RAYS@', term).replace('@TERM@', term))


def placard_bundle(keys=()):
    keys = tuple(dict.fromkeys((*keys, *NAME_PLACARD_SCENE_MOTIONS.values())))
    css = (WORK / 'name_placard_art.css').read_text()
    timelines = json.loads((WORK / 'name_placard_motions.json').read_text())
    script = (WORK / 'handbook_v52_name_placards.js').read_text().replace(
        '/* NAME_PLACARD_MOTIONS */ {}',
        json.dumps({key: timelines[key] for key in keys}, separators=(',', ':')),
    )
    return css, script
