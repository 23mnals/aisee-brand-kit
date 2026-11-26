"""Build the pale-yellow motion review from the current character artwork."""
from pathlib import Path
from xml.etree import ElementTree as ET

from build_crew_banner_motion_v6 import NS, by_id, child, namespace_ids, outline_after
from build_lime_character_motion_review import (
    crew_actor_svg, group, handbook_registry, mark, prepare_motion_art,
    render_card, render_review_page, source_svg, stroke_pair,
)
from handbook_v52_crew_banner import approved_crew_scene


def path_at(parent, prefix):
    return next(node for node in parent if node.get('d', '').startswith(prefix))


def arm_spine(parent, arm, name):
    spine = mark(outline_after(parent, arm), name)
    spine.set('data-arm-spine', arm.get('d'))


def arm_pair(art):
    for side in ('left', 'right'):
        arm_spine(art, by_id(art, f'{side}-arm'), f'{side}-arm')


def icecream_parts(art):
    mark(by_id(art, 'sun-cap'), 'cap')
    arm_spine(art, path_at(art, 'M197 139 C205'), 'arm')
    cone = by_id(art, 'icecream-cone')
    scoop = path_at(cone, 'M209 116')
    group(cone, list(cone)[list(cone).index(scoop):], 'scoop')
    hand = stroke_pair(art, art.find(f'{{{NS}}}circle[@cx="220"]'), 'hand')
    group(art, [cone, hand], 'held-cone')
    mark(by_id(art, 'icecream-spark'), 'spark')


def ukulele_parts(art):
    for identifier, name in (('fretting-arm-behind-neck', 'fret-arm'), ('strumming-arm-in-front-of-body', 'strum-arm')):
        arm = by_id(art, identifier)
        arm_spine(arm, arm[0], name)
    instrument = by_id(art, 'ukulele')
    group(art, [instrument], 'held-ukulele')
    grips = by_id(art, 'ukulele-grips')
    mark(grips, 'grips')
    hands = list(grips.findall(f'{{{NS}}}circle'))
    stroke_pair(grips, hands[0], 'strum-hand')
    stroke_pair(grips, hands[1], 'fret-hand')
    group(art, [grips], 'held-grips')
    stroke_pair(art, path_at(art, 'M210 77'), 'rest-note')
    notes = mark(child(art, 'g', fill='none', stroke='#111111',
                       **{'stroke-width': '1.85', 'stroke-linecap': 'round'}), 'notes')
    for _ in range(3):
        note = child(notes, 'g', opacity='0')
        child(note, 'path', d='M0 1 V-8 Q5-9 6-5')
        child(note, 'ellipse', cx='-2', cy='1', rx='2.6', ry='1.65', fill='#111111')


def letter_parts(art):
    arm_spine(art, path_at(art, 'M82 137'), 'left-arm')
    arm_spine(art, path_at(art, 'M196 137'), 'right-arm')
    mark(by_id(art, 'letter-and-grips'), 'held-letter')
    stroke_pair(art, path_at(art, 'M202 91'), 'spark')


def tray_parts(art):
    arm_pair(art)
    tray = by_id(art, 'dessert-tray')
    cup = path_at(tray, 'M144 134')
    handle = path_at(tray, 'M167 135')
    group(tray, [cup, outline_after(tray, cup), handle, outline_after(tray, handle)], 'cup')
    stroke_pair(tray, tray.find(f'{{{NS}}}circle[@cx="126"]'), 'cherry')
    hands = [stroke_pair(art, by_id(art, f'{side}-hand'), f'{side}-hand') for side in ('left', 'right')]
    group(art, [tray, *hands], 'held-tray')
    ticks = mark(child(tray, 'g', opacity='0', fill='none', stroke='#111111',
                       **{'stroke-width': '1.35', 'stroke-linecap': 'round'}), 'cup-ticks')
    child(ticks, 'path', d='M146 126 L142 124 M152 123 L150 119')


def pinwheel_parts(art):
    arm_pair(art)
    stroke_pair(art, by_id(art, 'left-hand'), 'left-hand')
    wheel = by_id(art, 'pinwheel')
    blade = path_at(wheel, 'M217 84 Q202')
    hub = wheel.find(f'{{{NS}}}circle')
    group(wheel, list(wheel)[list(wheel).index(blade):list(wheel).index(hub)], 'rotor')
    right = stroke_pair(art, by_id(art, 'right-hand'), 'right-hand')
    group(art, [wheel, right], 'held-pinwheel')
    stroke_pair(art, path_at(art, 'M248 78'), 'spin-marks')
    air = mark(child(art, 'g', fill='none', stroke='#686038', opacity='0',
                     **{'stroke-width': '1.55', 'stroke-linecap': 'round'}), 'breath')
    child(air, 'path')
    child(air, 'path')
    mark(child(art, 'ellipse', rx='3.1', ry='3.5', fill='#2A2520', opacity='0'), 'mouth')


CHARACTERS = (
    ('icecream', '冰淇淋时间', '球滑出去，赶紧用锥筒接住', icecream_parts),
    ('kite', '放风筝', '沿用 V6，尾结晚一点跟着风筝摆', None),
    ('ukulele', '弹一小曲', '短扫两下、晃两拍，最后一个音多留一会儿', ukulele_parts),
    ('letter', '寄封信', '把信抱近，停一拍，再双手递出去', letter_parts),
    ('tray', '端点心', '托盘一歪，赶紧把滑走的杯子稳住', tray_parts),
    ('pinwheel', '转风车', '吹一口停一拍，看叶片慢慢转停', pinwheel_parts),
)


def build(root):
    registry = handbook_registry(root)
    approved_art, choreography = approved_crew_scene(root)
    cards = []
    for pose, label, description, arrange in CHARACTERS:
        asset_id = f'avatar-paleyellow-{pose}'
        if pose == 'kite':
            artwork = crew_actor_svg(approved_art, asset_id)
        else:
            pupil_id = 'letter-pupil' if pose in ('tray', 'pinwheel') else None
            art = prepare_motion_art(source_svg(registry, asset_id), pose, closed_line=False, pupil_id=pupil_id)
            arrange(art)
            namespace_ids(art, f'paleyellow-{pose}')
            artwork = ET.tostring(art, encoding='unicode')
        cards.append(render_card(pose, label, description, artwork))
    code = (root / 'work/paleyellow_character_motion_v52.js').read_text()
    page = render_review_page(root, '浅黄', '#FCEB63', 'V1', cards, code, choreography)
    output = root / 'v5-2/review/预览/AISEE-paleyellow-character-motion-review-v1.html'
    output.write_text(page, encoding='utf-8')
    print(output)


if __name__ == '__main__':
    build(Path(__file__).resolve().parents[1])
