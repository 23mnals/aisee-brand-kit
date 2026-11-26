"""Build the pale-blue motion review from the current handbook SVGs."""
from copy import deepcopy
from pathlib import Path
from xml.etree import ElementTree as ET

from build_crew_banner_motion_v6 import NS, by_id, child, namespace_ids
from build_lime_character_motion_review import (
    crew_actor_svg, group, handbook_registry, mark, render_card, render_review_page,
    source_svg, stroke_pair,
)
from build_paleyellow_character_motion_review import arm_spine, path_at
from handbook_v52_crew_banner import approved_crew_scene


def arms(art):
    for side in ('near', 'far'):
        arm_spine(art, by_id(art, f'{side}-arm'), f'{side}-arm')


def hand(art, side):
    return stroke_pair(art, by_id(art, f'{side}-hand'), f'{side}-hand')


def prepare(raw):
    art = ET.fromstring(raw)
    art.remove(art.find(f'{{{NS}}}title'))
    art.attrib.update({'class': 'artwork', 'aria-hidden': 'true', 'focusable': 'false'})
    body = mark(by_id(art, 'body-layer'), 'body')
    mark(body[0], 'silhouette')
    mark(by_id(art, 'eye-opening')[0], 'eye-mask')
    eye = by_id(art, 'eye-layer')
    mark(eye[0][0], 'eye-white')
    mark(by_id(art, 'pupil'), 'pupil')
    group(art, [eye], 'eye')
    arms(art)
    return art


def paint_parts(art):
    body = by_id(art, 'body-layer')
    defs = art.find(f'{{{NS}}}defs')
    clip = child(defs, 'clipPath', id='paint-body-turn')
    mark(child(clip, 'path', d=body[0].get('d')), 'paint-body-mask')
    mark(child(body, 'path', d='M139 62 C184 68 190 134 180 176 H212 V61Z',
               fill='#659ADD', opacity='0', **{'clip-path': 'url(#paint-body-turn)'}), 'turn-shade')
    palette = by_id(art, 'palette')
    underside = deepcopy(palette[0])
    underside.attrib.update({'fill': '#C27F43', 'transform': 'translate(0 3)', 'opacity': '0'})
    palette.insert(0, mark(underside, 'palette-edge'))
    group(art, [palette, hand(art, 'far')], 'held-palette')
    pen = mark(by_id(art, 'brush'), 'paint-pen')
    group(art, [pen, hand(art, 'near')], 'held-brush')
    easel = by_id(art, 'easel')
    arc = mark(path_at(easel, 'M228 128'), 'paint-arc')
    finish = deepcopy(arc)
    finish.attrib.update({'d': 'M229 133 C226.4 131.5 226.1 128.7 228 128', 'opacity': '0'})
    easel.insert(list(easel).index(arc) + 1, mark(finish, 'paint-close'))
    mark(child(palette, 'ellipse', cx='68', cy='145', rx='4.5', ry='3.5',
               fill='#FFAA89', stroke='none', opacity='0'), 'wet-ink')


def bird_parts(art):
    group(art, [by_id(art, 'seed-pouch'), hand(art, 'far')], 'held-pouch')
    hand(art, 'near')
    bird = mark(by_id(art, 'bird'), 'bird')
    feet = stroke_pair(bird, path_at(bird, 'M77 137'), 'rest-feet')
    stroke_pair(bird, path_at(bird, 'M56 120'), 'tail')
    stroke_pair(bird, path_at(bird, 'M58 125'), 'wing')
    torso = group(bird, [node for node in bird if node is not feet], 'bird-torso')
    legs = mark(child(bird, 'path', fill='none', stroke='#111111', opacity='0',
                      **{'stroke-width': '1.65', 'stroke-linecap': 'round'}), 'bird-legs')
    bird.remove(legs)
    bird.insert(list(bird).index(torso), legs)
    stroke_pair(art, path_at(art, 'M54 102'), 'bird-marks')
    mark(child(art, 'ellipse', cx='0', cy='0', rx='2.7', ry='1.8', fill='#F6B76C',
               stroke='#8B5334', **{'stroke-width': '1'}, opacity='0'), 'seed')
    crumbs = mark(child(art, 'g', fill='#FFDD06', opacity='0'), 'crumbs')
    child(crumbs, 'circle', cx='-3', cy='-1', r='1.25')
    child(crumbs, 'circle', cx='2', cy='-2.5', r='1.1')


