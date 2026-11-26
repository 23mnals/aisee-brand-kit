"""Use the approved lime-green motion and artwork from the exact review."""
from hashlib import sha256
import re


REVIEW_SHAS = {
    1: 'eac62bb9f2980018b4beab4f1938ed025603f719d7cc8a9994757563ffdace71',
    2: '7d087d44d9c0a1498e1f6d116409f087cd065c479c3c1ea031f71091277c4a16',
}
APPROVED_POSES = ('reading', 'flag', 'party', 'camera', 'space')


def approved_limegreen_review(root, version=2):
    path = root / f'v5-2/review/预览/AISEE-limegreen-character-motion-review-v{version}.html'
    snapshot = path.read_bytes()
    if sha256(snapshot).hexdigest() != REVIEW_SHAS[version]:
        raise ValueError(f'The reviewed lime-green V{version} has changed')
    return snapshot.decode('utf-8')


def approved_limegreen_clips(root):
    page = approved_limegreen_review(root)
    script = re.search(r'<script>(.*?)</script>', page, re.S)[1]
    rig = script[script.index('  const part ='):script.index('  function magnifierMotion()')]
    lengths = dict(re.findall(r'([a-z]+): (\d+\.\d+)', re.search(r'  const lengths = {([^}]+)}', script)[1]))
    clips = {}
    actions = []
    # The magnifier is already available through the V6 Banner motions.
    for pose in APPROVED_POSES:
        card = re.search(fr'<article class="motion-card" data-pose="{pose}" data-name="([^"]+)">(.*?)</article>', page, re.S)
        art = re.search(r'<svg [^>]*class="artwork"[^>]*>.*?</svg>', card[2], re.S)[0]
        actions.append(re.search(fr'  function {pose}\(art\) {{.*?\n  }}', script, re.S)[0])
        clips[f'avatar-limegreen-{pose}'] = {
            'name': card[1], 'pose': pose, 'duration': float(lengths[pose]), 'svg': art,
        }
    factory = ('function createLimegreenActions() {\n' + rig + '\n'.join(actions)
               + '\n  return { ' + ', '.join(APPROVED_POSES) + ' };\n}')
    return factory, clips


def approved_limegreen_archive(root):
    page = approved_limegreen_review(root, 1)
    for pose in ('reading', 'party'):
        page, cards = re.subn(fr'\s*<article class="motion-card" data-pose="{pose}".*?</article>', '', page, flags=re.S)
        page, actions = re.subn(fr'  function {pose}\(art\) {{.*?\n  }}\n\n', '', page, flags=re.S)
        if cards != 1 or actions != 1:
            raise ValueError(f'Expected a single V1 card and action for {pose}')
        page = page.replace(f', {pose},', ',')
        page = re.sub(fr'(?<=, )\b{pose}: \d+\.\d+, ', '', page, count=1)
    return page
