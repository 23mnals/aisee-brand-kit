"""Build the six selected sprout-green motions from current handbook art."""
import re
from pathlib import Path
from xml.etree import ElementTree as ET

from build_crew_banner_motion_v6 import NS, by_id, child, namespace_ids, outline_after
from build_lime_character_motion_review import (
    group, handbook_registry, mark, prepare_motion_art, render_card,
    render_review_page, source_svg, split_arms, stroke_pair,
)
from handbook_v52_crew_banner import approved_crew_scene


def painter_parts(art):
    arm = by_id(art, 'arm-layer')
    mark(outline_after(arm, arm[0]), 'arm')
    pencil = by_id(art, 'pencil-layer')
    grip = by_id(art, 'grip-layer')
    mark(pencil, 'pencil')
    mark(by_id(grip, 'hand'), 'hand')
    group(art, [pencil, grip], 'held-pencil')
    paper = mark(child(art, 'g', opacity='0'), 'paper')
    art.remove(paper)
    art.insert(list(art).index(arm), paper)
    child(paper, 'path', d='M211 160 L249 153 Q251 174 260 189 L216 197 Q215 174 211 160Z',
          fill='#FFFCF0', stroke='#76785D', **{'stroke-width': '1.2', 'stroke-linejoin': 'round'})
    mark(child(paper, 'path', d='M230 163 L241 186 L217 172 L248 169 L224 189 L230 163',
               fill='none', stroke='#4B4243', opacity='0', pathLength='100',
               **{'stroke-width': '1.8', 'stroke-linecap': 'round', 'stroke-linejoin': 'round',
                  'stroke-dasharray': '100', 'stroke-dashoffset': '100'}), 'star-drawing')


def summer_parts(art):
    arm = next(node for node in art if node.get('d', '').startswith('M198 132 Q214'))
    hand = art.find(f'{{{NS}}}circle[@cx="211"]')
    mark(outline_after(art, arm), 'arm')
    hand_group = stroke_pair(art, hand, 'hand')
    rear = by_id(art, 'swim-ring-back')
    raft = list(art)[list(art).index(rear):list(art).index(hand_group) + 1]
    group(art, raft, 'raft')
    ripples = mark(child(art, 'g', fill='none', stroke='#4353FF', opacity='0'), 'ripples')
    for _ in range(2):
        child(ripples, 'ellipse', cx='231', cy='171', rx='1', ry='.3', **{'stroke-width': '1.5'})
    droplets = mark(child(art, 'g', fill='#A7CBF6', stroke='#4353FF', opacity='0'), 'droplets')
    for radius in ('1.55', '1.2', '1.05'):
        child(droplets, 'circle', r=radius, **{'stroke-width': '.8'})


def growth_parts(art):
    sprout = mark(by_id(art, 'sprout-layer'), 'sprout')
    stem = next(node for node in sprout if node.get('d', '').startswith('M139 64 V50'))
    stem.set('d', stem.get('d').replace('V50', 'L139 50'))
    split_arms(by_id(art, 'arms-layer'))
    hands = by_id(art, 'hands-layer')
    for side, hand in zip(('left', 'right'), hands.findall(f'{{{NS}}}circle')):
        stroke_pair(hands, hand, f'{side}-hand')
    body = by_id(art, 'body-layer')
    group(art, list(art)[list(art).index(body):list(art).index(hands) + 1], 'growth-body')
    breeze = mark(child(art, 'g', opacity='0', fill='none', stroke='#8B9E7C',
                        **{'stroke-width': '1.4', 'stroke-linecap': 'round'}), 'breeze')
    child(breeze, 'path', d='M62 39 Q78 43 92 35 M72 48 Q82 49 88 46')


def trophy_parts(art):
    mark(outline_after(art, by_id(art, 'trophy-arm')), 'arm')
    hand = stroke_pair(art, by_id(art, 'trophy-hand'), 'hand')
    held = group(art, [by_id(art, 'raised-trophy'), hand], 'held-trophy')
    mark(child(held, 'path', d='M238 38 Q239 46 246 48 Q239 49 237 57 Q236 50 229 48 Q236 46 238 38Z',
               fill='#FFFBE9', stroke='#D49439', opacity='0', **{'stroke-width': '1.1'}), 'glint')


