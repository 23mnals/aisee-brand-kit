"""Pick the approved single-character clips from the frozen V4 review."""
from hashlib import sha256
from pathlib import Path
import re


APPROVED_LIME_REVIEW = '8ffc19624ddeab91f8e7daee0f471fa8e7b3534208181b587412d7d6e8f8f56c'
APPROVED_POSES = ('standard', 'wave', 'star', 'headphones', 'box')


def approved_lime_review(root):
    path = Path(root) / 'v5-2/review/预览/AISEE-lime-character-motion-review-v4.html'
    snapshot = path.read_bytes()
    if sha256(snapshot).hexdigest() != APPROVED_LIME_REVIEW:
        raise ValueError('The approved lime review V4 has changed')
    return snapshot.decode('utf-8')


def approved_lime_clips(root):
    page = approved_lime_review(root)
    script = re.search(r'<script>(.*?)</script>', page, re.S)[1]
    approved_motion = script[script.index('  const part ='):script.index('  function cape()')]
    lengths = dict(re.findall(r'([a-z]+): ([0-9]+[.][0-9]+)', re.search(r'const lengths = {([^}]+)}', script)[1]))
    clips = {}
    for pose in APPROVED_POSES:
        card = re.search(fr'<article class="motion-card" data-pose="{pose}" data-name="([^"]+)">(.*?)</article>', page, re.S)
        art = re.search(r'<svg [^>]*class="artwork"[^>]*>.*?</svg>', card[2], re.S)[0]
        clips[f'avatar-lime-{pose}-review'] = {
            'name': card[1], 'pose': pose, 'duration': float(lengths[pose]), 'svg': art,
        }
    return approved_motion, clips
