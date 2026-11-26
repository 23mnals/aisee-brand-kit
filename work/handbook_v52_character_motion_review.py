"""Reuse approved SVG clips directly from a frozen character review."""
from hashlib import sha256
import re


def read_motion_review(root, family, version, digest):
    path = root / f'v5-2/review/预览/AISEE-{family}-character-motion-review-v{version}.html'
    snapshot = path.read_bytes()
    if sha256(snapshot).hexdigest() != digest:
        raise ValueError(f'The reviewed {family} V{version} has changed')
    return snapshot.decode('utf-8')


def review_durations(source):
    return dict(re.findall(r'(\w+): (\d+\.\d+)', re.search(r'const lengths = {([^}]+)}', source)[1]))


def review_clips(page, family, factory_name, poses):
    script = re.search(r'<script>(.*?)</script>', page, re.S)[1]
    durations = review_durations(script)
    first = next(iter(durations))
    rig = script[script.index('  const part ='):script.index(f'  function {first}(art)')]
    clips, actions = {}, []
    for pose in poses:
        card = re.search(fr'<article class="motion-card" data-pose="{pose}" data-name="([^"]+)">(.*?)</article>', page, re.S)
        art = re.search(r'<svg [^>]*class="artwork"[^>]*>.*?</svg>', card[2], re.S)[0]
        actions.append(re.search(fr'  function {pose}\(art\) {{.*?\n  }}', script, re.S)[0])
        clips[f'avatar-{family}-{pose}'] = {'name': card[1], 'pose': pose, 'duration': float(durations[pose]), 'svg': art}
    factory = (f'function {factory_name}() {{\n' + rig + '\n'.join(actions)
               + '\n  return { ' + ', '.join(poses) + ' };\n}')
    return factory, clips


def review_subset(page, poses, label):
    durations = review_durations(page)
    action_map = re.search(r'const poses = {([^}]+)}', page)[1]
    entries = {action.split(':', 1)[0].strip(): action.strip() for action in action_map.split(',')}
    for pose in (pose for pose in durations if pose not in poses):
        action = entries[pose].split(':')[-1].strip()
        page, cards = re.subn(fr'\s*<article class="motion-card" data-pose="{pose}".*?</article>', '', page, flags=re.S)
        page, actions = re.subn(fr'  function {action}\([^)]*\) {{.*?\n  }}\n\n', '', page, flags=re.S)
        if cards != 1 or actions != 1:
            raise ValueError(f'Expected one card and action for {pose}')
    actions = ', '.join(entries[pose] for pose in poses)
    lengths = ', '.join(f'{pose}: {durations[pose]}' for pose in poses)
    page = re.sub(r'const poses = {[^}]+}', f'const poses = {{ {actions} }}', page, count=1)
    page = re.sub(r'const lengths = {[^}]+}', f'const lengths = {{ {lengths} }}', page, count=1)
    return page.replace('aria-label="六款人物动作"', f'aria-label="{label}"')