def graduate_parts(art):
    cap = mark(by_id(art, 'graduate-cap'), 'cap')
    cord = [node for node in cap if node.get('d', '') == 'M140 47 L100 61 V86']
    outline = outline_after(cap, cord[0])
    for node in cord:
        node.set('d', 'M140 47 L100 61 L100 86')
    group(cap, [cord[0], outline, cord[1]], 'cord')
    knot = cap.find(f'{{{NS}}}circle[@cx="100"]')
    group(cap, list(cap)[list(cap).index(knot):], 'tassel')
    arm = by_id(art, 'arm-layer')
    mark(outline_after(arm, arm[0]), 'arm')
    stroke_pair(art, by_id(art, 'hand'), 'hand')


def coffee_parts(art):
    mark(outline_after(art, by_id(art, 'cup-arm')), 'arm')
    hand = stroke_pair(art, by_id(art, 'cup-hand'), 'hand')
    steam = mark(by_id(art, 'steam'), 'rest-steam')
    cup = group(art, [by_id(art, 'cup-handle'), by_id(art, 'cup-layer'), hand, steam], 'held-cup')
    trails = mark(child(cup, 'g', opacity='0', fill='none', stroke='#4A443F',
                        **{'stroke-width': '1.35', 'stroke-linecap': 'round'}), 'steam-trails')
    for _ in range(2):
        child(trails, 'path')
    mark(child(art, 'ellipse', rx='3.75', ry='4.05', fill='#111111', opacity='0'), 'blow-mouth')
    air = mark(child(art, 'g', opacity='0', fill='none', stroke='#717F61',
                     **{'stroke-width': '1.6', 'stroke-linecap': 'round'}), 'breath-lines')
    child(air, 'path', d='M181 125 Q189 123 199 120 M185 129 Q191 127 195 126')


CHARACTERS = (
    ('painter', '涂涂画画', '画一颗歪歪的小星，收笔再端详', painter_parts),
    ('summer', '夏日漂浮', '轻拍水面，眼珠追着水波走', summer_parts),
    ('growth', '小芽冒头', '叶子被风吹歪，双手捂头摇两下', growth_parts),
    ('trophy', '捧起奖杯', '往下托一下蓄力，再举高停一拍', trophy_parts),
    ('graduate', '小小毕业生', '点头把帽子点歪了，赶紧伸手扶正', graduate_parts),
    ('coffee', '暖暖一杯', '轻轻吹两下，热气跟着偏过去', coffee_parts),
)


def review_primitives(choreography):
    constants = ('clamp', 'mix', 'ease', 'format')
    functions = ('localEyeBox', 'sample', 'bendOutline', 'cubic', 'curveDirection',
                 'articulatedArm', 'transform', 'transformPoint', 'blinkAt', 'drawEye')
    snippets = [re.search(fr'^const {name} = .*?;$', choreography, re.M)[0] for name in constants]
    snippets += [re.search(fr'^function {name}\(.*?\n^}}', choreography, re.M | re.S)[0] for name in functions]
    return '\n\n'.join(snippets)


def build(root):
    registry = handbook_registry(root)
    _, choreography = approved_crew_scene(root)
    cards = []
    for pose, name, description, arrange in CHARACTERS:
        art = prepare_motion_art(source_svg(registry, f'avatar-sproutgreen-{pose}'), pose, closed_line=False)
        arrange(art)
        namespace_ids(art, f'sproutgreen-{pose}')
        cards.append(render_card(pose, name, description, ET.tostring(art, encoding='unicode')))
    code = (root / 'work/sproutgreen_character_motion_v52.js').read_text()
    page = render_review_page(root, '浅芽绿', '#D3F6A8', 'V3', cards, code, review_primitives(choreography))
    output = root / 'v5-2/review/预览/AISEE-sproutgreen-character-motion-review-v3.html'
    output.write_text(page, encoding='utf-8')
    print(output)


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[1])
