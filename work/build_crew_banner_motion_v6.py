"""Compose the selected handbook characters and attach SVG motion layers."""
import argparse
import base64
import gzip
import hashlib
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
CREW = [
    ('avatar-limegreen-magnifier', '拿放大镜', 111),
    ('avatar-lime-cape-review', '小小超人', 415),
    ('avatar-paleyellow-kite', '放风筝', 632),
    ('avatar-paleblue-stamp', '盖个章', 870),
    ('avatar-hotpink-bow', '系个蝴蝶结', 1099),
]
BASELINE = 176


def svg(tag, **attrs):
    return ET.Element(f'{{{NS}}}{tag}', attrs)


def child(parent, tag, **attrs):
    node = svg(tag, **attrs)
    parent.append(node)
    return node


def by_id(root, name):
    node = root.find(f".//*[@id='{name}']")
    if node is None:
        raise ValueError(f'Missing SVG layer {name}')
    return node


def outline_after(parent, original):
    outline = parent[list(parent).index(original) + 1]
    if 'data-brush-outline' not in outline.attrib:
        raise ValueError(f'Missing brush outline after {original.attrib}')
    return outline


def group_range(parent, originals, marker):
    first = list(parent).index(originals[0])
    group = svg('g', **{marker: ''})
    for node in originals:
        parent.remove(node)
        group.append(node)
    parent.insert(first, group)
    return group


def namespace_ids(source, prefix):
    ids = {node.get('id'): f'{prefix}-{node.get("id")}' for node in source.iter() if node.get('id')}

    def reference(match):
        return f'url(#{ids.get(match[1], match[1])})'

    for node in source.iter():
        for key, value in node.attrib.items():
            if key == 'id':
                node.set(key, ids[value])
            elif key.endswith('href') and value.startswith('#') and value[1:] in ids:
                node.set(key, f'#{ids[value[1:]]}')
            else:
                node.set(key, re.sub(r'url\(#([^)]*)\)', reference, value))


def read_handbook_characters(project):
    handbook = (project / 'v5-2/AISEE-brand-handbook.html').read_text(encoding='utf-8')
    chapter = handbook.split('<section class="chapter" id="chapter-09">', 1)[1]
    chapter = chapter.split('<section class="chapter" id="chapter-10">', 1)[0]
    assets, _ = json.JSONDecoder().raw_decode(handbook.split('const files=', 1)[1])
    characters = {}
    for key, label, _ in CREW:
        card = re.search(r'<figure\b[^>]*>(?:(?!</figure>).)*data-asset-preview="' +
                         re.escape(key) + r'"(?:(?!</figure>).)*</figure>', chapter, re.S)
        if not card or f'<figcaption>{label}</figcaption>' not in card[0]:
            raise ValueError(f'Handbook chapter 09 card missing or renamed: {key}')
        data_url = assets[key]['svg']
        if data_url.startswith('gzip:'):
            characters[key] = gzip.decompress(base64.b64decode(data_url[5:], validate=True))
        elif data_url.startswith('data:image/svg+xml;base64,'):
            characters[key] = base64.b64decode(data_url.split(',', 1)[1], validate=True)
        else:
            raise ValueError(f'Unexpected format for {key}')
    return characters


def attach_magnifier(source):
    arm = by_id(source, 'arm-layer')
    outline_after(arm, arm[0]).set('data-magnifier-arm', '')
    by_id(source, 'magnifier-layer').set('data-magnifier', '')
    by_id(source, 'magnifier-pupil').set('data-observation-pupil', '')


def attach_kite(source):
    thread = by_id(source, 'kite-thread')
    outline_after(source, thread).set('data-kite-thread', '')
    frame = by_id(source, 'kite-frame')
    frame.set('data-kite', '')
    tail = source[list(source).index(frame) + 1]
    if not tail.get('d', '').startswith('M228 79'):
        raise ValueError('Expected the original kite tail after its frame')
    group_range(source, [tail, outline_after(source, tail)], 'data-kite-tail')


def attach_bow(source):
    bow = by_id(source, 'bow')
    bow.set('data-bow', '')
    group_range(bow, list(bow)[:2], 'data-bow-ribbons')
    for side in ('left', 'right'):
        arm = by_id(source, f'{side}-arm')
        outline_after(source, arm).set(f'data-bow-arm-{side}', '')
        hand = by_id(source, f'{side}-hand')
        group_range(source, [hand, outline_after(source, hand)], f'data-bow-hand-{side}')


