"""Build an offline review of the first six lime character motions."""
import base64
import gzip
import json
import re
from copy import deepcopy
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

from build_crew_banner_motion_v6 import NS, by_id, child, group_range, namespace_ids, outline_after
from handbook_v52_crew_banner import approved_crew_scene


CHARACTERS = (
    ('standard', '标准形象', '探高后双手叉腰，停一下'),
    ('wave', '招招手', '同一高度轻轻左右挥手'),
    ('star', '抱颗星星', '举到眼旁，亮一下，再抱回'),
    ('headphones', '戴上耳机', '左右各晃一拍，中间留半拍'),
    ('cape', '小小超人', 'V6 披风和挥手'),
    ('box', '惊喜开箱', '先露半只眼，探出时纸盖轻颤'),
)
PLAY = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5.5 19 12 9 18.5Z" fill="currentColor"/></svg>'
EXPAND = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M14 5h5v5m0-5-6 6M10 19H5v-5m0 5 6-6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def mark(node, part):
    node.set('data-part', part)
    return node


def group(parent, nodes, part):
    return mark(group_range(parent, nodes, 'data-part'), part)


def stroke_pair(parent, original, part):
    return group(parent, [original, outline_after(parent, original)], part)


def split_arms(arm):
    outline = outline_after(arm, arm[0])
    sides = re.findall(r'M[^M]+', outline.get('d'))
    if len(sides) != 2:
        raise ValueError('Expected two arm outlines')
    position = list(arm).index(outline)
    for index, (side, path) in enumerate(zip(('left', 'right'), sides)):
        item = mark(deepcopy(outline), f'{side}-arm')
        item.set('d', path)
        arm.insert(position + index, item)
    arm.remove(outline)


def eye_parts(art, pose, *, closed_line, pupil_id=None):
    eye = by_id(art, 'eye-layer')
    eye.set('data-eye-layer', '')
    eye.find(f'.//{{{NS}}}mask/{{{NS}}}g/{{{NS}}}path').set('data-eye-white', '')
    pupil = pupil_id or ('Background_45' if pose == 'standard' else f'{pose}-pupil')
    mark(by_id(eye, pupil), 'pupil')
    defs = art.find(f'{{{NS}}}defs')
    clip = child(defs, 'clipPath', id='eye-lid')
    mark(child(clip, 'path', d='M0 0H280V211H0Z'), 'eyelid')
    mover = group(art, [eye], 'eye')
    mover.remove(eye)
    child(mover, 'g', **{'clip-path': 'url(#eye-lid)'}).append(eye)
    mark(child(mover, 'path', opacity='0', fill='none', stroke='#111111' if closed_line else 'none',
               **{'stroke-width': '2.65', 'stroke-linecap': 'round'}), 'eye-closed')


def prepare_motion_art(raw, pose, *, closed_line, pupil_id=None):
    art = ET.fromstring(raw)
    for tag in ('title', 'desc'):
        node = art.find(f'{{{NS}}}{tag}')
        if node is not None:
            art.remove(node)
    art.set('aria-hidden', 'true')
    art.set('focusable', 'false')
    art.set('class', 'artwork')
    mark(by_id(art, 'body-layer'), 'body')
    eye_parts(art, pose, closed_line=closed_line, pupil_id=pupil_id)
    return art


def arrange_new_pose(raw, pose):
    art = prepare_motion_art(raw, pose, closed_line=pose not in ('standard', 'wave'))

    if pose == 'standard':
        arms = by_id(art, 'arm-layer')
        split_arms(arms)
        for side, hand in zip(('left', 'right'), arms.findall(f'{{{NS}}}circle')):
            stroke_pair(arms, hand, f'{side}-hand')
    elif pose == 'wave':
        arm = by_id(art, 'arm-layer')
        mark(outline_after(arm, by_id(arm, 'waving-arm')), 'arm')
        stroke_pair(arm, by_id(arm, 'waving-hand'), 'hand')
        mark(by_id(art, 'gesture-layer'), 'marks')
    elif pose == 'star':
        prop = by_id(art, 'prop-layer')
        hands = by_id(art, 'hands-layer')
        group(art, [prop, hands], 'held-star')
        split_arms(by_id(art, 'arm-layer'))
        shine = mark(child(art, 'g', opacity='0', fill='#FFE253', stroke='#111111',
                           **{'stroke-width': '1.6', 'stroke-linejoin': 'round'}), 'shine')
        child(shine, 'path', d='M227 77 Q227 84 234 84 Q227 84 227 91 Q227 84 220 84 Q227 84 227 77Z')
        child(shine, 'path', d='M245 100 Q245 104 249 104 Q245 104 245 108 Q245 104 241 104 Q245 104 245 100Z')
    elif pose == 'headphones':
        stroke_pair(art, by_id(art, 'headband'), 'headband')
        cups = mark(by_id(art, 'earcups'), 'earcups')
        mark(outline_after(art, list(art)[list(art).index(cups) + 1]), 'arm')
        stroke_pair(art, by_id(art, 'hand'), 'hand')
        mark(by_id(art, 'music-note'), 'note')
    elif pose == 'box':
        arms = by_id(art, 'arm-layer')
        split_arms(arms)
        # Below the opening the character is inside the carton.
        defs = art.find(f'{{{NS}}}defs')
        clip = child(defs, 'clipPath', id='box-opening')
        child(clip, 'path', d='M0 0H280V141H208V176H73V141H0Z')
        eye = art.find(f'{{{NS}}}g[@data-part="eye"]')
        peek = group_range(art, [by_id(art, 'body-layer'), eye, arms], 'clip-path')
        peek.set('clip-path', 'url(#box-opening)')
        box = by_id(art, 'box-layer')
        left, right = box[2], box[4]
        stroke_pair(box, left, 'left-flap')
        stroke_pair(box, right, 'right-flap')
        mark(by_id(art, 'surprise-layer'), 'marks')

    namespace_ids(art, f'lime-{pose}')
    return ET.tostring(art, encoding='unicode')


