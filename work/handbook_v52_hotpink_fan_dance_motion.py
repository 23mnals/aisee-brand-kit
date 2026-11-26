"""Embed the approved hot-pink fan and dance redo alongside the other hot-pink clips."""
from hashlib import sha256

from handbook_v52_character_motion_review import review_clips


REVIEW = 'v5-2/review/预览/AISEE-hotpink-fan-dance-motion-review-v1.html'
REVIEW_SHA = '3efdd5e868b91f882902d8d81475764c8af4aef4c727fb379749e6c8c63ec7d1'
APPROVAL_QUOTE = '可以同步'
POSES = ('fan', 'dance')


def approved_hotpink_fan_dance_clips(root):
    snapshot = (root / REVIEW).read_bytes()
    if sha256(snapshot).hexdigest() != REVIEW_SHA:
        raise ValueError('The approved hot-pink fan and dance redo has changed')
    return review_clips(snapshot.decode('utf-8'), 'hotpink', 'createHotpinkFanDanceActions', POSES)