def ski_parts(art):
    hand(art, 'far')
    near_hand = hand(art, 'near')
    poles = mark(by_id(art, 'ski-poles'), 'rest-poles')
    for side, shaft, handle in (
        ('far', 'M82 125 L53 173 M47 171 L57 174', 'M77 133 L85 121'),
        ('near', 'M202 136 L173 184 M168 181 L178 185', 'M197 144 L205 132'),
    ):
        pole = mark(child(art, 'g', fill='none', stroke='#111111', opacity='0',
                          **{'stroke-width': '2.2', 'stroke-linecap': 'round'}), f'{side}-pole')
        child(pole, 'path', d=shaft)
        child(pole, 'path', d=handle, stroke='#4353FF', **{'stroke-width': '5'})
        if side == 'far':
            art.remove(pole)
            art.insert(list(art).index(poles), pole)
    art.remove(near_hand)
    art.append(near_hand)
    mark(by_id(art, 'knit-hat'), 'hat')
    hat = by_id(art, 'knit-hat')
    pom = hat.find(f'{{{NS}}}circle')
    stroke_pair(hat, pom, 'pom')
    motion = stroke_pair(art, path_at(art, 'M43 153'), 'speed')
    nodes = [node for node in list(art)[1:] if node is not motion]
    group(art, nodes, 'skier')
    for part, count, fill in (('powder-back', 7, '#FCFCFF'), ('powder-front', 8, '#FDFDFF')):
        cloud = mark(child(art, 'g', fill=fill, stroke='#A7CBF6', opacity='0',
                           **{'stroke-width': '1.05'}), part)
        if part == 'powder-back':
            art.remove(cloud)
            art.insert(1, cloud)
        for index in range(count):
            child(cloud, 'ellipse', rx=str(2.5 + index % 3 * 1.85),
                  ry=str(1.75 + index % 3 * 1.2), opacity='0')


def row_parts(art):
    boat = by_id(art, 'rowboat')
    mark(boat, 'boat')
    mark(path_at(boat, 'M56 188'), 'waterline')
    group(art, [by_id(art, 'paddle'), hand(art, 'near'), hand(art, 'far')], 'held-paddle')
    wake = mark(child(art, 'g', fill='none', stroke='#6394D7', opacity='0',
                      **{'stroke-width': '1.45', 'stroke-linecap': 'round'}), 'wake')
    child(wake, 'path', d='M-11 1 Q-3 -4 7 0 T24 0')
    child(wake, 'path', d='M-4 5 Q6 2 13 5 T30 5', opacity='.55')
    splash = mark(child(wake, 'g', opacity='0', stroke='#9ABBEA'), 'splash')
    child(splash, 'path', d='M-2-1 Q-3-8-8-10 M2-2 Q7-9 12-10 M-12 3 Q-6 0 3 3 T16 4')
    drops = mark(child(art, 'g', fill='#8BBAEF', opacity='0'), 'drops')
    for _ in range(3):
        child(drops, 'ellipse', rx='1.85', ry='2.35', opacity='0')


def lantern_parts(art):
    hand(art, 'far')
    lamp = by_id(art, 'lantern')
    mark(path_at(lamp, 'M183 138 H204 L209'), 'glass')
    mark(path_at(lamp, 'M188 139'), 'glass-stripes')
    halo = mark(child(lamp, 'ellipse', cx='193.5', cy='150', rx='28', ry='23',
                     fill='#FFDD06', opacity='0', stroke='none'), 'glow')
    lamp.remove(halo)
    lamp.insert(0, halo)
    group(art, [lamp, hand(art, 'near')], 'held-lamp')
    stroke_pair(art, path_at(art, 'M216 130'), 'lamp-rays')
    ticks = mark(child(art, 'g', fill='none', stroke='#B56569', opacity='0',
                       **{'stroke-width': '1.5', 'stroke-linecap': 'round'}), 'tap')
    child(ticks, 'path', d='M-8 3 l-4 2 M-6 7 l-2 4 M5 7 l3 4')


CHARACTERS = (
    ('stamp', '盖个章', '沿用 Banner V6，压下时印出爱心', None),
    ('paint', '画一笔', '背对观众蘸墨，回身画一圈', paint_parts),
    ('bird', '喂小鸟', '递一粒种子，小鸟轻啄两下，尾巴一翘', bird_parts),
    ('ski', '滑雪出发', '左右依次点杖，板尾带起两小束雪', ski_parts),
    ('row', '划小船', '桨叶斜着入水，划完一桨看小船往前滑', row_parts),
    ('lantern', '提盏灯', '灯暗了，凑近敲两下，灯亮回来', lantern_parts),
)


def build(root):
    registry = handbook_registry(root)
    approved_art, choreography = approved_crew_scene(root)
    cards = []
    for pose, label, description, arrange in CHARACTERS:
        asset_id = f'avatar-paleblue-{pose}'
        if arrange is None:
            artwork = crew_actor_svg(approved_art, asset_id)
        else:
            art = prepare(source_svg(registry, asset_id))
            arrange(art)
            namespace_ids(art, f'paleblue-{pose}')
            artwork = ET.tostring(art, encoding='unicode')
        cards.append(render_card(pose, label, description, artwork))
    code = (root / 'work/paleblue_character_motion_v52.js').read_text()
    page = render_review_page(root, '浅蓝', '#A7CBF6', 'V2', cards, code, choreography)
    output = root / 'v5-2/review/预览/AISEE-paleblue-character-motion-review-v2.html'
    output.write_text(page, encoding='utf-8')
    print(output)


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[1])