def crew_actor_svg(source, actor_id):
    art = ET.fromstring(source)
    keep = {f'{{{NS}}}defs', f'{{{NS}}}g'}
    for node in list(art):
        if node.tag not in keep:
            art.remove(node)
    art.attrib.clear()
    art.attrib.update({'class': 'artwork', 'aria-hidden': 'true', 'focusable': 'false',
                       'width': '280', 'height': '211', 'viewBox': '0 0 280 211'})
    for node in art.findall(f'{{{NS}}}g'):
        node.attrib.pop('transform', None)
        if node.get('data-actor') != actor_id:
            node.set('visibility', 'hidden')
    return ET.tostring(art, encoding='unicode')


def source_svg(registry, asset_id):
    data = registry[asset_id]['svg']
    if data.startswith('gzip:'):
        return gzip.decompress(base64.b64decode(data[5:]))
    return base64.b64decode(data.split(',', 1)[1])


def render_card(key, label, description, artwork):
    return f'''<article class="motion-card" data-pose="{key}" data-name="{label}">
      <button class="stage" type="button" aria-label="播放{label}" data-play>
        {artwork}
        <span class="stage-play" aria-hidden="true">{PLAY}</span>
      </button>
      <div class="card-info"><div><h2>{label}</h2><p>{escape(description)}</p></div>
        <button class="icon-button" type="button" aria-label="放大{label}" title="放大{label}" data-expand>{EXPAND}</button>
      </div>
    </article>'''


def render_review_page(root, family, colour, version, cards, code, approved_motion, *, template=None):
    work = root / 'work'
    fonts = root / '产出/历史版本/V6/assets/fonts'
    karla = base64.b64encode((fonts / 'Karla.woff2').read_bytes()).decode()
    cjk = base64.b64encode((root / 'v5-2/NotoSansSC-subset.woff2').read_bytes()).decode()
    if template is None:
        template = (work / 'lime_character_motion_review.html.in').read_text()
    page = template.replace('%%FAMILY%%', family).replace('%%COLOUR%%', colour).replace('%%VERSION%%', version)
    page = page.replace('%%KARLA%%', karla).replace('%%CJK%%', cjk)
    page = page.replace('%%PLAY_ICON%%', PLAY).replace('%%CARDS%%', '\n'.join(cards))
    script = code.replace('/* APPROVED_V6_MOTION */', approved_motion, 1)
    if '  /* POSE_HELPERS */\n' in script:
        helpers = (work / 'character_motion_pose_helpers.js').read_text()
        script = script.replace('  /* POSE_HELPERS */\n', helpers, 1)
    for section in ('rig', 'player'):
        shared = (work / f'character_motion_review_{section}.js').read_text()
        script = script.replace(f'  /* REVIEW_{section.upper()} */\n', shared, 1)
    return page.replace('%%SCRIPT%%', script)


def handbook_registry(root):
    handbook = (root / 'v5-2/AISEE-brand-handbook.html').read_text()
    registry, _ = json.JSONDecoder().raw_decode(handbook.split('const files=', 1)[1])
    return registry


def build(root):
    output = root / 'v5-2/review/预览/AISEE-lime-character-motion-review-v4.html'
    registry = handbook_registry(root)
    approved_svg, approved_motion = approved_crew_scene(root)
    cards = []
    for key, label, description in CHARACTERS:
        asset_id = f'avatar-lime-{key}-review'
        artwork = (crew_actor_svg(approved_svg, asset_id) if key == 'cape'
                   else arrange_new_pose(source_svg(registry, asset_id), key))
        cards.append(render_card(key, label, description, artwork))
    code = (root / 'work/lime_character_motion_v52.js').read_text()
    page = render_review_page(root, '柠檬绿', '#C9FE12', 'V4', cards, code, approved_motion)
    output.write_text(page, encoding='utf-8')
    print(output)


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[1])