def attach_cape(source):
    layer = by_id(source, 'cape-layer')
    for path in layer:
        path.set('data-cape-fabric', '')
    arm = by_id(source, 'arm-layer')
    outline_after(arm, arm[0]).set('data-cape-arm', '')
    hands = by_id(source, 'hands-and-clasp')
    hand = by_id(source, 'hand')
    group_range(hands, [hand, outline_after(hands, hand)], 'data-cape-hand')
    by_id(source, 'cape-pupil').set('data-cape-gaze', '')
    by_id(source, 'wind').set('data-cape-wind', '')


def attach_stamp(source):
    arm = by_id(source, 'right-arm')
    outline_after(source, arm).set('data-stamp-arm', '')
    hand = by_id(source, 'right-hand')
    group_range(source, [hand, outline_after(source, hand)], 'data-stamp-hand')
    stamp = by_id(source, 'rubber-stamp')
    group_range(source, [stamp], 'data-stamp')
    postcard = by_id(source, 'postcard')
    mark = next((path for path in postcard if path.get('fill') == '#FC594C'), None)
    if mark is None:
        raise ValueError('Missing the original ink mark on the postcard')
    mark.set('data-stamp-ink', '')


ATTACH = {
    'avatar-limegreen-magnifier': attach_magnifier,
    'avatar-lime-cape-review': attach_cape,
    'avatar-paleyellow-kite': attach_kite,
    'avatar-paleblue-stamp': attach_stamp,
    'avatar-hotpink-bow': attach_bow,
}


def artwork(characters):
    scene = svg('svg', viewBox='0 0 1215 340', width='1215', height='340', role='img',
                **{'aria-labelledby': 'crew-banner-title crew-banner-desc'})
    child(scene, 'title', id='crew-banner-title').text = 'The See Crew · 手册人物 Banner'
    child(scene, 'desc', id='crew-banner-desc').text = '拿放大镜、小小超人、放风筝、盖个章、系个蝴蝶结。'
    definitions = child(scene, 'defs')
    child(scene, 'rect', width='1215', height='340', fill='#F7F6F4')

    for key, label, center in CREW:
        content = characters[key]
        source = ET.fromstring(content)
        ATTACH[key](source)
        eye = by_id(source, 'eye-layer')
        # Avatar eyes may use an alpha mask, or a transformed white path.
        mask = eye.find(f'.//{{{NS}}}mask')
        shape = next((mask if mask is not None else eye).iter(f'{{{NS}}}path'))
        shape.set('data-eye-white', '')
        eye.set('data-eye-layer', '')
        namespace_ids(source, f'crew-{key}')
        clip = child(definitions, 'clipPath', id=f'crew-{key}-eyelid')
        child(clip, 'path', d='M0 0H280V211H0Z', **{'data-lid': key})

        actor = child(scene, 'g', transform=f'translate({center} 64) scale(1.46) translate(-140 0)',
                      **{'data-actor': key, 'data-source-sha256': hashlib.sha256(content).hexdigest()})
        child(actor, 'title').text = label
        stage = child(actor, 'g', **{'data-stage': '', 'data-baseline': str(BASELINE)})
        for node in source:
            if node.tag in {f'{{{NS}}}title', f'{{{NS}}}desc'}:
                continue
            if node is eye:
                child(stage, 'g', **{'clip-path': f'url(#crew-{key}-eyelid)'}).append(node)
                child(stage, 'path', opacity='0', fill='none', stroke='#111111',
                      **{'stroke-width': '2.75', 'stroke-linecap': 'round', 'data-eye-closed': ''})
            else:
                stage.append(node)

    ET.indent(scene, space='  ')
    return ET.tostring(scene, encoding='unicode')


def build(project, output):
    scene = artwork(read_handbook_characters(project))
    template = Path(__file__).with_name('crew_banner_motion_v6.html.in').read_text(encoding='utf-8')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'the-see-crew-banner-v6.svg').write_text(scene + '\n', encoding='utf-8')
    (output / 'AISEE-five-character-motion-v6.html').write_text(
        template.replace('%%CREW_SVG%%', scene), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('project', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.project, args.output)
